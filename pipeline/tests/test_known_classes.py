"""The known answers (data/reference/known_classes.csv, pipeline/known_classes.py, D-195): vehicles whose section and segment an
independent published source settles.

Two things are held here. The rules and the lists as they stand give every answer of the live file, asked of made-up vehicles that
carry what each row names, and do not yet give an answer the file marks as a gap, so a change that moves a well-known model, or
closes a gap without saying so, fails on its pull request and not in the month's build. And the step itself: what makes a file
unreadable, what stops a build and what only warns.

No make, model, body or class is written in this file (invariant 1): the vehicles are made from the file's own cells.
"""

from __future__ import annotations

import itertools
import json

import duckdb
import pytest

from pipeline import build, config, known_classes, normalise, reference, schema
from pipeline.errors import GuardrailError

from .conftest import NOW, load_rows, make_cfg, source_for, write_pages

# A trade body's own sales tables are never the source of a class (D-117, D-177); test_passenger_segment.py holds the list to the same.
FORBIDDEN_SOURCE = "vfacts"
# The year of a made-up vehicle whose row asks nothing of it.
ANY_YEAR = 2020


def live():
    cfg = config.load()
    return cfg, cfg.pipeline["known_classes"], known_classes.answers(cfg)


def dimension(cfg, dim_id: str) -> dict:
    return next(d for d in cfg.dimensions["dimensions"] if d["id"] == dim_id)


# --- the live file and the rules ----------------------------------------------------------------------------------------------

def vehicles_of(cfg, row: dict[str, str], plain: dict) -> list[dict]:
    """Register rows that carry what an answer names: one for every model, body and model code it lists, at the lower end of its
    bounds and again at the upper end."""
    f = cfg.pipeline["fields"]
    status = cfg.pipeline["scope"]["status"]
    recorded_as = {r[status["label"]]: r[status["key"]] for r in reversed(reference.read(cfg.reference(status["file"])))}
    statuses = [recorded_as[s] for s in reference.split(row["import_statuses"], "|")] or [plain[f["import_status"]]]
    found = []
    for model, body, code, end in itertools.product(
            reference.split(row["models"], "|") or [plain[f["model"]]], reference.split(row["body_types"], "|") or [plain[f["body_type"]]],
            reference.split(row["model_codes"], "|") or [None], ("min", "max")):
        bound = {name: row[f"{name}_{end}{unit}"] or row[f"{name}_{'max' if end == 'min' else 'min'}{unit}"]
                 for name, unit in (("seats", ""), ("gvm", "_kg"), ("year", ""))}
        found.append({**plain, f["make"]: row["make"] or plain[f["make"]], f["model"]: model, f["body_type"]: body,
                      f["vehicle_type"]: reference.split(row["vehicle_types"], "|")[0], f["import_status"]: statuses[0],
                      f["industry_model_code"]: code, f["mvma_model_code"]: None,
                      f["seats"]: int(bound["seats"]) if bound["seats"] else None, f["gvm"]: int(bound["gvm"]) if bound["gvm"] else None,
                      f["vehicle_year"]: int(bound["year"]) if bound["year"] else ANY_YEAR})
    return found


@pytest.fixture(scope="module")
def asked(tmp_path_factory):
    """The live answers asked of made-up vehicles, read by the build's own steps with the live lists and rules."""
    cfg, _, rows = live()
    f = cfg.pipeline["fields"]
    plain = {**load_rows()[0]}
    vehicles = [v for row in rows for v in vehicles_of(cfg, row, plain)]
    for i, vehicle in enumerate(vehicles, start=1):
        vehicle[f["object_id"]] = i
    expected = json.loads(cfg.path("expected_schema").read_text(encoding="utf-8"))
    types = schema.pull_types(expected, list(f.values()))
    con = duckdb.connect()
    normalise.ingest(con, write_pages(tmp_path_factory.mktemp("pages"), vehicles), types)
    normalise.build_src(con, cfg, types, {x["name"] for x in expected["fields"]})
    normalise.build_rows(con, cfg)
    return cfg.pipeline["known_classes"], known_classes.compare(con, cfg, rows, NOW.year)


def told(result: dict) -> str:
    return f"{result['row']['answer']} {result['row']['vehicles']}: {result['wrong']} of {result['vehicles']} are {result['instead']}"


def test_the_rules_give_every_known_answer(asked):
    spec, results = asked
    held = [r for r in results if not r["row"][spec["gap"]]]
    assert [told(r) for r in results if not r["vehicles"]] == []
    assert held and [told(r) for r in held if r["wrong"]] == []


def test_an_answer_marked_as_a_gap_is_one_the_rules_do_not_give(asked):
    spec, results = asked
    assert [told(r) for r in results if r["row"][spec["gap"]] and not r["wrong"]] == []


def test_every_section_and_every_class_of_the_nameplate_list_has_an_answer_that_holds():
    cfg, spec, rows = live()
    given = {column: {r[column] for r in rows if not r[spec["gap"]]} for column in spec["answers"]}
    sections = dimension(cfg, spec["answers"]["section"])["derive"]
    assert given["section"] == {r[sections["value"]] for r in reference.read(cfg.reference(sections["reference"]))}
    assert set(cfg.pipeline["model_classes"]["classes"]) <= given["segment"]


def test_no_answer_rests_on_a_trade_body_s_sales_tables():
    _, _, rows = live()
    assert [r["answer"] for r in rows if FORBIDDEN_SOURCE in " ".join(r.values()).lower()] == []


# --- the file's own rules -----------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("change, said", [
    ({"source": ""}, "every answer needs a source"),
    ({"source_words": " "}, "every answer needs a source_words"),
    ({"evidence_url": "http://example.org/a"}, "is not a web address"),
    ({"evidence_url": "https://example.org/a, https://example.org/b"}, "is not a web address"),
    ({"date_read": "22/12/2026"}, "is not a date"),
    ({"section": "no such section"}, "is not a value of the dimension"),
    ({"segment": "no such segment"}, "is not a value of the dimension"),
    ({"vehicles": ""}, "must say in words which vehicles are meant"),
    ({"make": "no such make"}, "is not held by"),
    ({"seats_min": "7", "seats_max": "5"}, "lower bound on seats is above the upper bound"),
])
def test_each_fault_of_a_file_is_named(change, said):
    cfg, _, rows = live()
    found = known_classes.problems(cfg, [{**rows[0], **change}])
    assert any(said in p for p in found), found


def test_a_row_that_asks_nothing_and_a_name_used_twice_are_faults():
    cfg, spec, rows = live()
    blank = {**rows[0], **{t["column"]: "" for t in spec["tests"]}}
    assert any("it would mean every vehicle" in p for p in known_classes.problems(cfg, [blank]))
    twice = [rows[0], {**rows[1], "vehicles": rows[0]["vehicles"]}]
    assert any("has the same vehicles" in p for p in known_classes.problems(cfg, twice))


def test_a_file_that_lacks_a_column_is_refused():
    cfg, spec, rows = live()
    assert known_classes.problems(cfg, [{k: v for k, v in rows[0].items() if k != spec["gap"]}]) == [f"the file has no column {spec['gap']!r}"]


# --- what stops a build and what warns ----------------------------------------------------------------------------------------

def outcome(monkeypatch, vehicles: int, wrong: int, gap: str = "") -> tuple[list[str], list[str]]:
    cfg, spec, rows = live()
    row = {**rows[0], spec["gap"]: gap}
    monkeypatch.setattr(known_classes, "answers", lambda _: [row])
    monkeypatch.setattr(known_classes, "compare", lambda *_: [{"row": row, "vehicles": vehicles, "wrong": wrong,
                                                               "instead": [("another", wrong)] if wrong else []}])
    return known_classes.check(None, cfg, NOW.year)


@pytest.mark.parametrize("vehicles, wrong, stops", [
    (1000, 0, False), (1000, 5, False), (4000, 20, False), (4000, 21, True), (100, 9, False), (100, 10, True), (10, 10, True),
])
def test_a_build_stops_when_more_than_a_stray_vehicle_is_given_another_answer(monkeypatch, vehicles, wrong, stops):
    """The live limits: more than one vehicle in two hundred, and at least ten."""
    aborts, warnings = outcome(monkeypatch, vehicles, wrong)
    assert (len(aborts), len(warnings)) == ((1, 0) if stops else (0, 1 if wrong else 0))
    assert not wrong or f"{wrong:,} of {vehicles:,}" in (aborts + warnings)[0]


def test_a_gap_warns_and_never_stops_a_build_and_a_closed_one_is_said(monkeypatch):
    aborts, warnings = outcome(monkeypatch, 500, 500, gap="not yet")
    assert aborts == [] and len(warnings) == 1 and "not given yet" in warnings[0]
    aborts, warnings = outcome(monkeypatch, 500, 0, gap="not yet")
    assert aborts == [] and len(warnings) == 1 and "should be emptied" in warnings[0]


def test_an_answer_that_means_no_vehicle_is_said(monkeypatch):
    aborts, warnings = outcome(monkeypatch, 0, 0)
    assert aborts == [] and len(warnings) == 1 and "mean no vehicle" in warnings[0]


def test_a_build_that_moves_a_known_answer_publishes_nothing(workspace, tmp_path):
    """The whole build on the fixture register, with one answer that its commonest nameplate cannot meet."""
    rows = load_rows()
    cfg = make_cfg(workspace)
    f, spec = cfg.pipeline["fields"], cfg.pipeline["known_classes"]
    names = [(r[f["make"]], r[f["model"]]) for r in rows]
    makes = {r["make_canonical"] for r in reference.read(cfg.reference("brand_registry.csv"))}
    make, model = max((n for n in set(names) if n[0] in makes and n[1]), key=lambda n: (names.count(n), n))
    _, _, answers = live()
    other = next(r for r in answers if r["section"] == [a["section"] for a in answers][-1])
    row = {**{c: "" for c in answers[0]}, **{c: other[c] for c in ("section", "segment", "source", "source_words", "evidence_url", "date_read")},
           "answer": "1", "vehicles": "made up", "make": make, "models": model}
    file = tmp_path / "known.csv"
    file.write_text(",".join(row) + "\n" + ",".join(f'"{v}"' for v in row.values()) + "\n", encoding="utf-8")
    spec.update({"file": str(file), "stop_vehicles": 1})
    with pytest.raises(GuardrailError, match="made up should be"):
        build.build(cfg, source_for(rows), write_pages(tmp_path / "pages", rows), None, NOW)
    assert not (workspace["public"] / "manifest.json").exists()


# --- the maker's model code ---------------------------------------------------------------------------------------------------

PLACEHOLDER = "<a placeholder>"


def test_every_word_the_data_map_reads_as_no_code_is_read_as_none_here():
    cfg = config.load()
    m = cfg.pipeline["model_code"]
    fields = {source["field"] for source in m["fields"]}
    data_map = json.loads((cfg.root / "config" / "data_map.json").read_text(encoding="utf-8"))
    pending = {word for f in data_map["fields"] if f["bound"] in fields for word in f["sentinels_pending"]}
    assert pending and pending <= set(m["not_a_code"])


@pytest.mark.parametrize("industry, mvma, code", [
    ("DBA-ZZ10", None, "ZZ10"), ("DBA - ZZ10", None, "ZZ10"), ("DBA ZZ10", None, "DBA ZZ10"), ("zz10", None, "ZZ10"), ("E-ZZ10", "YY20", "ZZ10"), (None, "YY20", "YY20"), (None, "YY-20", "YY-20"),
    (PLACEHOLDER, "YY20", "YY20"), (f"DBA-{PLACEHOLDER}", None, None), (" ", PLACEHOLDER, None), (None, None, None),
])
def test_the_model_code_is_the_first_the_register_holds_without_its_prefix(industry, mvma, code):
    """Whatever word the config lists as no code at all is read as no code, with a prefix before it or without."""
    cfg = config.load()
    m = cfg.pipeline["model_code"]
    con = duckdb.connect()
    con.execute("CREATE TABLE src (" + ", ".join(f"{reference.quote(source['field'])} VARCHAR" for source in m["fields"]) + ")")
    for word in m["not_a_code"]:
        con.execute("DELETE FROM src")
        con.execute("INSERT INTO src VALUES (?, ?)", [v and v.replace(PLACEHOLDER, word) for v in (industry, mvma)])
        assert con.execute(f"SELECT {normalise.model_code_sql(cfg, 's')} FROM src s").fetchone()[0] == code, word
