"""The month as first read, frozen (D-186): a committed file of counts for the snapshot month, written once, never changed, and checked.

No field value is written in this file (invariant 1): every field and group is read from config and the data map.
"""

from __future__ import annotations

import copy
import hashlib
import json
import shutil

import duckdb
import pytest

from pipeline import build, first_read, outputs, privacy
from pipeline.errors import GuardrailError

from .conftest import NOW, load_rows, make_cfg, source_for, write_pages

BLOCK = "first_read"


def dmap(cfg) -> dict:
    return privacy.load_map(cfg)


def committed(cfg):
    return cfg.path("first_read")


def run(tmp_path, cfg, rows, name, state=None, source=None, publish=True):
    return build.build(cfg, source or source_for(rows), write_pages(tmp_path / name, rows), state, NOW, publish=publish)


def month_of(cfg, rows) -> tuple[int, int]:
    """The snapshot month the fixture source names, as (year, month)."""
    snapshot = source_for(rows)["change_key"]["snapshot"]
    return int(snapshot[:4]), int(snapshot[5:7])


def rows_of_snapshot(cfg, rows) -> list[dict]:
    year, month = month_of(cfg, rows)
    f = cfg.pipeline["fields"]
    return [r for r in rows if r.get(f["registration_year"]) == year and r.get(f["registration_month"]) == month]


def file_total(path) -> int:
    con = duckdb.connect()
    try:
        return con.execute(f"SELECT sum(vehicles) FROM read_parquet('{path.as_posix()}')").fetchone()[0]
    finally:
        con.close()


def the_state(workspace) -> dict:
    return json.loads(workspace["state"].read_text(encoding="utf-8"))


def first_build(tmp_path, workspace):
    rows = load_rows()
    cfg = make_cfg(workspace)
    run(tmp_path, cfg, rows, "first")
    return cfg, rows


def with_block(cfg, **changes):
    cfg.pipeline = copy.deepcopy(cfg.pipeline)
    cfg.pipeline[BLOCK].update(changes)
    return cfg


# --- what the file is -----------------------------------------------------------------------------------------------------


def test_a_build_writes_the_snapshot_months_file_and_a_ledger_that_records_it(tmp_path, workspace):
    cfg, rows = first_build(tmp_path, workspace)
    block = cfg.pipeline[BLOCK]
    path = committed(cfg) / "2026-08.parquet"
    assert path.exists()
    ledger = json.loads((committed(cfg) / block["ledger_file"]).read_text(encoding="utf-8"))
    entry = ledger["months"]["2026-08"]
    assert entry["sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()
    held = rows_of_snapshot(cfg, rows)
    assert entry["vehicles"] == file_total(path) == len(held)
    assert entry["groups"] >= 1 and 0 <= entry["single_vehicle_groups"] <= entry["groups"]
    con = duckdb.connect()
    described = [r[0] for r in con.execute(f"DESCRIBE SELECT * FROM read_parquet('{path.as_posix()}')").fetchall()]
    assert described == privacy.first_read_columns(cfg)
    months = con.execute(f"SELECT DISTINCT {block['period_fields'][0]}, {block['period_fields'][1]} FROM read_parquet('{path.as_posix()}')").fetchall()
    assert months == [month_of(cfg, rows)]


def test_the_file_counts_every_vehicle_of_the_month_whatever_its_scope(tmp_path, workspace):
    cfg, rows = first_build(tmp_path, workspace)
    assert file_total(committed(cfg) / "2026-08.parquet") == len(rows_of_snapshot(cfg, rows))


def test_the_file_is_in_the_register_files_own_terms_and_not_in_the_published_cube(tmp_path, workspace):
    cfg, _ = first_build(tmp_path, workspace)
    published = {p.name for p in workspace["public"].rglob("*")}
    assert "2026-08.parquet" not in published and cfg.pipeline[BLOCK]["ledger_file"] not in published
    con = duckdb.connect()
    path = committed(cfg) / "2026-08.parquet"
    metadata = {k.decode(): v.decode() for k, v in con.execute(f"SELECT key, value FROM parquet_kv_metadata('{path.as_posix()}')").fetchall()}
    assert metadata["attribution"] == cfg.pipeline[BLOCK]["attribution"] and metadata["snapshot"] == "2026-08"


# --- frozen ----------------------------------------------------------------------------------------------------------------


def test_a_frozen_month_stays_byte_identical_when_a_later_pull_has_lost_vehicles_of_it(tmp_path, workspace):
    cfg, rows = first_build(tmp_path, workspace)
    path = committed(cfg) / "2026-08.parquet"
    before, ledger_before = path.read_bytes(), json.loads((committed(cfg) / "ledger.json").read_text(encoding="utf-8"))
    lost = rows_of_snapshot(cfg, rows)[-1]["OBJECTID"]
    restated = [r for r in rows if r["OBJECTID"] != lost]
    source = source_for(restated)
    source["change_key"]["snapshot"] = "2026-09-30"
    run(tmp_path, cfg, restated, "later", state=the_state(workspace), source=source)
    assert path.read_bytes() == before
    ledger = json.loads((committed(cfg) / "ledger.json").read_text(encoding="utf-8"))
    assert ledger["months"]["2026-08"] == ledger_before["months"]["2026-08"]
    assert set(ledger["months"]) == {"2026-08", "2026-09"}
    assert (committed(cfg) / "2026-09.parquet").exists()


def test_a_rebuild_of_the_same_month_from_a_restated_register_keeps_the_first_read_and_says_so(tmp_path, workspace):
    cfg, rows = first_build(tmp_path, workspace)
    path = committed(cfg) / "2026-08.parquet"
    before = path.read_bytes()
    held = rows_of_snapshot(cfg, rows)
    restated = [r for r in rows if r["OBJECTID"] != held[-1]["OBJECTID"]]
    manifest = run(tmp_path, cfg, restated, "restated", state=the_state(workspace))
    assert path.read_bytes() == before
    assert any(f"frozen at {len(held):,} vehicles and the register now holds {len(held) - 1:,}" in w for w in manifest["warnings"]), manifest["warnings"]


def test_the_same_register_gives_the_same_bytes(tmp_path):
    rows, written = load_rows(), []
    for name in ("one", "two"):
        workspace = {k: tmp_path / name / k for k in ("staging", "public", "snapshots", "supplied")}
        workspace["state"] = tmp_path / name / "state" / "last_good.json"
        cfg = make_cfg(workspace)
        run(tmp_path / name, cfg, rows, "pages")
        written.append((committed(cfg) / "2026-08.parquet").read_bytes())
    assert written[0] == written[1]


def test_the_rows_of_the_file_are_sorted(tmp_path, workspace):
    cfg, _ = first_build(tmp_path, workspace)
    path = committed(cfg) / "2026-08.parquet"
    con = duckdb.connect()
    columns = ", ".join(privacy.first_read_columns(cfg))
    source = f"read_parquet('{path.as_posix()}')"
    assert con.execute(f"SELECT {columns} FROM {source}").fetchall() == con.execute(f"SELECT {columns} FROM {source} ORDER BY ALL").fetchall()


def test_a_dry_run_writes_to_staging_and_never_to_the_committed_folder(tmp_path, workspace):
    rows, cfg = load_rows(), make_cfg(workspace)
    run(tmp_path, cfg, rows, "dry", publish=False)
    assert not committed(cfg).exists()
    assert (workspace["staging"] / "first_read" / "2026-08.parquet").exists()
    assert (workspace["staging"] / "first_read" / cfg.pipeline[BLOCK]["ledger_file"]).exists()


# --- the self-check ------------------------------------------------------------------------------------------------------


def aborts_with(tmp_path, cfg, rows, name, fragment, workspace):
    with pytest.raises(GuardrailError) as info:
        run(tmp_path, cfg, rows, name, state=the_state(workspace))
    assert fragment in str(info.value), str(info.value)


def test_a_frozen_file_that_was_changed_stops_the_build(tmp_path, workspace):
    cfg, rows = first_build(tmp_path, workspace)
    path = committed(cfg) / "2026-08.parquet"
    path.write_bytes(path.read_bytes() + b"x")
    aborts_with(tmp_path, cfg, rows, "second", "is not the file the build wrote", workspace)


def test_a_frozen_file_that_is_missing_stops_the_build(tmp_path, workspace):
    cfg, rows = first_build(tmp_path, workspace)
    (committed(cfg) / "2026-08.parquet").unlink()
    aborts_with(tmp_path, cfg, rows, "second", "its file is missing", workspace)


def test_a_file_with_no_ledger_entry_stops_the_build(tmp_path, workspace):
    cfg, rows = first_build(tmp_path, workspace)
    ledger_path = committed(cfg) / cfg.pipeline[BLOCK]["ledger_file"]
    ledger_path.write_text(json.dumps({"months": {}}), encoding="utf-8")
    aborts_with(tmp_path, cfg, rows, "second", "has no entry", workspace)


def test_a_file_with_a_column_the_config_does_not_list_stops_the_build_even_if_the_ledger_agrees(tmp_path, workspace):
    """A hand edit that also corrects the ledger is still stopped, by what the file holds."""
    cfg, rows = first_build(tmp_path, workspace)
    path = committed(cfg) / "2026-08.parquet"
    owner = next(e for e in dmap(cfg)["fields"] if e["group"] in dmap(cfg)["owner_groups"] and e["bound"])
    edited = path.with_name("edited.parquet")
    con = duckdb.connect()
    con.execute(f"COPY (SELECT *, 'x' AS {owner['bound']} FROM read_parquet('{path.as_posix()}')) TO '{edited.as_posix()}' (FORMAT PARQUET)")
    con.close()
    edited.replace(path)
    ledger_path = committed(cfg) / cfg.pipeline[BLOCK]["ledger_file"]
    ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    ledger["months"]["2026-08"]["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    ledger_path.write_text(json.dumps(ledger), encoding="utf-8")
    aborts_with(tmp_path, cfg, rows, "second", f"the column '{owner['bound']}'", workspace)


def test_a_total_that_disagrees_with_the_snapshot_aggregate_of_the_build_stops_it(tmp_path, workspace, monkeypatch):
    rows, cfg = load_rows(), make_cfg(workspace)
    real = outputs.write_archive

    def one_more(con, config, path):
        real(con, config, path)
        counted = path.with_name("counted.parquet")
        con.execute(f"COPY (SELECT * REPLACE (n + 1 AS n) FROM read_parquet('{path.as_posix()}')) TO '{counted.as_posix()}' (FORMAT PARQUET)")
        counted.replace(path)

    monkeypatch.setattr(outputs, "write_archive", one_more)
    with pytest.raises(GuardrailError) as info:
        run(tmp_path, cfg, rows, "first")
    assert "snapshot aggregate of this build counts" in str(info.value)
    assert not committed(cfg).exists()


def test_a_check_that_fails_leaves_the_committed_folder_as_it_was(tmp_path, workspace):
    cfg, rows = first_build(tmp_path, workspace)
    before = {p.name: p.read_bytes() for p in committed(cfg).iterdir()}
    path = committed(cfg) / "2026-08.parquet"
    path.write_bytes(path.read_bytes() + b"x")
    tampered = path.read_bytes()
    source = source_for(rows)
    source["change_key"]["snapshot"] = "2026-09-30"
    with pytest.raises(GuardrailError):
        run(tmp_path, cfg, rows, "second", state=the_state(workspace), source=source)
    assert {p.name for p in committed(cfg).iterdir()} == set(before)
    assert path.read_bytes() == tampered


# --- the model codes in the pull -----------------------------------------------------------------------------------------


def held_names(cfg) -> list[str]:
    return [cfg.pipeline["fields"][f] for f in cfg.pipeline[BLOCK]["fields"]]


def test_a_real_run_whose_pull_lacks_a_field_the_file_holds_aborts_and_writes_nothing(tmp_path, workspace):
    rows, cfg = load_rows(), make_cfg(workspace)
    lacking = held_names(cfg)[-1]
    source = dict(source_for(rows), out_fields=[n for n in cfg.pipeline["fields"].values() if n != lacking])
    with pytest.raises(GuardrailError) as info:
        run(tmp_path, cfg, rows, "pull", source=source)
    assert f"did not take {lacking}" in str(info.value)
    assert not committed(cfg).exists()


def test_a_dry_run_whose_pull_lacks_a_field_warns_and_writes_it_empty_to_staging(tmp_path, workspace):
    rows, cfg = load_rows(), make_cfg(workspace)
    lacking = held_names(cfg)[-1]
    logical = cfg.pipeline[BLOCK]["fields"][-1]
    source = dict(source_for(rows), out_fields=[n for n in cfg.pipeline["fields"].values() if n != lacking])
    manifest = run(tmp_path, cfg, rows, "pull", source=source, publish=False)
    assert any(f"did not take {lacking}" in w and "not usable as a first read" in w for w in manifest["warnings"]), manifest["warnings"]
    staged = workspace["staging"] / "first_read" / "2026-08.parquet"
    con = duckdb.connect()
    assert con.execute(f"SELECT count({logical}) FROM read_parquet('{staged.as_posix()}')").fetchone()[0] == 0
    assert not committed(cfg).exists()


def test_a_publishing_build_refuses_a_pull_that_does_not_say_what_it_took(tmp_path, workspace):
    rows, cfg = load_rows(), make_cfg(workspace)
    source = source_for(rows)
    del source["out_fields"]
    with pytest.raises(GuardrailError) as info:
        run(tmp_path, cfg, rows, "pull", source=source)
    assert "does not record which fields it took" in str(info.value)
    assert not committed(cfg).exists()


def test_a_dry_run_of_a_pull_that_does_not_say_what_it_took_is_not_refused(tmp_path, workspace):
    rows, cfg = load_rows(), make_cfg(workspace)
    source = source_for(rows)
    del source["out_fields"]
    run(tmp_path, cfg, rows, "pull", source=source, publish=False)
    assert (workspace["staging"] / "first_read" / "2026-08.parquet").exists()


# --- what the file may hold, from the data map ----------------------------------------------------------------------------


def register_entries(cfg) -> list[dict]:
    return [e for e in dmap(cfg)["fields"] if e["source"] == privacy.REGISTER]


def barred_by_the_map(cfg, entry) -> bool:
    """The test's own reading of the map, apart from the code's: an owner or kind-of-owner group, a class the map does not publish, free text."""
    owner = set(dmap(cfg)["owner_groups"]) | set(dmap(cfg)["kind_of_owner_groups"])
    published = {n for n, c in dmap(cfg)["privacy_classes"].items() if c["published"]}
    return entry["group"] in owner or entry["privacy"] not in published or entry["kind"] == "free_text" or entry.get("stock_only") is True


def test_the_committed_configuration_has_no_problem():
    cfg = make_cfg({})
    assert privacy.first_read_problems(cfg) == []


def test_every_register_field_the_map_bars_is_refused_whether_or_not_it_is_bound():
    cfg = make_cfg({})
    barred = [e for e in register_entries(cfg) if barred_by_the_map(cfg, e)]
    owner = set(dmap(cfg)["owner_groups"]) | set(dmap(cfg)["kind_of_owner_groups"])
    assert any(e["group"] in owner for e in barred), "the map bars no owner field, so this proves nothing"
    assert any(e["privacy"] not in {"public"} and e["group"] not in owner for e in barred), "the map bars no unpublished field"
    assert any(e["kind"] == "free_text" for e in barred), "the map bars no free text"
    for entry in barred:
        asked = entry["bound"] or entry["name"]
        changed = with_block(make_cfg({}), fields=[*cfg.pipeline[BLOCK]["fields"], asked])
        problems = privacy.first_read_problems(changed)
        assert any(asked in p for p in problems), f"{entry['name']} was not refused: {problems}"


def test_every_register_field_the_map_publishes_and_the_build_binds_is_allowed():
    cfg = make_cfg({})
    allowed = [e for e in register_entries(cfg) if not barred_by_the_map(cfg, e) and e["bound"]
               and e["bound"] not in cfg.pipeline[BLOCK]["fields"] + cfg.pipeline[BLOCK]["period_fields"]]
    assert allowed
    for entry in allowed:
        changed = with_block(make_cfg({}), fields=[*cfg.pipeline[BLOCK]["fields"], entry["bound"]])
        assert privacy.first_read_problems(changed) == [], entry["name"]


def test_a_build_with_a_barred_field_in_the_file_stops_before_reading_anything(tmp_path, workspace):
    cfg = make_cfg(workspace)
    owner = next(e["bound"] for e in register_entries(cfg) if e["group"] in dmap(cfg)["owner_groups"] and e["bound"])
    with_block(cfg, fields=[*cfg.pipeline[BLOCK]["fields"], owner])
    with pytest.raises(GuardrailError) as info:
        run(tmp_path, cfg, load_rows(), "pages")
    assert "first_read lists" in str(info.value) and owner in str(info.value)
    assert not committed(cfg).exists() and not workspace["public"].exists()


def test_a_file_that_cannot_serve_its_dimensions_is_refused():
    cfg = make_cfg({})
    first = cfg.pipeline[BLOCK]["fields"]
    # Every field the dimensions read is needed; drop each in turn.
    dims = {d["id"]: d for d in cfg.dimensions["dimensions"] if "derive" in d}
    needed = set()
    for dim_id in cfg.pipeline[BLOCK]["dimensions"]:
        needed |= privacy.fields_read(dims[dim_id], cfg.pipeline, dmap(cfg)["derive_reads"])
    by_logical = {v: k for k, v in cfg.pipeline["fields"].items()}
    assert needed
    for name in needed:
        changed = with_block(make_cfg({}), fields=[f for f in first if f != by_logical[name]])
        assert any(name in problem and "must serve" in problem for problem in privacy.first_read_problems(changed)), name


def test_a_file_whose_columns_include_one_the_config_does_not_list_is_refused_with_the_maps_reason():
    cfg = make_cfg({})
    columns = privacy.first_read_columns(cfg)
    assert privacy.first_read_file_problems(cfg, columns) == []
    for entry in register_entries(cfg):
        if not barred_by_the_map(cfg, entry):
            continue
        for name in {entry["name"], *( [entry["bound"]] if entry["bound"] else [])}:
            problems = privacy.first_read_file_problems(cfg, [*columns, name])
            assert len(problems) == 1 and name in problems[0] and "first_read does not list" in problems[0], (name, problems)
    assert privacy.first_read_file_problems(cfg, columns[:-1])


def test_the_file_is_never_built_from_a_committed_folder_by_a_test():
    """The workspace of every test puts the first-read files in its own folder; the committed one is the build's alone."""
    cfg = make_cfg({"snapshots": "x/snapshots"})
    assert str(cfg.path("first_read")).replace("\\", "/") == "x/first_read"


# --- only the first observation of a month is a first read ------------------------------------------------------------------


def lose_the_first_read(cfg):
    """A month that has a snapshot aggregate and no first-read file: any month built before the file existed, or one whose file was lost."""
    shutil.rmtree(committed(cfg))


def test_a_month_that_already_has_a_snapshot_aggregate_gets_no_first_read_from_a_later_build(tmp_path, workspace):
    cfg, rows = first_build(tmp_path, workspace)
    lose_the_first_read(cfg)
    held = rows_of_snapshot(cfg, rows)
    restated = [r for r in rows if r["OBJECTID"] != held[-1]["OBJECTID"]]
    manifest = run(tmp_path, cfg, restated, "forced", state=the_state(workspace))
    assert not committed(cfg).exists()
    assert any("2026-08 already has a snapshot aggregate" in w and "cannot get one" in w for w in manifest["warnings"]), manifest["warnings"]


def test_a_dry_run_of_such_a_month_still_stages_the_file_and_marks_it(tmp_path, workspace):
    cfg, rows = first_build(tmp_path, workspace)
    lose_the_first_read(cfg)
    manifest = run(tmp_path, cfg, rows, "dry", state=the_state(workspace), publish=False)
    assert any("a real build would write no first-read file" in w for w in manifest["warnings"]), manifest["warnings"]
    staged = workspace["staging"] / "first_read"
    assert (staged / "2026-08.parquet").exists()
    assert json.loads((staged / "ledger.json").read_text(encoding="utf-8"))["dry_run"] is True
    assert not committed(cfg).exists()


def test_a_first_observation_writes_a_ledger_that_is_not_marked_as_a_dry_run(tmp_path, workspace):
    cfg, _ = first_build(tmp_path, workspace)
    assert "dry_run" not in json.loads((committed(cfg) / "ledger.json").read_text(encoding="utf-8"))


# --- a frozen file is checked against its own recorded columns -------------------------------------------------------------


def a_field_the_file_may_hold_and_does_not(cfg) -> str:
    listed = cfg.pipeline[BLOCK]["fields"] + cfg.pipeline[BLOCK]["period_fields"]
    return next(e["bound"] for e in register_entries(cfg) if e["bound"] and e["bound"] not in listed and not barred_by_the_map(cfg, e))


def test_the_ledger_records_the_columns_each_file_was_written_with(tmp_path, workspace):
    cfg, _ = first_build(tmp_path, workspace)
    ledger = json.loads((committed(cfg) / "ledger.json").read_text(encoding="utf-8"))
    assert ledger["months"]["2026-08"]["columns"] == privacy.first_read_columns(cfg)


def test_a_field_added_to_the_config_later_fails_no_frozen_file_and_is_in_the_files_after_it(tmp_path, workspace):
    cfg, rows = first_build(tmp_path, workspace)
    before = (committed(cfg) / "2026-08.parquet").read_bytes()
    added = a_field_the_file_may_hold_and_does_not(cfg)
    with_block(cfg, fields=[*cfg.pipeline[BLOCK]["fields"], added])
    source = source_for(rows)
    source["change_key"]["snapshot"] = "2026-09-30"
    run(tmp_path, cfg, rows, "later", state=the_state(workspace), source=source)
    assert (committed(cfg) / "2026-08.parquet").read_bytes() == before
    ledger = json.loads((committed(cfg) / "ledger.json").read_text(encoding="utf-8"))
    assert added not in ledger["months"]["2026-08"]["columns"] and added in ledger["months"]["2026-09"]["columns"]
    # And the next build, with the wider config, still passes over both files.
    run(tmp_path, cfg, rows, "after", state=the_state(workspace), source=source)


def test_a_frozen_file_is_still_held_to_the_data_map_whatever_it_recorded():
    cfg = make_cfg({})
    owner = next(e["bound"] for e in register_entries(cfg) if e["group"] in dmap(cfg)["owner_groups"] and e["bound"])
    columns = privacy.first_read_columns(cfg)
    assert privacy.first_read_file_problems(cfg, columns, recorded=columns) == []
    problems = privacy.first_read_file_problems(cfg, [*columns, owner], recorded=[*columns, owner])
    assert len(problems) == 1 and owner in problems[0] and "describes or locates the owner" in problems[0]
    extra = privacy.first_read_file_problems(cfg, [*columns, owner], recorded=columns)
    assert any("the ledger does not record" in p for p in extra)


# --- the owner-group bar, on its own ----------------------------------------------------------------------------------------


def test_a_field_in_an_owner_group_is_barred_even_when_the_map_gives_it_a_public_class():
    """The bar on the group must not rest on the privacy class: a made-up entry that is public in every other respect is refused."""
    cfg, map_ = make_cfg({}), copy.deepcopy(dmap(make_cfg({})))
    template = next(e for e in map_["fields"] if e["source"] == privacy.REGISTER and e["bound"] and not barred_by_the_map(cfg, e))
    probe = dict(copy.deepcopy(template), name="PROBE_FIELD", bound="probe", group=map_["owner_groups"][0])
    assert map_["privacy_classes"][probe["privacy"]]["published"] and probe["kind"] != "free_text" and not probe.get("stock_only")
    map_["fields"].append(probe)
    cfg.pipeline = copy.deepcopy(cfg.pipeline)
    cfg.pipeline["fields"]["probe"] = "PROBE_FIELD"
    cfg.pipeline[BLOCK]["fields"].append("probe")
    problems = privacy.first_read_problems(cfg, map_)
    assert len(problems) == 1 and "probe" in problems[0] and "describes or locates the owner" in problems[0], problems
    # The same entry in a group the map does not bar is allowed, so the group is what was refused.
    probe["group"] = template["group"]
    assert privacy.first_read_problems(cfg, map_) == []
