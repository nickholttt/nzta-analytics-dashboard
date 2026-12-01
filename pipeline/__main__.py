"""python -m pipeline {init-schema | run | build | archive | supply}"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import duckdb

from . import build as build_step
from . import archive, config, fetch, schema, series, supplied
from .arcgis import Client
from .errors import GuardrailError, SourceError


def supply_one(cfg, args) -> None:
    """Hand the file to the code for the kind of source it is. A flag that belongs to the other kind is refused."""
    kind = cfg.pipeline.get("supplied", {}).get(args.source, {}).get("kind")
    if kind == supplied.SERIES:
        wrong = [flag for flag, given in (("--month", args.month), ("--totals", args.totals), ("--replace", args.replace)) if given]
        if wrong:
            raise supplied.abort(f"{', '.join(wrong)} do not apply to {args.source}, a published table of series. "
                                 "A month whose figures differ from the store is accepted with --accept-revisions.")
        series.supply(cfg, args.source, args.csv, taken=args.taken, accept_revisions=args.accept_revisions)
        return
    if args.accept_revisions:
        raise supplied.abort(f"--accept-revisions does not apply to {args.source}. Name each restated month in --replace.")
    supplied.supply(cfg, args.source, args.csv, month=args.month, taken=args.taken, totals=args.totals, replace=args.replace)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m pipeline")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init-schema", help="read the live field list and write pipeline/expected_schema.json")
    run = sub.add_parser("run", help="check the source, and pull and build if it changed")
    run.add_argument("--force", action="store_true", help="build even if the change key matches the last good run")
    run.add_argument("--check-only", action="store_true",
                     help="decide whether a build is due (step output due) and stop; never pulls")
    run.add_argument("--github-output", help="append step outputs (built or due, snapshot) to this file")
    run.add_argument("--github-summary", help="append the reason nothing was built, or the warnings of a build, to this file")
    rebuild = sub.add_parser("build", help="rebuild from a saved pull directory (data/raw/YYYY-MM/<timestamp>)")
    rebuild.add_argument("pull_dir", type=Path)
    rebuild.add_argument("--dry-run", action="store_true", help="run every check but publish nothing")
    keep = sub.add_parser("archive", help="write the last built snapshot's whole register to one Parquet file")
    keep.add_argument("--out", type=Path, required=True, help="the Parquet file to write")
    keep.add_argument("--snapshot", help="fail unless the last good build is this month (YYYY-MM)")
    keep.add_argument("--from-pull", type=Path, help="write from a saved pull directory, not from the live register")
    supply = sub.add_parser("supply", help="check one supplied CSV and add its months to the committed store (by hand, never in the Action)")
    supply.add_argument("source", help="the supplied source's id in config/pipeline.json")
    supply.add_argument("csv", type=Path, help="the file to check and add")
    supply.add_argument("--month", help="YYYY-MM: the month of a one-month file that has no month column")
    supply.add_argument("--taken", help="YYYY-MM-DD: the day the export was taken (default: the file's modified date)")
    supply.add_argument("--totals", type=Path, help="a CSV of the dashboard's own totals (period, vehicles) to check the file against")
    supply.add_argument("--replace", nargs="+", default=[], metavar="YYYY-MM", help="months already in the store that this file restates")
    supply.add_argument("--accept-revisions", action="store_true",
                        help="for a source of kind series: accept the figures this file revises in months already in the store")
    args = parser.parse_args(argv)

    cfg = config.load()
    try:
        if args.command == "init-schema":
            service = Client(cfg.pipeline["source"]).discover()
            doc = schema.write_expected(cfg.path("expected_schema"), service)
            print(f"Wrote {cfg.path('expected_schema')} with {len(doc['fields'])} fields from {service.service_name}")
            return 0
        if args.command == "run":
            return fetch.run(cfg, force=args.force, github_output=args.github_output, github_summary=args.github_summary,
                             check_only=args.check_only)
        if args.command == "archive":
            done = archive.from_pull(cfg, args.from_pull, args.out) if args.from_pull else archive.run(cfg, args.out, args.snapshot)
            print(f"Wrote the register for snapshot {done['snapshot']}: {done['rows']:,} rows at {done['fields']} fields, "
                  f"{done['bytes']:,} bytes, to {args.out}")
            return 0
        if args.command == "supply":
            supply_one(cfg, args)
            return 0
        source = json.loads((args.pull_dir / "source.json").read_text(encoding="utf-8"))
        manifest = build_step.build(cfg, source, (args.pull_dir / "pages" / "*.json.gz").as_posix(),
                                    fetch.load_state(cfg), publish=not args.dry_run)
        # A build by hand writes to the summary page only where there is one: a runner sets this, a maintainer's shell does not.
        fetch.print_summary(cfg, manifest, os.environ.get("GITHUB_STEP_SUMMARY"))
        return 0
    except GuardrailError as exc:
        unchanged = "the store is unchanged" if args.command == "supply" else "the last good build is unchanged"
        print(f"ABORTED: {unchanged}.\n{exc}", file=sys.stderr)
        return 2
    except SourceError as exc:
        print(f"SOURCE FAILURE: the last good build is unchanged.\n{exc}", file=sys.stderr)
        return 3
    except duckdb.Error as exc:
        print(f"BUILD FAILURE: the last good build is unchanged.\n{type(exc).__name__}: {exc}", file=sys.stderr)
        return 4


if __name__ == "__main__":
    sys.exit(main())
