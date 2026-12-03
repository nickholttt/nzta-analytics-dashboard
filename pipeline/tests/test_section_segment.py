"""The segment of a vehicle within its section (D-177): the dimension `section_segment`, read from data/reference/section_segment_map.csv by
the generic ordered_rules kind. A passenger-registered vehicle takes its segment from the class of its nameplate (the column
`passenger_class` of `rows`, joined from passenger_segment.csv), and every other vehicle from its type, body and weight.

Held on the live file against a second evaluator written out here (the one test_section.py uses), over every type, body, class and
weight the file names. No type, body, class or segment is written in this file (invariant 1): each is read from the rule file, the
vehicle scope file and the config that lists the nameplate file's classes.
"""

from __future__ import annotations

import itertools

import duckdb
import pytest

from pipeline import config, derive, reference
from pipeline.contract import UNMAPPED

from .test_section import by_sql, vehicle_types, written_out

DIMENSION = "section_segment"
COLUMN = "passenger_class"


def live():
    cfg = config.load()
    dim = next(d for d in cfg.dimensions["dimensions"] if d["id"] == DIMENSION)
    return cfg, dim, reference.ordered_rules(cfg, dim["derive"], dim["id"])


def passenger_rules(rules: list[dict]) -> list[dict]:
    """The rules that read the nameplate's class, and the ones before and after them that take the same type: the rules of the
    type whose segment comes from the nameplate list."""
    reading = [r for r in rules if r[COLUMN]]
    types = reading[0]["vehicle_types"]
    assert all(r["vehicle_types"] == types for r in reading)
    return [r for r in rules if r["vehicle_types"] == types]


def grid(cfg, dim: dict, rules: list[dict]) -> list[dict]:
    tests = {t["column"]: t for t in dim["derive"]["tests"]}
    bodies = sorted({n for r in rules for n in reference.split(r["body_types"], tests["body_types"]["separator"])})
    nzta_classes = sorted({n for r in rules for n in reference.split(r["nzta_classes"], tests["nzta_classes"]["separator"])})
    bounds = sorted({int(r["gvm_min_kg"]) for r in rules if r["gvm_min_kg"]})
    masses = [None, *sorted({m for b in bounds for m in (b - 1, b, b + 1)})]
    seat_bounds = sorted({int(r["seats_min"]) for r in rules if r["seats_min"]})
    seats = [None, *sorted({s for b in seat_bounds for s in (b - 1, b)})]
    classes = [*cfg.pipeline["model_classes"]["classes"], "no such class", None]
    return [{"vehicle_type": t, "body_type": b, "nzta_class": nc, "gvm": g, "seats": s, COLUMN: c}
            for t, b, nc, g, s, c in itertools.product(
                [*vehicle_types(cfg), "no such type"], [*bodies, "no such body", None],
                [*nzta_classes, "no such class", None], masses, seats, classes)]


def test_the_live_file_is_one_the_validator_accepts_and_its_values_are_the_dimensions():
    cfg, dim, rules = live()
    values = {r[dim["derive"]["value"]] for r in rules}
    assert derive.derive(duckdb.connect(), cfg, dim, 0, 2026).vocabulary == values


def test_the_file_names_every_vehicle_type_the_vehicle_scope_file_holds_so_the_fleet_has_none_unplaced():
    cfg, dim, rules = live()
    tests = {t["column"]: t for t in dim["derive"]["tests"]}
    named = {n for r in rules for n in reference.split(r["vehicle_types"], tests["vehicle_types"]["separator"])}
    assert named == set(vehicle_types(cfg))


def test_the_sql_agrees_with_the_rules_written_out_and_every_rule_is_the_first_to_take_some_vehicle():
    cfg, dim, rules = live()
    vehicles = grid(cfg, dim, rules)
    assert len(vehicles) > 5_000
    got = by_sql(cfg, dim, vehicles, ["vehicle_type", "body_type", "nzta_class", "gvm", "seats", COLUMN])
    taken_by = set()
    for v, (value, unmapped) in zip(vehicles, got):
        expected, rule_number = written_out(dim, rules, v)
        assert (value, unmapped) == (expected, expected == UNMAPPED), v
        taken_by.add(rule_number)
    assert {int(r["rule_order"]) for r in rules} <= taken_by, "a rule no vehicle can reach is a rule that is never applied"


def test_a_passenger_registered_vehicle_takes_the_class_of_its_nameplate_and_is_unknown_when_the_list_has_none():
    cfg, dim, rules = live()
    classes = cfg.pipeline["model_classes"]["classes"]
    own = passenger_rules(rules)
    kind = reference.split(own[0]["vehicle_types"], "|")[0]
    at = lambda cls: written_out(dim, rules, {"vehicle_type": kind, "body_type": "no such body", "nzta_class": None, "gvm": 1800, "seats": 5, COLUMN: cls})[0]
    assert [at(c) for c in classes] == list(classes), "a class the list gives is the segment, in its own words"
    unknown = at(None)
    assert unknown not in classes and at("no such class") == unknown
    assert unknown == dim["coverage"]["not_known"]


def test_the_coverage_pool_is_every_value_a_passenger_registered_vehicle_can_take():
    cfg, dim, rules = live()
    own = passenger_rules(rules)
    kind = reference.split(own[0]["vehicle_types"], "|")[0]
    nzta_classes = [None, *sorted({n for r in own for n in reference.split(r["nzta_classes"], "|")})]
    taken = {written_out(dim, rules, {"vehicle_type": kind, "body_type": b, "nzta_class": nc, "gvm": g, "seats": s, COLUMN: c})[0]
             for b in ("no such body", None, *sorted({n for r in rules for n in r["body_types"].split("|") if n}))
             for nc in nzta_classes for g in (None, 1800, 90_000) for s in (None, 5, 7)
             for c in (*cfg.pipeline["model_classes"]["classes"], "no such class", None)}
    # Every passenger rule value except the non-car/SUV/PM body rules (three-wheelers and utes) sits in the coverage pool.
    non_pool = {r["segment"] for r in own if r["body_types"] and r["segment"] not in dim["coverage"]["pool"]}
    assert set(dim["coverage"]["pool"]) >= taken - non_pool
    assert dim["coverage"]["not_known"] in dim["coverage"]["pool"]


def test_nzta_class_body_and_seat_rules_place_unlisted_passenger_vehicles_without_needing_the_nameplate_list():
    """D-192: NZTA body, class (MB/MC) and seat-count rules place passenger vehicles even when the nameplate list has no row,
    and degrade cleanly to Unknown/nameplate fallback when optional fields (nzta_class, seats) are absent."""
    cfg, dim, rules = live()
    own = passenger_rules(rules)
    kind = reference.split(own[0]["vehicle_types"], "|")[0]
    for rule in own:
        if rule["nzta_classes"] and not rule[COLUMN]:
            nc = reference.split(rule["nzta_classes"], "|")[0]
            assert written_out(dim, rules, {"vehicle_type": kind, "body_type": "no such body", "nzta_class": nc, "gvm": 1800, "seats": 5, COLUMN: None})[0] == rule["segment"]
        if rule["seats_min"] and not rule[COLUMN]:
            body = reference.split(rule["body_types"], "|")[0]
            low = int(rule["seats_min"]) - 1
            assert written_out(dim, rules, {"vehicle_type": kind, "body_type": body, "nzta_class": None, "gvm": 1800, "seats": int(rule["seats_min"]), COLUMN: None})[0] == rule["segment"]
            assert written_out(dim, rules, {"vehicle_type": kind, "body_type": body, "nzta_class": None, "gvm": 1800, "seats": low, COLUMN: None})[0] == dim["coverage"]["not_known"]
            assert written_out(dim, rules, {"vehicle_type": kind, "body_type": body, "nzta_class": None, "gvm": 1800, "seats": None, COLUMN: None})[0] == dim["coverage"]["not_known"]


def test_a_cab_chassis_goods_vehicle_is_on_the_light_side_up_to_and_including_the_line_and_when_its_weight_is_not_recorded():
    cfg, dim, rules = live()
    heavy = next(r for r in rules if r["gvm_min_kg"])
    line = int(heavy["gvm_min_kg"]) - 1
    kind, body = heavy["vehicle_types"], heavy["body_types"]
    at = lambda mass: written_out(dim, rules, {"vehicle_type": kind, "body_type": body, "nzta_class": None, "gvm": mass, "seats": None, COLUMN: None})[0]
    assert at(line + 1) == at(10 * line) == heavy["segment"]
    assert at(line) == at(1) == at(None) != heavy["segment"]


def test_a_light_vehicle_of_a_body_no_rule_names_stops_the_build_where_the_type_has_only_rules_by_body_and_a_heavy_one_never_does():
    cfg, dim, rules = live()
    for kind in vehicle_types(cfg):
        own = [r for r in rules if kind in r["vehicle_types"].split("|")]
        light = written_out(dim, rules, {"vehicle_type": kind, "body_type": "no such body", "nzta_class": None, "gvm": 2000, "seats": None, COLUMN: None})[0]
        heavy = written_out(dim, rules, {"vehicle_type": kind, "body_type": "no such body", "nzta_class": None, "gvm": 90_000, "seats": None, COLUMN: None})[0]
        assert (light == UNMAPPED) == all(r["body_types"] or r["gvm_min_kg"] for r in own), kind
        assert heavy != UNMAPPED, kind


def test_a_word_for_a_nameplate_class_is_never_the_segment_of_a_vehicle_registered_as_anything_but_a_passenger_vehicle():
    cfg, dim, rules = live()
    classes = set(cfg.pipeline["model_classes"]["classes"])
    own = {r["segment"] for r in passenger_rules(rules)}
    others = {r["segment"] for r in rules if r not in passenger_rules(rules)}
    assert classes <= own and not classes & others


def test_a_ute_registered_as_a_passenger_vehicle_is_the_same_segment_as_a_goods_ute_unless_its_nameplate_is_marked_suv():
    cfg, dim, rules = live()
    own = passenger_rules(rules)
    suv_ute = next(r for r in own if r["body_types"] and r[COLUMN])
    ute_body, kinds = suv_ute["body_types"], reference.split(suv_ute["vehicle_types"], "|")
    goods = next(r for r in rules if ute_body in r["body_types"].split("|") and not r["gvm_min_kg"] and r["vehicle_types"] not in suv_ute["vehicle_types"])
    classes = [*cfg.pipeline["model_classes"]["classes"], "no such class", None]
    for kind in kinds:
        for mass in (None, 1800, 3500, 3501, 90_000):
            got = {c: written_out(dim, rules, {"vehicle_type": kind, "body_type": ute_body, "nzta_class": None, "gvm": mass, "seats": 5, COLUMN: c})[0] for c in classes}
            assert got.pop(suv_ute[COLUMN]) == suv_ute[COLUMN], (kind, mass)
            assert set(got.values()) == {goods["segment"]}, (kind, mass)
