# State

Last updated by claude on 2026-12-02 (#197 to #203 merged; the development copy rebuilt with the Carnival, Arcfox and the Polestar 4 split)

A snapshot of now. History is in git and the decision records (`docs/DECISIONS.md` lists them by number,
`docs/DECISIONS_BY_TOPIC.md` by topic); the queue and the Lanes table are in `docs/CHECKPOINT.md`. The
direction: `docs/brief/UI_DIRECTION.md` (2026-11-27, with the user's words of 30 November) over `WORK_ORDER.md`.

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
  NZTA's restated figure (45 fewer new vehicles than first published: the store with the gross vehicle mass is the restated one),
  so 14 checks pinned to October as first published fail: verify 3 of 55,144, interact 9 of 991, live 2 of 20. Nothing else
  failed. The preview's data before it: `data/data.js.2026-12-02c.bak`; what the development copy serves: `dist-dev`.

## In progress (all claude; nothing by gemini)

- **Merged 2 December on the user's word:** #197 (D-182, buyer type by section and segment in the narrow `buyer` table), #198
  (classification batch 1: Unknown new passenger vehicles 2021-2026 about 4.8% to 0.18%) and #199 (batch 2: used imports 11.63% to
  1.34%). Left Unknown on purpose: Jeep Gladiator (a passenger-registered ute), KGM KR23. The preview's cross table (Cross table
  view, the MIA's buyer table on one card) is promoted with them; the buyer table comes from `nzta-wt-buyer` until the next rebuild.
- **Merged 2 December on the user's word ("do the merges"), from the MIA comparison, after one review (opus) and its re-check:**
  #201: the Kia Carnival is a People mover (Kia NZ: "our flagship MPV", "8 seats"); the rule written
  down in `VEHICLE_CLASSES.md` (seats separate a people mover from a car only; a model's own page outweighs a menu heading); the
  make ARCFOX (BAIC Group) and the T1 as an SUV. #202 (D-183): a nameplate row may be bounded
  by NZTA body type (`match_body_types`), and the Polestar 4 is two rows, HATCHBACK coupe a Passenger car, STATION WAGON an SUV.
  The MIA classes the 2024-2025 Polestar 4s (all hatchbacks) SUV Large; the user confirmed the two variants. Notes #200 and #203 merged too.
- **The MIA comparison (outside the repository, internal, never published):** the user's MIA Common Segmentation workbook for
  September 2026 and its Report Builder export are in the scratch folder on F: (`mia-common-seg-202609`, `mia-report-builder`),
  with `FINDINGS.md`. Same source (the register); totals within 0.05%; fuel equal code by code; 97-98% of new vehicles in the
  same class by nameplate (94.7% over 2021-2025, most of the rest the MIA's unsegmented trucks). The MIA segments by variant and
  list price, has no motor caravan class, an "Other" of unsegmented models, Government and Lease buyers, and changed its bus split
  in 2026. Its classes are never a source (a test refuses VFACTS); they only list nameplates to read on makers' pages.
- **Industry reports (outside the repository, the user's: private, surfaced only in chat):** a vcore version of the MIA's
  Industry Analysis, YTD September 2026, 26 A4 pages, rebuilt on `main`'s rules after the merges (`industry-report`, with a README
  and `out/DIFFERENCES-2026-12-02.md`), and the MIA's own September 2026 edition from the workbook (`mia-industry-analysis-sep26`).
  Also `industry-report/out/vcore-classifications-2026-12-02.md`: every make and model (1,126 new, 2,372 used, 2021 to October 2026)
  with section, class and the list's evidence, made for Gemini to verify independently (NZTA data only, no MIA figures).
- **The Monthly build** has no run since 30 November: the first slot of #195's schedule (06:17 UTC on 1 December) did not
  fire. GitHub has run this workflow 9 to 13 hours late before; if 2 December's slot is missing too, look at the workflow.
- **Next in the preview, not started:** the map's makeup view, with two more postcode tables; rare brands named
  in place of "Other makes"; brand logos. The preview's `test/artifact.mjs` looks for the old Motorcycles tab
  and plant 40 of `review/round3/brand-areas-plant.mjs` no longer applies.
- Worktrees: `nzta-lane-a`, `-b`, `-c` on `main`, clean; not on `main`: `nzta-screens` (drafts, **uncommitted**,
  D-102), `nzta-segments` (D-103), `nzta-notes`, `nzta-wt-buyer` (above), `nzta-body-bound` (`claude/segment-body-bound`).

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

## Blocked or waiting on the user

Whether Cloudflare's Web Analytics stays on the development copy;
what the experts say; lane B's questions (D-167); D-158's questions; the NZTA email; the Existing fleet licence
line. Deleting the development copy's two oldest uploads was refused by the permission check on 2 December.

## How to run

`AGENTS.md` §Commands. `python -m pipeline run --check-only` says whether a month is due, without pulling;
`node scripts/decisions-index.mjs --check` checks the decision indexes. A merge into `main` needs the user's word in the
session and `Checks` passed on the newest commit; never during a Monthly build. A cube is published only from a Monthly
build on `main` (D-158). NZTA's sites are read only from files the user supplies.
