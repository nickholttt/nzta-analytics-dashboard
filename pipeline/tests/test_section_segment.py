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
    bounds = sorted({int(r["gvm_min_kg"]) for r in rules if r["gvm_min_kg"]})
    masses = [None, *sorted({m for b in bounds for m in (b - 1, b, b + 1)}), 1_000_000]
    classes = [*cfg.pipeline["model_classes"]["classes"], "no such class", None]
    return [{"vehicle_type": t, "body_type": b, "gvm": g, COLUMN: c}
            for t, b, g, c in itertools.product([*vehicle_types(cfg), "no such type"], [*bodies, "no such body", None], masses, classes)]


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
    assert len(vehicles) > 3_000
    got = by_sql(cfg, dim, vehicles, ["vehicle_type", "body_type", "gvm", COLUMN])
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
    at = lambda cls: written_out(dim, rules, {"vehicle_type": kind, "body_type": "no such body", "gvm": 1800, COLUMN: cls})[0]
    assert [at(c) for c in classes] == list(classes), "a class the list gives is the segment, in its own words"
    unknown = at(None)
    assert unknown not in classes and at("no such class") == unknown
    assert unknown == dim["coverage"]["not_known"]


def test_a_body_settles_the_class_only_where_the_list_has_no_row_and_every_other_passenger_body_is_unknown():
    """The owner's ruling of 11 December 2026 (D-193): a passenger-registered vehicle whose nameplate the list has no row for takes a
    class from its body only where the body settles it, and that rule comes after every rule that reads the list, so the maker's word
    decides wherever the list has a row. Every other passenger body the register uses (read from market_type's rules, which name them
    all) stays Unknown when the list has no row: it is not guessed. Which bodies the rule names is held by the golden, not here: no
    body is written in this file (invariant 1). When market_type leaves the cube (D-189), the passenger bodies must be read from
    another file."""
    cfg, dim, rules = live()
    classes = cfg.pipeline["model_classes"]["classes"]
    own = passenger_rules(rules)
    provisional = [r for r in own if r["body_types"] and not r[COLUMN] and r["segment"] in classes]
    assert len(provisional) == 1, "one rule places an unlisted nameplate by its body"
    rule = provisional[0]
    reading = [int(r["rule_order"]) for r in own if r[COLUMN] and not r["body_types"]]
    assert int(rule["rule_order"]) > max(reading), "the body rule comes after every rule that reads the nameplate list"
    kind = reference.split(own[0]["vehicle_types"], "|")[0]
    at = lambda body, cls: written_out(dim, rules, {"vehicle_type": kind, "body_type": body, "gvm": 1800, COLUMN: cls})[0]
    settled = reference.split(rule["body_types"], "|")
    for body in settled:
        assert [at(body, c) for c in classes] == list(classes), (body, "the list's class wins on the body the rule names")
        assert at(body, None) == at(body, "no such class") == rule["segment"], body
    market = next(d for d in cfg.dimensions["dimensions"] if d["id"] == "market_type")
    market_rules = reference.ordered_rules(cfg, market["derive"], market["id"])
    passenger_bodies = {n for r in market_rules if r["vehicle_types"] == own[0]["vehicle_types"] for n in reference.split(r["body_types"], "|") if n}
    assert set(settled) < passenger_bodies, "the rule names bodies the register uses, and not all of them"
    for body in sorted(passenger_bodies - set(settled)) + ["no such body", None]:
        if any(body in reference.split(r["body_types"], "|") for r in own if r["body_types"] and r is not rule):
            continue
        assert at(body, None) == dim["coverage"]["not_known"], body


def test_the_coverage_pool_is_every_value_a_passenger_registered_vehicle_can_take():
    cfg, dim, rules = live()
    own = passenger_rules(rules)
    kind = reference.split(own[0]["vehicle_types"], "|")[0]
    taken = {written_out(dim, rules, {"vehicle_type": kind, "body_type": b, "gvm": g, COLUMN: c})[0]
             for b in ("no such body", None, *sorted({n for r in rules for n in r["body_types"].split("|") if n}))
             for g in (None, 1800, 90_000) for c in (*cfg.pipeline["model_classes"]["classes"], "no such class", None)}
    assert set(dim["coverage"]["pool"]) >= taken - {r["segment"] for r in own if r["body_types"]}
    assert dim["coverage"]["not_known"] in dim["coverage"]["pool"]


def test_a_cab_chassis_goods_vehicle_is_on_the_light_side_up_to_and_including_the_line_and_when_its_weight_is_not_recorded():
    cfg, dim, rules = live()
    heavy = next(r for r in rules if r["gvm_min_kg"])
    line = int(heavy["gvm_min_kg"]) - 1
    kind, body = heavy["vehicle_types"], heavy["body_types"]
    at = lambda mass: written_out(dim, rules, {"vehicle_type": kind, "body_type": body, "gvm": mass, COLUMN: None})[0]
    assert at(line + 1) == at(10 * line) == heavy["segment"]
    assert at(line) == at(1) == at(None) != heavy["segment"]


def test_a_light_vehicle_of_a_body_no_rule_names_stops_the_build_where_the_type_has_only_rules_by_body_and_a_heavy_one_never_does():
    cfg, dim, rules = live()
    for kind in vehicle_types(cfg):
        own = [r for r in rules if kind in r["vehicle_types"].split("|")]
        light = written_out(dim, rules, {"vehicle_type": kind, "body_type": "no such body", "gvm": 2000, COLUMN: None})[0]
        heavy = written_out(dim, rules, {"vehicle_type": kind, "body_type": "no such body", "gvm": 90_000, COLUMN: None})[0]
        assert (light == UNMAPPED) == all(r["body_types"] or r["gvm_min_kg"] for r in own), kind
        assert heavy != UNMAPPED, kind


def test_a_word_for_a_nameplate_class_is_never_the_segment_of_a_vehicle_registered_as_anything_but_a_passenger_vehicle():
    cfg, dim, rules = live()
    classes = set(cfg.pipeline["model_classes"]["classes"])
    own = {r["segment"] for r in passenger_rules(rules)}
    others = {r["segment"] for r in rules if r not in passenger_rules(rules)}
    assert classes <= own and not classes & others


def section_live(cfg):
    section_dim = next(d for d in cfg.dimensions["dimensions"] if d["id"] == "section")
    return section_dim, reference.ordered_rules(cfg, section_dim["derive"], section_dim["id"])


def test_a_ute_registered_as_a_passenger_vehicle_is_the_same_segment_as_a_goods_ute_unless_its_nameplate_is_the_sections_exception():
    """The owner's ruling of 2 December 2026 (every ute is light commercial): the section file puts a passenger-registered ute in its
    commercial section, and this file must give it the segment a goods-registered ute has, from its body and not from the list. The one
    exception is the class the section's own rule names (the owner's answer of 3 December 2026, D-191: a utility-bodied SUV stays an
    SUV): that ute is in the passenger section, and its segment is its nameplate's class."""
    cfg, dim, rules = live()
    section_dim, section_rules = section_live(cfg)
    exception = next(r for r in section_rules if r[COLUMN])
    ute_body, kinds = exception["body_types"], reference.split(exception["vehicle_types"], "|")
    goods = next(r for r in rules if ute_body in r["body_types"].split("|") and not r["gvm_min_kg"] and r["vehicle_types"] not in exception["vehicle_types"])
    classes = [*cfg.pipeline["model_classes"]["classes"], "no such class", None]
    for kind in kinds:
        for mass in (None, 1800, 3500, 3501, 90_000):
            got = {c: written_out(dim, rules, {"vehicle_type": kind, "body_type": ute_body, "gvm": mass, COLUMN: c})[0] for c in classes}
            assert got.pop(exception[COLUMN]) == exception[COLUMN], (kind, mass)
            assert set(got.values()) == {goods["segment"]}, (kind, mass)


def test_the_section_and_the_segment_agree_on_every_passenger_registered_vehicle():
    """The two files are read apart, so they must place each passenger-registered vehicle consistently: in the section of a goods
    ute exactly when its segment is a goods ute's, and in the passenger section otherwise, whatever its body, weight or class."""
    cfg, dim, rules = live()
    section_dim, section_rules = section_live(cfg)
    exception = next(r for r in section_rules if r[COLUMN])
    goods_ute = next(r for r in rules if exception["body_types"] in r["body_types"].split("|") and not r["gvm_min_kg"] and r["vehicle_types"] not in exception["vehicle_types"])
    commercial = next(r["section"] for r in section_rules if r["body_types"] == exception["body_types"] and r["vehicle_types"] == exception["vehicle_types"] and not r[COLUMN])
    bodies = [*sorted({n for r in [*rules, *section_rules] for n in r["body_types"].split("|") if n}), "no such body", None]
    for kind in reference.split(exception["vehicle_types"], "|"):
        for b, g, c in itertools.product(bodies, (None, 1800, 3500, 3501, 90_000), (*cfg.pipeline["model_classes"]["classes"], "no such class", None)):
            v = {"vehicle_type": kind, "body_type": b, "gvm": g, COLUMN: c}
            section, segment = written_out(section_dim, section_rules, v)[0], written_out(dim, rules, v)[0]
            assert (section == commercial) == (segment == goods_ute["segment"]), v
            assert section in (commercial, exception["section"]), v
