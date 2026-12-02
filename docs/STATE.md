# State

Last updated by claude on 2026-12-03 (#204 and #205 merged; #206 and #207 open, both reviewed; the steering questions decided)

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
  **The development copy is ahead again (rebuilt the evening of 2 December, on the user's word):** a dry build of `main` with #201
  and #202 (the store read from a copy trimmed to October, since the committed store holds November and the register does not),
  swapped into `public/data` (the previous copy is `public/data.previous`), exported in full with no buyer splice. Its October is
  NZTA's restated figure (45 fewer new vehicles than first published). The 14 checks that were pinned to October as first
  published are re-pinned to it (2 December; two of them are used-import figures, which moved by 6): verify 55,144, interact 991
  and live 20 pass. The files as they were end `.2026-12-02-before-repin.bak`. What the development copy serves: `dist-dev`.

## In progress (all claude; nothing by gemini)

- **Merged 2 December on the user's word:** #197 to #205 (buyer type by section and segment, D-182; classification batches 1 to
  3; the body bound, D-183; the maker's Australian page, D-185).
- **#206 `claude/first-read-frozen` (D-186), open, checks passed, reviewed and re-checked:** each Monthly build writes
  `data/first_read/<month>.parquet` once (counts by import status, vehicle type, make, model, body, mass, vehicle year, motive
  power and the two model codes; no owner, place, VIN or free-text field) with a ledger of hashes; a month that has a snapshot
  aggregate never gets one. October as staged: 15,117 new of the five types, 11,832 Passenger, 2,805 Commercial, 475 Heavy and 5
  Other (480 heavy on a plain 3,500 kg line). The series starts with the first month built after the merge. It also carries
  D-187 to D-189, the steering review's three questions, decided by Claude.
- **#207 `claude/class-rulings` (D-190), open, stacked on #206, reviewed and re-checked; checks were running at the last look:**
  a passenger-registered ute is Commercial and a Ute (5,660 on the register), Sports is a tag (63 rows to Passenger car),
  `model_segment.csv` deleted and Market type reads the one list (SUV equal by Market type and Segment in all 1,814 cells).
- **Parked on the user's word:** `claude/segment-seat-bound` (D-184 not adopted; worktree `nzta-seat-bound`), kept until PR 4.
- **The MIA comparison (outside the repository, internal, never published):** the user's MIA Common Segmentation workbook for
  September 2026 and its Report Builder export are in the scratch folder on F: (`mia-common-seg-202609`, `mia-report-builder`),
  with `FINDINGS.md`. Same source (the register); totals within 0.05%; fuel equal code by code; 97-98% of new vehicles in the
  same class by nameplate (94.7% over 2021-2025, most of the rest the MIA's unsegmented trucks). The MIA segments by variant and
  list price, has no motor caravan class, an "Other" of unsegmented models, Government and Lease buyers, and changed its bus split
  in 2026. Its classes are never a source (a test refuses VFACTS); they only list nameplates to read on makers' pages.
- **Industry reports (outside the repository, the user's: private, surfaced only in chat):** `industry-report` and
  `mia-industry-analysis-sep26` in the scratch folder on F:, each with a README.
- **The Monthly build:** last run 30 November. No run on 1 December (#195 merged after the slot) and none had started on
  2 December by 12:29 UTC, six hours after the 06:17 slot. The register was unchanged then (`--check-only`). Not explained.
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

"merge 206", then "merge 207"; D-190's two questions (goods utes over 3,500 kg; SUVs NZTA records with a utility body); creating
the private repository for the preview's source (D-188); Web Analytics on the development copy; the NZTA email; the Existing
fleet licence line; the housekeeping deletions in `CHECKPOINT.md`.

## How to run

`AGENTS.md` §Commands. `python -m pipeline run --check-only` says whether a month is due, without pulling;
`node scripts/decisions-index.mjs --check` checks the decision indexes. A merge into `main` needs the user's word in the
session and `Checks` passed on the newest commit; never during a Monthly build. A cube is published only from a Monthly
build on `main` (D-158). NZTA's sites are read only from files the user supplies.
