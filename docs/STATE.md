# State

Last updated by claude on 2026-12-02 (#197 and #198 merged on the user's word; classification batch 2, used imports, on `claude/classify-batch-2`)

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
- **The stakeholder preview** (D-164) is built outside the repository: vcore.co.nz (unchanged since D-174) and a
  development copy (D-166), open, not for search results. The development copy is ahead, waiting for "promote":
  Brands by area, the use card, the sections and one Vehicles control (1 December), the cross table (2 December). Its
  data is the 28 November export for every table but the buyer table: a refresh only carried NZTA's restatement of
  October (about 45 fewer new vehicles), which moved October away from vstat and the MIA, so it was not uploaded.

## In progress (all claude; nothing by gemini)

- **Merged 2 December on the user's word: #197 `claude/buyer-by-segment`, D-182** (the user, 2 December: "build the functionality to make tables like
  these in the canvas area", with the MIA's "new vehicle sales by buyer type" table): the narrow `buyer` table of
  New registrations gains `section` and `section_segment` (config only; a test that each counts as the wide table
  does and none is missing). On a dry run of the 2026-10 pull only that table (82,454 to 89,362 rows, 177,167 to
  217,083 bytes) and three manifest lines change. One review (opus): nothing to fix; its doc points are fixed.
  Once a cube from this config is published, the site in `src/` answers buyer type with a section or segment
  condition with no code change (`factTableFor`). #196 (notes) is merged into this branch.
- **The preview's cross table (development copy, 2 December):** a Cross table view on cards (a field down the side, a
  second inside each value with subtotals, a total row; year to date, calendar years or 12 months to, each year); buyer
  type and Market type counted on the buyer table from its sections (`build/market_type_by_section.csv`), so one card is
  the MIA's table. Only the buyer table comes from the newer build (`build/splice_buyer.py`, from the worktree
  `nzta-wt-buyer`: keep it until the preview is rebuilt), so October stays as first published. Checks: verify 53,384,
  interact 1,007, probe 52, live 20, all passing; axe clean. Backups end `.2026-12-02.bak` or `.2026-12-02b.bak`.
- **Merged 2 December: #198 `claude/classify-batch-1`, classification batch 1 (the user's go, 2 December):** 94 rows in `passenger_segment.csv` for
  the largest new nameplates with none (1 high, 1 medium, 92 low: makers' NZ sites refused automated reads and the Wayback
  Machine could not be reached, so most rows carry the documented low basis). Unknown new passenger vehicles 2021 to 2026 fall
  from about 4.8% to 0.18% (0.10% to 0.34% a year); the dry run changes only the segment column, every total equal. One review
  (opus): nothing must be fixed; BMW 8 Series moved to Passenger car and four notes rewritten. Left Unknown on purpose: Jeep
  Gladiator (a passenger-registered ute; no ute has a row), KGM KR23 (not identified), makes not matched (`None`). The branch
  merges #197's branch. The preview's YTD September against the MIA: cars 20,213/20,682 (2021), 10,548/11,240 (2025); SUVs
  62,814/63,029 and 59,907/59,215. The preview was built before the 8 Series fix (26 vehicles still Sports there).
- **`claude/classify-batch-2`, batch 2 (used imports):** 71,026 of 610,480 used-import passenger vehicles 2021 to 2026 have
  no row (11.6%); the top 200 nameplates cover 64,868. Two Sonnet researchers draft rows from the Japanese makers' own
  catalogues; every row is checked before commit.
- **The Monthly build** has no run since 30 November: the first slot of #195's schedule (06:17 UTC on 1 December) did not
  fire. GitHub has run this workflow 9 to 13 hours late before; if 2 December's slot is missing too, look at the workflow.
- **Next in the preview, not started:** the map's makeup view, with two more postcode tables; rare brands named
  in place of "Other makes"; brand logos. The preview's `test/artifact.mjs` looks for the old Motorcycles tab
  and plant 40 of `review/round3/brand-areas-plant.mjs` no longer applies.
- Worktrees: `nzta-lane-a`, `-b`, `-c` on `main`, clean; not on `main`: `nzta-screens` (drafts, **uncommitted**,
  D-102), `nzta-segments` (D-103), `nzta-notes`, `nzta-wt-buyer` (above).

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
- `README.md` and `docs/playbooks/run-checks.md` are stale (the canvas's charts; the test counts).
- `docs/brief/MASTER_BRIEF.md` knows no canvas; the order wins. `docs/DATA_MAP.md` lists ten disagreements.

## Blocked or waiting on the user

"Promote" for the development copy's build; whether Cloudflare's Web Analytics stays on the development copy;
what the experts say; lane B's questions (D-167); D-158's questions; the NZTA email; the Existing fleet licence
line. Deleting the development copy's two oldest uploads was refused by the permission check on 2 December.

## How to run

`AGENTS.md` §Commands. `python -m pipeline run --check-only` says whether a month is due, without pulling;
`node scripts/decisions-index.mjs --check` checks the decision indexes. A merge into `main` needs the user's word in the
session and `Checks` passed on the newest commit; never during a Monthly build. A cube is published only from a Monthly
build on `main` (D-158). NZTA's sites are read only from files the user supplies.
