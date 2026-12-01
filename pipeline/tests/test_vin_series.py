"""scripts/vin_series.py, the maintainer's proposals of a passenger segment from the maker's VIN series (docs/VEHICLE_CLASSES.md,
Variant names and the VIN series). Run as a maintainer would, in a process of its own, on a small synthetic register in Parquet
whose VINs are made up. The nameplates are read from the real passenger_segment.csv, so what "classified" means is the build's."""

from __future__ import annotations

import csv
import json
import subprocess
import sys

import duckdb
import pytest

from pipeline import config, reference

from .conftest import load_rows

SCRIPT = config.ROOT / "scripts" / "vin_series.py"
CFG = config.load()
V = CFG.pipeline["vin_series"]
OLD, NEW = (2020, 3), (2026, 10)


def run_script(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-I", str(SCRIPT), *args], cwd=config.ROOT, capture_output=True, text=True, encoding="utf-8")


def single_models() -> list[tuple[str, str, str]]:
    """Rows of the list that name one model, bound nothing and are one class each: (make, model, class), one for each class."""
    sep = CFG.pipeline["brand"]["alias_separator"]
    seen: dict[str, tuple[str, str, str]] = {}
    for row in reference.read(CFG.reference("passenger_segment.csv")):
        bounded = any(row[c] for c in ("match_vehicle_year_min", "match_vehicle_year_max", "match_gvm_min", "match_gvm_max"))
        names = reference.split(row["models"], sep)
        if not bounded and len(names) == 1 and row["class"] not in seen:
            seen[row["class"]] = (row["make"], names[0], row["class"])
    assert len(seen) >= 2, "the list must hold two classes of unbounded single-model rows for this to prove anything"
    return list(seen.values())


def vin(wmi: str, key: str, tail: str, n: int) -> str:
    """A made-up 11-character VIN: three characters for the maker, three, two more, then a number."""
    return f"{wmi}{key}{tail}{n:03d}"


def register(tmp_path, vehicles: list[dict]):
    """A parquet of the template passenger row with each vehicle's own make, model, VIN, month, and an unrelated postcode and district."""
    # A vehicle of a type the section file puts in the section, with an import status that counts as entry to the fleet.
    types = {t for r in reference.read(CFG.reference("section_map.csv")) if r["section"] == V["section_value"] for t in r["vehicle_types"].split("|") if t}
    entering = {r["nzta_import_status"] for r in reference.read(CFG.reference("import_status_map.csv")) if r["counts_as_fleet_entry"] == CFG.pipeline["boolean_true"]}
    template = next(r for r in load_rows() if r["VEHICLE_TYPE"] in types and r["IMPORT_STATUS"] in entering)
    rows = []
    for v in vehicles:
        year, month = v.get("month", NEW)
        row = {**{name: None for name in CFG.pipeline["fields"].values()}, **template, "MAKE": v["make"], "MODEL": v["model"], "VIN11": v["vin"], "POSTCODE": 6011, "TLA": "SOMEWHERE",
               "FIRST_NZ_REGISTRATION_YEAR": year, "FIRST_NZ_REGISTRATION_MONTH": month, "VEHICLE_YEAR": 2015}
        row.pop("OBJECTID")
        rows.append(row)
    source = tmp_path / "register.json"
    source.write_text(json.dumps(rows), encoding="utf-8")
    parquet = tmp_path / "register.parquet"
    duckdb.connect().execute(f"COPY (SELECT * FROM read_json_auto('{source.as_posix()}', sample_size=-1)) TO '{parquet.as_posix()}' (FORMAT PARQUET)")
    return parquet


def outputs(tmp_path, vehicles: list[dict], *args: str):
    done = run_script(str(register(tmp_path, vehicles)), "--out", str(tmp_path / "proposals.csv"), *args)
    assert done.returncode == 0, done.stderr
    with (tmp_path / "proposals.csv").open(encoding="utf-8", newline="") as f:
        return done, list(csv.DictReader(f))


def population(models) -> list[dict]:
    """Four made-up series: one of a single class, one split between two classes, a maker-assigned filler series, and an NZ-assigned one."""
    (make_a, model_a, _), (make_b, model_b, _) = models[0], models[1]
    unknown = "NOT A NAMEPLATE"
    keys = {"one": ("AAA", "111", "XX"), "mixed": ("BBB", "222", "XX"), "filler": ("CCC", V["filler"], "QR"), "assigned": (V["skip_prefixes"][0] + "D", "444", "XX")}
    vehicles = []
    for n in range(25):
        vehicles.append({"make": make_a, "model": model_a, "vin": vin(*keys["one"], n), "month": OLD})
        vehicles.append({"make": make_a, "model": model_a, "vin": vin(*keys["filler"], n), "month": OLD})
        vehicles.append({"make": make_a, "model": model_a, "vin": vin(*keys["assigned"], n), "month": OLD})
    for n in range(15):
        vehicles.append({"make": make_a, "model": model_a, "vin": vin(*keys["mixed"], n), "month": OLD})
        vehicles.append({"make": make_b, "model": model_b, "vin": vin(*keys["mixed"], n + 100), "month": OLD})
    for name, count in (("one", 3), ("mixed", 2), ("filler", 4), ("assigned", 5)):
        for n in range(count):
            vehicles.append({"make": make_a, "model": unknown, "vin": vin(*keys[name], 500 + n)})
    return vehicles


@pytest.fixture
def models():
    found = single_models()
    sep = CFG.pipeline["brand"]["alias_separator"]
    assert not any("NOT A NAMEPLATE" in reference.split(r["models"], sep) for r in reference.read(CFG.reference("passenger_segment.csv")))
    return found


def test_a_series_whose_classified_vehicles_agree_proposes_its_class_and_a_mixed_one_proposes_nothing(tmp_path, models):
    done, rows = outputs(tmp_path, population(models))
    by_key = {r["series"]: r for r in rows}
    one = by_key["AAA|111"]
    assert (one["status"], one["proposed_class"], one["unknown_total"], one["known_vehicles"]) == ("proposed", models[0][2], "3", "25")
    assert float(one["agreement"]) == 1.0 and f"{models[0][0]} {models[0][1]} 25" in one["sibling_models"]
    mixed = by_key["BBB|222"]
    assert (mixed["status"], mixed["proposed_class"], mixed["known_vehicles"], mixed["unknown_total"]) == ("mixed", "", "30", "2")
    assert mixed["leading_class"] and 0.4 < float(mixed["agreement"]) < 0.6
    assert "mixed 1" in done.stdout


def test_the_filler_is_replaced_by_the_characters_config_names(tmp_path, models):
    _, rows = outputs(tmp_path, population(models))
    filler = next(r for r in rows if r["series"].startswith("CCC|"))
    assert filler["series"] == "CCC|QR" and filler["status"] == "proposed" and filler["unknown_total"] == "4"


def test_a_vin_the_register_assigns_to_a_used_import_is_ignored(tmp_path, models):
    done, rows = outputs(tmp_path, population(models))
    skipped = V["skip_prefixes"][0]
    assert not [r for r in rows if r["series"].startswith(skipped)], "an NZ-assigned VIN must not form a series"
    assert sum(int(r["unknown_total"]) for r in rows) == 3 + 2 + 4
    assert "no usable VIN" in done.stdout and "5" in next(l for l in done.stdout.splitlines() if "no usable VIN" in l)


def test_a_series_with_too_few_classified_vehicles_proposes_nothing_until_the_minimum_is_lowered(tmp_path, models):
    vehicles = population(models)
    _, rows = outputs(tmp_path, vehicles, "--min-known", "26")
    assert {r["status"] for r in rows if r["series"] in ("AAA|111", "CCC|QR")} == {"too_few_known"}
    assert not any(r["proposed_class"] for r in rows)


def test_a_path_inside_the_repository_is_refused_and_nothing_is_written(tmp_path, models):
    parquet = register(tmp_path, population(models))
    inside = config.ROOT / "data" / "reference" / "proposals_must_not_exist.csv"
    done = run_script(str(parquet), "--out", str(inside))
    assert done.returncode != 0 and "inside the repository" in done.stderr
    assert not inside.exists()
    # The register itself may not be kept there either.
    copy = config.ROOT / "register_must_not_exist.parquet"
    done = run_script(str(copy), "--out", str(tmp_path / "x.csv"))
    assert done.returncode != 0 and "inside the repository" in done.stderr and not (tmp_path / "x.csv").exists()


def test_nothing_that_comes_out_holds_a_vin_beyond_its_series_key_or_a_postcode_or_district(tmp_path, models):
    vehicles = population(models)
    done, rows = outputs(tmp_path, vehicles)
    text = done.stdout + (tmp_path / "proposals.csv").read_text(encoding="utf-8")
    # The key is the first six characters (or the first three and two more); a longer run of any VIN, or the postcode and district
    # the register carried beside it, would be a leak.
    for v in vehicles:
        assert v["vin"][:7] not in text and v["vin"][:8] not in text
    assert "SOMEWHERE" not in text and "6011" not in text
    columns = set(rows[0])
    assert not {c for c in columns if any(w in c.lower() for w in ("vin", "postcode", "tla", "district"))}
    assert (tmp_path / "proposals.csv").read_bytes().count(b"\r") == 0
