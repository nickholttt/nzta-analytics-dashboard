"""Shared test harness. Fixture data lives in JSON files, never in .py files (design invariant #1)."""

from __future__ import annotations

import atexit
import copy
import json
import os
import shutil
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import pytest

from pipeline import config, derive, reference

HERE = Path(__file__).parent
FIXTURES = HERE / "fixtures"
GOLDEN = HERE / "golden"
NOW = datetime(2026, 9, 11, tzinfo=timezone.utc)


def pytest_configure(config):
    """Under pytest-xdist (D-178) every worker is its own process, and DuckDB starts a thread for every core in each of them, so
    twelve workers on twelve logical cores run 144 threads. Each worker's connections are given its share of the cores instead.
    A run in one process is unchanged."""
    workers = int(os.environ.get("PYTEST_XDIST_WORKER_COUNT", "1"))
    if workers > 1:
        share = max(1, (os.cpu_count() or 1) // workers)
        real_connect = duckdb.connect

        def connect(*args, **kwargs):
            connection = real_connect(*args, **kwargs)
            connection.execute(f"SET threads TO {share}")
            return connection

        duckdb.connect = connect


def load_rows() -> list[dict]:
    return json.loads((FIXTURES / "rows.json").read_text(encoding="utf-8"))


def write_pages(directory: Path, rows: list[dict]) -> str:
    """Two pages in the service's response shape, so ingestion is exercised exactly as in production."""
    directory.mkdir(parents=True, exist_ok=True)
    half = len(rows) // 2
    for index, chunk in enumerate((rows[:half], rows[half:])):
        page = {"objectIdFieldName": "fixture", "features": [{"attributes": r} for r in chunk], "exceededTransferLimit": False}
        (directory / f"page_{index}.json").write_text(json.dumps(page), encoding="utf-8")
    return (directory / "*.json").as_posix()


def source_for(rows: list[dict]) -> dict:
    source = json.loads((FIXTURES / "source.json").read_text(encoding="utf-8"))
    source["row_count"] = len(rows)
    source["change_key"]["row_count"] = len(rows)
    # What a real pull records (fetch.pull): the fields it took, here every bound field. A build that publishes refuses a pull that does not say.
    source["out_fields"] = list(config.load().pipeline["fields"].values())
    return source


@pytest.fixture
def workspace(tmp_path) -> dict:
    return {
        "staging": tmp_path / "staging",
        "public": tmp_path / "public",
        "state": tmp_path / "state" / "last_good.json",
        "snapshots": tmp_path / "snapshots",
        "first_read": tmp_path / "first_read",
        # No test reads a store a maintainer has supplied on this computer.
        "supplied": tmp_path / "supplied",
    }


_FROZEN_REFERENCE: list[Path] = []


def frozen_published_reference() -> Path:
    """The live reference folder with the two published-figures files and the known answers header-only. A test builds a cube of a few fixture
    vehicles, and the live rows (data/reference/published_figures.csv) are real figures for real months: set beside a fixture
    cube they would be hundreds of times its size, and the hard limit (D-149) would stop every build that has a dataset those
    rows name. test_reconcile.py holds the step's own behaviour, and the live files are validated by its own test. The known answers
    (D-195) are facts about real vehicles, and a fixture gives a real name to a vehicle it makes up; test_known_classes.py holds them."""
    if not _FROZEN_REFERENCE:
        live = config.load()
        folder = Path(tempfile.mkdtemp(prefix="reference-"))
        atexit.register(shutil.rmtree, folder, ignore_errors=True)
        shutil.copytree(live.reference("x").parent, folder, dirs_exist_ok=True)
        for key in ("figures_file", "sources_file"):
            name = live.pipeline["reconciliation"][key]
            header = live.reference(name).read_text(encoding="utf-8").splitlines()[0]
            (folder / name).write_text(header + "\n", encoding="utf-8", newline="\n")
        name = live.pipeline["known_classes"]["file"]
        header = live.reference(name).read_text(encoding="utf-8").splitlines()[0]
        (folder / name).write_text(header + "\n", encoding="utf-8", newline="\n")
        _FROZEN_REFERENCE.append(folder)
    return _FROZEN_REFERENCE[0]


def make_cfg(workspace: dict, **extra) -> config.Config:
    if "reference_dir" not in extra and "reference_dir" not in workspace:
        extra["reference_dir"] = frozen_published_reference()
    merged = {**workspace, **extra}
    # The first-read files (D-186) are written beside the snapshot aggregate, so a test that moves that moves them too: none may write
    # into the committed folder.
    if "first_read" not in merged and "snapshots" in merged:
        merged["first_read"] = Path(merged["snapshots"]).parent / "first_read"
    cfg = config.load(overrides={k: str(v) for k, v in merged.items()})
    # Whatever reference folder a test makes for itself, no fixture build is held to the live answers.
    known = cfg.pipeline["known_classes"]
    known["file"] = str(frozen_published_reference() / known["file"])
    return cfg


def with_dimension_change(cfg: config.Config, dim_id: str, **changes) -> config.Config:
    dims = copy.deepcopy(cfg.dimensions)
    for dim in dims["dimensions"]:
        if dim["id"] == dim_id:
            for key, value in changes.items():
                dim["derive"][key] = value
    cfg.dimensions = dims
    return cfg


def market_type_rules(cfg) -> list[dict]:
    """The rules of the ordered rule file the market type dimension reads (D-161), validated as a build validates them."""
    dim = next(d for d in cfg.dimensions["dimensions"] if d["derive"]["kind"] == derive.ORDERED_RULES)
    return reference.ordered_rules(cfg, dim["derive"], dim["id"])


def body_for_type(cfg, vehicle_type: str, kept: str) -> str:
    """A body the market type rules name for the type, so that a made-up vehicle that takes a type from a table of types is placed by
    them (a vehicle no rule takes stops the build); a type whose rules name no body keeps `kept`."""
    for rule in market_type_rules(cfg):
        if vehicle_type in reference.split(rule["vehicle_types"], "|") and rule["body_types"]:
            return reference.split(rule["body_types"], "|")[0]
    return kept


def body_free_heavy_vehicle(cfg) -> dict:
    """The type and gross vehicle mass of a vehicle the market type rules place whatever its body (a rule that bounds the mass from
    below and names no body, class or nameplate class), for a test that needs a vehicle of a body no reference file knows."""
    rule = next(r for r in market_type_rules(cfg) if r["gvm_min_kg"] and not (r["body_types"] or r["nzta_classes"] or r["passenger_class"]))
    return {cfg.pipeline["fields"]["vehicle_type"]: reference.split(rule["vehicle_types"], "|")[0],
            cfg.pipeline["fields"]["gvm"]: int(rule["gvm_min_kg"])}
