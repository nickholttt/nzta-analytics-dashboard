"""The month as first read, frozen (D-186).

NZTA restates a month after it first shows it: vehicles drop out and the figure only falls. The committed snapshot aggregate
(`outputs.write_archive`) keeps five fields of it. This keeps the finer grain that classifying a vehicle needs, for the one month a
build is made from, in a committed file of counts that the build writes once and never again. A later build that meets the file
reads it back and leaves it as it is; the ledger beside it holds the file's hash, so a file edited by hand, or deleted, stops the
build (invariant 5). Which fields it holds, and which a field may never be, is config and the data map (`first_read` in
config/pipeline.json, privacy.first_read_problems): no owner field, no place, nothing derived from the VIN and no free text.
"""

from __future__ import annotations

import hashlib
import json
import shutil
from datetime import date
from pathlib import Path

from . import outputs, privacy
from .errors import GuardrailError
from .normalise import lit
from .reference import quote


def month_key(snapshot_month: date) -> str:
    return snapshot_month.strftime("%Y-%m")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_ledger(directory: Path, block: dict) -> dict:
    """The ledger the build wrote beside the files, or an empty one when there is none yet."""
    path = directory / block["ledger_file"]
    if not path.exists():
        return {"months": {}}
    try:
        ledger = json.loads(path.read_text(encoding="utf-8"))
        months = ledger["months"]
        if not isinstance(months, dict) or not all(
                isinstance(v, dict) and {"sha256", "vehicles", "columns"} <= set(v) and isinstance(v["columns"], list) for v in months.values()):
            raise ValueError("a month needs its sha256, vehicles and columns")
    except (ValueError, KeyError, OSError) as exc:
        raise GuardrailError("first read", f"{path.name} cannot be read ({exc!r}); it is written by the build alone and never edited") from exc
    return ledger


def counted(con, path: Path, columns: list[str], count_column: str) -> tuple[int, int, int, int]:
    """(vehicles, groups, distinct groups, groups of one vehicle), read back from the file itself."""
    source = f"read_parquet({lit(path.as_posix())})"
    vehicles, groups, single = con.execute(
        f"SELECT coalesce(sum({quote(count_column)}), 0), count(*), count(*) FILTER (WHERE {quote(count_column)} = 1) FROM {source}").fetchone()
    distinct = con.execute(f"SELECT count(*) FROM (SELECT DISTINCT {', '.join(quote(c) for c in columns)} FROM {source})").fetchone()[0]
    return int(vehicles), groups, distinct, single


def file_problems(con, cfg, path: Path, recorded: list[str] | None = None) -> list[str]:
    """What a first-read file breaks, from the file: its columns (privacy.first_read_file_problems; the config's for a new file, the
    ledger's record of the file for a frozen one), and that no group is repeated or counts less than one vehicle."""
    block = cfg.pipeline["first_read"]
    source = f"read_parquet({lit(path.as_posix())})"
    described = [row[0] for row in con.execute(f"DESCRIBE SELECT * FROM {source}").fetchall()]
    problems = privacy.first_read_file_problems(cfg, described, recorded=recorded)
    if problems:
        return problems
    columns = [c for c in described if c != block["count_column"]]
    vehicles, groups, distinct, _ = counted(con, path, columns, block["count_column"])
    if distinct != groups:
        problems.append(f"{groups - distinct:,} groups are repeated")
    if con.execute(f"SELECT count(*) FROM {source} WHERE {quote(block['count_column'])} IS NULL OR {quote(block['count_column'])} < 1").fetchone()[0]:
        problems.append("a group counts fewer than one vehicle")
    return problems


def stage(con, cfg, snapshot_month: date, source: dict, staged_archive: Path, work: Path, publish: bool, first_observation: bool,
          aborts: list[str], warnings: list[str]) -> dict | None:
    """The first-read file for the snapshot month, written to `work` and checked, or None when the month is already frozen or
    the build is stopped. `src` must hold the register as pulled. Everything wrong is added to `aborts`: the build stops, and
    nothing is written to the committed folder (`promote`) unless it publishes. A dry run (`publish` False) writes only to `work`.

    A month's first read is the register as this build first sees it, so a file is written only when this build is the first to observe
    the month (`first_observation`: the month has no snapshot aggregate yet). A later build of a month with no file, a forced one or one
    that follows a restatement, would freeze a restated month as its first read: it writes nothing and says the month cannot get one. A
    dry run stages the file anyway, for checking figures, and says it is not what a real build would write."""
    block, fields = cfg.pipeline["first_read"], cfg.pipeline["fields"]
    directory, key = cfg.path("first_read"), month_key(snapshot_month)
    count = block["count_column"]
    year, month = block["period_fields"]
    where = f"{quote(year)} = {snapshot_month.year} AND {quote(month)} = {snapshot_month.month}"

    ledger = read_ledger(directory, block)
    files = {p.stem: p for p in directory.glob("*.parquet")} if directory.exists() else {}
    for held in sorted(set(ledger["months"]) | set(files)):
        entry, path = ledger["months"].get(held), files.get(held)
        if path is None:
            aborts.append(f"first read: {held} is in {block['ledger_file']} but its file is missing; a month's first read cannot be made again")
        elif entry is None:
            aborts.append(f"first read: {path.name} has no entry in {block['ledger_file']}, which the build writes with each file")
        elif sha256(path) != entry["sha256"]:
            aborts.append(f"first read: {path.name} is not the file the build wrote (its hash differs from {block['ledger_file']}): "
                          "a frozen month is never edited")
        else:
            aborts += [f"first read: {path.name}: {problem}" for problem in file_problems(con, cfg, path, entry["columns"])]

    # The fields the file holds are bound fields of the build's own pull; a saved pull that did not take them has them empty.
    taken = source.get("out_fields")
    if taken is None and publish:
        # As the archive does (archive.write): a pull that does not say what it took cannot be shown to hold the fields.
        aborts.append("first read: the pull does not record which fields it took (out_fields), so it cannot be shown to hold the fields the "
                      "first-read file holds; a month's first read cannot be made again, so no file is written")
        return None
    absent = sorted(fields[f] for f in block["fields"] if taken is not None and fields[f] not in taken)
    if absent:
        note = f"the pull did not take {', '.join(absent)}, which the first-read file holds"
        if publish:
            aborts.append(f"first read: {note}; a month's first read cannot be made again, so no file is written without them")
            return None
        warnings.append(f"first read: {note}. This is a dry run, so those columns are written empty to the staging folder only; "
                        "the file is not usable as a first read")

    vehicles_now = con.execute(f"SELECT count(*) FROM src WHERE {where}").fetchone()[0]
    if key in files:
        if key in ledger["months"] and vehicles_now != ledger["months"][key]["vehicles"]:
            warnings.append(f"first read: {key} is frozen at {ledger['months'][key]['vehicles']:,} vehicles and the register now holds "
                            f"{vehicles_now:,}; the first read is kept")
        return None

    if not first_observation:
        note = (f"first read: {key} already has a snapshot aggregate, so this build is not the first to observe it and the register may have "
                "been restated since")
        if publish:
            warnings.append(f"{note}; no first-read file is written, and the month cannot get one")
            return None
        warnings.append(f"{note}; a real build would write no first-read file. This is a dry run, so the file is staged for checking only")

    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    path = work / f"{key}.parquet"
    columns = ", ".join(quote(c) for c in [*block["period_fields"], *block["fields"]])
    about = {"attribution": block["attribution"], "snapshot": key}
    metadata = ", ".join(f"{name}: {lit(value)}" for name, value in about.items())
    con.execute(f"""
        COPY (SELECT {columns}, CAST(count(*) AS INTEGER) AS {quote(count)} FROM src WHERE {where} GROUP BY ALL ORDER BY ALL)
        TO {lit(path.as_posix())} (FORMAT PARQUET, COMPRESSION ZSTD, ROW_GROUP_SIZE {int(block['row_group_size'])}, KV_METADATA {{{metadata}}})
    """)
    problems = file_problems(con, cfg, path)
    if not problems:
        names = [*block["period_fields"], *block["fields"]]
        vehicles, groups, _, single = counted(con, path, names, count)
        in_aggregate = con.execute(
            f"SELECT coalesce(sum(n), 0) FROM read_parquet({lit(staged_archive.as_posix())}) WHERE {where}").fetchone()[0]
        if vehicles != vehicles_now:
            problems.append(f"it counts {vehicles:,} vehicles, but the register holds {vehicles_now:,} first registered in {key}")
        if vehicles != in_aggregate:
            problems.append(f"it counts {vehicles:,} vehicles, but the snapshot aggregate of this build counts {in_aggregate:,} for {key}")
        if not vehicles:
            problems.append(f"it holds no vehicle first registered in {key}")
        periods = con.execute(f"SELECT count(*) FROM (SELECT DISTINCT {quote(year)}, {quote(month)} FROM read_parquet({lit(path.as_posix())}))").fetchone()[0]
        if periods > 1:
            problems.append(f"it holds {periods} months, not one")
    aborts += [f"first read: {key}: {problem}" for problem in problems]
    if problems:
        return None
    figures = {"sha256": sha256(path), "vehicles": vehicles, "groups": groups, "single_vehicle_groups": single, "columns": [*names, count]}
    staged = {"path": path, "key": key, "ledger": {**({} if publish else {"dry_run": True}),
                                                  "months": dict(sorted({**ledger["months"], key: figures}.items()))}}
    outputs.write_json(work / block["ledger_file"], staged["ledger"])
    return staged


def promote(cfg, staged: dict | None) -> None:
    """Move the month's file and the ledger into the committed folder, after every check has passed, and read the file back by its
    hash. Nothing to do for a month that is already frozen."""
    if staged is None:
        return
    block = cfg.pipeline["first_read"]
    directory = cfg.path("first_read")
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / staged["path"].name
    shutil.move(str(staged["path"]), target)
    outputs.write_json(directory / block["ledger_file"], staged["ledger"])
    if sha256(target) != staged["ledger"]["months"][staged["key"]]["sha256"]:
        raise GuardrailError("first read", f"{target.name} does not hold the bytes that were checked")
