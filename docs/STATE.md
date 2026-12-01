# State

Last updated by claude on 2026-12-02 (#193 to #195 merged; #197 open: buyer type crossed with section and segment, D-182; the cross table on the preview's development copy)

A snapshot of now. History is in git and the decision records (`docs/DECISIONS.md` lists them by number,
`docs/DECISIONS_BY_TOPIC.md` by topic); the queue and the Lanes table are in `docs/CHECKPOINT.md`. The
direction: `docs/brief/UI_DIRECTION.md` (2026-11-27, with the user's words of 30 November) over `WORK_ORDER.md`.

## Live now

- **The pipeline** runs on `main` in GitHub Actions, tried on the 1st to the 20th of each month (D-181, #195: a
  check first; the tests and the build run only when a month is due). The last build is the forced run of
  26 November 03:51 UTC, which rebuilt snapshot 2026-10 (release `cube-2026-10`). On 2 December the source was
  still at snapshot 2026-10-31 (a local `pipeline run --check-only`: nothing to do). The private archive
  (`nickholttt/nzta-register-archive`) holds one release, `snapshot-2026-10`.
- **Datasets**: `registrations_surviving` (five vehicle types, D-157); `fleet`; `new_registrations` (first
  registrations from January 2021, new and used, D-158); `registrations_cars_long_run`.
- **The dashboard store** holds January 2021 to November 2026 with the gross vehicle mass (D-180, #189) and
  November 2026 (#194, 27,206 vehicles). November waits for the register's November build: a store month ahead of
  the register aborts a build.
- **Buyer type is published** (#167, D-159) on `new_registrations`: a slice, a pair with new or used, a narrow
  fact table. **Section and segment** (D-177, D-180) are built for `new_registrations`; the cube gains them at the
  next build.
- **The accuracy guard** (D-149 to D-153): every build sets 389 published figures beside ours.
- **The site's code is on `main`; nothing in `src/` is deployed.** The canvas is the only builder (#132) and reads
  the narrow fact tables (#172).
- **The stakeholder preview** (D-164) is built outside the repository. vcore.co.nz shows it from a Cloudflare
  Pages project of its own; a second project is the development copy (D-166). Open to anyone; not for search
  results. vcore.co.nz is unchanged since D-174's promote.
- **The development copy is ahead of vcore.co.nz, waiting for the user's "promote":** a brand's true figure under
  All; the use card; Brands by area; the sections New vehicles, Used imports, Other vehicle types with one Vehicles
  control (1 December); and, since 2 December, the **cross table** (below). Its data is the 28 November export
  for every table but the buyer table: a refresh would only have carried NZTA's restatement of October (about 45
  fewer new vehicles, 30 of them BYD Atto 2), which moved October away from vstat and the MIA, so it was not
  uploaded. The refreshed export is kept beside the data as `data.js.2026-12-01-refresh`.

## In progress (all claude; nothing by gemini)

- **#197 `claude/buyer-by-segment`, D-182** (the user, 2 December: "build the functionality to make tables like
  these in the canvas area", with the MIA's "new vehicle sales by buyer type" table): the narrow `buyer` table of
  New registrations gains `section` and `section_segment` (config only; a test that each counts as the wide table
  does and none is missing). On a dry run of the 2026-10 pull only that table (82,454 to 89,362 rows, 177,167 to
  217,083 bytes) and three manifest lines change. One review (opus): nothing to fix; its doc points are fixed.
  Once a cube from this config is published, the site in `src/` answers buyer type with a section or segment
  condition with no code change (`factTableFor`). #196 (notes) is merged into this branch.
- **The preview's cross table (development copy, 2 December):**
  - a Cross table view on cards: a field down the side, an optional second inside each value with subtotals, a
    total row; columns year to date, calendar years or 12 months to, each year; long lists fold after 12 rows;
    the CSV holds every row; buyer types read Private, Business, Rental, Other;
  - buyer type counted for light commercial and heavy from the buyer table's own sections (the Buyers page opens
    under Commercial; a buyer card on a light page counts light vehicles and says where they are counted);
  - Market type on the buyer table too, from section and segment by `build/market_type_by_section.csv`, so one
    card (Market type, Buyer type inside) is the MIA's table; the engine answers from the first table that holds
    every field named;
  - only the buyer table comes from the newer build (`build/splice_buyer.py`, the store of 5a983a6), so October's
    headline figures stay as first published; that table differs from the rest by 1 to 5 vehicles a month and
    57 in October 2026;
  - checks: verify 53,384 (0 failed), interact 1,007 (0), axe 284 scans clean, `probe/cross_table.mjs` 52 (0,
    also on the development copy), live 20 (0). YTD September 2025 new vehicles of every class: 100,589 against
    the MIA's 100,796; SUVs 59,761 against 59,215;
  - backups of each changed preview file end `.2026-12-02.bak` or `.2026-12-02b.bak`. The dry run's detached
    worktree `nzta-wt-buyer` beside the repository holds the 5a983a6 store as an uncommitted change and the build
    the splice reads: keep it until the preview is rebuilt from a published cube.
- **"Car or SUV, not yet told apart"** (measured 2 December, a rough name match of the store against
  `passenger_segment.csv`): new vehicles, 206 nameplates and about 41,700 vehicles 2021 to 2026, the top 100
  covering 99% (418 vehicles in 2025, 11,085 in 2021); used imports, 1,623 nameplates and about 80,600 vehicles,
  the top 100 covering 80%. The user's go of 2 December: batch 1, the top 100 new nameplates (CHECKPOINT).
- **Next in the preview, not started:** the map's makeup view, with two more postcode tables; rare brands named
  in place of "Other makes"; brand logos. The preview's `test/artifact.mjs` looks for the old Motorcycles tab
  and plant 40 of `review/round3/brand-areas-plant.mjs` no longer applies.
- Worktrees: `nzta-lane-a`, `-b`, `-c` on `main`, clean; not on `main`: `nzta-screens` (drafts, **uncommitted**,
  D-102), `nzta-segments` (D-103), `nzta-notes`, `nzta-wt-buyer` (above).

## Raw files on this computer (gitignored)

- `data/raw/2026-08/`, `data/raw/2026-10/20261113T045017Z` (5,926,990 rows, 36 fields), the dashboard exports
  (November 2026's in `data/raw/nzta-dashboard/2026-11/script-2026-12-01/`) and Stats NZ's series; none holds
  `VIN11` or `POSTCODE`.
- The main folder's `public/data` and `data/staging/build` hold the dry run of 1 December (made at f3f5ed4, the
  store of 5a983a6); the copies before it are `public/data.previous` and `data/staging/build.previous`.

## Known issues

1. A link that reads the fact table is bound by its data (6.5 s first chart). No link draws a map today.
2. A page left open across a monthly refresh draws new figures under the old snapshot date.
3. `/method`, `/caveats` and `/differences` are hand-written and fall behind at each refresh. Nothing checks a
   `restated_from` figure (D-153). The site's tests that read built data are skipped in `Checks`.
4. Not tested: Safari, a real screen reader, a browser without `:has()`. A chosen period is not kept in the
   address. The latest month's powertrain table at 12 months is 11 px too wide at 390 px, with a cue (#171).
5. The canvas in `src/` has no year to date and no "New entry"; a buyer-type chart does not say it counts new vehicles.
6. A chart of SUV or Passenger over many years shows the nameplate list's coverage too (D-161): up to 8,871 new
   passenger vehicles a year are "not yet told apart" before 2024.
7. What D-164 found is answered in the preview only: the published data still counts light and heavy together,
   splits Haval, Ora and Tank out of GWM (D-165), records Honda CR-V two ways and has no MIA powertrain grouping.
8. A month loses vehicles after it is first read (October 2026 lost about 45 by 1 December). Lane B item 1 (the
   month as first read, frozen) is what stops a restatement moving published figures.
9. NZTA's licence reads two ways: the data page says CC BY 4.0, the site's terms say personal use under
   CC BY-NC 4.0. Held for the NZTA email, which waits until the figures are proven (the user, 1 December).
10. The MIA's Gov't and Lease buyer columns cannot be made: NZTA records no government owner type (Other holds
    them) and a leased vehicle is registered to its leasing company (Business). D-182.

## Where docs and code disagree (noted, not changed)

- **Small counts (D-176):** `CLAUDE.md` says no count is left out for being small. The pipeline still hides counts
  under 10 on the owner's region and on Current use (D-127, D-135), and `docs/DATA_MAP.md` and
  `docs/CUBE_SCHEMA.md` describe that code truly. The code changes in a pull request of its own.
- `README.md` (status of 15 November) still gives the canvas one chart, and `docs/playbooks/run-checks.md` expects
  38 pipeline tests in about 3 minutes where `AGENTS.md` records 1,267 in 27 minutes: both are stale.
- `docs/brief/MASTER_BRIEF.md` knows no canvas; the order wins. `docs/DATA_MAP.md` lists ten disagreements, fixed
  as each field is touched. The stub dataset `ownership_changes` says "vehicles"; it counts changes.

## Blocked or waiting on the user

"Promote" for the development copy's build; whether Cloudflare's Web Analytics stays on the development copy;
what the experts say; lane B's questions (D-167); D-158's questions; the NZTA email; the Existing fleet licence
line. Deleting the development copy's two oldest uploads was refused by the permission check on 2 December.

## How to run

`AGENTS.md` §Commands has the verified commands. `node scripts/decisions-index.mjs --check` says whether the
decision indexes and the records agree. `python -m pipeline run --check-only` says whether a month is due,
without pulling.

- Claude Code refuses a merge into `main` without the user's word in that session's own messages. It is asked
  for, never worked around. Before a merge, wait for `Checks` on the newest commit in a command of its own; never
  merge during a Monthly build. Before a high-risk pull request, run every test that builds a cube.
- A cube is published only from a Monthly build on `main` (D-158). A forced build of the month already built
  needs no asking only after the counts in `data/supplied/` changed on `main` (D-120).
- NZTA's sites block automated readers: they are read only from files the user supplies.
