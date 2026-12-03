"""Raw pages -> `raw` -> `src` (sentinels applied) -> `rows` (scope, brand overrides, hybrid classification, engine flag,
fuel consumption)."""

from __future__ import annotations

import glob
from pathlib import Path

from . import reference
from .errors import GuardrailError
from .reference import quote

# Suffix of the column in `rows` that keeps a value as NZTA recorded it, beside the overridden one.
SOURCE_SUFFIX = "__source"
INGEST_BATCH_SIZE = 16


def lit(value) -> str:
    return "'" + str(value).replace("'", "''") + "'"


def ingest(con, pages_glob: str, types: dict[str, str]) -> int:
    """Load saved pages in bounded batches so DuckDB parallelises gzip decompression and JSON
    parsing across cores without holding every page's nested feature list in memory at once."""
    pages = sorted(glob.glob(pages_glob))
    if not pages:
        raise GuardrailError("pull", f"no saved pages match {pages_glob}")
    struct = ", ".join(f"{quote(name)} {typ}" for name, typ in types.items())
    features_type = f"STRUCT(attributes STRUCT({struct}))[]"
    con.execute(f"CREATE OR REPLACE TABLE raw ({', '.join(f'{quote(n)} {t}' for n, t in types.items())})")
    for i in range(0, len(pages), INGEST_BATCH_SIZE):
        batch = pages[i:i + INGEST_BATCH_SIZE]
        files = "[" + ", ".join(lit(Path(p).as_posix()) for p in batch) + "]"
        con.execute(f"""
            INSERT INTO raw
            SELECT unnest(feature.attributes)
            FROM (
                SELECT unnest(features) AS feature
                FROM read_json({files},
                               columns = {{'features': {lit(features_type)}}},
                               maximum_object_size = 268435456)
            )
        """)
    return con.execute("SELECT count(*) FROM raw").fetchone()[0]


def sentinel_values(cfg, schema_fields: set[str]) -> dict[str, list[str]]:
    s = cfg.pipeline["sentinels"]
    tokens = {s["null_token"], s["empty_token"]}
    by_field: dict[str, list[str]] = {}
    for row in reference.read(cfg.reference(s["file"])):
        by_field.setdefault(row[s["field"]], [])
        if row[s["value"]] not in tokens:
            by_field[row[s["field"]]].append(row[s["value"]])
    unknown = sorted(f for f in by_field if f != s["any_field"] and f not in schema_fields)
    if unknown:
        raise GuardrailError("reference", f"{s['file']} names fields that are not in the source schema: {unknown}")
    return by_field


def band_source_fields(cfg) -> set[str]:
    """The logical fields whose `__missing` and `__sentinel` flags are read by a banded dimension."""
    fields = set()
    for dim in cfg.dimensions.get("dimensions", []):
        spec = dim.get("derive") or {}
        if spec.get("kind") == "band":
            fields.add(spec["field"] if "field" in spec else spec["minus"])
    return fields


def build_src(con, cfg, types: dict[str, str], schema_fields: set[str], extra: list[str] | None = None,
              weight_col: str | None = None) -> None:
    """Logical column names; empty and sentinel values become NULL, with missing/sentinel flags emitted for fields
    that banded dimensions inspect. `extra` names columns of `raw` that are not register fields (a supplied export's
    extra_fields that a dimension reads): each is kept under its own name as text, empty as NULL. `weight_col` names
    a count column on `raw` for pre-aggregated sources (so supplied stores run without unnesting into per-vehicle rows);
    when omitted every row carries weight 1."""
    by_field = sentinel_values(cfg, schema_fields)
    any_values = by_field.get(cfg.pipeline["sentinels"]["any_field"], [])
    flag_fields = band_source_fields(cfg)
    columns = [f"CAST({quote(weight_col)} AS BIGINT) AS weight" if weight_col else "CAST(1 AS BIGINT) AS weight"]
    for logical, source in cfg.pipeline["fields"].items():
        col = quote(source)
        text = f"trim(CAST({col} AS VARCHAR))"
        missing = f"({col} IS NULL OR {text} = '')"
        values = by_field.get(source, []) + any_values
        sentinel = f"coalesce({text} IN ({', '.join(lit(v) for v in values)}), FALSE)" if values else "FALSE"
        value = f"trim({col})" if types[source] == "VARCHAR" else col
        columns.append(f"CASE WHEN {missing} OR {sentinel} THEN NULL ELSE {value} END AS {quote(logical)}")
        if logical in flag_fields:
            columns += [
                f"{missing} AS {quote(logical + '__missing')}",
                f"(NOT {missing} AND {sentinel}) AS {quote(logical + '__sentinel')}",
            ]
    columns += [f"NULLIF(trim(CAST({quote(name)} AS VARCHAR)), '') AS {quote(name)}" for name in extra or []]
    con.execute(f"CREATE OR REPLACE TABLE src AS SELECT {', '.join(columns)} FROM raw")


def scope_columns(cfg) -> dict[str, str]:
    """The flags of `rows` that say a vehicle type is counted, each with the column of the vehicle scope file it reads: the
    default scope first, then every wider one config lists (`scope.vehicle.also`)."""
    vehicle = cfg.pipeline["scope"]["vehicle"]
    return {"in_scope": vehicle["in_scope"], **vehicle.get("also", {})}


def scope_flag(cfg, dataset: str, require: list[str], stock: bool = False) -> str | None:
    """The one flag in a dataset's `require` that decides which vehicle types it counts. Which `rows` the dataset's table
    `dims` holds follows from it, so a dataset naming none, or two, has no scope to build. A stock (D-135) counts every
    vehicle of the register, so it has no scope: it names no flag, and None says every row is counted."""
    if stock:
        if require:
            raise GuardrailError("build", f"{dataset}: a stock counts every vehicle, so its require must be empty; it names {require}")
        return None
    named = [f for f in require if f in scope_columns(cfg)]
    if len(named) != 1:
        raise GuardrailError("build", f"{dataset}: require must name exactly one of the scope flags {sorted(scope_columns(cfg))} "
                                      f"to say which vehicle types it counts; it names {named or 'none'}")
    return named[0]


def scope_flags(cfg) -> dict:
    """The flags of `rows` that come from the two scope files, each as a function of a vehicle-type row and an
    import-status row of those files. `build_rows` sets the same flags in SQL; a test holds the two together."""
    p = cfg.pipeline
    true = p["boolean_true"]
    status = p["scope"]["status"]
    flags = {name: (lambda v, s, column=column: v[column] == true and s[status["in_scope"]] == true)
             for name, column in scope_columns(cfg).items()}
    flags["fleet_entry"] = lambda v, s: s[status["fleet_entry"]] == true
    return flags


def build_rows(con, cfg) -> None:
    p = cfg.pipeline
    true = lit(p["boolean_true"])
    vehicle, status = p["scope"]["vehicle"], p["scope"]["status"]
    vehicle_rows, status_rows = reference.read(cfg.reference(vehicle["file"])), reference.read(cfg.reference(status["file"]))
    # Both are joined to every vehicle below: a key listed twice would count each of its vehicles twice.
    reference.require_unique([r[vehicle["key"]] for r in vehicle_rows], vehicle["file"])
    reference.require_unique([r[status["key"]] for r in status_rows], status["file"])
    scopes = scope_columns(cfg)
    reference.register(con, "ref_vehicle_scope", ["key", *scopes],
                       [(r[vehicle["key"]], *(r[column] for column in scopes.values())) for r in vehicle_rows])
    reference.register(con, "ref_status", ["key", "in_scope", "fleet_entry", "label"],
                       [(r[status["key"]], r[status["in_scope"]], r[status["fleet_entry"]], r[status["label"]])
                        for r in status_rows])
    for table, logical, file in (("ref_vehicle_scope", vehicle["field"], vehicle["file"]), ("ref_status", status["field"], status["file"])):
        unknown = con.execute(
            f"SELECT DISTINCT {quote(logical)} FROM src WHERE {quote(logical)} IS NULL "
            f"OR {quote(logical)} NOT IN (SELECT key FROM {table}) ORDER BY 1"
        ).fetchall()
        if unknown:
            raise GuardrailError("scope", f"{logical} values with no row in {file}, so scope cannot be decided: {[u[0] for u in unknown]}")

    reference.brand_tables(con, cfg)
    reference.hybrid_tables(con, cfg)
    reference.model_class_tables(con, cfg)
    hybrids = reference.hybrid_keys(cfg)
    engine = p["engine"]
    engine_rows = reference.read(cfg.reference(engine["reference"]))
    reference.require_unique([r[engine["key"]] for r in engine_rows], engine["reference"])
    reference.register(con, "ref_engine", ["key", "flag"], [(r[engine["key"]], r[engine["flag"]]) for r in engine_rows])

    b, fc = p["brand"], p["fuel_consumption"]
    make, model = f"s.{quote(b['make_field'])}", f"s.{quote(b['model_field'])}"
    fuel = f"s.{quote(fc['field'])}"
    number = f"TRY_CAST({fuel} AS DOUBLE)"
    # Match columns compare against the raw motive power, vehicle type and vehicle year, and the import status label.
    # A vehicle with no vehicle year matches no row that bounds it.
    condition_values = {
        "motive_power": f"s.{quote(engine['field'])}",
        "import_status": "st.label",
        "vehicle_type": f"s.{quote(vehicle['field'])}",
        reference.YEAR_FROM: "s.vehicle_year",
        reference.YEAR_TO: "s.vehicle_year",
    }

    def matches(alias: str) -> str:
        parts = []
        for c in b["model_registry_conditions"]:
            column = f"{alias}.{quote(c)}"
            if c in reference.RANGE_CONDITIONS:
                parts.append(f"({column} IS NULL OR {condition_values[c]} {reference.RANGE_CONDITIONS[c]} CAST({column} AS BIGINT))")
            else:
                parts.append(f"({column} IS NULL OR {column} = {condition_values[c]})")
        return " AND ".join(parts)

    # Hybrid classification applies only to vehicles recorded under a hybrid code, keyed on the make and model after brand
    # aliases and model overrides. Its override replaces the motive power every later lookup sees; the recorded value
    # stays alongside.
    motive = quote(engine["field"])
    make_final = "coalesce(pr.target_make, bk.canonical)"
    model_final = f"coalesce(pr.model_canonical, ma.model_canonical, {model})"
    source_hybrid = ", ".join(lit(k) for k in sorted(hybrids["source_hybrid"])) or "NULL"
    resolved = f"coalesce(hy.target, s.{motive})"
    # The model's class (passenger_segment.csv, pipeline.json model_classes): a row of the file applies when the vehicle's year and
    # mass are inside its bounds (and its body is one of the row's, for a file that bounds body), and a vehicle with no recorded year,
    # mass or body meets no row that bounds it, as in the match columns above. Each file has a join and a column of its own.
    classes = reference.model_class_blocks(cfg)

    def model_class_match(i: int, mc: dict) -> str:
        year, mass, a = f"s.{quote(mc['year_field'])}", f"s.{quote(mc['gvm_field'])}", f"mc{i}"
        # Pre-expanded in reference.model_class_tables: one row per allowed body_type, or NULL for any body.
        # With no recorded body, `a.body_type = s.<body_field>` is NULL and a body-bounded row is not met.
        body = [f"({a}.body_type IS NULL OR {a}.body_type = s.{quote(mc['body_field'])})"] if "body_field" in mc else []
        return " AND ".join([
            f"{a}.make = {make_final} AND {a}.model_key = {model_final}",
            f"({a}.year_min IS NULL OR {year} >= CAST({a}.year_min AS BIGINT))", f"({a}.year_max IS NULL OR {year} <= CAST({a}.year_max AS BIGINT))",
            f"({a}.gvm_min IS NULL OR {mass} >= CAST({a}.gvm_min AS BIGINT))", f"({a}.gvm_max IS NULL OR {mass} <= CAST({a}.gvm_max AS BIGINT))",
            *body,
        ])

    class_columns = "".join(f"mc{i}.value AS {quote(mc['column'])},\n            " for i, mc in enumerate(classes))
    class_joins = "\n        ".join(f"LEFT JOIN {reference.model_class_table(mc)} mc{i} ON {model_class_match(i, mc)}" for i, mc in enumerate(classes))
    # One flag per scope config lists, each in a column of its own name: the vehicle type is counted by that scope and the
    # import status is in scope.
    scope_sql = " ".join(f"(vs.{quote(name)} = {true} AND st.in_scope = {true}) AS {quote(name)}," for name in scopes)
    con.execute(f"""
        CREATE OR REPLACE TABLE rows AS
        SELECT s.* REPLACE ({resolved} AS {motive}),
            s.{motive} AS {quote(engine['field'] + SOURCE_SUFFIX)},
            hy.hybrid_type AS hybrid_class,
            hy.confidence AS hybrid_confidence,
            {class_columns}{scope_sql}
            (st.fleet_entry = {true}) AS fleet_entry,
            st.label AS status_label,
            CASE WHEN s.registration_year IS NOT NULL AND s.registration_month BETWEEN 1 AND 12
                 THEN make_date(CAST(s.registration_year AS INTEGER), CAST(s.registration_month AS INTEGER), 1) END AS reg_month,
            bk.canonical AS make_key,
            {make_final} AS make_final,
            {model_final} AS model_final,
            CASE WHEN eng.key IS NULL THEN NULL ELSE eng.flag = {true} END AS has_engine,
            {number} AS fc_value,
            CASE WHEN {fuel} IS NULL THEN 'missing'
                 WHEN {number} IS NULL THEN 'parse_failure'
                 WHEN {number} <= {float(fc['valid_min_exclusive'])} OR {number} > {float(fc['valid_max_inclusive'])} THEN 'out_of_range'
                 ELSE 'valid' END AS fc_status
        FROM src s
        JOIN ref_vehicle_scope vs ON s.{quote(vehicle['field'])} = vs.key
        JOIN ref_status st ON s.{quote(status['field'])} = st.key
        LEFT JOIN ref_brand_keys bk ON {make} = bk.key
        LEFT JOIN ref_model_alias ma ON ma.make = bk.canonical AND ma.model_key = {model}
        LEFT JOIN ref_promotion pr ON pr.make = bk.canonical AND pr.model_key = {model} AND {matches('pr')}
        LEFT JOIN ref_hybrid hy ON hy.make = {make_final} AND hy.model_key = {model_final}
            AND s.{motive} IN ({source_hybrid}) AND {matches('hy')}
        {class_joins}
        LEFT JOIN ref_engine eng ON {resolved} = eng.key
    """)
    # A vehicle that met two rows of the model class file would be here twice. The file is checked before this point
    # (reference.model_class_tables); this is the same rule held to the data. Every vehicle of `src` has a vehicle type and an import
    # status the scope files hold (checked above), so the joins that decide scope lose none, and `rows` has as many rows as `src`.
    repeated = con.execute("SELECT (SELECT count(*) FROM rows) - (SELECT count(*) FROM src)").fetchone()[0]
    if repeated:
        raise GuardrailError("reference", f"{repeated:,} vehicles meet more than one row of one of {', '.join(c['file'] for c in classes)}: it has overlapping rows")
