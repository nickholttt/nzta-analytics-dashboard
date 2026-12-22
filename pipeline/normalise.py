"""Raw pages -> `raw` -> `src` (sentinels applied) -> `rows` (scope, brand overrides, hybrid classification, engine flag,
fuel consumption)."""

from __future__ import annotations

import glob
from pathlib import Path

from . import reference
from .errors import GuardrailError
from .reference import lit, quote

# Suffix of the column in `rows` that keeps a value as NZTA recorded it, beside the overridden one.
SOURCE_SUFFIX = "__source"


def ingest(con, pages_glob: str, types: dict[str, str]) -> int:
    """Load saved pages one at a time: a page is one large JSON object, and reading them all in one
    query holds every page's nested feature list in memory at once."""
    pages = sorted(glob.glob(pages_glob))
    if not pages:
        raise GuardrailError("pull", f"no saved pages match {pages_glob}")
    struct = ", ".join(f"{quote(name)} {typ}" for name, typ in types.items())
    features_type = f"STRUCT(attributes STRUCT({struct}))[]"
    con.execute(f"CREATE OR REPLACE TABLE raw ({', '.join(f'{quote(n)} {t}' for n, t in types.items())})")
    for page in pages:
        con.execute(f"""
            INSERT INTO raw
            SELECT unnest(feature.attributes)
            FROM (
                SELECT unnest(features) AS feature
                FROM read_json({lit(Path(page).as_posix())},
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


def build_src(con, cfg, types: dict[str, str], schema_fields: set[str], extra: list[str] | None = None) -> None:
    """Logical column names; empty and sentinel values become NULL, with flags recording which it was. `extra` names columns
    of `raw` that are not register fields (a supplied export's extra_fields that a dimension reads): each is kept under its own
    name as text, empty as NULL. A sentinel list is a register notion, so none applies to them."""
    by_field = sentinel_values(cfg, schema_fields)
    any_values = by_field.get(cfg.pipeline["sentinels"]["any_field"], [])
    columns = []
    for logical, source in cfg.pipeline["fields"].items():
        col = quote(source)
        text = f"trim(CAST({col} AS VARCHAR))"
        missing = f"({col} IS NULL OR {text} = '')"
        values = by_field.get(source, []) + any_values
        sentinel = f"coalesce({text} IN ({', '.join(lit(v) for v in values)}), FALSE)" if values else "FALSE"
        value = f"trim({col})" if types[source] == "VARCHAR" else col
        columns += [
            f"CASE WHEN {missing} OR {sentinel} THEN NULL ELSE {value} END AS {quote(logical)}",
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


def model_code_sql(cfg, alias: str) -> str:
    """The maker's model code as one value (config/pipeline.json, model_code): the first of its fields the register holds, in upper
    case, without the prefix that field drops or the spaces round it. A placeholder counts as not recorded."""
    m = cfg.pipeline["model_code"]
    codes = []
    for source in m["fields"]:
        value = f"upper(trim({alias}.{quote(source['field'])}))"
        if "drop" in source:
            value = f"trim(regexp_replace({value}, {lit(source['drop'])}, ''))"
        codes.append(f"CASE WHEN {value} NOT IN ({', '.join(lit(v) for v in ['', *m['not_a_code']])}) THEN {value} END")
    return f"coalesce({', '.join(codes)})"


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
        "vehicle_type": f"s.{quote(vehicle['field'])}",
        reference.YEAR_FROM: "s.vehicle_year",
        reference.YEAR_TO: "s.vehicle_year",
    }

    def matches(alias: str, status_label: str) -> str:
        parts, values = [], {**condition_values, "import_status": status_label}
        for c in b["model_registry_conditions"]:
            column = f"{alias}.{quote(c)}"
            if c in reference.RANGE_CONDITIONS:
                parts.append(f"({column} IS NULL OR {values[c]} {reference.RANGE_CONDITIONS[c]} CAST({column} AS BIGINT))")
            else:
                parts.append(f"({column} IS NULL OR {column} = {values[c]})")
        return " AND ".join(parts)

    # Hybrid classification applies only to vehicles recorded under a hybrid code, keyed on the make and model after brand
    # aliases and model overrides. Its override replaces the motive power every later lookup sees; the recorded value
    # stays alongside.
    motive = quote(engine["field"])
    # A name correction asks what the vehicle is called once the brand files have been read, and what else the register says of it: the
    # first row whose tests hold gives the make and model everything below uses (config/pipeline.json, name_corrections). The names and
    # the model code are worked out once for each vehicle (`named` in the query), and every correction reads them from there. The two names
    # stay in `rows` as named_make and named_model, beside the corrected ones, for the check on the corrections (unmet_corrections).
    names, corrections = p["name_corrections"], reference.name_corrections(cfg)
    asked = {t["field"]: f"s.{quote(t['field'])}" for t in names["tests"]}
    asked |= {names["names"]["make"]: "s.named_make", names["names"]["model"]: "s.named_model"}
    met = " ".join(f"WHEN {reference.rule_condition(c, names['tests'], asked)} THEN {lit(c[names['order']])}" for c in corrections)
    reference.register(con, "ref_name_correction", ["rule", "make", "model"],
                       [(c[names["order"]], c[names["make_shown"]], c[names["model_shown"]]) for c in corrections])
    make_final, model_final = "coalesce(nc.make, s.named_make)", "coalesce(nc.model, s.named_model)"
    source_hybrid = ", ".join(lit(k) for k in sorted(hybrids["source_hybrid"])) or "NULL"
    resolved = f"coalesce(hy.target, s.{motive})"
    # The model's class (passenger_segment.csv, pipeline.json model_classes): a row of the file applies when the vehicle's year and
    # mass are inside its bounds (and its body is one of the row's, for a file that bounds body), and a vehicle with no recorded year,
    # mass or body meets no row that bounds it, as in the match columns above. Each file has a join and a column of its own.
    classes = reference.model_class_blocks(cfg)

    def model_class_match(i: int, mc: dict) -> str:
        year, mass, a = f"s.{quote(mc['year_field'])}", f"s.{quote(mc['gvm_field'])}", f"mc{i}"
        # A file that bounds body (the block names body_field) applies a row only when the vehicle's body is one of the row's; with
        # no recorded body the test is NULL and the row is not met.
        body = [f"({a}.body_types IS NULL OR list_contains(string_split({a}.body_types, {lit(mc['body_separator'])}), s.{quote(mc['body_field'])}))"] if "body_field" in mc else []
        return " AND ".join([
            f"{a}.make = {make_final} AND {a}.model_key = {model_final}",
            f"({a}.year_min IS NULL OR {year} >= CAST({a}.year_min AS BIGINT))", f"({a}.year_max IS NULL OR {year} <= CAST({a}.year_max AS BIGINT))",
            f"({a}.gvm_min IS NULL OR {mass} >= CAST({a}.gvm_min AS BIGINT))", f"({a}.gvm_max IS NULL OR {mass} <= CAST({a}.gvm_max AS BIGINT))",
            *body,
        ])

    class_columns = "".join(f"mc{i}.value AS {quote(mc['column'])},\n            " for i, mc in enumerate(classes))
    class_joins = "\n        ".join(f"LEFT JOIN LATERAL (SELECT * FROM {reference.model_class_table(mc)} mc{i} WHERE {model_class_match(i, mc)}) mc{i} ON TRUE" for i, mc in enumerate(classes))
    # The hybrid and class lists are joined LATERAL: their conditions are more than equalities, and a plain LEFT JOIN on them tries every
    # row of the list on every vehicle. This way a vehicle meets only the rows of its own make and model.
    # One flag per scope config lists, each in a column of its own name: the vehicle type is counted by that scope and the
    # import status is in scope.
    scope_sql = " ".join(f"(vs.{quote(name)} = {true} AND s.status_in_scope = {true}) AS {quote(name)}," for name in scopes)
    con.execute(f"""
        CREATE OR REPLACE TABLE rows AS
        WITH named AS (
            SELECT s.*, st.in_scope AS status_in_scope, st.fleet_entry AS status_fleet_entry, st.label AS status_label, bk.canonical AS make_key,
                {model_code_sql(cfg, 's')} AS {quote(p['model_code']['column'])},
                coalesce(pr.target_make, bk.canonical) AS named_make,
                coalesce(pr.model_canonical, ma.model_canonical, {model}) AS named_model
            FROM src s
            JOIN ref_status st ON s.{quote(status['field'])} = st.key
            LEFT JOIN ref_brand_keys bk ON {make} = bk.key
            LEFT JOIN ref_model_alias ma ON ma.make = bk.canonical AND ma.model_key = {model}
            LEFT JOIN ref_promotion pr ON pr.make = bk.canonical AND pr.model_key = {model} AND {matches('pr', 'st.label')}
        )
        SELECT s.* EXCLUDE (status_in_scope, status_fleet_entry) REPLACE ({resolved} AS {motive}),
            s.{motive} AS {quote(engine['field'] + SOURCE_SUFFIX)},
            hy.hybrid_type AS hybrid_class,
            hy.confidence AS hybrid_confidence,
            {class_columns}{scope_sql}
            (s.status_fleet_entry = {true}) AS fleet_entry,
            CASE WHEN s.registration_year IS NOT NULL AND s.registration_month BETWEEN 1 AND 12
                 THEN make_date(CAST(s.registration_year AS INTEGER), CAST(s.registration_month AS INTEGER), 1) END AS reg_month,
            nc.rule AS {quote(names['column'])},
            {make_final} AS make_final,
            {model_final} AS model_final,
            CASE WHEN eng.key IS NULL THEN NULL ELSE eng.flag = {true} END AS has_engine,
            {number} AS fc_value,
            CASE WHEN {fuel} IS NULL THEN 'missing'
                 WHEN {number} IS NULL THEN 'parse_failure'
                 WHEN {number} <= {float(fc['valid_min_exclusive'])} OR {number} > {float(fc['valid_max_inclusive'])} THEN 'out_of_range'
                 ELSE 'valid' END AS fc_status
        FROM named s
        JOIN ref_vehicle_scope vs ON s.{quote(vehicle['field'])} = vs.key
        LEFT JOIN ref_name_correction nc ON nc.rule = {f'CASE {met} END' if met else 'NULL'}
        LEFT JOIN LATERAL (SELECT * FROM ref_hybrid hy WHERE hy.make = {make_final} AND hy.model_key = {model_final}
            AND s.{motive} IN ({source_hybrid}) AND {matches('hy', 's.status_label')}) hy ON TRUE
        {class_joins}
        LEFT JOIN ref_engine eng ON {resolved} = eng.key
    """)
    # A vehicle that met two rows of the model class file would be here twice. The file is checked before this point
    # (reference.model_class_tables); this is the same rule held to the data. Every vehicle of `src` has a vehicle type and an import
    # status the scope files hold (checked above), so the joins that decide scope lose none, and `rows` has as many rows as `src`.
    repeated = con.execute("SELECT (SELECT count(*) FROM rows) - (SELECT count(*) FROM src)").fetchone()[0]
    if repeated:
        raise GuardrailError("reference", f"{repeated:,} vehicles meet more than one row of one of {', '.join(c['file'] for c in classes)}: it has overlapping rows")


def unmet_corrections(con, cfg) -> list[str]:
    """One warning naming the name corrections no vehicle of `rows` met, or nothing: a row that corrects nothing is a mistyped name or
    code, or a model that has left the register. A row that asks no model code serves a source that records none and stands behind the
    rows that ask it, which take the register's vehicles first; it is sound while one of those, by the name it was recorded under, holds
    all the row asks but the missing code. Asked of the register only; an export that lacks a field meets fewer rows."""
    names, code = cfg.pipeline["name_corrections"], cfg.pipeline["model_code"]["column"]
    met = {rule for (rule,) in con.execute(f"SELECT DISTINCT {quote(names['column'])} FROM rows").fetchall()}
    tests = [t for t in names["tests"] if t["test"] != reference.RECORDED]
    asked = {t["field"]: f"r.{quote(t['field'])}" for t in tests} | {names["names"]["make"]: "r.named_make", names["names"]["model"]: "r.named_model"}

    def sound(c: dict[str, str]) -> bool:
        if any(c[t["column"]] for t in tests if t["field"] == code):
            return False
        return con.execute(f"""SELECT EXISTS (SELECT 1 FROM rows r WHERE r.make_final = {lit(c[names['make_shown']])}
            AND r.model_final = {lit(c[names['model_shown']])} AND {reference.rule_condition(c, tests, asked)})""").fetchone()[0]

    unmet = [c[names["order"]] for c in reference.name_corrections(cfg) if c[names["order"]] not in met and not sound(c)]
    return [f"{names['file']}: corrections {', '.join(unmet)} name no vehicle on the register"] if unmet else []
