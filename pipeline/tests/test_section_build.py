"""The section of a vehicle is a dimension of the register's datasets (D-177): live on the vehicles still registered and on the vehicles
registered today, not offered to the dashboard's dataset, and every vehicle placed by the rules of its file.

The expected figures are worked out here from the fixture's own rows and the rule file's words, read the way the file states them, not
from the pipeline's derivation. No vehicle type, body or section is written in this file (invariant 1): each is read from config and the
reference files.
"""

from __future__ import annotations

from collections import Counter

import duckdb
import pytest

from pipeline import build, config, derive, privacy, reference
from pipeline.contract import FACTS_DIR

from .conftest import NOW, load_rows, make_cfg, source_for, write_pages
from .test_section import written_out

SURVIVORS, STOCK, DASHBOARD = "registrations_surviving", "fleet", "new_registrations"
DIMENSIONS = ["section"]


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
def test_the_dashboards_dataset_does_not_get_it_and_the_manifest_says_what_its_source_lacks(dim_id):
    cfg = config.load()
    dims, not_live = derive.applicable(cfg, DASHBOARD)
    assert dim_id not in [d["id"] for d in dims]
    lacking = sorted(derive.needed_fields(cfg, dimension(cfg, dim_id)["derive"]) - derive.carried_fields(cfg, DASHBOARD))
    assert lacking and not_live[dim_id] == "the source does not carry " + ", ".join(cfg.pipeline["fields"].get(f, f) for f in lacking)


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
