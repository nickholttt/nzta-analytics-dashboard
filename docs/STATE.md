# State

Last updated by gemini on 2026-12-03 (built `gemini/engine-and-classification-v2`, D-192: DuckDB engine 6.3x faster, NZTA-rule-first classification, expanded `first_read`, 3,742 pipeline tests passing in 2m 06s; ready for review)

A snapshot of now. History is in git and the decision records (`docs/DECISIONS.md` lists them by number,
`docs/DECISIONS_BY_TOPIC.md` by topic); the queue is in `docs/CHECKPOINT.md`. The direction since 2 December:
the steering review's six pull requests (in `CHECKPOINT.md`; the user: "I agree with it"), over work order 3's lanes.

## Live now

- **The pipeline** runs on `main`, tried on the 1st to the 20th (D-181): a check first; tests and build only when a month
  is due. The last build: 26 November, snapshot 2026-10 (`cube-2026-10`); on 2 December the source was unchanged.
- **Datasets**: `registrations_surviving` (D-157), `fleet`, `new_registrations` (from January 2021, D-158),
  `registrations_cars_long_run`. The dashboard store holds January 2021 to November 2026 with the weight (D-180, #194);
  November waits for the register's November build. Buyer type is published (D-159); section and segment reach the
  cube at the next build. Every build sets 389 published figures beside ours (D-149 to D-153).
- **The site's code is on `main`; nothing in `src/` is deployed.** The canvas reads the narrow fact tables (#172).
- **The stakeholder preview** (D-164) is built outside the repository: vcore.co.nz and a development copy (D-166), open, not
  for search results. **Promoted on 2 December on the user's word:** both now serve the same build (sections and one Vehicles
  control, Brands by area, the use card, the cross table, classification batches 1 and 2); vcore.co.nz passed 20 live checks and
  the cross-table probe's 52 after it. The build before is kept in the preview folder as `dist-before-promote-2026-12-02`.
  **Promoted 3 December on the user's word ("promote"): vcore.co.nz and the development copy serve the same build** (`dist-verified`
  and `dist-dev`; 100 live checks passed on each). That build: a dry build of `main` at ef67513 (#206, #207, #209)
  on the October register, the store read from a copy trimmed to October, swapped into `public/data` (the copy before is
  `public/data.previous`, the one before that `public/data.before-2026-12-02`), exported and uploaded. Market type's October SUV
  check re-pinned from 10,004 to 10,082 (D-190). verify 55,386 comparisons and interact 991 pass, none failed. Old uploads were
  not pruned (the permission check refused the delete; the user's to allow). The build before is `dist-verified.2026-12-02`.

## In progress (claude and gemini)

- **Gemini branch `gemini/engine-and-classification-v2` (D-192, unmerged, ready for review):**
  - Files: `pipeline/{normalise,reference,derive,metrics,outputs,association,build,small_cells,pair_cells}.py`, `config/{pipeline,dimensions}.json`, `data/reference/{section_map,section_segment_map,published_figures,model_registry}.csv`, `pipeline/tests/{test_invariants,test_section,test_section_segment}.py`, `pipeline/tests/golden/contract.json`, `docs/{CUBE_SCHEMA,VEHICLE_CLASSES,DECISIONS,DECISIONS_BY_TOPIC}.md`, `docs/decisions/D-192.md`.
  - Summary: adds `nzta_class`, `seats`, `original_country` to `first_read.fields`; optimises DuckDB engine (slim `rowid` hash joins replacing `BLOCKWISE_NL_JOIN`s, weighted supplied rows, bulk loads, batched ingest, single-sort facts + reused association scans) cutting the 5.9M-row dry run to **188.8s (3.15 min)** and the full test suite to **2m 06s** (3,742 passed, 38 skipped); simplifies `section` to pure NZTA fields and `section_segment` to an NZTA-rule-first waterfall (`CLASS=MB/MC`, `seats>=6`, body rules ahead of `passenger_segment.csv`); tightens all 22 `mta_vstat` Light Commercial rows to `section=Commercial` at 1% tolerance (all pass, -0.36% to -0.06%); aliases `HONDA CRV -> CR-V`; documents platform advantages over MIA/MTA in `docs/VEHICLE_CLASSES.md`.
- **Merged on the user's word:** #197 to #205 (2 December: buyer type by section and segment, classification batches 1 to 3, the
  body bound, the maker's Australian page); #206 (3 December, D-186: each Monthly build writes `data/first_read/<month>.parquet`
  once, with a ledger; the series starts with the next month built; also D-187 to D-189) and #207 (3 December, D-190: a
  passenger-registered ute is Commercial and a Ute, Sports is a tag, one nameplate list for Market type and Segment).
- **The MIA comparison (outside the repository, internal, never published):** the user's MIA Common Segmentation workbook for
  September 2026 and its Report Builder export are in the scratch folder on F: (`mia-common-seg-202609`, `mia-report-builder`),
  with `FINDINGS.md`. Same source (the register); totals within 0.05%; fuel equal code by code; 97-98% of new vehicles in the
  same class by nameplate (94.7% over 2021-2025, most of the rest the MIA's unsegmented trucks). The MIA segments by variant and
  list price, has no motor caravan class, an "Other" of unsegmented models, Government and Lease buyers, and changed its bus split
  in 2026. Its classes are never a source (a test refuses VFACTS); they only list nameplates to read on makers' pages.
- **Industry reports (outside the repository, the user's: private, surfaced only in chat):** rebuilt 3 December on `main`'s rules,
  year to date October 2026 and September 2026 (26 pages each, `out/` in `industry-report`, sent to the user). `industry-report` and
  `mia-industry-analysis-sep26` in the scratch folder on F:, each with a README.
- **The Monthly build:** last run 30 November; GitHub started no scheduled run on 1, 2 or 3 December (by 20:00 UTC on 2 December;
  the slot is 06:17 UTC and runs had started 9 to 13 hours late). `--check-only` on 3 December (NZ): the register is still at 2026-10,
  so nothing is lost yet. The user (3 December): November reaches the open data on the 8th, 9th or 10th of December (other
  agencies get it earlier). If no scheduled run starts by then, a run started by hand (workflow_dispatch) builds it.
- **#209 (2b, D-191), merged 3 December on the user's word:** a passenger-registered ute whose nameplate the list calls an SUV is
  Passenger and an SUV in all three class fields (704 vehicles of the register; 40 first registered since 2021; one used import in October
  2026). The Ineos Grenadier's row is bounded to the station wagon body (the Quartermaster pickup stays a Ute). Reviewed once, re-checked.
- **Preview features parked** (the steering review): the map's makeup view, rare brands named, brand logos.
- Worktrees: as before, and two new ones: `nzta-first-read` (#206) and `nzta-class-rulings` (#207, with a local branch
  `claude/class-rulings-asbuilt`, the builder's commits before two text fixes were folded into the first).

## Raw files on this computer (gitignored)

- `data/raw/2026-10/20261113T045017Z` (the October pull), `data/raw/2026-08/`, the dashboard exports and Stats NZ's series; none holds
  `VIN11` or `POSTCODE`. `public/data` and `data/staging/build` hold the dry run of 1 December; the copies before it end `.previous`.

## Known issues

1. A link that reads the fact table is bound by its data (6.5 s first chart). No link draws a map today.
2. A page left open across a monthly refresh draws new figures under the old snapshot date.
3. `/method`, `/caveats` and `/differences` are hand-written and fall behind at each refresh. Nothing checks a
   `restated_from` figure (D-153). The site's tests that read built data are skipped in `Checks`.
4. Not tested: Safari, a real screen reader, a browser without `:has()`.
5. A chart of SUV or Passenger over many years shows the nameplate list's coverage too (D-161): up to 8,871 new
   passenger vehicles a year are "not yet told apart" before 2024.
6. What D-164 found is answered in the preview only: the published data still counts light and heavy together,
   splits Haval, Ora and Tank out of GWM (D-165), records Honda CR-V two ways and has no MIA powertrain grouping.
7. A month loses vehicles after it is first read (October 2026 lost about 45 by 1 December). Lane B item 1 (the
   month as first read, frozen) is what stops a restatement moving published figures.
8. NZTA's licence reads two ways: the data page says CC BY 4.0, the site's terms say personal use under
   CC BY-NC 4.0. Held for the NZTA email, which waits until the figures are proven (the user, 1 December).
9. The MIA's Gov't and Lease buyer columns cannot be made: NZTA records no government owner type (Other holds
   them) and a leased vehicle is registered to its leasing company (Business). D-182.

## Where docs and code disagree (noted, not changed)

- **Small counts (D-176):** `CLAUDE.md` says no count is left out for being small. The pipeline still hides counts
  under 10 on the owner's region and on Current use (D-127, D-135), and `docs/DATA_MAP.md` and
  `docs/CUBE_SCHEMA.md` describe that code truly. The code changes in a pull request of its own.

- **Hard rule 3** (`AGENTS.md`) names `data/snapshots/` and `data/state/` as the Action's alone. #206 adds `data/first_read/`,
  written the same way; the rule's words are not changed (a hard rule is the user's).
- **`CLAUDE.md` describes `src/` as the site.** D-188 makes the preview the product; the brief's words wait for the user.

## Blocked or waiting on the user

Web Analytics on the development copy; the NZTA email; the Existing fleet licence line; the housekeeping deletions in
`CHECKPOINT.md`; the words of hard rule 3 and of the brief about `src/` (above). The preview's source is in the private
repository the user made (3 December, one commit; built output, backups and review evidence stay out of it).

## How to run

`AGENTS.md` §Commands. `python -m pipeline run --check-only` says whether a month is due, without pulling;
`node scripts/decisions-index.mjs --check` checks the decision indexes. A merge into `main` needs the user's word in the
session and `Checks` passed on the newest commit; never during a Monthly build. A cube is published only from a Monthly
build on `main` (D-158). NZTA's sites are read only from files the user supplies.
