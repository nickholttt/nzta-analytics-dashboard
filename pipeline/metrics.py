"""Per-dataset figures for the manifest: month counts, unmapped rates, coverage, data-quality counts,
the moving cutoff, the used-import age report and mild hybrid identification coverage."""

from __future__ import annotations

import statistics
from collections import Counter
from datetime import date

from . import normalise, reference
from .contract import UNDEFINED, UNMAPPED
from .normalise import SOURCE_SUFFIX, lit
from .reference import quote


def month_add(d: date, months: int) -> date:
    year, month = divmod(d.year * 12 + d.month - 1 + months, 12)
    return date(year, month + 1, 1)


def date_sql(d: date) -> str:
    return f"DATE {lit(d.isoformat())}"


def dataset_filter(require: list[str], snapshot_month: date) -> str:
    return " AND ".join([quote(c) for c in require] + ["reg_month IS NOT NULL", f"reg_month <= {date_sql(snapshot_month)}"])


def month_counts(con, ds: str) -> dict[str, int]:
    rows = con.execute(f"SELECT reg_month, CAST(coalesce(sum(weight), 0) AS BIGINT) FROM dims WHERE {ds} GROUP BY 1 ORDER BY 1").fetchall()
    return {m.strftime("%Y-%m"): int(n) for m, n in rows}


def latest_month_deviation(counts: dict[str, int], snapshot_month: date, window: int) -> float | None:
    previous = [counts.get(month_add(snapshot_month, -k).strftime("%Y-%m"), 0) for k in range(1, window + 1)]
    median = statistics.median(previous)
    if not median:
        return None
    return (counts.get(snapshot_month.strftime("%Y-%m"), 0) - median) / median


def unmapped_rates(con, derived) -> dict[str, float]:
    if not derived:
        return {}
    parts = [f"CAST(coalesce(sum(weight) FILTER (WHERE {d.unmapped_column}), 0) AS DOUBLE) / nullif(sum(weight), 0)" for d in derived]
    values = con.execute(f"SELECT {', '.join(parts)} FROM dims").fetchone()
    return {d.dim_id: round(v or 0.0, 6) for d, v in zip(derived, values)}


def unmapped_guard(con, derived, g: dict, start: date, end: date, window: int) -> dict:
    """Both bases of the unmapped guard for each dimension in abort_on_unmapped: every in-scope row, and in-scope rows
    first registered in the trailing window. Headroom is how many more rows could be unmapped before the run aborts."""
    guarded = [d for d in derived if d.dim_id in g["abort_on_unmapped"]]
    if not guarded:
        return {}
    trailing = f"reg_month BETWEEN {date_sql(start)} AND {date_sql(end)}"
    w = lambda cond=None: f"CAST(coalesce(sum(weight){f' FILTER (WHERE {cond})' if cond else ''}, 0) AS BIGINT)"
    parts = [w(), w(trailing)]
    for d in guarded:
        parts += [w(d.unmapped_column), w(f"{d.unmapped_column} AND {trailing}")]
    values = con.execute(f"SELECT {', '.join(parts)} FROM dims").fetchone()

    def basis(rows: int, unmapped: int, abort: float, warn: float | None = None) -> dict:
        doc = {"rows": rows, "unmapped": unmapped, "rate": round(unmapped / rows, 6) if rows else None}
        if warn is not None:
            doc["warn_above"] = warn
        doc["abort_above"] = abort
        doc["headroom_rows"] = int(abort * rows) - unmapped
        return doc

    out = {}
    for i, d in enumerate(guarded):
        whole, recent = values[2 + 2 * i], values[3 + 2 * i]
        out[d.dim_id] = {
            "whole_run": basis(values[0], whole, g["max_unmapped_rate"]),
            "trailing": {"window_months": window,
                         **basis(values[1], recent, g["max_unmapped_rate_trailing"], g["warn_unmapped_rate_trailing"])},
        }
    return out


def hybrid_base(ds: str, conditions: dict[str, str]) -> str:
    """The vehicles of a dataset that are recorded under a hybrid code, as a condition on `rows`: the dataset's own row set
    `ds` (dataset_filter), with a hybrid code. `ds` holds the dataset's own scope flag (it is in its `require`), so a wider
    scope is counted as it counts. A window is a further condition on `reg_month`."""
    return f"{ds} AND {conditions['source_hybrid']}"


def hybrid_conditions(cfg) -> dict[str, str]:
    """The conditions on `rows` that mild hybrid identification coverage counts with (docs/METRICS.md), as SQL: the vehicles
    recorded under a hybrid code (`source_hybrid`), and which of them are identified mild, identified full or identified by the
    code mapping alone. `against_high` is what the figure at high confidence only leaves out of its numerator: a vehicle that is
    no mild call at the high level, not identified by the code mapping alone, and not a full call at the high level (which
    leaves the denominator). hybrid_coverage and anything that lists the vehicles behind its figure read them from here."""
    h = cfg.pipeline["hybrid_classification"]
    keys, kind = reference.hybrid_keys(cfg), h["types"]
    shown, recorded = cfg.pipeline["engine"]["field"], cfg.pipeline["engine"]["field"] + SOURCE_SUFFIX

    def among(column: str, values: set[str]) -> str:
        return f"coalesce({quote(column)} IN ({', '.join(lit(v) for v in sorted(values)) or 'NULL'}), FALSE)"

    classified_mild = f"coalesce(hybrid_class = {lit(kind['mild'])}, FALSE)"
    code_default = f"(hybrid_class IS NULL AND {among(recorded, keys['mild'])})"
    full = f"coalesce(hybrid_class = {lit(kind['full'])}, FALSE)"
    at_high = f"coalesce(hybrid_confidence = {lit(h['high_confidence_level'])}, FALSE)"
    return {
        "among_shown_mild": among(shown, keys["mild"]),
        "source_hybrid": among(recorded, keys["source_hybrid"]),
        "classified_mild": classified_mild,
        "code_default": code_default,
        "mild": f"({classified_mild} OR {code_default})",
        "full": full,
        "against_high": f"NOT ({classified_mild} AND {at_high}) AND NOT {code_default} AND NOT ({full} AND {at_high})",
    }


def hybrid_coverage(con, cfg, ds: str, start: date, end: date, window: int) -> tuple[dict, dict[str, tuple[int, int]]]:
    """mild_hybrid_identification_coverage for one dataset (docs/METRICS.md): of the vehicles recorded under a hybrid
    code, how many are identified mild, identified full, or unknown, and the label the category must carry. Also the
    whole counts behind the figure at high confidence only, (numerator, denominator) for the whole history and the
    trailing window: the decisions taken on it compare these, not the figure rounded for the manifest."""
    from .outputs import weight_expr
    h = cfg.pipeline["hybrid_classification"]
    c = hybrid_conditions(cfg)
    classified_mild, code_default, mild, full = c["classified_mild"], c["code_default"], c["mild"], c["full"]
    wcol = weight_expr(con, "rows")
    w = lambda cond=None: f"CAST(coalesce(sum({wcol}){f' FILTER (WHERE {cond})' if cond else ''}, 0) AS BIGINT)"
    measures = [
        w(), w(mild), w(full),
        w(f"NOT {mild} AND NOT {full}"), w(code_default),
        w(f"{full} AND hybrid_confidence = {lit(h['high_confidence_level'])}"),
    ] + [w(f"{classified_mild} AND hybrid_confidence = {lit(level)}") for level in h["confidence_levels"]]
    base = hybrid_base(ds, c)

    def basis(where: str) -> tuple[dict, tuple[int, int]]:
        n, identified, full_n, unknown, code, full_high, *levels = con.execute(f"SELECT {', '.join(measures)} FROM rows WHERE {where}").fetchone()
        by_confidence = dict(zip(h["confidence_levels"], levels))
        doc = {
            "source_hybrids": n,
            "identified_mild": identified,
            "identified_full": full_n,
            "unknown": unknown,
            "coverage_stated_confidence": None,
            "coverage_high_confidence_only": None,
            "mild_share_of_source_hybrids": round(identified / n, 4) if n else None,
            "identified_mild_by_confidence": {**by_confidence, "code_default": code},
        }
        # High confidence only: a classification below the high level counts as no classification, whichever way it
        # points. A mild row below it counts as unknown, as does a full row below it, which would otherwise leave the
        # denominator on the strength of a call that may be wrong (a mild hybrid missed). A full row at the high level
        # leaves the denominator, as at stated confidence. Vehicles identified by the code mapping alone rest on no
        # nameplate call, so they count at both levels.
        high = by_confidence[h["high_confidence_level"]] + code
        denominator = identified + unknown
        denominator_high = denominator + (full_n - full_high)
        if denominator:
            doc["coverage_stated_confidence"] = round(identified / denominator, 4)
        if denominator_high:
            doc["coverage_high_confidence_only"] = round(high / denominator_high, 4)
        return doc, (high, denominator_high)

    whole, whole_counts = basis(base)
    recent, recent_counts = basis(f"{base} AND reg_month BETWEEN {date_sql(start)} AND {date_sql(end)}")
    disagreeing = con.execute(f"""
        SELECT CAST(coalesce(sum({wcol}), 0) AS BIGINT) FROM rows WHERE {base}
          AND (({classified_mild} AND NOT {c['among_shown_mild']}) OR ({full} AND {c['among_shown_mild']}))
    """).fetchone()[0]
    figures = [b["coverage_stated_confidence"] for b in (whole, recent) if b["coverage_stated_confidence"] is not None]
    complete = bool(figures) and min(figures) >= h["complete_at_coverage"]
    # The split is judged on the trailing figure at high confidence, the stricter of the two trailing figures, from the
    # whole counts and not the figure rounded for the manifest: "at or above the threshold publishes" holds to the last
    # vehicle. A division of whole counts is correctly rounded, so a ratio equal to the threshold compares equal to it.
    # A window with no hybrid to count has nothing to divide wrongly, so it is not withheld.
    high, denominator = recent_counts
    publish_at = h["publish_split_at_trailing_high_confidence_coverage"]
    block = {
        "all_time": whole,
        "trailing": {"window_months": window, **recent},
        "complete_at_coverage": h["complete_at_coverage"],
        "warn_below_trailing_high_confidence_coverage": h["warn_below_trailing_high_confidence_coverage"],
        "publish_split_at_trailing_high_confidence_coverage": publish_at,
        "mild_split_published": not denominator or high / denominator >= publish_at,
        "label": h["labels"]["complete" if complete else "partial"],
        "classification_disagrees_with_powertrain": disagreeing,
    }
    return block, {"all_time": whole_counts, "trailing": recent_counts}


def coverage(con, derived, ds: str, start: date, end: date, window: int) -> dict:
    tokens = f"({lit(UNDEFINED)}, {lit(UNMAPPED)})"
    named = [d for d in derived if d.kind != "band"]
    parts = ["CAST(coalesce(sum(weight) FILTER (WHERE has_engine AND fc_status = 'valid'), 0) AS DOUBLE) / nullif(sum(weight) FILTER (WHERE has_engine), 0)"]
    parts += [f"CAST(coalesce(sum(weight) FILTER (WHERE {d.column} NOT IN {tokens}), 0) AS DOUBLE) / nullif(sum(weight), 0)" for d in named]
    values = con.execute(
        f"SELECT {', '.join(parts)} FROM dims WHERE {ds} AND reg_month BETWEEN {date_sql(start)} AND {date_sql(end)}"
    ).fetchone()
    return {
        "window_months": window,
        "fuel_consumption": round(values[0] or 0.0, 4),
        "dimensions": {d.dim_id: round(v or 0.0, 4) for d, v in zip(named, values[1:])},
    }


def quality_counts(con, derived, require: list[str], snapshot_month: date) -> dict:
    member = " AND ".join(quote(c) for c in require) or "TRUE"
    ds = dataset_filter(require, snapshot_month)
    w = lambda cond: f"CAST(coalesce(sum(weight) FILTER (WHERE {cond}), 0) AS BIGINT)"
    no_month, after = con.execute(
        f"SELECT {w('reg_month IS NULL')}, {w(f'reg_month > {date_sql(snapshot_month)}')} FROM dims WHERE {member}"
    ).fetchone()
    bands = {}
    band_dims = [d for d in derived if d.kind == "band"]
    # Single scan of dims for fuel consumption quality + all banded dimensions together.
    q_parts = [
        w("has_engine AND fc_status = 'parse_failure'"),
        w("has_engine AND fc_status = 'out_of_range'"),
        w("has_engine = FALSE AND fc_status <> 'missing'"),
        w("fuel_alternative IS NOT NULL AND fuel_alternative <> fuel_primary"),
    ]
    for d in band_dims:
        bv, bm, bs = (quote(f"{p}__{d.dim_id}") for p in ("bv", "bm", "bs"))
        q_parts += [w(bm), w(bs), w(f"{bv} < 0"), w(f"{bv} >= 0 AND {d.column} = {lit(d.band_unknown)}")]
    q_vals = con.execute(f"SELECT {', '.join(q_parts)} FROM dims WHERE {ds}").fetchone()
    parse, out_of_range, no_engine, alternative = q_vals[:4]
    for i, d in enumerate(band_dims):
        missing, sentinel, negative, out = q_vals[4 + 4 * i:8 + 4 * i]
        bands[d.dim_id] = {"source_missing": missing, "source_sentinel": sentinel, "negative": negative, "out_of_bands": out}
    return {
        "no_registration_month": no_month,
        "registration_after_snapshot": after,
        "bands": bands,
        "fuel_consumption": {"parse_failures": parse, "out_of_range": out_of_range, "on_no_engine": no_engine},
        "alternative_fuel_differs": alternative,
    }


def used_import_years(con, cfg, ds: str, start: date, end: date) -> tuple[Counter, Counter]:
    labels = ", ".join(lit(x) for x in cfg.pipeline["used_imports"]["status_labels"])
    rows = con.execute(f"""
        SELECT vehicle_year, registration_year, CAST(coalesce(sum(weight), 0) AS BIGINT) FROM dims
        WHERE {ds} AND status_label IN ({labels}) AND vehicle_year IS NOT NULL
          AND reg_month BETWEEN {date_sql(start)} AND {date_sql(end)}
        GROUP BY 1, 2
    """).fetchall()
    by_vehicle_year, by_age = Counter(), Counter()
    for vehicle_year, registration_year, n in rows:
        by_vehicle_year[int(vehicle_year)] += n
        by_age[int(registration_year) - int(vehicle_year)] += n
    return by_vehicle_year, by_age


def moving_cutoff(by_vehicle_year: Counter, snapshot_year: int, cfg) -> tuple[int | None, int | None]:
    """Oldest vehicle year below the exemption age that arrives in volume, with a cliff to the year before it."""
    rule = cfg.pipeline["moving_cutoff"]
    total = sum(by_vehicle_year.values())
    if not total:
        return None, None
    for year in sorted((y for y in by_vehicle_year if snapshot_year - y < rule["exemption_age"]), reverse=True):
        older_is_exempt = snapshot_year - (year - 1) >= rule["exemption_age"]
        if (not older_is_exempt and by_vehicle_year[year] >= rule["min_share"] * total
                and by_vehicle_year.get(year - 1, 0) * rule["cliff_ratio"] < by_vehicle_year[year]):
            return year, snapshot_year - year
    return None, None


def age_report(by_age: Counter, cfg, window: int) -> dict:
    rule = cfg.pipeline["used_import_age_report"]
    valid = {a: n for a, n in by_age.items() if a >= 0}
    total = sum(valid.values())
    if not total:
        return {"window_months": window, "rows": 0}
    running, median = 0, None
    for age in sorted(valid):
        running += valid[age]
        if running * 2 >= total:
            median = age
            break
    shares = {str(a): round(valid.get(a, 0) / total, 4) for a in range(rule["max_age"] + 1)}
    shares[f"{rule['max_age'] + 1}+"] = round(sum(n for a, n in valid.items() if a > rule["max_age"]) / total, 4)
    cluster = sum(n for a, n in valid.items() if rule["cluster_min"] <= a <= rule["cluster_max"])
    return {
        "window_months": window,
        "rows": total,
        "median": median,
        "mode": max(valid, key=lambda a: (valid[a], -a)),
        "cluster": [rule["cluster_min"], rule["cluster_max"]],
        "share_cluster": round(cluster / total, 4),
        "shares": shares,
    }


def coverage_problems(cfg, dim: dict, vocabulary: set[str] | None) -> list[str]:
    """What a dimension's `coverage` block (config/dimensions.json) gets wrong, found before anything is counted: a value it names
    that the dimension never produces, a flag of `rows` or an import status label that does not exist, or thresholds that are not
    in order. A guard that quietly judged nothing would be worse than none."""
    spec, who = dim["coverage"], f"dimension {dim['id']}"
    problems = []
    named = [spec["not_known"], *spec["pool"]]
    if vocabulary is not None and set(named) - vocabulary:
        problems.append(f"{who}: coverage names {sorted(set(named) - vocabulary)}, which the dimension never produces")
    if spec["not_known"] not in spec["pool"]:
        problems.append(f"{who}: coverage's pool must hold the value for not known, {spec['not_known']!r}")
    flags = {*normalise.scope_columns(cfg), "fleet_entry"}
    if set(spec["over"]["require"]) - flags:
        problems.append(f"{who}: coverage requires {sorted(set(spec['over']['require']) - flags)}, which are not flags of rows ({sorted(flags)})")
    status = cfg.pipeline["scope"]["status"]
    labels = {r[status["label"]] for r in reference.read(cfg.reference(status["file"]))}
    if set(spec["over"]["status_labels"]) - labels:
        problems.append(f"{who}: coverage names the import statuses {sorted(set(spec['over']['status_labels']) - labels)}, which {status['file']} does not hold")
    if not 0 <= spec["live_at"] <= spec["warn_below"] <= 1:
        problems.append(f"{who}: coverage needs 0 <= live_at <= warn_below <= 1")
    return problems


def dimension_coverage(con, d, spec: dict, snapshot_month: date, window_start: date, window: int) -> dict:
    """How much of a pool of vehicles a dimension places, over the vehicles of the register `over` describes (the flags of `rows`
    they must hold and the import statuses they must have), first registered by the snapshot month. The pool is the vehicles whose
    value is one of `pool`; `not_known` is the value that says the dimension could not place one, so coverage is the share of the
    pool that is not that value. Counted twice: over the trailing window and over every month. Whole counts are kept, so a
    judgement against a threshold is made on them and not on the rounded figure published (as the mild hybrid split is)."""
    over = spec["over"]
    flags = " AND ".join(quote(f) for f in over["require"])
    labels = ", ".join(lit(x) for x in over["status_labels"])
    pool, unknown = ", ".join(lit(v) for v in spec["pool"]), lit(spec["not_known"])
    base = f"{flags} AND r.status_label IN ({labels}) AND r.reg_month IS NOT NULL AND r.reg_month <= {date_sql(snapshot_month)}"
    trailing = f"r.reg_month BETWEEN {date_sql(window_start)} AND {date_sql(snapshot_month)}"
    w = lambda cond: f"CAST(coalesce(sum(r.weight) FILTER (WHERE {cond}), 0) AS BIGINT)"
    values = con.execute(f"""
        SELECT {w(f'v IN ({pool}) AND {trailing}')}, {w(f'v = {unknown} AND {trailing}')},
               {w(f'v IN ({pool})')}, {w(f'v = {unknown}')}
        FROM (SELECT {d.expr} AS v, r.weight, r.reg_month, r.status_label FROM rows r {' '.join(d.joins)} WHERE {base}) r
    """).fetchone()

    def basis(vehicles: int, not_known: int) -> dict:
        return {"vehicles": vehicles, "not_known": not_known, "coverage": round((vehicles - not_known) / vehicles, 4) if vehicles else None}

    return {
        "not_known": spec["not_known"],
        "pool": spec["pool"],
        "status_labels": over["status_labels"],
        "trailing": {"window_months": window, **basis(values[0], values[1])},
        "all_time": basis(values[2], values[3]),
        "warn_below_coverage": spec["warn_below"],
        "live_at_coverage": spec["live_at"],
        "counts": {"trailing": (values[0], values[1])},
    }
