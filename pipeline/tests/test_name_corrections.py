"""The name corrections (data/reference/name_corrections.csv, D-196): vehicles the register records under a cut-short name or another
model's, shown under their own.

Held here: every live row gives the name it says to vehicles that carry what it asks, and only those; what makes the file unreadable; that
the first row met wins, and that hybrids and classes are read from the corrected name. No make, model or code is written in this file
(invariant 1): the vehicles are made from the files' own cells, and the small files from made-up words.
"""

from __future__ import annotations

import csv
import json

import duckdb
import pytest

from pipeline import config, normalise, reference, schema
from pipeline.errors import GuardrailError

from .conftest import load_rows, make_cfg, vehicles_of, write_pages

# A trade body's own sales tables are never a source (D-117); test_passenger_segment.py holds the class list to the same.
FORBIDDEN_SOURCE = "vfacts"


def rows_of(cfg, vehicles: list[dict], folder) -> duckdb.DuckDBPyConnection:
    """The vehicles, read by the build's own steps."""
    f = cfg.pipeline["fields"]
    vehicles = [{**v, f["object_id"]: i} for i, v in enumerate(vehicles, start=1)]
    expected = json.loads(cfg.path("expected_schema").read_text(encoding="utf-8"))
    types = schema.pull_types(expected, list(f.values()))
    con = duckdb.connect()
    normalise.ingest(con, write_pages(folder, vehicles), types)
    normalise.build_src(con, cfg, types, {x["name"] for x in expected["fields"]})
    normalise.build_rows(con, cfg)
    return con


def named(con, cfg) -> list[tuple]:
    """Each vehicle's make, model and correction, in the order they were given."""
    column = reference.quote(cfg.pipeline["name_corrections"]["column"])
    return con.execute(f"SELECT make_final, model_final, {column} FROM rows ORDER BY {reference.quote('object_id')}").fetchall()


# --- the live file ------------------------------------------------------------------------------------------------------------

def test_every_live_correction_gives_the_name_it_says(tmp_path):
    """Asked of made-up vehicles that carry what each row asks: an earlier row may take one first, but only to give it the same name."""
    cfg = config.load()
    spec, live = cfg.pipeline["name_corrections"], reference.name_corrections(cfg)
    plain = {**load_rows()[0]}
    asked = [(row, v) for row in live for v in vehicles_of(cfg, row, plain)]
    given = named(rows_of(cfg, [v for _, v in asked], tmp_path / "pages"), cfg)
    assert live and len(given) == len(asked)
    assert [(row[spec["order"]], got) for (row, _), got in zip(asked, given) if got[:2] != (row[spec["make_shown"]], row[spec["model_shown"]])] == []
    assert {rule for _, _, rule in given} == {row[spec["order"]] for row in live}, "a row no vehicle can meet: an earlier one takes them all"


def test_a_vehicle_of_which_nothing_else_is_recorded_keeps_its_name(tmp_path):
    """A row tells two models apart by something the register says. Where it says nothing, the recorded name stands."""
    cfg = config.load()
    f, live = cfg.pipeline["fields"], reference.name_corrections(cfg)
    plain = {**load_rows()[0], f["industry_model_code"]: None, f["mvma_model_code"]: None, f["seats"]: None, f["gvm"]: None,
             f["vehicle_year"]: None, f["body_type"]: None}
    names = sorted({(row["make"], model) for row in live for model in reference.split(row["models"], "|")})
    given = named(rows_of(cfg, [{**plain, f["make"]: make, f["model"]: model} for make, model in names], tmp_path / "pages"), cfg)
    assert given == [(make, model, None) for make, model in names]


def test_every_name_shown_is_one_the_files_after_it_know():
    """A shown name that is mistyped, is an alias of another, or is itself corrected by a row would leave its vehicles under a name
    nothing else uses."""
    cfg = config.load()
    p = cfg.pipeline
    live, classes = reference.name_corrections(cfg), p["model_classes"]
    listed = {(r["make"], m) for r in reference.read(cfg.reference(classes["file"])) for m in reference.split(r["models"], "|")}
    aliases = {(r["make"], a) for r in reference.read(cfg.reference(p["brand"]["model_registry"])) for a in reference.split(r["aliases"], "|")}
    recorded = {(r["make"], m) for r in live for m in reference.split(r["models"], "|")}
    shown = {(r["make_shown"], r["model_shown"]) for r in live}
    assert shown - listed == set(), "no class in the nameplate list"
    assert shown & aliases == set(), "an alias in the model registry"
    assert shown & recorded == set(), "corrected by another row"


def test_no_correction_rests_on_a_trade_body_s_sales_tables():
    cfg = config.load()
    assert [r for r in reference.name_corrections(cfg) if FORBIDDEN_SOURCE in " ".join(r.values()).lower()] == []


def test_the_data_map_says_a_name_reads_every_field_a_correction_asks():
    """The first-read files and the owner rule work from what the data map says a dimension reads, so a test the corrections gain must be
    listed there."""
    cfg = config.load()
    p = cfg.pipeline
    spec, reads = p["name_corrections"], json.loads((cfg.root / "config" / "data_map.json").read_text(encoding="utf-8"))["derive_reads"]
    stands_for = {p["model_code"]["column"]: {x["field"] for x in p["model_code"]["fields"]}, "status_label": {p["scope"]["status"]["field"]},
                  **{column: set() for column in spec["names"].values()}}
    asked = set().union(*(stands_for.get(t["field"], {t["field"]}) for t in spec["tests"]))
    assert asked <= set(p["fields"])
    for listed in (*(reads["by_kind"][kind] for kind in ("brand", "model", "ordered_rules")), *reads["by_field"].values()):
        assert asked <= set(listed)


# --- the file's own rules -----------------------------------------------------------------------------------------------------

def with_corrections(cfg, folder, rows: list[dict]):
    """`cfg` reading a corrections file of these rows alone, each filled out with what every row needs."""
    spec = cfg.pipeline["name_corrections"]
    columns = [spec["order"], *(t["column"] for t in spec["tests"]), spec["make_shown"], spec["model_shown"], *spec["evidence"].values()]
    whole = {"source": "a catalogue", "source_words": "its words", "evidence_url": "https://example.org/page", "date_read": "2026-12-23"}
    file = folder / "corrections.csv"
    with file.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, columns)
        writer.writeheader()
        writer.writerows([{**{c: "" for c in columns}, **whole, spec["order"]: i, **row} for i, row in enumerate(rows, start=1)])
    spec["file"] = str(file)
    return cfg


def two_makes(cfg) -> list[str]:
    return sorted({r["make_canonical"] for r in reference.read(cfg.reference(cfg.pipeline["brand"]["registry"]))})[:2]


@pytest.mark.parametrize("change, said", [
    ({"make": ""}, "must say which make and which recorded models"),
    ({"models": ""}, "must say which make and which recorded models"),
    ({"model_codes": ""}, "asks nothing but the name"),
    ({"model_codes": "", "model_code_recorded": "false"}, "asks nothing but the name"),
    ({"model_code_recorded": "false"}, "model_code is asked for and also said not to be recorded"),
    ({"make": "NO SUCH MAKE"}, "is not held by"),
    ({"make_shown": "NO SUCH MAKE"}, "is not a make in"),
    ({"model_shown": "Long Name"}, "model_shown 'Long Name' must be in capitals"),
    ({"models": "Short"}, "models 'Short' must be in capitals"),
    ({"model_codes": "ZZ1|zz2"}, "must be in capitals"),
    ({"model_shown": "SHORT"}, "to itself"),
    ({"model_shown": ""}, "must be a trimmed, non-empty word"),
    ({"import_statuses": "NO SUCH STATUS"}, "does not hold"),
    ({"seats_min": "7", "seats_max": "5"}, "the lower bound on seats is above the upper bound"),
    ({"source": ""}, "every row needs a source"),
    ({"evidence_url": "a page"}, "is not a web address"),
    ({"date_read": "yesterday"}, "is not a date"),
])
def test_a_row_that_breaks_a_rule_stops_the_build_naming_the_fault(tmp_path, change, said):
    cfg = config.load()
    make = two_makes(cfg)[0]
    good = {"make": make, "models": "SHORT", "model_codes": "ZZ1", "make_shown": make, "model_shown": "SHORT AND LONG"}
    assert len(reference.name_corrections(with_corrections(cfg, tmp_path, [good]))) == 1
    with pytest.raises(GuardrailError, match=said):
        reference.name_corrections(with_corrections(cfg, tmp_path, [{**good, **change}]))


# --- what a correction does ---------------------------------------------------------------------------------------------------

def test_the_first_row_met_wins_and_a_row_nothing_meets_is_named(tmp_path, workspace):
    cfg = make_cfg(workspace)
    f, (first, second) = cfg.pipeline["fields"], two_makes(cfg)
    same = {"make": first, "models": "SHORT|SHRT", "make_shown": first}
    with_corrections(cfg, tmp_path, [
        {**same, "model_codes": "ZZ1", "seats_min": 6, "model_shown": "SHORT WAGON"}, {**same, "model_codes": "ZZ", "model_shown": "SHORT TALL"},
        {**same, "model_codes": "QQ", "make_shown": second, "model_shown": "SECOND NAME"}, {**same, "model_codes": "NOBODY", "model_shown": "NEVER"}])
    plain = {**load_rows()[0], f["make"]: first, f["mvma_model_code"]: None}
    vehicle = lambda model, code, seats: {**plain, f["model"]: model, f["industry_model_code"]: code, f["seats"]: seats}  # noqa: E731
    con = rows_of(cfg, [vehicle("SHORT", "DBA-ZZ10", 7), vehicle("SHRT", "ZZ10", 5), vehicle("SHORT", "ZZ10", None), vehicle("SHORT", "QQ1", 5),
                        vehicle("SHORT", None, 7), vehicle("LONG", "ZZ10", 7)], tmp_path / "pages")
    assert named(con, cfg) == [(first, "SHORT WAGON", "1"), (first, "SHORT TALL", "2"), (first, "SHORT TALL", "2"), (second, "SECOND NAME", "3"),
                               (first, "SHORT", None), (first, "LONG", None)]
    assert [text for text in normalise.unmet_corrections(con, cfg) if "corrections 4 name no vehicle" in text]


def test_a_row_for_a_source_with_no_codes_leaves_a_vehicle_whose_code_is_recorded(tmp_path, workspace):
    """The code tells models apart wherever it is recorded: such a row takes a vehicle that has none, and no other."""
    cfg = make_cfg(workspace)
    f, make = cfg.pipeline["fields"], two_makes(cfg)[0]
    with_corrections(cfg, tmp_path, [{"make": make, "models": "SHORT", "make_shown": make, "model_shown": "SHORT TALL", "model_code_recorded": "false", "gvm_min_kg": 1800}])
    plain = {**load_rows()[0], f["make"]: make, f["model"]: "SHORT", f["mvma_model_code"]: None, f["gvm"]: 1850}
    con = rows_of(cfg, [{**plain, f["industry_model_code"]: None}, {**plain, f["industry_model_code"]: "QQ1"}], tmp_path / "pages")
    assert named(con, cfg) == [(make, "SHORT TALL", "1"), (make, "SHORT", None)]


def test_a_row_that_asks_no_code_is_sound_while_a_code_gives_its_name_to_what_it_asks(tmp_path, workspace):
    """It serves a source that records no code. On the register the row that asks the code takes the vehicles first, so what is checked is
    that those vehicles, by the name they were recorded under, hold what the row asks: here the second row's masses, and neither the
    third's masses nor the fourth's name. The last vehicle was recorded under the right name, which says nothing for any row."""
    cfg = make_cfg(workspace)
    f, make = cfg.pipeline["fields"], two_makes(cfg)[0]
    same = {"make": make, "models": "SHORT", "make_shown": make, "model_shown": "SHORT TALL"}
    no_code = {**same, "model_code_recorded": "false"}
    with_corrections(cfg, tmp_path, [{**same, "model_codes": "ZZ"}, {**no_code, "gvm_min_kg": 1800, "gvm_max_kg": 1900}, {**no_code, "gvm_min_kg": 2000},
                                     {**no_code, "models": "SHORTT", "gvm_min_kg": 1800, "gvm_max_kg": 1900}])
    plain = {**load_rows()[0], f["make"]: make, f["model"]: "SHORT", f["mvma_model_code"]: None}
    con = rows_of(cfg, [{**plain, f["industry_model_code"]: "ZZ10", f["gvm"]: 1850}, {**plain, f["industry_model_code"]: "QQ1", f["gvm"]: 1500},
                        {**plain, f["model"]: "SHORT TALL", f["industry_model_code"]: "ZZ10", f["gvm"]: 2050}], tmp_path / "pages")
    assert named(con, cfg) == [(make, "SHORT TALL", "1"), (make, "SHORT", None), (make, "SHORT TALL", None)]
    assert [text.split(": ")[1] for text in normalise.unmet_corrections(con, cfg)] == ["corrections 3, 4 name no vehicle on the register"]


def test_the_class_and_the_hybrid_type_are_those_of_the_corrected_name(tmp_path, workspace):
    """The class list and the hybrid list are joined on the name a vehicle is shown under, so a correction carries both with it."""
    cfg = make_cfg(workspace)
    p, f = cfg.pipeline, cfg.pipeline["fields"]
    classes, hybrids = p["model_classes"], p["hybrid_classification"]
    listed = reference.read(cfg.reference(classes["file"]))
    full = next(r for r in reference.read(cfg.reference(hybrids["file"])) if r[hybrids["type"]] == hybrids["types"]["full"]
                and not any(r[c] for c in r if c.startswith("match_")) and any(
                    c["make"] == r["make"] and set(reference.split(c["models"], "|")) & set(reference.split(r["models"], "|"))
                    and not any(c[k] for k in c if k.startswith("match_")) for c in listed))
    known = {(c["make"], m): c["class"] for c in listed for m in reference.split(c["models"], "|") if not any(c[k] for k in c if k.startswith("match_"))}
    model = next(m for m in reference.split(full["models"], "|") if (full["make"], m) in known)
    with_corrections(cfg, tmp_path, [{"make": full["make"], "models": "SHORT", "model_codes": "ZZ", "make_shown": full["make"], "model_shown": model}])
    powertrain = p["hybrid_classification"]["source_hybrid"]
    motive = next(r["nzta_motive_power"] for r in reference.read(cfg.reference("powertrain_map.csv")) if r[powertrain["column"]] == powertrain["value"])
    plain = {**load_rows()[0], f["make"]: full["make"], f["model"]: "SHORT", f["mvma_model_code"]: None, f["motive_power"]: motive}
    con = rows_of(cfg, [{**plain, f["industry_model_code"]: "ZZ10"}, {**plain, f["industry_model_code"]: None}], tmp_path / "pages")
    got = con.execute(f"SELECT model_final, {reference.quote(classes['column'])}, hybrid_class FROM rows ORDER BY object_id").fetchall()
    assert got == [(model, known[(full["make"], model)], hybrids["types"]["full"]), ("SHORT", None, None)]
