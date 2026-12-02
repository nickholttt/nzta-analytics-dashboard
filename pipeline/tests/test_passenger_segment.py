"""data/reference/passenger_segment.csv is well formed (D-177). The build reads the file as it reads model_segment.csv
(config/pipeline.json, more_model_classes) and checks only that a bound is a number and that no vehicle can meet two rows
(reference.model_class_tables), so this is the check that stands between a bad row and a published figure: a row with the wrong number
of fields, a class config does not list, a make the brand registry does not know, a call made at high or medium
confidence without a page and the date it was read, a call made from no source that does not say so, and a source that is a
trade body's sales report, which the owner ruled out.

The checks are written over the text of a file so that the tests below can show each one failing on a made-up file. No class word is
written here (invariant 1): the allowed classes are the ones config lists beside the file's name.
"""

from __future__ import annotations

import csv
import io
import json
import re
import shutil

import duckdb
import pytest

from pipeline import config, normalise, reference, schema
from pipeline.errors import GuardrailError

from .conftest import load_rows, make_cfg, write_pages
from .test_model_class_on_rows import body_fixture, expected_class, plain_nameplates

FILE = "passenger_segment.csv"
HEADER = ["make", "models", "class", "tags", "match_vehicle_year_min", "match_vehicle_year_max", "match_gvm_min", "match_gvm_max", "match_body_types",
          "confidence", "basis", "evidence_url", "date_read", "note"]
CONFIDENCE = {"high", "medium", "low"}
# An address is whole: it may not end in the punctuation of the sentence it was copied from.
URL = re.compile(r"https?://[^\s;,)]*[^\s;,).:]")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
# What a row says when nothing was read: the call is the agent's own knowledge, and it is low confidence.
KNOWLEDGE = "Claude's knowledge, not checked against a source"
# The owner's rule (D-177): nothing is taken from a trade body's sales report.
FORBIDDEN_SOURCE = "vfacts"


def disjoint(lo1: int | None, hi1: int | None, lo2: int | None, hi2: int | None) -> bool:
    """True when no value lies in both inclusive ranges; a missing bound is open."""
    lows = [x for x in (lo1, lo2) if x is not None]
    highs = [x for x in (hi1, hi2) if x is not None]
    return bool(lows and highs and max(lows) > min(highs))


def problems(text: str, makes: set[str], classes: set[str], tags: set[str] = frozenset({"tag1", "tag2"})) -> list[str]:
    """Everything wrong with a file's text, one line each; empty when it is well formed."""
    found: list[str] = []
    if "\r" in text:
        found.append("the file has carriage returns: it must be written with LF line endings")
    rows = list(csv.reader(io.StringIO(text, newline="")))
    if not rows or rows[0] != HEADER:
        return found + [f"the header must be exactly {HEADER}, not {rows[0] if rows else 'empty'}"]
    seen: dict[tuple[str, str], list[tuple[int, int | None, int | None, int | None, int | None, frozenset[str] | None]]] = {}
    for line, row in enumerate(rows[1:], start=2):
        if len(row) != len(HEADER):
            found.append(f"line {line}: {len(row)} fields where the header has {len(HEADER)}")
            continue
        r = dict(zip(HEADER, row))
        label = f"line {line} ({r['make']}|{r['models']})"
        if r["make"] not in makes:
            found.append(f"{label}: make is not a make_canonical in the brand registry")
        models = r["models"].split("|")
        if not r["models"] or any(m == "" or m != m.strip() for m in models) or len(set(models)) != len(models):
            found.append(f"{label}: models must be non-empty, trimmed, pipe-separated names with none repeated")
        if r["class"] not in classes:
            found.append(f"{label}: class {r['class']!r} is not one of {sorted(classes)}")
        if r["tags"]:
            names = r["tags"].split("|")
            if any(n == "" or n != n.strip() for n in names) or len(set(names)) != len(names):
                found.append(f"{label}: tags must be trimmed, pipe-separated names with none empty or repeated")
            elif set(names) - tags:
                found.append(f"{label}: tags {sorted(set(names) - tags)} are not among {sorted(tags)}")
        if r["confidence"] not in CONFIDENCE:
            found.append(f"{label}: confidence {r['confidence']!r} is not one of {sorted(CONFIDENCE)}")
        if not r["basis"].strip():
            found.append(f"{label}: every row needs a basis")
        if bool(r["evidence_url"]) != bool(r["date_read"]):
            found.append(f"{label}: evidence_url and date_read go together: a page without the date it was read, or a date with no page")
        if r["evidence_url"] and not URL.fullmatch(r["evidence_url"]):
            found.append(f"{label}: evidence_url {r['evidence_url']!r} is not a web address")
        if r["date_read"] and not DATE.fullmatch(r["date_read"]):
            found.append(f"{label}: date_read {r['date_read']!r} is not a date (YYYY-MM-DD)")
        if r["confidence"] in ("high", "medium") and not (r["evidence_url"] and r["date_read"]):
            found.append(f"{label}: a {r['confidence']} row needs the page it rests on (evidence_url) and the date it was read (date_read)")
        if "page text was not read" in r["basis"] and (r["evidence_url"] or r["date_read"] or r["confidence"] != "low"):
            found.append(f"{label}: the basis says the page text was not read, so there is no address and no date, and the confidence is low")
        if r["confidence"] in ("high", "medium") and KNOWLEDGE in r["basis"]:
            found.append(f"{label}: a call from the agent's own knowledge cannot be {r['confidence']} confidence")
        if r["confidence"] == "low" and not r["evidence_url"] and not (KNOWLEDGE in r["basis"] or "judgement" in r["basis"]):
            found.append(f"{label}: a low row with no page must say its basis is {KNOWLEDGE!r} or a recorded judgement")
        if any(FORBIDDEN_SOURCE in r[c].lower() for c in ("basis", "evidence_url", "note")):
            found.append(f"{label}: a trade body's sales report is not a source for a class (the owner's rule, D-177)")
        years = []
        for column in ("match_vehicle_year_min", "match_vehicle_year_max"):
            value = r[column]
            if value and not (value.isdigit() and len(value) == 4):
                found.append(f"{label}: {column} {value!r} is not a four-digit year")
            years.append(int(value) if value.isdigit() else None)
        if None not in years and years[0] > years[1]:
            found.append(f"{label}: match_vehicle_year_min is after match_vehicle_year_max")
        gvms = []
        for column in ("match_gvm_min", "match_gvm_max"):
            value = r[column]
            if value and not (value.isdigit() and 3 <= len(value) <= 5):
                found.append(f"{label}: {column} {value!r} is not a whole number of kilograms (three to five digits)")
            gvms.append(int(value) if value.isdigit() else None)
        if None not in gvms and gvms[0] > gvms[1]:
            found.append(f"{label}: match_gvm_min is after match_gvm_max")
        bodies: frozenset[str] | None = None
        if r["match_body_types"]:
            names = r["match_body_types"].split("|")
            if any(b == "" or b != b.strip() for b in names) or len(set(names)) != len(names):
                found.append(f"{label}: match_body_types must be trimmed, pipe-separated body types with none empty or repeated")
            bodies = frozenset(names)
        for model in models:
            for other_line, ylo, yhi, glo, ghi, other_bodies in seen.get((r["make"], model), []):
                if (not disjoint(years[0], years[1], ylo, yhi) and not disjoint(gvms[0], gvms[1], glo, ghi)
                        and not (bodies is not None and other_bodies is not None and not bodies & other_bodies)):
                    found.append(f"{label}: {model} is also matched by line {other_line}, and some vehicle could meet both")
            seen.setdefault((r["make"], model), []).append((line, years[0], years[1], gvms[0], gvms[1], bodies))
    return found


def registry_makes() -> set[str]:
    cfg = config.load()
    b = cfg.pipeline["brand"]
    return {r[b["canonical"]] for r in reference.read(cfg.reference(b["registry"]))}


def allowed_classes() -> set[str]:
    """The words the file may use for a class, which config lists beside the file's name (pipeline.json, more_model_classes)."""
    return set(config.load().pipeline["more_model_classes"][0]["classes"])


def test_the_file_is_well_formed():
    text = config.load().reference(FILE).read_bytes().decode("utf-8")
    assert problems(text, registry_makes(), allowed_classes(), allowed_tags()) == []


def allowed_tags() -> set[str]:
    """The tags the file may use, which config lists beside the file's name (pipeline.json, more_model_classes): a tag is a fact about a
    nameplate that is not a class, validated and joined to nothing."""
    return set(config.load().pipeline["more_model_classes"][0]["tag_values"])


def test_the_file_holds_a_row_of_every_tag_config_lists_and_no_tag_is_a_class():
    cfg = config.load()
    rows = list(csv.DictReader(io.StringIO(cfg.reference(FILE).read_text(encoding="utf-8"), newline="")))
    assert {n for r in rows for n in r["tags"].split("|") if n} == allowed_tags()
    assert not allowed_tags() & allowed_classes(), "a word is a class or a tag, not both"


def test_the_file_holds_a_row_of_every_class_config_lists():
    cfg = config.load()
    rows = list(csv.DictReader(io.StringIO(cfg.reference(FILE).read_text(encoding="utf-8"), newline="")))
    assert {r["class"] for r in rows} == allowed_classes()


def test_the_file_is_the_one_the_build_reads_into_its_own_column():
    cfg = config.load()
    (block,) = cfg.pipeline["more_model_classes"]
    assert block["file"] == FILE and block["column"] != cfg.pipeline["model_classes"]["column"]
    # The passenger file's block alone bounds body (D-183); the older file's does not.
    own = ("$comment", "file", "column", "classes", "body_field", "body_types", "body_separator", "tags", "tag_separator", "tag_values")
    assert {k: v for k, v in block.items() if k not in own} == {k: v for k, v in cfg.pipeline["model_classes"].items() if k not in own}


def test_the_nameplates_it_seeds_from_the_car_or_suv_file_keep_that_file_s_evidence():
    """A row that came from model_segment.csv is not weakened: where the older file read a page at high or medium confidence, the same
    nameplate here is at that confidence and carries the page, unless a refinement replaced it with a call of the agent's own."""
    cfg = config.load()
    older = {(r["make"], m): r for r in reference.read(cfg.reference(cfg.pipeline["model_classes"]["file"])) for m in r["models"].split("|")}
    here = {(r["make"], m): r for r in reference.read(cfg.reference(FILE)) for m in r["models"].split("|")}
    assert set(here) & set(older), "no nameplate is common to both files"
    carried = [(k, older[k], here[k]) for k in older if k in here and here[k]["confidence"] == older[k]["confidence"] and KNOWLEDGE not in here[k]["basis"]]
    assert carried
    for key, was, now in carried:
        # The older basis is kept; a call the maker's own listing later settled may add a sentence after it.
        assert now["basis"].startswith(was["basis"].rstrip().rstrip(".")), key
    refined = [k for k in older if k in here and KNOWLEDGE in here[k]["basis"]]
    assert all(here[k]["confidence"] == "low" for k in refined)
    # A refinement of a car row (a finer class, from the agent's own knowledge) keeps the older row's page and the day it was read: they
    # prove the nameplate is not an SUV. Only the finer class is the agent's knowledge, and the basis says so.
    finer = [k for k in refined if here[k]["note"].startswith("was ")]
    assert finer
    for key in finer:
        assert here[key]["basis"].startswith(older[key]["basis"].rstrip().rstrip(".")), key
        assert here[key]["evidence_url"] in older[key]["basis"] and f"read {here[key]['date_read']}" in older[key]["basis"], key


PAGE = "a page https://example.org/a"


def build(*rows: list[str], header: list[str] = HEADER, newline: str = chr(10)) -> str:
    out = io.StringIO()
    writer = csv.writer(out, lineterminator=newline)
    writer.writerow(header)
    writer.writerows(rows)
    return out.getvalue()


# make, models, class, tags, year min, year max, gvm min, gvm max, body types, confidence, basis, evidence_url, date_read, note
CAR = ["AAAA", "XX1|XX2", "cls1", "", "", "", "", "", "", "medium", PAGE, "https://example.org/a", "2026-01-01", ""]
SUV = ["AAAA", "XX3", "cls2", "", "", "2019", "", "", "", "high", PAGE, "https://example.org/a", "2026-01-01", ""]
LATER = ["AAAA", "XX3", "cls1", "", "2020", "", "", "", "", "low", KNOWLEDGE, "", "", ""]
CLASSES = {"cls1", "cls2"}


def with_(row: list[str], **changes: str) -> list[str]:
    return [changes.get(name, value) for name, value in zip(HEADER, row)]


@pytest.mark.parametrize("text, said", [
    (build(CAR, SUV, LATER), None),
    (build(CAR + ["extra"]), "15 fields where the header has 14"),
    (build(CAR[:-1]), "13 fields where the header has 14"),
    (build(with_(CAR, **{"class": "wagon"})), "is not one of ['cls1', 'cls2']"),
    (build(with_(CAR, make="ZZZZ")), "not a make_canonical"),
    (build(with_(CAR, models="XX1||XX2")), "non-empty, trimmed"),
    (build(with_(CAR, models="XX1|XX1")), "none repeated"),
    (build(with_(SUV, date_read="")), "go together"),
    (build(with_(SUV, evidence_url="")), "go together"),
    (build(with_(SUV, evidence_url="example.org/a")), "is not a web address"),
    (build(with_(SUV, evidence_url="https://example.org/a:")), "is not a web address"),
    (build(with_(SUV, evidence_url="https://example.org/a.")), "is not a web address"),
    (build(with_(SUV, evidence_url="https://example.org/a;")), "is not a web address"),
    (build(with_(SUV, evidence_url="https://example.org/a,")), "is not a web address"),
    (build(with_(SUV, evidence_url="https://example.org/a)")), "is not a web address"),
    (build(with_(SUV, date_read="1 January 2026")), "is not a date"),
    (build(with_(CAR, evidence_url="", date_read="")), "needs the page it rests on"),
    (build(with_(CAR, basis="")), "every row needs a basis"),
    (build(with_(CAR, basis="the maker's page text was not read; a judgement")), "the page text was not read"),
    (build(with_(LATER, basis="the maker's page text was not read; a judgement")), None),
    (build(with_(CAR, confidence="medium", basis=KNOWLEDGE)), "cannot be medium confidence"),
    (build(with_(LATER, confidence="high")), "needs the page it rests on"),
    (build(with_(LATER, basis="a guess")), "must say its basis is"),
    (build(with_(LATER, basis="a judgement: nothing settled it")), None),
    (build(with_(CAR, basis="a page https://example.org/a, a VFACTS table")), "trade body's sales report"),
    (build(with_(CAR, note="matches the VFACTS segment")), "trade body's sales report"),
    (build(with_(CAR, confidence="certain")), "is not one of ['high', 'low', 'medium']"),
    # a tag is a word config lists, beside the class, and the cell is a list read as the body bounds are
    (build(with_(CAR, tags="tag1"), with_(SUV, tags="tag1|tag2")), None),
    (build(with_(CAR, tags="tag3")), "are not among ['tag1', 'tag2']"),
    (build(with_(CAR, tags="tag1|tag3")), "are not among ['tag1', 'tag2']"),
    (build(with_(CAR, tags="tag1||tag2")), "tags must be trimmed"),
    (build(with_(CAR, tags="tag1|tag1")), "tags must be trimmed"),
    (build(with_(CAR, tags=" tag1")), "tags must be trimmed"),
    (build(SUV, with_(LATER, match_vehicle_year_min="2018")), "also matched by line 2"),
    (build(SUV, with_(LATER, match_vehicle_year_min="")), "also matched by line 2"),
    (build(with_(SUV, match_vehicle_year_max="19")), "not a four-digit year"),
    (build(with_(SUV, match_vehicle_year_min="2021")), "is after match_vehicle_year_max"),
    # mass bounds work as the year bounds do: inclusive, a missing bound is open, and two rows may not overlap in both
    (build(with_(CAR, models="XX1", match_gvm_min="1000", match_gvm_max="1499"), with_(CAR, models="XX1", match_gvm_min="1500")), None),
    (build(with_(CAR, models="XX1", match_gvm_min="1000", match_gvm_max="1500"), with_(CAR, models="XX1", match_gvm_min="1500")), "also matched by line 2"),
    (build(with_(CAR, match_gvm_min="2000", match_gvm_max="1900")), "match_gvm_min is after match_gvm_max"),
    (build(with_(CAR, match_gvm_min="1.5t")), "not a whole number of kilograms"),
    # body bounds: sets of NZTA body types; an empty set is every body, so two rows conflict only when the years, the masses and the bodies all overlap
    (build(with_(CAR, models="XX1", match_body_types="BODY ONE"), with_(CAR, models="XX1", match_body_types="BODY TWO")), None),
    (build(with_(CAR, models="XX1", match_body_types="BODY ONE|BODY THREE"), with_(CAR, models="XX1", match_body_types="BODY TWO|BODY THREE")), "also matched by line 2"),
    (build(with_(CAR, models="XX1", match_body_types="BODY ONE"), with_(CAR, models="XX1")), "also matched by line 2"),
    (build(with_(CAR, models="XX1"), with_(CAR, models="XX1", match_body_types="BODY ONE")), "also matched by line 2"),
    (build(with_(CAR, models="XX1", match_body_types="BODY ONE", match_vehicle_year_max="2020"),
           with_(CAR, models="XX1", match_body_types="BODY TWO", match_vehicle_year_min="2020")), None),
    (build(with_(CAR, match_body_types="BODY ONE||BODY THREE")), "match_body_types must be trimmed"),
    (build(with_(CAR, match_body_types="BODY ONE|BODY ONE")), "match_body_types must be trimmed"),
    (build(with_(CAR, match_body_types=" BODY ONE")), "match_body_types must be trimmed"),
    (build(CAR, newline=chr(13) + chr(10)), "carriage returns"),
    (build(CAR, header=["make", "model", *HEADER[2:]]), "the header must be exactly"),
])
def test_each_check_fails_on_a_file_that_breaks_it(text, said):
    found = problems(text, {"AAAA"}, CLASSES)
    if said is None:
        assert found == []
    else:
        assert any(said in line for line in found), found


# --- the build reads the file into a column of its own -----------------------------------------------------------------------------

def passenger_rows(tmp_path, workspace, text: str, fixture: list[dict]):
    """`rows` as the build makes it, with `text` as the passenger segment file and every other reference file as it is."""
    live = config.load()
    reference_dir = tmp_path / "reference"
    shutil.copytree(live.reference("x").parent, reference_dir, dirs_exist_ok=True)
    (reference_dir / FILE).write_text(text, encoding="utf-8", newline="")
    cfg = make_cfg(workspace, reference_dir=reference_dir)
    expected = json.loads(cfg.path("expected_schema").read_text(encoding="utf-8"))
    types = schema.pull_types(expected, list(cfg.pipeline["fields"].values()))
    con = duckdb.connect()
    normalise.ingest(con, write_pages(tmp_path / "pages", fixture), types)
    normalise.build_src(con, cfg, types, {f["name"] for f in expected["fields"]})
    con.execute("DROP TABLE raw")
    normalise.build_rows(con, cfg)
    return cfg, con


def segment_row(pair: tuple[str, str], cls: str, **bounds: str) -> list[str]:
    cells = {"make": pair[0], "models": pair[1], "class": cls, "confidence": "low", "basis": KNOWLEDGE, **bounds}
    return [cells.get(h, "") for h in HEADER]


def test_each_vehicle_takes_the_class_of_the_row_it_meets_in_a_column_of_its_own_and_the_older_file_s_column_does_not_move(tmp_path, workspace):
    fixture = load_rows()
    cfg = make_cfg(workspace)
    f = cfg.pipeline["fields"]
    column, older = cfg.pipeline["more_model_classes"][0]["column"], cfg.pipeline["model_classes"]["column"]
    first_class, second_class = cfg.pipeline["more_model_classes"][0]["classes"][:2]
    plain = plain_nameplates(cfg, fixture)
    first, second = plain[:2]
    years = sorted({r[f["vehicle_year"]] for r in fixture if (r[f["make"]], r[f["model"]]) == second})
    split = years[0] if len(years) == 1 else years[len(years) // 2]
    spec = [(first, first_class, {}), (second, second_class, {"match_vehicle_year_min": str(split)})]
    text = build(*[segment_row(pair, cls, **bounds) for pair, cls, bounds in spec])
    cfg, con = passenger_rows(tmp_path / "a", workspace, text, fixture)
    got = dict(con.execute(f'SELECT "object_id", "{column}" FROM rows').fetchall())
    assert len(got) == len(fixture)
    for vehicle in fixture:
        assert got[vehicle[f["object_id"]]] == expected_class(cfg, vehicle, spec), vehicle
    assert {first_class, second_class, None} <= set(got.values())
    before = dict(con.execute(f'SELECT "object_id", "{older}" FROM rows').fetchall())
    _, other = passenger_rows(tmp_path / "b", workspace, build(), fixture)
    assert dict(other.execute(f'SELECT "object_id", "{older}" FROM rows').fetchall()) == before
    assert set(dict(other.execute(f'SELECT "object_id", "{column}" FROM rows').fetchall()).values()) == {None}


def test_a_row_of_the_passenger_file_bounded_by_body_meets_only_those_bodies(tmp_path, workspace):
    cfg = make_cfg(workspace)
    f = cfg.pipeline["fields"]
    block = cfg.pipeline["more_model_classes"][0]
    assert {"body_field", "body_types", "body_separator"} <= set(block), "the passenger file's block must bound body (D-183)"
    first_class, second_class = block["classes"][:2]
    fixture, pair, own = body_fixture(cfg)
    spec = [(pair, first_class, {"match_body_types": "AAA BODY|CCC BODY"}), (pair, second_class, {"match_body_types": "BBB BODY"})]
    cfg, con = passenger_rows(tmp_path, workspace, build(*[segment_row(p, cls, **bounds) for p, cls, bounds in spec]), fixture)
    got = dict(con.execute(f'SELECT "object_id", "{block["column"]}" FROM rows').fetchall())
    for vehicle in fixture:
        assert got[vehicle[f["object_id"]]] == expected_class(cfg, vehicle, spec), vehicle
    assert got[own[0][f["object_id"]]] == first_class and got[own[1][f["object_id"]]] == second_class and got[own[2][f["object_id"]]] is None


def test_a_class_or_tag_config_does_not_list_stops_the_build_and_two_rows_a_vehicle_could_meet_stop_it_too(tmp_path, workspace):
    fixture = load_rows()
    cfg = make_cfg(workspace)
    pair = plain_nameplates(cfg, fixture)[0]
    with pytest.raises(GuardrailError, match="is not one of"):
        passenger_rows(tmp_path / "a", workspace, build(segment_row(pair, "no such class")), fixture)
    first_class = cfg.pipeline["more_model_classes"][0]["classes"][0]
    tag = cfg.pipeline["more_model_classes"][0]["tag_values"][0]
    passenger_rows(tmp_path / "tag", workspace, build(segment_row(pair, first_class, tags=tag)), fixture)
    for n, cell in enumerate(["no such tag", f"{tag}|{tag}", f" {tag}", f"{tag}|"]):
        with pytest.raises(GuardrailError, match="tags"):
            passenger_rows(tmp_path / f"badtag{n}", workspace, build(segment_row(pair, first_class, tags=cell)), fixture)
    with pytest.raises(GuardrailError, match="some vehicle could meet both"):
        passenger_rows(tmp_path / "b", workspace, build(segment_row(pair, first_class, match_vehicle_year_max="2020"),
                                                        segment_row(pair, first_class, match_vehicle_year_min="2020")), fixture)


def test_the_live_file_is_one_the_build_accepts():
    live = config.load()
    con = duckdb.connect()
    reference.model_class_tables(con, live)
    block = live.pipeline["more_model_classes"][0]
    entries = con.execute(f"SELECT count(*) FROM {reference.model_class_table(block)}").fetchone()[0]
    assert entries >= len(reference.read(live.reference(FILE))) > 0


def test_a_block_with_only_some_of_the_tag_keys_stops_the_build():
    cfg = config.load()
    block = cfg.pipeline["more_model_classes"][0]
    del block["tag_separator"]
    with pytest.raises(GuardrailError, match="tags, tag_separator and tag_values all in config/pipeline.json"):
        reference.model_class_tables(duckdb.connect(), cfg, block)
