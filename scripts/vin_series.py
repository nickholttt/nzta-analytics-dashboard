"""Proposes a passenger segment for the nameplates the list leaves Unknown, from the maker's VIN series.

    python -I scripts/vin_series.py <register parquet with VIN11> --out <csv outside the repository>
                                    [--months N] [--min-known N] [--min-agree SHARE] [--top N]
                                    (from the repository root)

Many used imports are recorded under a variant name (a trim or engine code) instead of the nameplate, so passenger_segment.csv has
no row for them. The maker's VIN groups the variants of one model: a vehicle's series key is the first characters of its VIN and
the characters that say the model (config/pipeline.json, vin_series, which also says which VINs carry no key). Where the vehicles
of a series that the list does classify (all years) agree on one class, an Unknown vehicle of the same series is proposed that
class. Needs at least --min-known classified vehicles (default 20) of which at least --min-agree (default 0.95) share one class.

The register file is private: it holds VIN11, the postcode and the district, and must never be in the repository. This script reads
it, builds `rows` with the pipeline's own code (the brand registry, the model registry, the sentinels and every model class file,
so "classified" means what the build means) and writes only counts per make, model and series key to --out, which must be outside
the repository. No VIN and no postcode or district is written or printed beyond the series key. A maintainer script, run by hand;
the pipeline never runs it. A proposal becomes a row of passenger_segment.csv only after review (docs/VEHICLE_CLASSES.md).
"""

import argparse
import csv
import json
import shutil
import sys
import tempfile
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pipeline import config, derive, metrics, normalise, reference, schema  # noqa: E402
from pipeline.errors import GuardrailError  # noqa: E402

QUOTE = reference.quote
LIT = normalise.lit


def arguments(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("register", help="the private parquet of the register, with the VIN field named in config (vin_series.field)")
    parser.add_argument("--out", required=True, help="the CSV to write: a path outside the repository")
    parser.add_argument("--months", type=int, default=12, help="the trailing window of months, ending at the register's latest month, whose Unknown vehicles are proposed for")
    parser.add_argument("--min-known", type=int, default=20, help="classified vehicles a series needs before it proposes anything")
    parser.add_argument("--min-agree", type=float, default=0.95, help="the share of a series' classified vehicles that must be of one class")
    parser.add_argument("--top", type=int, default=30, help="how many proposals to print, by Unknown vehicles")
    return parser.parse_args(argv)


def inside(path: Path, folder: Path) -> bool:
    path, folder = path.resolve(), folder.resolve()
    return path == folder or folder in path.parents


def in_a_work_tree(path: Path) -> bool:
    # Any checkout or worktree, not only this one: a run from one worktree must not write into another.
    resolved = path.resolve()
    return any((p / ".git").exists() for p in (resolved, *resolved.parents))


def series_key_sql(vin: str, v: dict) -> str:
    """The series key of a VIN column, as config says: NULL where the VIN has no key."""
    def part(p: dict) -> str:
        return f"substr({vin}, {int(p['start'])}, {int(p['length'])})"

    reaches = max(int(v[k]["start"]) + int(v[k]["length"]) - 1 for k in ("wmi", "key", "filler_key"))
    skipped = " OR ".join(f"substr({vin}, 1, {len(prefix)}) = {LIT(prefix.upper())}" for prefix in v["skip_prefixes"]) or "FALSE"
    return (f"CASE WHEN {vin} IS NOT NULL AND length({vin}) >= {reaches} AND NOT ({skipped}) "
            f"THEN {part(v['wmi'])} || '|' || CASE WHEN {part(v['key'])} = {LIT(v['filler'])} THEN {part(v['filler_key'])} ELSE {part(v['key'])} END END")


def load_register(con, cfg, register: Path, types: dict[str, str], vin_field: str) -> int:
    """`raw` from the parquet, with the register's own columns as the pull types them. The parquet has no object id, so one is
    numbered; any other configured field the file lacks is an error, not a column of nulls."""
    present = {r[0] for r in con.execute(f"DESCRIBE SELECT * FROM read_parquet({LIT(register.as_posix())})").fetchall()}
    if vin_field not in present:
        raise GuardrailError("pull", f"{register.name} has no {vin_field} column: it is not the private register file")
    object_id = cfg.source_field("object_id")
    missing = sorted(n for n in types if n not in present and n != object_id)
    if missing:
        raise GuardrailError("schema", f"{register.name} lacks the register fields {missing}")
    columns = [f"row_number() OVER () AS {QUOTE(n)}" if n == object_id and n not in present else f"CAST({QUOTE(n)} AS {t}) AS {QUOTE(n)}" for n, t in types.items()]
    columns.append(QUOTE(vin_field))
    con.execute(f"CREATE OR REPLACE TABLE raw AS SELECT {', '.join(columns)} FROM read_parquet({LIT(register.as_posix())})")
    return con.execute("SELECT count(*) FROM raw").fetchone()[0]


def snapshot_month(con, cfg):
    """The register's latest month as the pipeline reads it: the latest month that holds at least `min_share_of_trailing_median`
    of the median of the months before it (pipeline.json, snapshot), so a few rows dated later are not taken for a month."""
    import statistics
    window, share = cfg.pipeline["trailing_window_months"], cfg.pipeline["snapshot"]["min_share_of_trailing_median"]
    totals = dict(con.execute("SELECT reg_month, count(*) FROM rows WHERE reg_month IS NOT NULL GROUP BY 1 ORDER BY 1").fetchall())
    months = sorted(totals)
    for i in range(len(months) - 1, -1, -1):
        before = [totals[m] for m in months[max(0, i - window):i]]
        if not before or totals[months[i]] >= share * statistics.median(before):
            return months[i]
    raise GuardrailError("snapshot", "the register has no month of first registrations")


def main(argv: list[str] | None = None) -> int:
    args = arguments(argv)
    cfg = config.load()
    v = cfg.pipeline["vin_series"]
    register, out = Path(args.register), Path(args.out)
    for label, path in (("the register file", register), ("--out", out)):
        if inside(path, config.ROOT) or in_a_work_tree(path):
            sys.exit(f"{label} is inside the repository ({path.name}): the register carries VINs, and nothing derived from them may be kept here. Use a path outside it.")
    if not register.is_file():
        sys.exit(f"{register.name} is not a file")
    if not 0 < args.min_agree <= 1 or args.min_known < 1 or args.months < 1:
        sys.exit("--min-agree must be in (0, 1], --min-known and --months at least 1")
    out.parent.mkdir(parents=True, exist_ok=True)

    p = cfg.pipeline
    expected = json.loads(cfg.path("expected_schema").read_text(encoding="utf-8"))
    types = schema.pull_types(expected, list(p["fields"].values()))
    names = {f["name"] for f in expected["fields"]}
    # DuckDB would spill to a folder under the working directory, which is the repository: keep it beside the output.
    spill = Path(tempfile.mkdtemp(prefix="vin_series_", dir=out.parent))
    con = duckdb.connect()
    con.execute(f"SET temp_directory = {LIT(spill.as_posix())}")
    try:
        load_register(con, cfg, register, types, v["field"])
        normalise.build_src(con, cfg, types, names, extra=[v["field"]])
        con.execute("DROP TABLE raw")
        normalise.build_rows(con, cfg)
        con.execute("DROP TABLE src")
        dim = next((d for d in cfg.dimensions["dimensions"] if d["id"] == v["section_dimension"]), None)
        if dim is None:
            sys.exit(f"config/pipeline.json vin_series names the dimension {v['section_dimension']!r}, which config/dimensions.json has not")
        section = derive.derive(con, cfg, dim, 0, 0)
        classes = [m["column"] for m in reference.model_class_blocks(cfg) if m["column"] == "passenger_class"]
        if not classes:
            sys.exit("pipeline.json has no model class block that fills passenger_class")
        snapshot = snapshot_month(con, cfg)
        start = metrics.month_add(snapshot, -(args.months - 1))
        ds = metrics.dataset_filter(v["require"], snapshot)
        key = series_key_sql(f"upper(r.{QUOTE(v['field'])})", v)
        con.execute(f"""
            CREATE TABLE passenger AS
            SELECT r.make_final AS make, r.model_final AS model, r.body_type AS body, r.status_label AS status, r.reg_month,
                   r.passenger_class AS cls, {key} AS series
            FROM rows r
            WHERE {ds} AND ({section.expr}) = {LIT(v['section_value'])}
        """)
        con.execute("DROP TABLE rows")
        report(con, args, out, snapshot, start)
    except GuardrailError as exc:
        sys.exit(f"the register could not be read: {exc}")
    finally:
        con.close()
        shutil.rmtree(spill, ignore_errors=True)
    return 0


def report(con, args, out: Path, snapshot, start) -> None:
    window = f"reg_month BETWEEN {metrics.date_sql(start)} AND {metrics.date_sql(snapshot)}"
    statuses = [r[0] for r in con.execute(f"SELECT DISTINCT status FROM passenger WHERE {window} AND cls IS NULL ORDER BY 1").fetchall()]
    known = "series IS NOT NULL AND cls IS NOT NULL"
    # Known: every classified vehicle of the series, all years. Its class is the one most of them share, with the share.
    con.execute(f"""
        CREATE TABLE series AS
        SELECT series, sum(n) AS known, arg_max(cls, n) AS leading, max(n) / sum(n) AS agreement,
               string_agg(cls || ' ' || n, ', ' ORDER BY n DESC, cls) AS classes
        FROM (SELECT series, cls, count(*) n FROM passenger WHERE {known} GROUP BY ALL) GROUP BY series
    """)
    con.execute(f"CREATE TABLE sibling AS SELECT series, make, model, count(*) n FROM passenger WHERE {known} GROUP BY ALL")
    con.execute("""
        CREATE TABLE sibling_names AS
        SELECT series, string_agg(make || ' ' || model || ' ' || n, ' | ' ORDER BY n DESC, make, model) AS siblings
        FROM (SELECT *, row_number() OVER (PARTITION BY series ORDER BY n DESC, make, model) AS place FROM sibling)
        WHERE place <= 6 GROUP BY series
    """)
    con.execute(f"""
        CREATE TABLE body_known AS
        SELECT series, arg_max(body, n) AS body FROM (SELECT series, body, count(*) n FROM passenger WHERE {known} AND body IS NOT NULL GROUP BY ALL)
        GROUP BY series
    """)
    con.execute(f"""
        CREATE TABLE body_unknown AS
        SELECT make, model, series, arg_max(body, n) AS body
        FROM (SELECT make, model, series, body, count(*) n FROM passenger
              WHERE cls IS NULL AND series IS NOT NULL AND body IS NOT NULL AND {window} GROUP BY ALL)
        GROUP BY make, model, series
    """)
    by_status = "".join(f"count(*) FILTER (WHERE u.status = {LIT(s)}) AS {QUOTE('unknown_' + s)}, " for s in statuses)
    con.execute(f"""
        CREATE TABLE proposals AS
        SELECT u.make, u.model, u.series, {by_status}count(*) AS unknown_total,
               CASE WHEN s.series IS NULL THEN 'no_known' WHEN s.known < {int(args.min_known)} THEN 'too_few_known'
                    WHEN s.agreement >= {float(args.min_agree)} THEN 'proposed' ELSE 'mixed' END AS status,
               CASE WHEN s.known >= {int(args.min_known)} AND s.agreement >= {float(args.min_agree)} THEN s.leading END AS proposed_class,
               s.leading AS leading_class, round(s.agreement, 4) AS agreement, coalesce(s.known, 0) AS known_vehicles,
               coalesce(max(o.n), 0) AS own_model_known, s.classes AS class_counts, sn.siblings AS sibling_models,
               bu.body AS body_unknown, bk.body AS body_series
        FROM passenger u
        LEFT JOIN series s ON s.series = u.series
        LEFT JOIN sibling o ON o.series = u.series AND o.make = u.make AND o.model = u.model
        LEFT JOIN sibling_names sn ON sn.series = u.series
        LEFT JOIN body_known bk ON bk.series = u.series
        LEFT JOIN body_unknown bu ON bu.series = u.series AND bu.make = u.make AND bu.model = u.model
        WHERE u.cls IS NULL AND u.series IS NOT NULL AND {window.replace('reg_month', 'u.reg_month')}
        GROUP BY u.make, u.model, u.series, s.series, s.known, s.agreement, s.leading, s.classes, sn.siblings, bk.body, bu.body
    """)
    cursor = con.execute("SELECT * FROM proposals ORDER BY unknown_total DESC, make, model, series")
    columns = [d[0] for d in cursor.description]
    rows = [dict(zip(columns, r)) for r in cursor.fetchall()]
    with out.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    in_window = dict(con.execute(f"SELECT status, count(*) FROM passenger WHERE {window} GROUP BY 1").fetchall())
    unknown = dict(con.execute(f"SELECT status, count(*) FROM passenger WHERE cls IS NULL AND {window} GROUP BY 1").fetchall())
    no_key = dict(con.execute(f"SELECT status, count(*) FROM passenger WHERE cls IS NULL AND series IS NULL AND {window} GROUP BY 1").fetchall())
    total = sum(unknown.values())

    def line(label: str, n: dict[str, int]) -> None:
        got = sum(n.get(s, 0) for s in statuses)
        print(f"{label:<48}{got:>9,} {got / total if total else 0:>7.1%}   " + ", ".join(f"{s} {n.get(s, 0):,}" for s in statuses))

    print(f"passenger vehicles, {start:%Y-%m} to {snapshot:%Y-%m}: {sum(in_window.values()):,} ("
          + ", ".join(f"{s} {in_window.get(s, 0):,}" for s in statuses) + f"); a series needs {args.min_known} classified vehicles, {args.min_agree:.0%} of one class")
    line("Unknown in the window (no row in the list)", unknown)
    line("  with no usable VIN (NZ-assigned or short)", no_key)
    for status, text in (("proposed", "  covered by a proposal"), ("mixed", "  in a series whose classified vehicles disagree"),
                         ("too_few_known", "  in a series with too few classified"), ("no_known", "  in a series with none classified")):
        line(text, {s: sum(r[f"unknown_{s}"] for r in rows if r["status"] == status) for s in statuses})
    series_of = lambda status: len({r["series"] for r in rows if r["status"] == status})  # noqa: E731
    print(f"series with an Unknown vehicle in the window: {len({r['series'] for r in rows}):,}; proposing {series_of('proposed'):,} "
          f"({sum(r['status'] == 'proposed' for r in rows):,} rows of make, model and series); mixed {series_of('mixed'):,}")
    print(f"written to {out.name}: {len(rows):,} rows\n")
    print(f"top {args.top} proposals by Unknown vehicles (make model as recorded [series] Unknown -> class, agreement of classified <- siblings):")
    for r in [r for r in rows if r["status"] == "proposed"][:args.top]:
        print(f"{r['unknown_total']:>6,}  {r['make']} {r['model']}  [{r['series']}]  -> {r['proposed_class']}  {r['agreement']:.1%} of {r['known_vehicles']:,}  <- {r['sibling_models']}")


if __name__ == "__main__":
    sys.exit(main())
