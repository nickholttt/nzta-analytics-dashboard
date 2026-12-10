"""The section of a vehicle and its segment are dimensions of the register's datasets (D-177): live on the vehicles still registered and on
the vehicles registered today, every vehicle placed by the rules of its file, and the segment held to a coverage threshold (invariant 4)
with a vehicle no rule takes stopping the build. They are offered to the dashboard's dataset since its export carries the gross vehicle
mass (D-180): the last tests here build that dataset and hold its sections to the rule file.

The expected figures are worked out here from the fixture's own rows and the rule file's words, read the way the file states them, not
from the pipeline's derivation. No vehicle type, body or section is written in this file (invariant 1): each is read from config and the
reference files.
"""

from __future__ import annotations

from collections import Counter

import copy
import csv
import json

import duckdb
import pytest

from pipeline import build, config, contract, derive, privacy, reference, supplied
from pipeline.contract import FACTS_DIR
from pipeline.errors import GuardrailError

from .conftest import NOW, load_rows, make_cfg, source_for, write_pages
from .test_new_registrations import HISTORY, SOURCE as SUPPLIED, counted_statuses, fact_rows, run as run_dashboard, scope_rows, types_in, workspace_for
from .test_section import written_out

SURVIVORS, STOCK, DASHBOARD = "registrations_surviving", "fleet", "new_registrations"
DIMENSIONS = ["section", "section_segment"]


def dimension(cfg, dim_id: str) -> dict:
    return next(d for d in cfg.dimensions["dimensions"] if d["id"] == dim_id)


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    root = tmp_path_factory.mktemp("section")
    workspace = {"staging": root / "staging", "public": root / "public", "state": root / "state" / "last_good.json",
                 "snapshots": root / "snapshots", "supplied": root / "supplied"}
    cfg = make_cfg(workspace)
    rows = load_rows()
    return cfg, build.build(cfg, source_for(rows), write_pages(root / "pages", rows), None, NOW), workspace, rows


def read(path, sql: str):
    return duckdb.connect().execute(sql.replace("$f", f"read_parquet('{path.as_posix()}')")).fetchall()


@pytest.mark.parametrize("dim_id", DIMENSIONS)
def test_it_is_live_on_the_two_register_datasets_and_has_a_slice_and_a_fact_column_on_the_vehicles_still_registered(built, dim_id):
    cfg, manifest, workspace, _ = built
    datasets = manifest["datasets"]
    assert dim_id in datasets[SURVIVORS]["live_dimensions"] and dim_id in datasets[SURVIVORS]["facts"]["dimensions"]
    assert dim_id in datasets[STOCK]["live_dimensions"] and datasets[STOCK]["facts"] is None
    public = workspace["public"]
    assert (public / "cube" / SURVIVORS / f"{dim_id}.parquet").exists() and (public / FACTS_DIR / SURVIVORS / f"{dim_id}.parquet").exists()
    assert (public / "cube" / STOCK / f"{dim_id}.parquet").exists() and not (public / FACTS_DIR / STOCK).exists()


@pytest.mark.parametrize("dim_id", DIMENSIONS)
def test_the_dashboards_dataset_is_offered_it_because_its_source_carries_every_field_the_rules_read(dim_id):
    cfg = config.load()
    dims, not_live = derive.applicable(cfg, DASHBOARD)
    assert dim_id in [d["id"] for d in dims] and dim_id not in not_live
    assert not derive.needed_fields(cfg, dimension(cfg, dim_id)["derive"]) - derive.carried_fields(cfg, DASHBOARD)
    assert dim_id in cfg.pipeline["datasets"][DASHBOARD]["facts"]


@pytest.mark.parametrize("dim_id", DIMENSIONS)
def test_a_vehicle_no_rule_takes_stops_the_build_however_few_there_are(dim_id):
    guards = config.load().pipeline["guardrails"]
    assert dim_id in guards["abort_on_unmapped"] and dim_id in guards["abort_on_any_unmapped"]


@pytest.mark.parametrize("dim_id", DIMENSIONS)
def test_it_reads_no_owner_field_and_is_public(dim_id):
    cfg = config.load()
    dmap = privacy.load_map(cfg)
    dim = dimension(cfg, dim_id)
    assert dim_id not in privacy.owner_dimensions(cfg, dmap)
    read_fields = privacy.fields_read(dim, cfg.pipeline, dmap["derive_reads"])
    assert read_fields and not read_fields & privacy.owner_fields(dmap)
    by_name = {e["name"]: e for e in dmap["fields"] if e["source"] == privacy.REGISTER}
    assert {by_name[f]["privacy"] for f in read_fields} == {"public"}


def test_the_fleet_s_slice_counts_every_vehicle_of_the_fixture_by_the_section_its_rules_give(built):
    """Every vehicle on the fixture's register, of every type and import status, in the section the rule file gives it."""
    cfg, manifest, workspace, rows = built
    dim = dimension(cfg, "section")
    f = cfg.pipeline["fields"]
    expected = Counter(written_out(dim, reference.ordered_rules(cfg, dim["derive"], dim["id"]),
                                   {"vehicle_type": r[f["vehicle_type"]], "body_type": r.get(f["body_type"]), "gvm": r.get(f["gvm"]) or None})[0]
                       for r in rows)
    got = dict(read(workspace["public"] / "cube" / STOCK / "section.parquet", "SELECT dim_value, sum(n) FROM $f GROUP BY 1"))
    assert got == dict(expected) and sum(got.values()) == manifest["datasets"][STOCK]["rows"] == len(rows)
    assert len(got) > 1, "the fixture must hold vehicles of more than one section for the check to prove anything"


def test_the_vehicles_still_registered_are_counted_once_in_the_slice_and_the_fact_table_and_every_value_is_one_the_file_gives(built):
    cfg, manifest, workspace, _ = built
    dim = dimension(cfg, "section")
    public = workspace["public"]
    values = {r[dim["derive"]["value"]] for r in reference.ordered_rules(cfg, dim["derive"], dim["id"])}
    in_slice = read(public / "cube" / SURVIVORS / "section.parquet", "SELECT dim_value, sum(n) FROM $f GROUP BY 1")
    assert {v for v, _ in in_slice} <= values and sum(n for _, n in in_slice) == manifest["datasets"][SURVIVORS]["rows"]
    facts = public / FACTS_DIR / SURVIVORS
    in_facts = duckdb.connect().execute(
        f"SELECT m.\"section\", sum(n.n) FROM (SELECT row_number() OVER () AS i, * FROM read_parquet('{(facts / 'section.parquet').as_posix()}')) m "
        f"JOIN (SELECT row_number() OVER () AS i, * FROM read_parquet('{(facts / 'n.parquet').as_posix()}')) n USING (i) GROUP BY 1").fetchall()
    assert dict(in_facts) == dict(in_slice)


def test_the_segments_of_the_vehicles_the_nameplate_list_does_not_decide_are_the_ones_their_rules_give(built):
    """Every vehicle registered as something other than a passenger vehicle is in the segment its type and body give; every passenger
    vehicle is in a segment its nameplate gives or in the one that says the list has no row, and none is left over."""
    cfg, manifest, workspace, rows = built
    dim = dimension(cfg, "section_segment")
    rules = reference.ordered_rules(cfg, dim["derive"], dim["id"])
    f = cfg.pipeline["fields"]
    kind = next(r for r in rules if r["passenger_class"])["vehicle_types"].split("|")[0]
    classes = cfg.pipeline["model_classes"]["classes"]
    own = set(classes) | {dim["coverage"]["not_known"]}
    got = dict(read(workspace["public"] / "cube" / STOCK / "section_segment.parquet", "SELECT dim_value, sum(n) FROM $f GROUP BY 1"))
    others = Counter(written_out(dim, rules, {"vehicle_type": r[f["vehicle_type"]], "body_type": r.get(f["body_type"]), "gvm": r.get(f["gvm"]) or None,
                                              "passenger_class": None})[0]
                     for r in rows if r[f["vehicle_type"]] != kind)
    passenger = [r for r in rows if r[f["vehicle_type"]] == kind]
    odd = [r for r in passenger if written_out(dim, rules, {"vehicle_type": kind, "body_type": r.get(f["body_type"]), "gvm": None, "passenger_class": None})[0] not in own]
    assert sum(n for v, n in got.items() if v in own) == len(passenger) - len(odd)
    assert sum(got.values()) == len(rows) and set(got) <= {r["segment"] for r in rules}
    assert all(got.get(v, 0) >= n for v, n in others.items() if v not in own)
    assert any(got.get(v, 0) for v in classes), "no passenger vehicle of the fixture is placed by the list, so the check proves nothing"


def test_the_manifest_publishes_the_coverage_and_it_agrees_with_the_fact_table(built):
    cfg, manifest, workspace, _ = built
    dim = dimension(cfg, "section_segment")
    spec = dim["coverage"]
    for dataset in (SURVIVORS, STOCK):
        block = manifest["datasets"][dataset]["dimension_coverage"][dim["id"]]
        assert block["not_known"] == spec["not_known"] and block["pool"] == spec["pool"] and block["status_labels"] == spec["over"]["status_labels"]
        assert (block["warn_below_coverage"], block["live_at_coverage"]) == (spec["warn_below"], spec["live_at"])
        assert block["live"] is True and dim["id"] in manifest["datasets"][dataset]["live_dimensions"]
    block = manifest["datasets"][SURVIVORS]["dimension_coverage"][dim["id"]]
    facts = workspace["public"] / FACTS_DIR / SURVIVORS
    con = duckdb.connect()
    for name in ("month", dim["id"], "import_status", "n"):
        con.execute(f"CREATE TABLE f_{name} AS SELECT row_number() OVER () AS i, * FROM read_parquet('{(facts / (name + '.parquet')).as_posix()}')")
    window_start = f"{manifest['datasets'][SURVIVORS]['latest_month']}-01"
    labels = ", ".join(f"'{x}'" for x in spec["over"]["status_labels"])
    pool = ", ".join(f"'{x}'" for x in spec["pool"])
    got = con.execute(f"""
        SELECT sum(n) FILTER (WHERE v IN ({pool})), sum(n) FILTER (WHERE v = '{spec['not_known']}') FROM (
            SELECT sg."{dim['id']}" AS v, f_n.n AS n, f_month.month AS m FROM f_{dim['id']} sg JOIN f_import_status s USING (i) JOIN f_n USING (i) JOIN f_month USING (i)
            WHERE s.import_status IN ({labels}) AND f_month.month > CAST('{window_start}' AS DATE) - INTERVAL {cfg.pipeline['trailing_window_months']} MONTH)""").fetchone()
    assert (block["trailing"]["vehicles"], block["trailing"]["not_known"]) == (got[0] or 0, got[1] or 0)
    if got[0]:
        assert block["trailing"]["coverage"] == round((got[0] - (got[1] or 0)) / got[0], 4)


def with_coverage(cfg, **changes):
    cfg = copy.deepcopy(cfg)
    next(d for d in cfg.dimensions["dimensions"] if d["id"] == "section_segment")["coverage"].update(changes)
    return cfg


def run(workspace, root, cfg, rows=None, state=None, name="pages", publish=True):
    rows = rows if rows is not None else load_rows()
    return build.build(cfg, source_for(rows), write_pages(root / name, rows), state, NOW, publish=publish)


def test_a_coverage_below_the_live_level_leaves_the_segment_not_live_and_says_why(tmp_path, workspace):
    cfg = with_coverage(make_cfg(workspace), warn_below=1.0, live_at=1.0)
    manifest = run(workspace, tmp_path, cfg, publish=False)
    entry = manifest["datasets"][SURVIVORS]
    block = entry["dimension_coverage"]["section_segment"]
    assert block["trailing"]["coverage"] is not None and block["trailing"]["coverage"] < 1.0, "the fixture must leave some passenger vehicle unplaced"
    assert "section_segment" not in entry["live_dimensions"] and "section_segment" not in entry["facts"]["dimensions"]
    assert "is below 100% of the vehicles in its pool" in entry["not_live"]["section_segment"] and block["live"] is False
    assert any("so the dimension is not live" in w for w in manifest["warnings"])


def test_a_segment_that_was_live_in_the_last_good_build_aborts_instead_of_dropping_out(tmp_path, workspace):
    manifest = run(workspace, tmp_path, make_cfg(workspace), name="first")
    state = json.loads(workspace["state"].read_text(encoding="utf-8"))
    assert "section_segment" in state["live_dimensions"][SURVIVORS] and manifest["datasets"][SURVIVORS]["dimension_coverage"]
    with pytest.raises(GuardrailError, match="it was live in the last good build, so the run aborts"):
        run(workspace, tmp_path, with_coverage(make_cfg(workspace), warn_below=1.0, live_at=1.0), state=state, name="second", publish=False)


def test_a_coverage_below_the_warning_level_warns_and_the_segment_stays_live(tmp_path, workspace):
    manifest = run(workspace, tmp_path, with_coverage(make_cfg(workspace), warn_below=1.0, live_at=0.0), publish=False)
    block = manifest["datasets"][SURVIVORS]["dimension_coverage"]["section_segment"]
    if block["trailing"]["coverage"] == 1.0:
        pytest.skip("the fixture's pool is wholly placed, so no warning is due")
    assert any(f"{SURVIVORS}.section_segment" in w and "below 100%" in w for w in manifest["warnings"])
    assert "section_segment" in manifest["datasets"][SURVIVORS]["live_dimensions"]


def test_a_vehicle_no_rule_takes_stops_the_build_however_few_there_are_for_the_segment_too(tmp_path, workspace):
    """A goods vehicle of a body no rule names: one such vehicle in the whole run aborts, not only a share above 2%."""
    cfg = make_cfg(workspace)
    rows = load_rows()
    f = cfg.pipeline["fields"]
    dim = dimension(cfg, "section_segment")
    rules = reference.ordered_rules(cfg, dim["derive"], dim["id"])
    passenger_type = next(r for r in rules if r["passenger_class"])["vehicle_types"]
    by_body = next(r for r in rules if r["body_types"] and r["vehicle_types"] != passenger_type and not r["gvm_min_kg"])
    template = next(r for r in rows if r[f["vehicle_type"]] in by_body["vehicle_types"].split("|"))
    odd = copy.deepcopy(template)
    odd[f["object_id"]] = max(r[f["object_id"]] for r in rows) + 1
    odd[f["body_type"]] = "NO SUCH BODY"
    with pytest.raises(GuardrailError, match=r"section_segment: 1 of [\d,]+ in-scope rows read unmapped"):
        run(workspace, tmp_path, cfg, rows=rows + [odd], publish=False)


def test_a_passenger_nameplate_the_list_has_no_row_for_is_counted_in_the_one_value_that_says_so_and_never_stops_the_build(tmp_path, workspace):
    cfg = make_cfg(workspace)
    rows = load_rows()
    f = cfg.pipeline["fields"]
    dim = dimension(cfg, "section_segment")
    kind = next(r for r in reference.ordered_rules(cfg, dim["derive"], dim["id"]) if r["passenger_class"])["vehicle_types"].split("|")[0]
    named = {n for r in reference.ordered_rules(cfg, dim["derive"], dim["id"]) for n in r["body_types"].split("|") if n}
    template = next(r for r in rows if r[f["vehicle_type"]] == kind and r[f["body_type"]] not in named)  # a body no rule places by itself (D-193)
    first = max(r[f["object_id"]] for r in rows) + 1
    extra = [dict(template, **{f["object_id"]: first + i, f["model"]: f"UNLISTED NAMEPLATE {i}"}) for i in range(5)]
    manifest = run(workspace, tmp_path, cfg, rows=rows + extra)
    assert manifest["datasets"][STOCK]["unmapped_rates"]["section_segment"] == 0
    got = dict(read(workspace["public"] / "cube" / STOCK / "section_segment.parquet", "SELECT dim_value, sum(n) FROM $f GROUP BY 1"))
    assert got[dim["coverage"]["not_known"]] >= 5


@pytest.mark.parametrize("change, said", [
    ({"not_known": "no such value"}, "which the dimension never produces"),
    ({"pool": ["no such value"]}, "which the dimension never produces"),
    ({"warn_below": 0.5, "live_at": 0.9}, "0 <= live_at <= warn_below <= 1"),
])
def test_a_coverage_block_that_names_what_does_not_exist_aborts_before_anything_is_counted(tmp_path, workspace, change, said):
    with pytest.raises(GuardrailError, match=said):
        run(workspace, tmp_path, with_coverage(make_cfg(workspace), **change), publish=False)

# --- the dashboard's dataset (D-180) --------------------------------------------------------------------------------------------------

ADDED = 7  # vehicles of each weight case added to every month of the history


def goods_cases(cfg) -> dict[str, dict]:
    """One vehicle of each weight case the section rules turn on, each found by what its rule asks and not by a name: over the line, on the
    line, under it, and a body the rules place by itself with no recorded mass. The type and, where the rule names one, the body come from
    the rule; a mass of 0 is how the export writes one that was not recorded."""
    dim = dimension(cfg, "section")
    rules = reference.ordered_rules(cfg, dim["derive"], dim["id"])
    heavy = next(r for r in rules if r["gvm_min_kg"] and not r["gvm_max_kg"])
    light = next(r for r in rules if r["gvm_max_kg"] and not r["gvm_min_kg"])
    bare = next(r for r in rules if r["gvm_recorded"] == reference.RECORDED_CELLS[1] and r["body_types"])
    neither = next(r for r in rules if r["gvm_recorded"] == reference.RECORDED_CELLS[1] and not r["body_types"])
    line = int(light["gvm_max_kg"])
    # A body of the same type that the segment rules place but the section's own no-mass rule does not name, so the vehicle with no mass is
    # one neither side of the line can be applied to.
    segments = reference.ordered_rules(cfg, dimension(cfg, "section_segment")["derive"], "section_segment")
    named = set(bare["body_types"].split("|"))
    other_body = next(b for r in segments if set(neither["vehicle_types"].split("|")) & set(r["vehicle_types"].split("|")) and not r["gvm_min_kg"]
                      for b in r["body_types"].split("|") if b and b not in named)

    def case(rule, mass):
        return {"vehicle_type": rule["vehicle_types"].split("|")[0], "body_type": (rule["body_types"] or "").split("|")[0] or None, "gvm": mass}

    return {"light": case(light, line - 500), "on the line": case(light, line), "heavy": case(heavy, int(heavy["gvm_min_kg"]) + 1000),
            "no mass, a body the rules place": case(bare, 0), "no mass, any other body": dict(case(neither, 0), body_type=other_body)}


def history_with_goods(cfg, tmp_path):
    """The dashboard fixture's history plus, in every month, `ADDED` vehicles of each weight case, made from its first goods row (its
    make and model are ones the reference files know). The vehicles of the fixture itself stay: the check is over all of them."""
    s = cfg.supplied(SUPPLIED)
    f = s["fields"]
    cases = goods_cases(cfg)
    with HISTORY.open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        header, rows = reader.fieldnames, list(reader)
    goods = next(iter(cases.values()))["vehicle_type"]
    template = next(r for r in rows if r[f["vehicle_type"]] == goods and r[f["import_status"]] in counted_statuses(cfg))
    months = sorted({r[s["month"]["column"]] for r in rows})
    added = []
    for month in months:
        for c in cases.values():
            row = dict(template, **{s["month"]["column"]: month, f["vehicle_type"]: c["vehicle_type"], f["gvm"]: str(c["gvm"]),
                                    s["count_column"]: str(ADDED)})
            if c["body_type"]:
                row[f["body_type"]] = c["body_type"]
            added.append(row)
    path = tmp_path / "history_with_goods.csv"
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=header, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows + added)
    return path, rows + added


@pytest.fixture(scope="module")
def dashboard(tmp_path_factory):
    root = tmp_path_factory.mktemp("section_dashboard")
    workspace = workspace_for(root)
    cfg = make_cfg(workspace)
    path, rows = history_with_goods(cfg, root)
    supplied.supply(cfg, SUPPLIED, path, taken="2026-09-05", echo=lambda *_: None)
    manifest = run_dashboard(root, cfg)
    return cfg, manifest, workspace["public"], rows


def label_of_type(cfg) -> dict[str, str]:
    derive_block = dimension(cfg, "vehicle_type")["derive"]
    return {r[derive_block["key"]]: r[derive_block["value"]] for r in scope_rows(cfg)}


def expected_counts(cfg, rows, dim_id: str) -> Counter:
    """(vehicle type label, value) -> vehicles the store holds, the value worked out from the rule file for the type, body and mass of each
    row as the export writes them (a mass of 0 is not recorded). No nameplate class is given, so a passenger-registered vehicle's value is
    not meaningful for a dimension that reads one."""
    s = cfg.supplied(SUPPLIED)
    f = s["fields"]
    dim = dimension(cfg, dim_id)
    rules = reference.ordered_rules(cfg, dim["derive"], dim["id"])
    labels = label_of_type(cfg)
    five, counted = types_in(cfg, "trade_scope"), counted_statuses(cfg)
    out: Counter = Counter()
    for r in rows:
        if r[f["vehicle_type"]] in five and r[f["import_status"]] in counted:
            vehicle = {"vehicle_type": r[f["vehicle_type"]], "body_type": r[f["body_type"]], "gvm": int(r[f["gvm"]]) or None, "passenger_class": None}
            out[(labels[r[f["vehicle_type"]]], written_out(dim, rules, vehicle)[0])] += int(r[s["count_column"]])
    return out


def test_on_the_dashboard_every_vehicle_is_in_the_section_the_rule_file_gives_its_type_body_and_weight(dashboard):
    """A light goods vehicle, a heavy one, one on the line and two with no recorded mass, among every vehicle of the fixture, through the
    dataset's fact table: the sections the file gives."""
    cfg, manifest, public, rows = dashboard
    entry = manifest["datasets"][DASHBOARD]
    assert "section" in entry["live_dimensions"] and "section" in entry["facts"]["dimensions"] and "section" not in entry["not_live"]
    got: Counter = Counter()
    for _, vehicle_type, section, n in fact_rows(public, DASHBOARD, ["vehicle_type", "section"]):
        got[(vehicle_type, section)] += n
    assert got == expected_counts(cfg, rows, "section")
    assert sum(got.values()) == entry["rows"]
    # The cases land where the file puts them, and the line decides: over it, and on it or under it, are different sections.
    dim = dimension(cfg, "section")
    rules = reference.ordered_rules(cfg, dim["derive"], dim["id"])
    labels = label_of_type(cfg)
    cases = goods_cases(cfg)
    placed = {name: written_out(dim, rules, dict(c, gvm=c["gvm"] or None))[0] for name, c in cases.items()}
    assert placed["heavy"] != placed["light"] == placed["on the line"], placed
    assert placed["no mass, a body the rules place"] == placed["light"] != placed["no mass, any other body"], placed
    assert len(set(placed.values())) == 3 and contract.UNMAPPED not in placed.values(), placed
    for name, case in cases.items():
        assert got[(labels[case["vehicle_type"]], placed[name])] >= ADDED, name


def test_on_the_dashboard_the_segment_of_every_vehicle_not_registered_as_passenger_is_the_one_the_rule_file_gives(dashboard):
    cfg, manifest, public, rows = dashboard
    dim = dimension(cfg, "section_segment")
    rules = reference.ordered_rules(cfg, dim["derive"], dim["id"])
    own = set(cfg.pipeline["model_classes"]["classes"]) | {dim["coverage"]["not_known"]}
    kind = next(r for r in rules if r["passenger_class"])["vehicle_types"].split("|")[0]
    passenger_label = label_of_type(cfg)[kind]
    # What the file gives a passenger-registered vehicle: a class of the list, or the value of a rule that names no class (a body it places by itself).
    by_rule = {r[dim["derive"]["value"]] for r in rules if kind in r["vehicle_types"].split("|")}
    entry = manifest["datasets"][DASHBOARD]
    assert "section_segment" in entry["live_dimensions"] and "section_segment" in entry["facts"]["dimensions"]
    got: Counter = Counter()
    for _, vehicle_type, segment, n in fact_rows(public, DASHBOARD, ["vehicle_type", "section_segment"]):
        got[(vehicle_type, segment)] += n
    others = {k: n for k, n in expected_counts(cfg, rows, "section_segment").items() if k[0] != passenger_label}
    assert others and {k: n for k, n in got.items() if k[0] != passenger_label} == others
    passenger = {k for k in got if k[0] == passenger_label}
    assert passenger and {v for _, v in passenger} <= own | by_rule
    assert sum(got.values()) == entry["rows"]
    block = entry["dimension_coverage"]["section_segment"]
    assert block["live"] is True and block["trailing"]["vehicles"] > 0


def test_on_the_dashboard_the_market_type_stays_off_because_the_class_is_not_carried(dashboard):
    _, manifest, _, _ = dashboard
    assert manifest["datasets"][DASHBOARD]["not_live"]["market_type"] == "the source does not carry CLASS"
