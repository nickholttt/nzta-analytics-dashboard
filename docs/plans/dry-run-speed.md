# Plan: faster dry runs, with no figure changed

Asked for by the user on 2 December 2026 ("make a plan and add it for the next session ... when a session moves through the
changes, marks the progress"). Queued in `docs/CHECKPOINT.md` after lane B item 1 (the month as first read). This file has no
line limit. A session that works on it ticks the boxes below, adds a line to the progress log at the end, and keeps the
"Status" line current.

**Status:** not started.

## Why

- A dry run of a saved register pull (`python -m pipeline build <pull> --dry-run`) took 25m21s on 2 December 2026 (measured;
  part of that time it shared the machine with a test run). On 13 September 2026 the same command took 397 s
  (`docs/playbooks/refresh-public-data.md`). The build has since grown to four datasets, many more dimensions, narrow tables and
  the reconciliation of 389 published figures.
- The monthly build is unattended, so its speed matters little. Dry runs are what development waits on: on 2 December four were
  run (about 100 minutes of waiting) to check two classification batches and refresh the preview. More batches and preview
  refreshes are coming.
- Pull-request checks (`pipeline-tests`, about 7 minutes in CI) are acceptable. They are not the target of this plan.

## The rule this plan keeps

**No published or staged figure may change.** A build with any change from this plan must write files byte for byte the same as
a build without it (the manifest's `generated_at` aside). The monthly build on GitHub Actions never uses a cache. The golden
contract test and the reconciliation keep running unchanged. A change that cannot meet this rule is dropped, not adjusted.

## What was decided against, and why

- **A rewrite in Rust or another language:** not chosen. DuckDB already runs the row work in compiled, vectorised C++. Python
  mostly sends it SQL. A rewrite would replace the cheap part, cost weeks and break the repository's stack (Python and DuckDB,
  `CLAUDE.md`, Stack) and its tests as the contract. Gemini also works in this repository.
- **Polars (a Rust engine with a Python API):** only if step 1's profile shows row work done in Python rather than in DuckDB.
  Not expected.
- **Speeding up the monthly build itself:** not a goal (above).

## How the build runs today (read from the code on 2 December 2026)

`pipeline/build.py`, `build()`:

1. Configuration checks (series dimensions, stock settings, owner rules, the kind-of-owner floor, continuations), then
   `reconcile.prepare`.
2. A disk-backed DuckDB database, `data/staging/work.duckdb`, deleted and made anew on every run, with a temp directory beside it.
3. `normalise.ingest`: the pull's compressed JSON pages into the table `raw` (5,926,990 rows, 36 fields, for the 2026-10 pull).
   Then checks: the row count against the service's, repeated OBJECTIDs.
4. `normalise.build_src`: `raw` to `src` (typed fields, sentinel values from `sentinels.csv`). `raw` is dropped.
5. `normalise.build_rows`: `src` to `rows`. **This step reads reference files**: the brand registry and model registry
   (canonical make and model), the model class files (`model_segment.csv`, `passenger_segment.csv` through
   `more_model_classes`), the scope files. So a classification batch changes `rows`.
6. For each register dataset (`register_datasets`), `build_dataset`: derive every dimension (`pipeline/derive.py`, SQL joins and
   rule files), coverage guards, then write slices, pairs, the wide fact table and narrow tables as Parquet under
   `data/staging/build/`.
7. The supplied datasets (`build_supplied`: the dashboard store, Stats NZ), the reconciliation, the manifest.

Where the time goes is **not yet measured**. The guesses to test: step 3 (reading 5.9 million rows from JSON pages), step 6
(hundreds of separate queries and small files), and the supplied dataset's own normalise.

## Steps

### Step 1. Profile a dry run (no code change kept)

- [ ] On a branch `claude/dry-run-speed`, add timing around each stage of `build()` (steps 2 to 7 above) and around each
      dataset in step 6 and each `build_dataset` phase (derive, guards, slices, pairs, facts, narrow). Use `time.perf_counter`.
      Print one line per stage.
- [ ] Run one dry run of the 2026-10 pull with nothing else running on the machine. Record the total and each stage in the
      progress log below.
- [ ] Also record DuckDB's thread count and memory setting as used, and the machine's free disk on F: and C:.
- [ ] Decide from the numbers which of steps 2 to 4 are worth doing. Write the decision in the progress log, with the figures.
      If no stage is above about 20% of the total, stop the plan here and say so.
- [ ] Keep the timing lines only if they are useful in every run (one summary line). Otherwise remove them before any commit.

Done when: the progress log has a measured table of stages and a decision.

### Step 2. Keep the `src` table between dry runs (only if step 1 shows steps 3 and 4 are large)

Why at `src`, not `rows`: `rows` depends on the reference files (step 5 above), so a cache of `rows` would be thrown away by every
classification batch, which is the case this plan is for. `src` depends only on the pull, the expected schema, the sentinels and
the field bindings.

- [ ] Write `src` once to a cache file beside the pull's staging (a DuckDB file or Parquet, in `data/staging/`, which is
      gitignored).
- [ ] Label the cache with a key made of everything `src` depends on: the pull's `source.json` (snapshot and row count), a hash
      of every page file's name and size, a hash of `pipeline/expected_schema.json`, `data/reference/sentinels.csv`, the field
      bindings in `config/pipeline.json` (`fields`, and whatever `build_src` reads), and a hash of `pipeline/normalise.py`
      itself. Any difference: the cache is ignored and rebuilt.
- [ ] Use the cache only for `--dry-run`. The monthly build (`run`, and `build` without `--dry-run`) always ingests from the
      pages. A test holds this.
- [ ] A flag `--no-cache` for a dry run that must start from scratch.
- [ ] Print one line saying whether the cache was used, and why not when it was not.
- [ ] Decision record (a change to the build): what is cached, the key, that the monthly build never uses it, and how to
      reverse it (delete the cache file; remove the flag).

Done when: a second dry run after a reference-file edit skips steps 3 and 4, and step 5 below shows identical files.

### Step 3. Fewer, wider queries for slices (only if step 1 shows step 6's slice writing is large)

- [ ] Compute the one-field slices of a dataset in one `GROUP BY GROUPING SETS` pass (or a few) instead of one query per
      dimension, then split the result into the same files.
- [ ] Keep each file's rows, order, types and names exactly as now (`docs/CUBE_SCHEMA.md`). The golden test must pass with no
      golden change.
- [ ] Small-cell rules and owner-field rules (`pipeline/privacy.py`, `small_cells.py`, `pair_cells.py`) still apply per slice
      exactly as now: check each one.

Done when: the slices are byte for byte the same and the step is measurably faster.

### Step 4. Datasets in parallel (only if step 1 shows the datasets take similar, large shares)

- [ ] Build each register dataset on its own DuckDB connection to the same database, read-only on `rows`, sharing DuckDB's
      threads (as D-178 shares them between test workers).
- [ ] Keep the order of warnings and aborts stable, so a run's output reads the same.

Done when: identical files, and a measured saving.

### Step 5. Prove no figure changed (for any of steps 2 to 4 that was built)

- [ ] Run a dry run with the change and one with it switched off (or from `main`), on the same pull and the same reference
      files, into two folders.
- [ ] Compare every file: `diff -rq`, and for Parquet a content comparison (the same rows, in the same order) where bytes could
      differ for a harmless reason. Any difference stops the plan until it is explained; "harmless" must be shown, not assumed.
- [ ] Add a test: a build from the fixture pull, with and without the cache, gives identical output files (step 2). If step 3 or
      4 was built, the golden test already covers its output; add a test only if it does not.
- [ ] The full pipeline suite passes in CI. Locally, every test that builds a cube (`AGENTS.md`).

### Step 6. Pull request and review

- [ ] One pull request for the plan's code (it changes the build: high risk). One independent reviewer, briefed with the change
      and these things to test: the cache key misses nothing `src` depends on; the monthly build cannot use the cache; outputs
      are identical; a stale cache cannot be used after a schema or sentinel change.
- [ ] Update `docs/playbooks/refresh-public-data.md` with the new timing and the cache flag.
- [ ] Update this file's Status and progress log.

## Optional, for the tests (not started unless asked)

- Many tests build a small cube from the fixture history, and tests in different files build similar ones. Session-scoped
  fixtures could build each once. CI's 7 minutes is acceptable, so this waits unless local runs become the bottleneck.

## Risks

- **A stale cache** is the only way this plan could change a figure: old `src` rows used after something they depend on changed.
  The key (step 2), the monthly build never using a cache, and the identical-output test (step 5) are what stop it.
- **Disk:** C: is small and nearly full; the cache goes on F: with the rest of staging (the repository is on F:).
- **Two heavy jobs at once** distort timings: profile with nothing else running.

## Progress log

Add one line per session: the date, what was done, what was measured, what was decided.

- 2026-12-02: plan written (claude). Nothing measured or changed yet.
