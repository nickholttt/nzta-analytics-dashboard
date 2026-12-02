# Plan: faster dry runs, with no figure changed

Asked for by the user on 2 December 2026 ("make a plan and add it for the next session ... when a session moves through the
changes, marks the progress"), then scrutinised and cut down the same day at the user's request ("optimise the plan"). Queued in
`docs/CHECKPOINT.md` after lane B item 1 (the month as first read). This file has no line limit. A session that works on it ticks
the boxes, adds a dated line to the progress log at the end, and keeps the Status line current.

**Status:** not started. The next action is Step 1, the next time a dry run is needed anyway.

## In one paragraph

Every dry run reads all 5.9 million register rows from scratch, cleans them and counts them again, even when only one reference
file changed. That is slow, but how slow, and which part is slow, has never been measured. So the plan is: measure once, then fix
only the one part that is clearly the bulk of the time, and only if dry runs are still frequent enough to matter. The rule that
cannot bend: no figure may change.

## The rule this plan keeps

**No published or staged figure may change.** Any change made under this plan must make a build write files byte for byte the
same as before (the manifest's `generated_at` aside), shown by comparing two builds and held by a test. The monthly build on
GitHub Actions never uses a cache. The golden contract test and the reconciliation of 389 published figures keep running.

## What is known (measured or read on 2 December 2026)

- **The baseline is not known.** A dry run of the 2026-10 pull took 25m21s on 2 December, but a test suite ran beside it. The same
  command took 397 s on 13 September 2026 (`docs/playbooks/refresh-public-data.md`), before the build grew to four datasets, narrow
  tables and the reconciliation. Run alone today it is somewhere between those: not measured.
- **How often dry runs are needed.** Four were run on 2 December, which was unusual: two to check classification batches and two
  for the preview. A classification batch can be measured in a minute or two without a build (`scripts/segment_coverage.py`, used
  for both batches), so it needs a dry run only once, as a final check before its pull request. The preview needs a dry run only
  until a monthly build publishes a cube with the buyer table's section and segment (D-182); after that it reads the published
  cube and `build/splice_buyer.py` retires. Expected: a few dry runs a month, most of them in the background.
- **How the build runs** (`pipeline/build.py`, `build()`): configuration checks; a disk-backed DuckDB file
  `data/staging/work.duckdb`, deleted and made anew each run; `normalise.ingest` reads the pull's JSON pages into `raw` (5,926,990
  rows); `normalise.build_src` makes `src`; `normalise.build_rows` makes `rows`, **joining the reference files** (brand and model
  registries, `model_segment.csv`, `passenger_segment.csv`), so any classification batch changes `rows`; then each dataset derives
  its dimensions and writes its Parquet files; then the supplied datasets, the reconciliation and the manifest.
- **The dashboard store is expanded.** It holds 568,042 rows of counts (1,910,916 vehicles), and the build repeats each row once per
  vehicle (`unnest(range(n))`, `pipeline/build.py`) so the register's per-vehicle code can be reused: about 3.4 times the rows it
  needs. Its share of the build's time is not measured.
- **How far the register's rows would shrink if grouped.** With all 22 of its output fields kept, the 4,615,306 vehicles of
  `registrations_surviving` group into 867,109 rows of the wide fact table; the 1,506,126 of `new_registrations` into 144,689.
  Grouping on the raw fields the lookups read (exact weight, year, engine size) would shrink them less: not measured.
- **What does not repeat.** The "9,050,400 rows" printed for `registrations_cars_long_run` is the number of cars counted, not rows
  held; that dataset is a few thousand published totals.
- **What cannot be made incremental.** `registrations_surviving` and `fleet` count vehicles still registered: every past month can
  change at each pull, as vehicles leave the register, so they must be recomputed in full every month whatever is done. Only the
  first-read figures of lane B item 1 never change once written.

## Step 1. Measure one dry run (about an hour; nothing committed)

- [ ] When a dry run is next needed for other work, run it with nothing else running on the machine.
- [ ] Wrap each stage of `build()` in a timer (`time.perf_counter`), printing one line per stage: configuration checks, ingest,
      `build_src`, `build_rows`, each register dataset (and within it: derive, guards, slices, pairs, fact table, narrow tables),
      the supplied datasets (store expansion, normalise, outputs), the reconciliation, the manifest.
- [ ] Record the total and every stage in the progress log below, with the date and the pull.
- [ ] Remove the timers before anything is committed (or keep one summary line, if it would help every run).

Done when: the progress log has a measured table of stages.

## Step 2. Decide (minutes)

Read the table from Step 1, and write the decision in the progress log:

- **If one stage is more than half the total, and dry runs are still needed more than about twice a month:** fix that stage alone
  (Step 3), choosing from the options below.
- **Otherwise:** close the plan. Write "closed: not worth it" with the figures, and set the Status line.

## Step 3. Fix the one stage (only if Step 2 says so)

Choose the option that matches the slow stage. Each comes with its cost.

| Slow stage | Option | Saves | Cost and risk |
|---|---|---|---|
| Ingest and `build_src` | Keep `src` in a file between dry runs, labelled with everything it depends on (the pull's pages, `expected_schema.json`, `sentinels.csv`, the field bindings in `pipeline.json`, `normalise.py`); used by `--dry-run` only; `--no-cache` to start fresh | the reading and cleaning, on every dry run after the first | a cache key that misses something would let a dry run use old rows; the monthly build is safe because it never reads the cache |
| The supplied datasets | Count the dashboard store as counts, without repeating each row per vehicle | about two thirds of that dataset's rows | the supplied path shares code with the register; every output of `new_registrations` must stay identical |
| Each dataset's derive and outputs | Group rows on the fields the lookups read before deriving | depends on how far the rows shrink (Step 1 can measure it) | the largest change of the three; touches every dimension's derivation |

Not options, and why:
- **Building the datasets in parallel:** DuckDB already spreads each query over every core.
- **Merging the slice queries:** each slice carries its own privacy rules (small cells, owner fields); merging risks them for an
  unmeasured gain.
- **Rewriting in Rust or another language:** DuckDB already does the row work in compiled C++; a rewrite would replace the cheap
  part, cost weeks and break the repository's stack and its tests as the contract.

For whichever option is built:
- [ ] Prove no figure changed: two dry runs on the same pull and reference files, one with the change and one without, into two
      folders; every file the same (`diff -rq`; for a Parquet file whose bytes could differ harmlessly, the same rows in the same
      order). Any difference stops the work until it is explained.
- [ ] A test that keeps proving it (for the cache: a build from the fixture pull with and without it gives identical files).
- [ ] Every test that builds a cube passes locally; the full suite in CI.
- [ ] A decision record (a change to the build), and one independent reviewer, briefed to test: nothing the change depends on is
      missed; the monthly build is untouched; the outputs are identical.
- [ ] `docs/playbooks/refresh-public-data.md` gets the new timing (and the cache flag, if there is one).

## Risks

- A stale cache is the only way this plan could change a figure (above).
- Timings taken with another job running are worthless: Step 1 runs alone.
- C: is small and nearly full; anything kept goes on F: with the rest of `data/staging/`.

## Progress log

One line per session: the date, what was done, what was measured, what was decided.

- 2026-12-02: plan written (claude), then scrutinised and cut down to "measure, then decide" at the user's request. Measured while
  scrutinising: the store's expansion (568,042 to 1,910,916 rows) and the fact tables' sizes (above). Nothing changed in the build.
