# State

Last updated by claude on 2026-12-02 (`claude/buyer-by-segment`, D-182, its pull request open: buyer type crossed with section and segment; the cross table on the preview's development copy)

A snapshot of now. History is in git and the decision records (`docs/DECISIONS.md` lists them by number,
`docs/DECISIONS_BY_TOPIC.md` by topic); the queue and the Lanes table are in `docs/CHECKPOINT.md`. The
direction: `docs/brief/UI_DIRECTION.md` (2026-11-27, with the user's words of 30 November) over `WORK_ORDER.md`.

## Live now

- **The pipeline** runs on `main` in GitHub Actions, tried every day (D-064; from the 1st to the 20th with a check first once `claude/monthly-check-window` merges, D-181). The last build is the forced
  run of 26 November 03:51 UTC, which rebuilt snapshot 2026-10 (release `cube-2026-10`) after #167. The
  private archive (`nickholttt/nzta-register-archive`) holds one release, `snapshot-2026-10`, untouched.
- **Datasets**: `registrations_surviving` (five vehicle types, D-157: 4,615,306 vehicles); `fleet`;
  `new_registrations` (first registrations from January 2021, new and used, D-158); `registrations_cars_long_run`.
- **Buyer type is published** (#167, D-159) on `new_registrations`: a slice, a pair with new or used, a narrow
  fact table with brand and model. The store drops the district beside it.
- **The accuracy guard** (D-149 to D-153): every build sets 389 published figures beside ours; a figure
  past its tolerance warns, and the hard limits stop the build. The rebuilt October: 388 pass, 1 warns.
- **Market type is built on `main`** (#173, D-161) for the register datasets; the cube gains it at the next build.
- **The site's code is on `main`; nothing is deployed** (`CLOUDFLARE_PAGES_PROJECT` is unset). Pages:
  Explore, Canvas, Method, Caveats, About (a draft), Feedback, Differences, a not-found page, and script-free
  pages for 64 brands, 265 models and 6 powertrains. The canvas is the only builder (#132); it reads the
  narrow fact tables (#172), and its first chart is held to 3.0 s on the phone profile (D-156).

## Current step

The user's direction of 27 November (`docs/brief/UI_DIRECTION.md`): the site built so far is the engine's proof
and is not published; vcore.co.nz gets a new UI in which every page is a canvas the visitor can re-ask (D-162,
D-163). Re-scoped the same day (D-164): first a working preview for the user and a few automotive experts, with
two standing rules that still hold: set and forget; every brand apart, as NZTA registers it.

**The user's rules of 30 November (D-176), now in `CLAUDE.md`:** the site is divided into New vehicles
(passenger, commercial), Used imports (passenger, commercial) and Other vehicle types; a place chosen on a map
shows the makeup of what was registered there, for a region, a district, a postcode or chosen postcodes; no
count is left out for being small. None of the three is built yet. Lane F's rebuild in `src/` waits.

## In progress (all claude; nothing by gemini)

- **`claude/buyer-by-segment`, D-182 (2 December, the user's ask for tables like the MIA's "new vehicle sales by buyer type" on the canvas):** the narrow `buyer` table of New registrations gains `section` and `section_segment` (config only; a test that each counts as the wide table does and that none is missing). On a dry run of the 2026-10 pull only that table and three manifest lines change (82,454 to 89,362 rows, 177,167 to 217,083 bytes). One review (opus): nothing to fix; its doc points are fixed. Once a cube from this config is published, the site in `src/` answers buyer type with a section or segment condition with no code change (`factTableFor`). **The preview (development copy, uploaded 2 December):** a Cross table view on cards (a field down the side, an optional second inside each value with subtotals, a total row; columns year to date, calendar years or 12 months to, each year); buyer type counted for light commercial and heavy from the buyer table's sections; Market type on the buyer table too, from section and segment by `build/market_type_by_section.csv`, so one card of Market type with buyer type inside is the MIA's table (the engine answers from the first table holding every field named); so the Buyers page is no longer greyed under Commercial and a buyer card on a light page counts light vehicles, with a caption. Only the buyer table comes from the newer build (`build/splice_buyer.py`, store of 5a983a6), so October's headline figures stay as first published; that table differs from the rest by 1 to 5 vehicles a month and 57 in October 2026. Checks after Market type was added: verify 53,384 (0 failed), interact 1,007 (0), axe 284 scans clean, `probe/cross_table.mjs` 52 (0, also on the development copy), live 20 (0; a first run seconds after the upload crashed, a second passed). YTD September 2025 new vehicles of every class: 100,589 against the MIA's 100,796; SUV 59,761 against 59,215. Backups of each changed preview file end `.2026-12-02.bak`. The dry run's detached worktree `nzta-wt-buyer` beside the repository holds the 5a983a6 store as an uncommitted change: remove it once the preview no longer needs its build. The two oldest development-copy uploads were not deleted (the permission check refused it).
- **Merged on 30 November:** #186, the maker's page read for 41 passenger nameplates in `passenger_segment.csv` (the XPENG L03 becomes an SUV). No pull request is open but #187 (these notes).
- **D-177, merged in #184 on 30 November (the cube gains it at the next build):** the user's word "build it if you are confident and its reversable". Sections per vehicle (Passenger, Commercial up to 3,500 kg, Heavy, Other) from register fields only, which reproduces vstat's October section totals to within 8 vehicles; segments within them (car, SUV, people mover, sports from `passenger_segment.csv`; ute, van, bus, motor caravan, truck from body). Additive: Market type is untouched. The private review tables behind it (our classes, vstat's, the VFACTS check, kept private on the user's word) are in the preview folder's `review/classes/`.

- **The stakeholder preview** (D-164) is built outside the repository. vcore.co.nz shows it from a Cloudflare Pages project of its own; a second project is the development copy (D-166). Open to anyone; every response says it is not for search results. Nothing in `src/` or the pipeline changed for it.
- **On vcore.co.nz (unchanged since the user's "promote when stage 2 finishes", D-174):** the rebuilt controls; Areas with maps by one place at a time, a page for each area and a market-area box; "How this is counted" with the vehicles that have no postcode; brand figures on each area's page, a comparison of up to four brands in an area, and one brand against another on the map.
- **On the development copy only, waiting for the user's "promote":** a brand shown with its true figure when All is chosen; a card of the use recorded on a district's or region's vehicles; the sentence about a fleet's owner removed; and the page **Brands by area**: a grid of areas against the country's largest brands, each cell the brand's share there less its share of the country, with a view for one area and one for one brand. Since 1 December also the **refined sections and controls** (D-176 in vcore's own look, after the user rejected a side-menu mock): the pills New vehicles, Used imports, Other vehicle types; one Vehicles control (Passenger and commercial, Passenger, Commercial) in place of the Class filter and the New/Used/All tiles; a one-line scope; rare filter fields behind "More fields"; buyer type paused unless Passenger is chosen; a Motorcycles question by buyer type now refused (it gave the whole dashboard's figure). Its checks on 1 December: the ten suites that cover it pass, no figure changed on 22 page states (742 rows), and 100 live checks on the development copy pass.
- Its checks on 30 November: 34 suites on a fresh build, every one passing; an independent recount of Brands by area from the data file (22,234 figures, none differ); 122 live checks on the development copy. Each Pages project holds its newest two uploads.
- **Next in the preview, not started:** the map's makeup view, with two more postcode tables; rare brands named in place of "Other makes"; brand logos. The preview's area figures are built under the `whole` rule (the build's default since 30 November).
- **Merged on 1 December (#192):** the user asked (1 December) for makers' pages to be read in their own browser. Read: Mercedes-Benz (and its V-Class), BMW, MINI, Audi, Volvo, Peugeot, Ford (Everest), Honda, Tesla, MG. 39 rows of `passenger_segment.csv` go to high confidence with the page's words as basis (after review: rows whose vehicles are mostly used imports stay medium); one class changed, the MINI Convertible to Sports. A re-run of `scripts/vin_series.py` then qualified 15 more rows (64 variant names after review), vetted by hand.
- **Merged on 1 December on the user's word:** #188 the dashboard export by saved script (D-179); #189 (squash) the store retaken by that script with the exact gross vehicle mass, January 2021 to October 2026 (D-180), so New registrations gain section and segment at the next build (October new Commercial 2,800, the dashboard's; used Commercial 374 and Heavy 64, vstat's; Unknown passenger segment 1.1% new, 8.4% used); #190 (squash) `scripts/vin_series.py`, which reads the private register file with `VIN11` and proposes a passenger segment for variant names from classified siblings in the maker's VIN series, and 26 rows from it. The build never reads `VIN11`. VIN series keys from a first commit stay in #190's history: the user, 1 December, "leave the vin, nzta published it and didnt release any identifiable material". November 2026's store month is exported and kept in gitignored `data/raw/nzta-dashboard/2026-11/script-2026-12-01/` (27,206 vehicles), and supplied to the store on `claude/store-2026-11` (equal to the engine's total; no earlier month moved), to merge before the register's November build. Moved inside tolerance by #189: the MIA's October new passenger 11,833 against our 11,779 (-0.46%, tolerance 1%).
- **NZTA's dashboard, checked read-only on 1 December** (a Claude session in the user's browser; nothing exported): its GVM group splits at 3,500 kg on the same rows as owner type, so light and heavy, and buyers for light commercial, can come from one source. October 2026 new: light commercial 2,800 (ours from the register 2,805), heavy 479 (ours 480); light commercial buyers Company 2,210, Individual 510, Other 80. It now holds January 2021 to November 2026. The user said yes to a saved export script run with them present (CHECKPOINT, "Next, first"); nothing is built yet.
- **Why the dashboard is below the MIA** (D-164, D-167): a month is largest when first read; October 2026 as first read is 15,117 against the MIA's 15,118.
- Worktrees: `nzta-lane-a`, `-b`, `-c` on `main`, clean; not on `main`: `nzta-screens` (drafts, **uncommitted**, D-102), `nzta-segments` (D-103), `nzta-notes`.
- Private, on the computer: the preview and its reviews; the dive (D-167); the UI proposal; the vstat study; the location plan; and, since 30 November, a notes vault on how things are built (36 pages from 16 of the project's documents, each statement traced to its source).

## Raw files on this computer (gitignored)

- `data/raw/2026-08/`, `data/raw/2026-10/20261113T045017Z` (5,926,990 rows, 36 fields), the dashboard exports and Stats NZ's series; none holds `VIN11` or `POSTCODE`. The main folder's `public/data` is the release `cube-2026-10` as rebuilt on 26 November (with buyer type).
- `data/raw/geo/`: two map sources no build reads yet. The dashboard history's yearly totals are with the exports.
- `data/staging/build` is a dry run of the October pull made on 27 November (exit 0), with Market type on the register datasets. It was not copied over `public/data`; the preview reads Market type from it (D-164).

## Known issues

1. A link that reads the fact table is bound by its data (6.5 s first chart). No link draws a map today.
2. A page left open across a monthly refresh draws new figures under the old snapshot date.
3. `/method`, `/caveats` and `/differences` are hand-written and fall behind at each refresh. Nothing checks a `restated_from` figure (D-153). The site's tests that read built data are skipped in `Checks`.
4. Not tested: Safari, a real screen reader, a browser without `:has()`. A chosen period is not kept in the address. The latest month's powertrain table at 12 months is 11 px too wide at 390 px, with a cue (#171).
5. The canvas has no year to date and no "New entry"; a buyer-type chart does not say it counts new vehicles.
6. With #173, a chart of SUV or Passenger over many years shows the nameplate list's coverage too (D-161).
7. What D-164 found is answered in the preview only: the published data still counts light and heavy together, splits Haval, Ora and Tank out of GWM (D-165), records Honda CR-V two ways, hides 36 of October's new vehicles under an unmatched make and has no MIA powertrain grouping. `new_registrations` is a hand export (D-167).
8. NZTA's licence reads two ways: the data page says CC BY 4.0, the site's terms say personal use under CC BY-NC 4.0. Held for the NZTA email, which waits until the figures are proven (the user, 1 December).

## Where docs and code disagree (noted, not changed)

- **Small counts (D-176):** `CLAUDE.md` says no count is left out for being small. The pipeline still hides counts under 10 on the owner's region and on Current use (D-127, D-135), and `docs/DATA_MAP.md` and `docs/CUBE_SCHEMA.md` describe that code truly. The code changes in a pull request of its own.
- `README.md` (status of 15 November) still gives the canvas one chart, and `docs/playbooks/run-checks.md` expects 38 pipeline tests in about 3 minutes where `AGENTS.md` records 1,267 in 27 minutes: both are stale.
- `docs/brief/MASTER_BRIEF.md` knows no canvas; the order wins. `docs/DATA_MAP.md` lists ten disagreements, fixed as each field is touched. The stub dataset `ownership_changes` says "vehicles"; it counts changes. D-144, D-159 and D-160 say the site does not read the narrow tables: true when written; #172 reads them.

## Blocked or waiting on the user

Waiting on the user (CHECKPOINT): "promote" for the development copy's build; whether Cloudflare's Web Analytics stays on the development copy (it adds a script there; vcore.co.nz has none); what the experts
say; lane B's questions (D-167); D-158's questions; the NZTA email; the Existing fleet licence line.
`www.vcore.co.nz` still showed the registrar's parking page on 28 November.

## How to run

`AGENTS.md` §Commands has the verified commands. On 2026-11-26: the site's tests on #172's branch, with
the site built on the rebuilt cube, 933 passed; the pipeline suite on #173's branch, 3,618 passed.
`node scripts/decisions-index.mjs --check` says whether the decision indexes and the records agree.

- Claude Code refuses a merge into `main` without the user's word in that session's own messages. It is asked for, never worked around. Before a merge, wait for `Checks` on the newest commit in a command of its own; never merge during a Monthly build. Before a high-risk pull request, run every test that builds a cube.
- A cube is published only from a Monthly build on `main` (D-158). A forced build of the month already built needs no asking only after the counts in `data/supplied/` changed on `main` (D-120).
- NZTA's sites block automated readers: they are read only from files the user supplies.
