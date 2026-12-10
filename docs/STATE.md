# State

Last updated by claude on 2026-12-10 (#215, batch 4, merged; #212 closed; industry analysis on November; the preview has moved on)

A snapshot of now. History is in git and the decision records (`docs/DECISIONS.md` lists them by number,
`docs/DECISIONS_BY_TOPIC.md` by topic); the queue is in `docs/CHECKPOINT.md`. The direction since 2 December:
the steering review's six pull requests (in `CHECKPOINT.md`; the user: "I agree with it"), over work order 3's lanes.

## Live now

- **The pipeline** runs on `main`, tried on the 1st to the 20th (D-181): a check first; tests and build only when a month
  is due. The last build: 3 December, snapshot 2026-11 (`cube-2026-11`), earlier than the 8th to 10th expected; it wrote
  `data/first_read/2026-11.parquet` (27,170 vehicles, the 12 fields of D-186). Scheduled checks ran 4 to 9 December, none due.
- **Datasets**: `registrations_surviving` (D-157), `fleet`, `new_registrations` (from January 2021, D-158),
  `registrations_cars_long_run`. The dashboard store holds January 2021 to November 2026 with the weight (D-180, #194);
  Buyer type is published (D-159); section and segment were due in the cube at the November build (inferred — confirm). Every build sets 389 published figures beside ours (D-149 to D-153).
- **The site's code is on `main`; nothing in `src/` is deployed.** The canvas reads the narrow fact tables (#172).
- **The stakeholder preview** (D-164) is built outside the repository: vcore.co.nz and a development copy (D-166), open, not
  for search results. **Promoted 3 December on the user's word:** both serve `main`'s October build at ef67513 (#206, #207,
  #209; `dist-verified` and `dist-dev`; 100 live checks passed on each; verify 55,386 comparisons and interact 991 passed).
  The builds before are `dist-verified.2026-12-02` and `dist-before-promote-2026-12-02`. **The development copy is ahead of it and
  of these notes:** since the evening of 3 December it serves gemini's "UX exploration waves" (preview commit 42ec2b4, data from
  gemini's unmerged engine v2, #214). A claude session committed fixes fitting those waves to engine v2's data on 7 December
  (d54dca2), not uploaded; the preview folder also holds uncommitted data files (`data/data.js`, `data/expected.json`,
  `build/dist-names.json`) and the main folder's `public/data` is gemini's engine v2 build (the copy before it,
  `public/data.before-engine-v2`). Nothing of the preview is rebuilt on November: which source and data is the user's call.

## In progress (claude and gemini)

- **PR 3, batch 4: merged (#215, 10 December, on the user's word).** 269 rows; trailing-12-month passenger vehicles with no row
  1,420 to 1,040 (October register), all time 12.70% to 7.90%. #212 closed (superseded). #197 to #211 merged 2 and 3 December.
- **Industry analysis (private, outside the repository) rebuilt on November** (10 December): `main` at 361efec on the register as
  pulled that day (snapshot 2026-11, 5,933,525 rows, pulled into the `nzta-batch4` worktree's `data/raw` with nothing built or
  committed); a full edition (35 pages) and a brand-list edition (22 pages), sent to the user. Its README records the steps.
- **gemini, `gemini/engine-and-first-read` (#213) and `gemini/engine-and-classification-v2` (#214, D-192), open, green:** the
  pipeline engine (`pipeline/*.py`), `config/{pipeline,dimensions}.json`, `data/reference/{section_map,section_segment_map,
  published_figures,model_registry}.csv`, the golden contract, `docs/{CUBE_SCHEMA,VEHICLE_CLASSES}.md`. Claude does not touch these.
- **The MIA comparison (outside the repository, internal, never published):** the user's MIA Common Segmentation workbook for
  September 2026 and its Report Builder export are in the scratch folder on F: (`mia-common-seg-202609`, `mia-report-builder`),
  with `FINDINGS.md`. Same source (the register); totals within 0.05%; fuel equal code by code; 97-98% of new vehicles in the
  same class by nameplate (94.7% over 2021-2025, most of the rest the MIA's unsegmented trucks). The MIA segments by variant and
  list price, has no motor caravan class, an "Other" of unsegmented models, Government and Lease buyers, and changed its bus split
  in 2026. Its classes are never a source (a test refuses VFACTS); they only list nameplates to read on makers' pages.
- **Industry reports (outside the repository, the user's: private, surfaced only in chat):** rebuilt 3 December on `main`'s rules,
  year to date October 2026 and September 2026 (26 pages each, `out/` in `industry-report`, sent to the user). `industry-report` and
  `mia-industry-analysis-sep26` in the scratch folder on F:, each with a README.
- **Preview features parked** (the steering review): the map's makeup view, rare brands named, brand logos.
- Worktrees: as listed in `CHECKPOINT.md` housekeeping, plus `nzta-first-read`, `nzta-class-rulings` and `nzta-batch4`.

## Raw files on this computer (gitignored)

- The October pull and `data/raw/2026-08/` in the main folder, the November pull (10 December) in the `nzta-batch4` worktree, the
  dashboard exports and Stats NZ's series; none holds `VIN11` or `POSTCODE`. `public/data`: see the preview above.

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

- **#214 (gemini, unmerged) against the records:** its `section_map.csv` makes every passenger-registered vehicle Passenger,
  where D-190 (the user's ruling of 2 December) makes a passenger-registered ute Commercial and D-192's own text says Commercial;
  its `section_segment_map.csv` adds a six-seat people-mover rule, the seat bound the user parked on 2 December (D-184). D-192
  also expands the first-read grain "before November freezes", but November froze on 3 December with the old grain.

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
