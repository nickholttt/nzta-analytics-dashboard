"""The section of a vehicle (D-177): the dimension `section`, read from data/reference/section_map.csv by the generic ordered_rules
kind from the type NZTA registers the vehicle under, its body and its gross vehicle mass, and, for a passenger-registered ute only, the
class the nameplate list gives it (the owner's answer of 3 December 2026, D-191).

Held on the live file against a second evaluator written out here, over every combination of the types, bodies, masses and nameplate
classes the file names and the edges around each bound, and on the edge cases the owner's rule turns on: a weight of exactly the line, a
weight that is not recorded, and each vehicle type. No type, body, class or section is written in this file (invariant 1): each is read
from the rule file, the vehicle types from the vehicle scope file and the classes from the nameplate list's block.
"""

from __future__ import annotations

import itertools

import duckdb
import pytest

from pipeline import config, derive, reference
from pipeline.contract import UNMAPPED
from pipeline.normalise import lit

DIMENSION = "section"


def live():
    cfg = config.load()
    dim = next(d for d in cfg.dimensions["dimensions"] if d["id"] == DIMENSION)
    return cfg, dim, reference.ordered_rules(cfg, dim["derive"], dim["id"])


def meets(rule: dict, tests: list[dict], vehicle: dict) -> bool:
    """Whether one vehicle meets every test one rule of a file asks, written out in plain Python from the derive block. A vehicle that
    names no nameplate class has none, as one whose nameplate the list has no row for."""
    for t in tests:
        cell, got = rule[t["column"]], vehicle.get(t["field"])
        if cell == "":
            continue
        if t["test"] == reference.ANY_OF and got not in cell.split(t["separator"]):
            return False
        if t["test"] == reference.AT_LEAST and (got is None or got < int(cell)):
            return False
        if t["test"] == reference.AT_MOST and (got is None or got > int(cell)):
            return False
        if t["test"] == reference.RECORDED and (got is not None) != (cell == reference.RECORDED_CELLS[0]):
            return False
        if t["test"] == reference.EQUALS and got != cell:
            return False
    return True


def written_out(dim: dict, rules: list[dict], vehicle: dict) -> tuple[str, int | None]:
    """The value and the rule number the file gives one vehicle, the rules applied one after the other."""
    for rule in rules:
        if meets(rule, dim["derive"]["tests"], vehicle):
            return rule[dim["derive"]["value"]], int(rule[dim["derive"]["order"]])
    return UNMAPPED, None


def by_sql(cfg, dim: dict, vehicles: list[dict], columns: list[str]) -> list[tuple]:
    """(value, unmapped flag) of each vehicle as the build's own derivation gives them, in order."""
    con = duckdb.connect()
    numeric = {"gvm", "seats"}
    con.execute("CREATE TABLE rows (id INTEGER, " + ", ".join(f'"{c}" ' + ("BIGINT" if c in numeric else "VARCHAR") for c in columns) + ")")
    values = ", ".join("(" + ", ".join("NULL" if x is None else lit(x) if isinstance(x, str) else str(x)
                                       for x in (i, *(v[c] for c in columns))) + ")" for i, v in enumerate(vehicles))
    con.execute(f"INSERT INTO rows VALUES {values}")
    d = derive.derive(con, cfg, dim, 0, 2026)
    return con.execute(f"SELECT {d.expr}, {d.unmapped} FROM rows r ORDER BY r.id").fetchall()


def vehicle_types(cfg) -> list[str]:
    spec = cfg.pipeline["scope"]["vehicle"]
    return sorted(r[spec["key"]] for r in reference.read(cfg.reference(spec["file"])))


def grid(cfg, dim: dict, rules: list[dict]) -> list[dict]:
    """Vehicles made of every type and body the file names, one it does not, and every bound of the file with the
    masses on and either side of it, so each rule is met and each edge is crossed."""
    tests = {t["column"]: t for t in dim["derive"]["tests"]}
    bodies = sorted({n for r in rules for n in reference.split(r["body_types"], tests["body_types"]["separator"])})
    bounds = sorted({int(r[c]) for r in rules for c in ("gvm_min_kg", "gvm_max_kg") if r[c]})
    masses = [None, *sorted({m for b in bounds for m in (b - 1, b, b + 1)}), 1_000_000]
    return [{"vehicle_type": t, "body_type": b, "gvm": g}
            for t, b, g in itertools.product([*vehicle_types(cfg), "no such type"], [*bodies, "no such body", None], masses)]


def test_the_live_file_is_one_the_validator_accepts_and_its_values_are_the_dimensions():
    cfg, dim, rules = live()
    values = {r[dim["derive"]["value"]] for r in rules}
    assert len(values) == 4
    assert derive.derive(duckdb.connect(), cfg, dim, 0, 2026).vocabulary == values


def test_the_file_names_every_vehicle_type_the_vehicle_scope_file_holds_so_the_fleet_has_none_unplaced():
    cfg, dim, rules = live()
    tests = {t["column"]: t for t in dim["derive"]["tests"]}
    named = {n for r in rules for n in reference.split(r["vehicle_types"], tests["vehicle_types"]["separator"])}
    assert named == set(vehicle_types(cfg))


def test_the_sql_agrees_with_the_rules_written_out_and_every_rule_is_the_first_to_take_some_vehicle():
    cfg, dim, rules = live()
    vehicles = grid(cfg, dim, rules)
    assert len(vehicles) > 100
    got = by_sql(cfg, dim, vehicles, ["vehicle_type", "body_type", "gvm"])
    taken_by = set()
    for v, (value, unmapped) in zip(vehicles, got):
        expected, rule_number = written_out(dim, rules, v)
        assert (value, unmapped) == (expected, expected == UNMAPPED), v
        taken_by.add(rule_number)
    assert {int(r["rule_order"]) for r in rules} <= taken_by, "a rule no vehicle can reach is a rule that is never applied"
    assert UNMAPPED in {written_out(dim, rules, v)[0] for v in vehicles if v["vehicle_type"] == "no such type"}, "a type no rule names must stop the build"


def weight_rules(dim: dict, rules: list[dict]) -> tuple[dict, dict]:
    """The rule that takes the vehicles over the line and the rule that takes the vehicles up to it, read from the file: the two with a
    bound on the mass and no condition on the body."""
    heavy = [r for r in rules if r["gvm_min_kg"] and not r["body_types"]]
    light = [r for r in rules if r["gvm_max_kg"] and not r["body_types"]]
    assert len(heavy) == len(light) == 1
    return heavy[0], light[0]


def test_the_line_is_inclusive_on_the_light_side_and_the_two_sides_leave_no_mass_between():
    cfg, dim, rules = live()
    heavy, light = weight_rules(dim, rules)
    line = int(light["gvm_max_kg"])
    assert int(heavy["gvm_min_kg"]) == line + 1
    assert heavy["vehicle_types"] == light["vehicle_types"]
    for vehicle_type in reference.split(heavy["vehicle_types"], "|"):
        for body in ("no such body", None):
            at = lambda mass: written_out(dim, rules, {"vehicle_type": vehicle_type, "body_type": body, "gvm": mass})[0]
            assert (at(line - 1), at(line), at(line + 1), at(10 * line)) == (light["section"], light["section"], heavy["section"], heavy["section"])
    assert heavy["section"] != light["section"]


def test_a_weight_that_is_not_recorded_puts_the_three_commercial_types_in_neither_the_light_nor_the_heavy_section_unless_the_body_says_light():
    cfg, dim, rules = live()
    heavy, light = weight_rules(dim, rules)
    by_body = next(r for r in rules if r["body_types"] and r["gvm_recorded"] == reference.RECORDED_CELLS[1])
    none_recorded = next(r for r in rules if not r["body_types"] and r["gvm_recorded"] == reference.RECORDED_CELLS[1])
    assert none_recorded["vehicle_types"] == light["vehicle_types"]
    assert none_recorded["section"] not in (light["section"], heavy["section"])
    assert by_body["section"] == light["section"]
    for vehicle_type in reference.split(light["vehicle_types"], "|"):
        for body in reference.split(by_body["body_types"], "|"):
            expected = by_body["section"] if vehicle_type in by_body["vehicle_types"].split("|") else none_recorded["section"]
            assert written_out(dim, rules, {"vehicle_type": vehicle_type, "body_type": body, "gvm": None})[0] == expected
        assert written_out(dim, rules, {"vehicle_type": vehicle_type, "body_type": "no such body", "gvm": None})[0] == none_recorded["section"]


def test_section_follows_nzta_registered_type_and_reads_no_nameplate_list():
    """D-192: NZTA's registered type decides passenger or commercial. The section file reads no nameplate class, and every
    passenger-registered vehicle takes the passenger section regardless of body or weight."""
    cfg, dim, rules = live()
    assert all(t["field"] != "passenger_class" for t in dim["derive"]["tests"])
    passenger_rule = rules[0]
    assert not passenger_rule["body_types"] and not passenger_rule["gvm_min_kg"] and not passenger_rule["gvm_max_kg"]
    bodies = [*sorted({n for r in rules for n in r["body_types"].split("|") if n}), "no such body", None]
    for vehicle_type in reference.split(passenger_rule["vehicle_types"], "|"):
        for b in bodies:
            for g in (None, 1, 3500, 3501, 90_000):
                assert written_out(dim, rules, {"vehicle_type": vehicle_type, "body_type": b, "gvm": g}) == (
                    passenger_rule["section"], int(passenger_rule["rule_order"])
                )


def test_every_type_outside_the_five_the_registrations_dataset_counts_is_placed_whatever_its_body_or_weight():
    """Motorcycles, trailers and machines are outside the vehicle scope file's trade scope, so the vehicles still registered never hold
    them and the dataset of every vehicle on the register does: each reads one value and none stops the build."""
    cfg, dim, rules = live()
    spec = cfg.pipeline["scope"]["vehicle"]
    wider = next(iter(spec["also"].values()))
    outside = [r[spec["key"]] for r in reference.read(cfg.reference(spec["file"])) if r[wider] != cfg.pipeline["boolean_true"] and r[spec["in_scope"]] != cfg.pipeline["boolean_true"]]
    assert len(outside) == 9
    got = {written_out(dim, rules, {"vehicle_type": t, "body_type": b, "gvm": g})[0] for t in outside for b in ("no such body", None) for g in (None, 1, 3500, 3501, 90_000)}
    assert len(got) == 1 and UNMAPPED not in got
