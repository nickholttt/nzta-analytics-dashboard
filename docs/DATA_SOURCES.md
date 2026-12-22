# Data Sources

All NZTA registration data used here is released under **CC BY 4.0**.
Attribution is required in the site footer and in every CSV export.

## A. ArcGIS Feature Service — Motor Vehicle Register (primary)

Point-in-time snapshot of all vehicles currently registered in NZ, updated
monthly and accurate to the end of the previous month. NZTA has
algorithmically cleaned make and model errors.

- **Find the item by searching the portal on every run** (query in
  `config/pipeline.json`); never trust a pinned ID. The item is currently
  `7b4df667d5014f1a93e6050b31d18407`, kept only as a fallback that warns
  loudly. NZTA has republished the register under new items before, and
  the service name is not a date: `MVR_Mar26` held August 2026 data.
- The service exposes a single **table**, not a layer. Resolve its URL
  from the item, then read `.../FeatureServer/0?f=json` for the live field
  list. **Do not hardcode field names from this doc**: they are bound in
  `config/pipeline.json` and asserted against
  `pipeline/expected_schema.json` on every run.
- There is no snapshot-date field. The snapshot is the latest
  first-registration month in the table, capped at the month before the
  fetch.
- Supports `where`, `groupByFieldsForStatistics` + `outStatistics`, and
  `resultType=standard` pages of 32,000 rows. Change detection uses one
  grouped-statistics query. The build pulls rows, only the bound fields,
  in OBJECTID ranges (about 185 requests), because most dimensions need
  several fields from the same row (make with model, segment from three
  fields, fuel consumption stored as text): a grouped query over them would
  be as large as the rows.
- **Refresh timing.** The register refreshes early in the month, on no
  fixed day: the 2026-08 snapshot was last edited on 3 September 2026,
  2026-09 on 6 October and 2026-10 on 9 November. So the workflow asks
  on each of the 1st to the 20th (06:17 UTC; every day until 2026-12-01,
  D-181) and builds within a day of a refresh landing. A day with nothing
  to build takes seconds: the tests run only before a build. Two rules go
  with a run on many days:
  - **Each month is built once.** If NZTA edits the register again after
    its snapshot month was built, the run reports the change on its
    summary page and builds nothing. Rebuilding a month takes a run
    started by hand with `force`. This keeps the first observation of
    every month.
  - **A missed month fails the run.** From the 15th (UTC;
    `schedule.missed_month_alarm_day` in `config/pipeline.json`), a run
    that builds nothing fails, on each run, while the month before is still
    not built, and names it. A skipped run is green, so without this a
    month NZTA never published would pass unseen.

## B. Azure Blob CSVs — full fleet (for the stock cube)

- Container: `nztaopendata.blob.core.windows.net/motorvehicleregister/`
- Split into one CSV per vehicle year from 1990; pre-1990 in a single zip
- A cleaned version and a raw ungroomed version exist. **Use the cleaned
  version.** NZTA only recommends the raw one for specialist use.
- The all-years file takes roughly 20 minutes to download and exceeds
  Excel's row limit. Stream it into DuckDB, never load it in memory.

## C. Stats NZ Transport (TPT) time series — backfill and cross-check

Monthly aggregates of vehicles currently licensed by type and new /
ex-overseas vehicles registered by type, derived from NZTA administrative
data. Small, long history. This is the source of the long-run totals
of true monthly first registrations (build step 1b), including vehicles
since scrapped, which the register snapshot cannot give: cars from 1961.
The name `registrations_flow` now belongs to the dataset built from
NZTA's dashboard (§D, D-084, D-087); the dataset built from this series
is named `registrations_cars_long_run` and counts cars only. Also an
independent sanity check on our own totals.

**Read on Infoshare on 2026-11-13** (`infoshare.stats.govt.nz`, Browse >
Industry sectors > Transport - TPT). Six tables: registrations and vehicles
licensed, each monthly, quarterly and annual.

- **"New and Ex-Oseas Motor Vehicles Registered by Type (Monthly)"**
  (Stats NZ's spelling): file `TPT052601`, table reference `TPT001AA`,
  January 1961 to September 2026, last updated 19 October 2026, footnote
  "Source: NZ Transport Agency". 26 series: cars and station wagons in
  seven engine-size bands and in total, cars previously registered
  overseas, motorcycles, power cycles, tractors, commercial vehicles in ten
  gross-mass bands, buses and coaches in two, and two commercial totals.
  - "New Cars and Station Wagons Total" **includes** the ex-overseas cars,
    and so do the seven engine-size bands (August 2026: they sum to the
    total, 17,297). New cars are the total less "New Cars/Stat'n Wags Prev
    Reg'd Ovrseas".
  - Only the cars total goes back to January 1961. The new and ex-overseas
    split exists **for cars only**, from July 1975. Commercial vehicles
    and motorcycles are not split, and trailers are not in the table.
  - For cars it agrees with the register, which is its own source. August
    2026: 9,138 new and 8,159 ex-overseas cars, against 9,136 `NEW` and
    8,156 `USED` passenger cars/vans in our 2026-08 snapshot. Its
    commercial and motorcycle classes are not yet lined up with NZTA's
    vehicle types (August 2026: 474 "New Motor Cycles" against 452 `NEW`
    motorcycles).
  - It publishes a month about two weeks after NZTA's service has it, on
    the one month observed: September 2026 was in the service by 6 October
    and in the series on 19 October. On 2026-11-13 its latest month was
    September, while the service held October. So the series' newest month is
    usually a month behind the register's (an estimate from that one month).
- **"Motor Vehicles Currently Licensed by Type (Monthly)"**: file
  `TPT053001`, January 1988 to September 2026.
- **Export**: on screen, Excel, CSV, or a saved "Table Query" that the
  "Export direct" page re-runs. A table's address changes with every
  session, so there is no stable download link and no API.
- **Licence**: CC BY 4.0 (`stats.govt.nz/about-us/copyright/`, page updated
  3 May 2021). For adapted content Stats NZ asks for: "This work is based
  on/includes Stats NZ's data which are licensed by Stats NZ for reuse
  under the Creative Commons Attribution 4.0 International licence."
- **Infoshare is being replaced.** Stats NZ plans to move its time series
  to the Aotearoa Data Explorer in 2027, and Infoshare stays the official
  source until then (`stats.govt.nz/tools/we-are-changing-our-data-tools`).
  The Explorer's catalogue (`api.data.stats.govt.nz/rest/dataflow/STATSNZ/all/latest`)
  held 913 dataflows on 2026-11-13 and none is a transport series. Its data
  queries need a subscription key (`portal.apis.stats.govt.nz`).

**What each column means is data**, in `data/reference/statsnz_series.csv`
(a supplied source of kind `series`, `docs/CUBE_SCHEMA.md`). One row for each
of the table's 26 column headers, in the order the table has them: `header`
(verbatim, as Infoshare writes it, including its spelling), `series_id` (the
name everything else uses), `label` (the words a visitor sees), `group` (cars,
motorcycles, power cycles, tractors, commercial, buses), `role`, `total_of`
and `notes`. `role` is `total` where the column is the sum of other columns
(`total_of` lists them, separated by `|`), `subset` where it is already
counted inside another column (the cars previously registered overseas, in the
cars total), and `part` otherwise, which covers a component of a total and a
series that stands alone (motorcycles, power cycles, tractors). Three columns
are totals: the cars total (of the seven engine-size bands), the commercial
total excluding buses (of the ten gross-mass bands) and the commercial total
including buses (of the total excluding buses and the two bus bands). The
headers, the notes and these relations were checked against the 2026-11-14
export.

The user chose on 2026-10-22 to wait for the Data Explorer, and on
2026-11-13 to use the Infoshare series now (`docs/brief/MASTER_BRIEF.md`
§7). D-065 says how, and the user accepted it that day by its option 2
(D-066): the user exports the series from Infoshare by hand each month.
The monthly check
still looks for the series in the Explorer (`docs/playbooks/check-monthly-run.md`).

**How an export is supplied.** From the repository root:

```
.venv/Scripts/python.exe -m pipeline supply statsnz_tpt <export.csv> [--taken YYYY-MM-DD] [--accept-revisions]
```

The file is the CSV Infoshare writes for the table, exported by hand as below. Its name is probably
`TPT052601_<date>_<time>_26.csv` (inferred - confirm: the saved export on file is named `TPT052601.csv`, and was
fetched by a script, so the name Infoshare gives a browser download has not been seen). The command fetches nothing and the Action never runs it. It aborts, writing nothing, unless:

- the title and the 26 column headers are exactly the configured ones (`supplied.statsnz_tpt` in
  `config/pipeline.json` and `data/reference/statsnz_series.csv`), in that order;
- the months parse (`1961M01`), run oldest first, have no gap and none is repeated;
- the month rows run unbroken into the footer: the line after the last month row is the footer's first line
  (`Table information:`), and no later line has the table's 27 fields or begins like a month. A blank line or a
  mistyped month in the middle of the file would otherwise end the rows early and drop every month after it;
- every figure is a whole number or `..`, and a `..` appears only before a series' first month;
- the footer says the table reference is `TPT001AA` and has a "Last updated" line;
- each total equals the sum of its parts in every month from `arithmetic_from` (1998-01 in the config;
  the file of 2026-11-14 has 11 disagreements in 7 distinct months, all earlier: the cars total in 2 months, the
  commercial total excluding buses in 5 and the one including buses in 4. Earlier ones are only warnings);
- a month already in the store gives the same figures. If a figure differs, the command lists
  every changed figure and stops; `--accept-revisions` replaces the month and records the change in the ledger
  (D-065 did not check whether Stats NZ revises: this is how the first revision will be seen);
- the months added join the stored months without a gap.

The store is `data/supplied/statsnz_tpt/`, committed to this repository like the dashboard's (the user, 2026-11-16,
D-097): `series.parquet`, a row for
each month and series that has a figure, and `ledger.json` (`docs/CUBE_SCHEMA.md`, *A source of kind
`series`*). It holds all 26 series. Only the cars total, the cars
previously registered overseas and the seven engine-size bands are built into a dataset,
`registrations_cars_long_run`; commercial vehicles, buses, motorcycles, power cycles and tractors stay in the
store, because Stats NZ's classes are not lined up with NZTA's vehicle types (D-065). Anything that shows
the dataset shows Stats NZ's attribution statement, which the build copies from
`supplied.statsnz_tpt.attribution` into the dataset's block of `manifest.json`. The step-by-step is `docs/playbooks/supply-statsnz-series.md`.

**Where the committed store came from, and its terms.** The one file supplied so far is `TPT052601.csv`: the whole
table, fetched read-only from Infoshare by a script on 14 November 2026 (789 months, 1961-01 to 2026-09, "last
updated 19 October 2026 10:45am"); it was not a browser export. The user will replace it with their own export
later: run `supply` on it as for any month (the store is the whole table every time; unchanged months stay,
a revised figure is refused without `--accept-revisions` and recorded in the ledger when accepted). The ledger's
`files` entry has the file's SHA-256, name, the day it was taken and the "last updated" text. The committed
store and ledger were written from it by `supply` on 16 November 2026: the Parquet file has the same SHA-256 as the
store of 14 November, the ledger differs only by its `source` block. The licence is CC BY 4.0 (the statement in
`supplied.statsnz_tpt.attribution`, which the ledger's `source` block and the dataset's manifest block both carry).
Not checked: whether Stats NZ's terms say anything about scripted access to Infoshare (D-094), or whether the
committed copy of the whole table, including the 21 series no dataset uses, is within what the licence allows
beyond the attribution it asks for (read as CC BY 4.0, which allows reuse; not confirmed with Stats NZ).

**The hand export** (read from Infoshare's pages on 2026-11-14; the clicks were not confirmed in a browser,
so the steps marked "inferred - confirm" are to be checked the first time):

1. Open `https://infoshare.stats.govt.nz/` (the "Browse" tab).
2. Under "Subject categories", click **Industry sectors** (inferred - confirm).
3. Click **Transport - TPT**.
4. Click the table **New and Ex-Oseas Motor Vehicles Registered by Type (Monthly)**, not the
   "(Annual-Dec)" or "(Qrtly-Mar/Jun/Sep/Dec)" tables beside it.
5. Click **Select variables** (inferred - confirm).
6. In the first box ("New Motor Vehicles Registered by Type", Total: 26), click **Select all**.
7. In the "Time" box, click **Select all**.
8. At the bottom right, change "Table on screen" to **Comma delimited (.csv)**.
9. Click **Go** (inferred - confirm the button's caption).
10. The browser saves `TPT052601_<date>_<time>_26.csv` (inferred - confirm the name). Put it in `data/raw/statsnz/<today's date>/` and
    run the command.

## D. Registrations dashboard — exported in the user's browser, never by the pipeline

The source of true first registrations from January 2021 (the user,
2026-11-14, D-084, accepting D-075's option 3). vstat and StatsHub take
first registrations and buyer type from the same dashboard.

- **What it is.** A report builder, "First registration", at
  `qap.nzta.govt.nz`. It holds vehicles "with a date of first ownership
  within the past five years", is updated at the start of each month, and
  is "a snapshot of the data at the end of every month". Past months can
  change, and it includes "a subset of reregistered vehicles" (NZTA's
  page, read from the user's saved copy, D-075). Licence: CC BY 4.0.
- **How it is fetched.** Never by the pipeline and never by an agent
  working in this repository: `nzta.govt.nz` and the dashboard block
  automated readers, and that is not worked around. A Claude session in
  the user's own browser reads the dashboard's data engine and saves a
  CSV, which the user puts in gitignored `data/raw/nzta-dashboard/`:
  `<YYYY-MM>/` for one month, `history/` for the backfill. Each month the
  same export is taken for the newest month.
  Since D-179 the session runs a saved script
  (`scripts/dashboard-export/`, `docs/playbooks/dashboard-export.md`)
  that asks the engine for counts only and checks each month's rows
  against the engine's own total.
- **The file.** A long table: one row per combination, then a `Vehicles`
  count. The history file starts with `Registration month` (text such as
  "Jan 2021"). The thirteen dimensions (twelve until the exact
  `GVM` joined them, D-180): `Body type`, `Country of origin`, `GVM`,
  `Import status`, `Make`, `Model`, `Motive power`, `Owner Type`,
  `Territorial authority`, `Vehicle Status`, `Vehicle type`,
  `Vehicle usage`, `Vehicle year`. `VIN - first 11` and
  `Physical post code` are not taken (D-076).
- **What is held** (measured 2026-11-14, D-084): January 2021 to
  October 2026, 70 months, 991,274 rows, 1,883,786 vehicles. It was taken
  on 14 November 2026 (the user's account). January 2021 is 30,011
  vehicles, of which 2,970 are marked `INACTIVE`. What `Vehicle Status`
  means is defined with the dataset (`docs/METRICS.md`, D-087).
- **The engine cuts an export off at 5,000,000 cells**, so the history
  was taken a year at a time and joined (the user's account).
- **What is kept, and what is not.** `Owner Type` and `Vehicle usage`
  say what kind of owner registered the vehicle, not who or where. On the
  user's direction of 2026-11-25 they are public and shown in full, and the
  committed store keeps them (as `owner_type` and `usage_registered`); the
  data map holds them as the group `kind_of_owner`, which the build keeps
  out of any table with a field that says where the owner lives. The
  repository is public, so the committed store publishes them, by month and
  with the other public fields, and the dimension `buyer_type` of `new_registrations` is built from them (D-159). `Territorial authority`, the owner's district,
  is not kept: `supply` checks that it is in the file and drops it, and
  under the user's rule (2026-11-16, D-096) it could be published only in a
  table of one or two fields with cells under 10 vehicles hidden.
- **How it reaches the cube.** A maintainer adds each file to the store
  with one command, below; the build reads the store and writes the
  dataset `new_registrations` (`docs/CUBE_SCHEMA.md`, *Supplied
  sources*). The store is committed to this repository (the user,
  2026-11-16, D-097), so GitHub's runs build the dataset from the same
  files a local build reads. The raw exports, which carry the owner
  columns, stay in gitignored `data/raw/nzta-dashboard/`.
- **Where the committed store came from.** The one file supplied so far
  is the history export of 2021-01 to 2026-10, taken by the user on
  14 November 2026 and named `nzta-first-registrations-2021-01_to_2026-10.csv`
  (its SHA-256 is the key of the ledger's `files` entry, and the seven totals it
  was checked against are recorded there). The committed store and ledger
  were first written from it by `supply` on 16 November 2026 without the owner
  type and usage, and written again from the same file on 26 November 2026 with
  them (the kind of owner, above), the model kept
  only where a dataset or the wider scope counts the vehicle (below): 395,199 rows,
  1,102,012 bytes of Parquet and a 20,250-byte ledger (306,771 rows and 843,345
  bytes before). Every month's vehicles are as they were, and the seven totals were
  checked again (the earlier ledger's `totals_checked`, as the totals file itself
  was not kept). The earlier ledger had no `replaced` entry, so none was lost.
  The user means to retake the
  history with the vehicle's mass and engine-size groupings and replace the
  file; the steps for that are in the playbook, *Replacing the whole history*.
- **What the committed store keeps of the model.** The model is free
  text for some vehicle types (the model of a trailer or caravan is typed
  at registration and sometimes reads like a name). The store keeps a model
  where the vehicle type is in the default scope or marked `trade_scope` in
  `vehicle_scope.csv` (the types of the wider scope, with which our counts of new vehicles
  come within 0.06% of the published total for October 2026 and within 1.3% for the other periods compared,
  `docs/METRICS.md`, D-105 and D-106) and the import status is one `new_registrations` counts. For every
  other row the model is stored as not recorded, and the rows that become
  identical are summed; every other field stays, so every vehicle type's counts
  remain askable. The rule is `supplied.nzta_dashboard.outside_scope` in
  `config/pipeline.json` (the dataset it follows, the fields it blanks and the
  scope-file column that widens it); the scope is read from the scope files the
  build reads, and the ledger's `outside_scope` block records the scope the store
  was written under. A scope that later counts a pair whose model the store
  blanked needs the whole history supplied again from the raw exports; one that
  narrows, or gains a value NZTA has not used before, only warns (D-108). In the committed store 2,758 distinct models
  remain, from 58,164 in the export.
- **Terms.** NZTA's page gives CC BY 4.0 (above). The ledger's `source`
  block carries the licence and the attribution statement
  (`supplied.nzta_dashboard` in `config/pipeline.json`), so the file states its
  terms wherever it is copied. The statement is this repository's wording
  of the licence's requirement, not NZTA's own text: not checked with NZTA.

Its address, from NZTA's open data listing:
`https://www.nzta.govt.nz/vehicles/how-the-motor-vehicle-register-affects-you/motor-vehicle-registrations-dashboard-and-open-data/`

**How a file is supplied.** Export the thirteen dimensions of the earlier
files (the three owner columns included, and `GVM` since D-180), then, from the repository root:

```
.venv/Scripts/python.exe -m pipeline supply nzta_dashboard <file.csv> [--month YYYY-MM] [--taken YYYY-MM-DD] [--totals <totals.csv>] [--replace YYYY-MM ...]
```

The file is the history form (with a `Registration month` column such as
`Jan 2021`) or the one-month form (without it, and `--month` names the
month). The command aborts, writing nothing, unless:

- the header is exactly the configured columns (`supplied.nzta_dashboard`
  in `config/pipeline.json`), the three owner columns among them (the district
  as a private column, the other two as stored fields);
- every count is a whole number above zero, every numeric field parses,
  and no two rows share all their key columns;
- every month text parses, and the months in the file have no gap;
- `--taken` (default: the file's modified date) is not before the last
  month in the file ends;
- when `--totals` is given (a CSV of `period,vehicles`, a period being
  `YYYY-MM` or `YYYY`), each period's total equals the file's sum. Without
  it the command runs and prints a warning that the totals were not
  checked;
- a month already in the store gives the same rows (reported unchanged), or
  is named in `--replace`, in which case the old and new totals, taken dates
  and file hashes are recorded in the ledger. The dashboard restates past
  months, so a changed month is never replaced silently;
- the months added join the stored months without a gap.

Of the three owner columns, `Territorial authority` is checked and dropped:
the owner's district is not in the store or in anything built from it. Nothing
is built privately from it either: it is used for one thing, to check that the
export is the one expected (the header and the uniqueness of its rows), and the
counts are summed over it before anything is written. A private build over the
district would need the export itself, which stays on the maintainer's computer.
`Owner Type` and `Vehicle usage` are kept, as `owner_type` and `usage_registered`
(above). The store is
`data/supplied/nzta_dashboard/`, committed (D-097): `registrations.parquet`,
counts by month and the public fields with `vehicle_status`, `owner_type` and
`usage_registered`, and `ledger.json`,
which records the source's terms and, for each month, the file's name, its
SHA-256, the day it was taken, and its rows and vehicles. A test
(`pipeline/tests/test_stores_in_repo.py`) fails if the data map's held columns
(read from `config/data_map.json`) appear in either file in any form. The
step-by-step is `docs/playbooks/supply-dashboard-month.md`.

## E. Motor Industry Association — reference only

Not open data. Do not scrape. The MIA's own page shows the latest month only,
as images: "New vehicle registrations", in total and for light passenger
(including SUVs), light commercial and heavy commercial (read 2026-11-16;
its statistics pages are for members). Its monthly media releases are public,
and are the only other place its figures are taken from (section F, D-151):
never its members' data. An earlier line here said the MIA
"counts vehicles delivered to buyers"; nothing read supports that, and its
page calls the figures registrations, in a table whose columns are headed
"Sales". Our numbers do not match theirs exactly and are never adjusted
to; how far apart they are, and what is known about why, was
measured on 2026-11-16 and is in `docs/METRICS.md`, "Set beside published
figures" (D-105).

## F. Published sources our figures are set beside (D-149)

Every build sets some of its own figures beside figures other organisations publish, and writes the result to
`reconciliation.json` (`docs/CUBE_SCHEMA.md`, `reconciliation.json`). What is compared, and against whom, is data, in two
reference files that a maintainer edits; no source, measure or vehicle type is named in code.

`data/reference/published_sources.csv` has one row for each organisation whose figures are compared:

| column | meaning |
|---|---|
| `id` | a short key of lower case letters, digits and underscores, which the `source` column of `published_figures.csv` uses |
| `name` | the organisation's name as the site shows it |
| `home_url` | the organisation's own address, `https://` |
| `independent` | `true` if the source counts the vehicles separately from the data our datasets are built from; `false` for a copy of the same export (the dashboard export feeds `new_registrations`, so its totals should match to the vehicle and prove nothing about whether ours are right). A source that is not independent is compared and shown, and does not count towards the hard limit |
| `definition` | what the source says it counts, in its own words, copied from the page it was read on; blank until read |
| `definition_date_read` | the day that page was read, `YYYY-MM-DD`; blank exactly when `definition` is |
| `data_basis` | a few words saying what data the source's figures are made from, shown beside its name on the site; free text; blank when nothing has been stated |

The Differences page states each source's definition from this file. A source with no row here cannot have figures.
The file is read at the start of every build, before the register is read: a row that breaks any rule above, a repeated
`id`, or a header that is not exactly these columns in this order aborts the build and names the row.

What it holds (read on 2026-11-23): three organisations, each counted as independent.

| `id` | Where its definition was read | What could be read | `data_basis` |
|---|---|---|---|
| `mia` | the "Detailed data table" image of its home page's Monthly Numbers, October 2026 | on its own site, one month's table and its year-earlier column. Earlier months come from what it releases publicly: news reports that credit it for the figure, and, where no such report gives a figure, its monthly media releases as published by Scoop (D-151, D-152). Its statistics pages are for members and are not used | blank |
| `mta_vstat` | its About page | 22 months; the page says its figures are NZTA's records as they were when it published | `same NZTA data, processed separately` |
| `statsnz` | the group title of its monthly release file, Transport vehicle registrations | 22 months, each marked final | blank |

The MIA publishes no figure for used imports. NZTA's registrations dashboard has no row: it cannot be read automatically,
and our true registrations are its export, so it would not be independent.

`data/reference/published_figures.csv` has one row for each figure a source publishes for one month:

| column | meaning |
|---|---|
| `source` | the `id` of a row of `published_sources.csv` |
| `source_url` | the page the figure was read on, `https://` |
| `date_read` | the day it was read, `YYYY-MM-DD` |
| `month` | the month the figure is for, `YYYY-MM` |
| `measure_as_published` | the measure exactly as the source defines and names it |
| `figure` | the source's figure, a whole number above zero (a figure of zero cannot be set against as a percentage) |
| `dataset` | one of the datasets of `config/pipeline.json` |
| `filters` | the question put to that dataset (below); blank for the dataset's whole total |
| `tolerance_pct` | how far ours may be from theirs, as a percentage of theirs, before the row warns; 0 up to `reconciliation.max_tolerance_pct` in `config/pipeline.json` |
| `known_difference` | a short note where a difference is known and explained; blank otherwise. It is shown beside the row and never used to hide it |
| `added_up_from` | blank when the figure is one the source prints itself. Otherwise one or more lower case words (letters and single spaces, refused otherwise) saying what of the source's the figure was added up from, such as `chart` or `table`; the site writes "added up from <the source's name>'s published <these words>" beside the figure |
| `figure_kind` | an id (lower case letters, digits and underscores, starting with a letter) saying what sort of figure it is; required, and one of `reconciliation.figure_kinds` in `config/pipeline.json` (any other is refused, so a misspelt kind stops the build). `reconciliation.single_figure_limit.kinds` in `config/pipeline.json` lists the kinds that stop a build on one figure (below). A row of a listed kind whose `tolerance_pct` is `reconciliation.single_figure_limit.gap_pct` or more must have a `known_difference` that says why ours cannot come that close |
| `restated_from` | blank, or a whole number above zero that is not the same as `figure`: the figure this source published before for the same month and measure, when its page now shows a different one. The row then holds the new figure in `figure` and the old one here (D-153). It is filled in by hand when the row is corrected, never worked out |

**Scope is carried by the dataset and its filters, so there is no scope column.** First registrations are one dataset,
`new_registrations`, of five vehicle types (D-158; it replaced `registrations_flow`, which counted two, and
`registrations_flow_wider`, which counted five), so a source that counts fewer types is set against it with a `vehicle_type`
filter. The dataset also says whether it counts first registrations or vehicles still registered (`registrations_surviving`:
survivors are not registrations, and since D-157 they count the same five types). A row is set against that dataset's counts, narrowed by
its filters, and nothing else.

**Filters** are one JSON object in the cell, each key a dimension id and each value a list of the values wanted:
`{"import_status": ["<value>"], "vehicle_type": ["<value>", "<value>"]}`. The dimensions are all required at once; the values
of one dimension are alternatives. A value is written as the published files hold it (the label, never NZTA's raw code), and a
model as `MAKE|MODEL`, which is the model dimension's own value. JSON is used because a model's name can hold any character a
plainer encoding would split on. A blank cell means no filter, and `{}` is refused so that there is one way to say it. Every
filter must be answerable from the files the build is about to publish: the dimension must be one the dataset can derive, live
in this build, and in the dataset's fact table (or, when it is the row's only dimension, have a one-field slice). Anything the
configuration can prove wrong aborts the build and names the row: an unknown dataset or dimension, a dimension that is not live,
two dimensions no one table holds. A value is different: which values a build holds depends on the month (the model dimension
keeps only the largest models of the trailing year, so a model that was large in an old month can be gone from a later build),
so a value the published files do not hold makes the row `not_compared` (`value_not_held`), with a warning for the source, and
never a zero and never a stopped build.

Two rows are the same figure when their source, month, measure and filters are the same; the second aborts the build.

**When rows stop a build.** A row past its tolerance only warns. Two rules stop it (exit 2).

*One figure.* A compared row of an independent source whose `figure_kind` is one of `reconciliation.single_figure_limit.kinds`
stops the build alone when ours is `gap_pct` percent or more from theirs (today 5, and exactly 5 stops it), on either side. One
row is enough: no second source and no share of the month. A row of a listed kind whose own `tolerance_pct` is below `gap_pct` is
subject to it; one whose tolerance is `gap_pct` or more is exempt, because the row itself says ours cannot come that close, and
must say why in `known_difference`. A kind that is not listed, a source with `independent` false, and a row that was not compared
never stop it. (D-150; the whole rule, with the sizes it was measured at, is in `docs/CUBE_SCHEMA.md`.)

*A source restating its own figure* (D-153) does not stop a build. When a source's page shows a different figure for a month and
measure already in the file, read it again, put the new figure in `figure` and the old one in `restated_from`. A restatement of
`reconciliation.restatement_warn_pct` percent or more of the old figure (today 5, exactly 5 counts) is warned about in the build
and listed on `/status`, and the row is never better than `warn`. On such a row the one-figure rule stops the build only when
ours is `gap_pct` percent or more from both the new and the old figure; the separate-counts rule is unchanged. The column is
blank on every row today.

*Separate counts.* The build stops when separate counts agree with each other and not with ours: in one month, at least two independent sources, and more than half of the independent sources that
have a compared row that month, each have half or more of what they published (the weight of a row is its figure, so a total
and its parts both count) in rows further from ours than twice their tolerance, never less than 2%, on the same side. A month
with compared rows from fewer than two independent sources cannot stop a build. The numbers are in `config/pipeline.json`
(`reconciliation.hard_limit`); the whole rule is in `docs/CUBE_SCHEMA.md`. On the 389 rows
committed on 2026-11-24, an error of 3% or more in all of our figures, either way, stops the build in every month. A fault
confined to one kind of figure (new passenger vehicles counted as commercial) is stopped by this rule in one month of the 22,
from 5%, and by the one-figure rule at 2% in 10 months and from 5% in all 22; the measured sizes, and those on the 336 rows of
2026-11-23, are in `docs/CUBE_SCHEMA.md`, "What size of error stops a build".

What it holds (for January 2025 to October 2026): 389 rows, 336 read on 2026-11-23 and 53 of the MIA's read on 2026-11-24.

| Source | Measure | `figure_kind` | Months | Set beside | Tolerance |
|---|---|---|---|---|---|
| `statsnz` | New Cars and Station Wagons Total (series TPTM.S22IZ) | `passenger` | 22 | new registrations, passenger cars and vans, new and used | 1% |
| `statsnz` | New Cars/Stat'n Wags Prev Reg'd Ovrseas (series TPTM.S22JZ) | `passenger` | 22 | the same, used imports only | 1% |
| `mta_vstat` | new passenger cars | `passenger` | 22 | new registrations, new passenger cars and vans | 1% |
| `mta_vstat` | used import passenger cars | `passenger` | 22 | the same, used imports | 1% |
| `mta_vstat` | new light commercial vehicles | `commercial` | 22 | new registrations, new, the section Commercial (3,500 kg or less) | 1% (since D-193's pull request; before it, every new goods van, truck and ute at 12%, with a known difference and exempt from the one-figure rule) |
| `mta_vstat` | each of the ten largest new models of the month | `model` | 22, ten rows each | new registrations, new, that model | 3% |
| `mia` | total new vehicle registrations | `total` | 21 | new registrations, new | 1% |
| `mia` | light passenger registrations, including SUVs | `passenger` | 19 | new registrations, new passenger cars and vans | 1% |
| `mia` | light commercial plus heavy commercial registrations | `commercial` | 19 | new registrations, new, commercial | 2% |

The config lists `passenger`, `commercial` and `total` for the one-figure rule, so it applies to 169 of the 389 rows (a count
made with the real functions on the committed rows: 59 of the MIA's, 66 of vstat's, 44 of Stats NZ's); the 220 `model` rows
are not subject to it. (Before vstat's light commercial rows were set beside the section Commercial, they were exempt and the
rule applied to 147.)

How each was read, and what that means for a row:

- Stats NZ: the file of its October 2026 release (the row's `source_url`), every value marked final. All 44 were read
  again from a second download of that file on the same day and agree.
- vstat: its page for new vehicles carries the data its charts draw, by month, powertrain and model. A total is that
  data added across powertrains, and the ten largest models of a month are the ten largest sums: vstat prints neither as
  text for a past month. Every one of its 286 rows says so in its measure and has `added_up_from` `chart`. For October 2026 the page's own text gives the same four figures. A model is set beside the wider
  scope because vstat's count of a van takes in its minibus and camper versions, which the default scope leaves out.
- The MIA, October 2026 and October 2025 (6 rows): one table on its own site, published as an image, read by eye by two
  readers. The October 2025 rows are the year-earlier column of that table.
- The MIA, January 2025 to September 2026 (53 rows, D-151): only figures it releases publicly. 41 are from its monthly media
  releases as published by Scoop, 11 from GoAuto's monthly reports and one from Autofile's, each of which credits the MIA for
  the figure on the page. Since D-152 a figure's link is a news page where one gives the same figure, and Scoop's copy of the
  release only where none does: 6 rows are still Scoop's (the light passenger and commercial figures of January and February 2025,
  the commercial figure, light and heavy added, of February 2026 and of June 2026), 45 are GoAuto's, one Autofile's and one Autotrader NZ's, which
  carries the one passenger figure for February 2026. Its own site carries no past month, and its statistics pages are for members and were not read.
  Every figure was read on the page at the row's `source_url` on 2026-11-24, twice: by a reader, and then by a script that
  fetched each page again and found the figure and its sentence in the page's text. A row's measure is this file's
  one wording for the figure (the releases give each in a sentence), followed in brackets by where it was read. Where no
  count was released for a month at the time (March 2025), the row is the figure a later release or report gives
  for that month, and its measure says so. A figure that may be rounded, or that is on a page that does not credit the MIA, has no row.
  The months with a figure missing: September 2025 has no total; January, April and May 2026 have a total only.
- In every MIA month its two commercial figures are added, and the row's measure says so, because our figures cannot
  separate light from heavy commercial vehicles: `added_up_from` is `table` on the two rows from its table and `figures` on
  the 17 from its releases.

Left out, because our figures have no matching question: vstat's used import commercial vehicles (a few hundred a month,
light only) and the MIA's and vstat's year-to-date and whole-market totals. A tolerance was set from the gaps measured on
2026-11-23 against the build of the October 2026 snapshot, with room above the largest: passenger figures were within
0.71% of every source in every month. One row was past its tolerance that day and is left as it is: one model in
November 2025, 283 against 302. The 53 MIA rows of 2026-11-24 were measured the same way and keep the tolerances of its
October rows: ours is below the MIA's in all 53, by 0.11% to 0.56% of its total (13 to 56 vehicles, 19 months), 0.01% to
0.65% of its light passenger figure (1 to 42 vehicles, 17 months) and 0.09% to 0.77% of its two commercial figures added
(3 to 28 vehicles, 17 months).

---

## G. The published lists a vehicle's class rests on (D-195, D-197)

Whether a passenger model is a car, an SUV or a people mover is read from lists that other organisations publish.
`data/reference/passenger_segment.csv` holds the answers: a row quotes the line of the source that decides, and at times others that agree, with the
address and the day it was read.
`known_classes.csv` and `name_corrections.csv` quote the same sources in the same way. They were read by hand. The build never fetches them.
Which of them decides is in `docs/VEHICLE_CLASSES.md`.

| Source | What it gives | Terms, and how it is used |
|---|---|---|
| [ANCAP safety ratings](https://www.ancap.com.au/safety-ratings) | A category for each model it has rated: Small Car, Medium SUV, People Mover, Utility, Van. | One line quoted per model, linked to the rating it is on. |
| [Monash University Accident Research Centre, report 390](https://www.tmr.qld.gov.au/_/media/safety/vehicle-standards-and-modifications/vehicle-standards/used-car-safety-ratings/2026-evaluation-australian-and-new-zealand-crashes-1987-2024.pdf) | A market group for the cars in Australian and New Zealand crashes, 1987 to 2024. | One line quoted per model. |
| [FCAI Segmentation Criteria](https://www.fcai.com.au/wp-content/uploads/2024/10/FCAI_Segmentation_doc.pdf) | Written definitions of a car, an SUV, a people mover and a ute. | The definitions only. The same body's sales tables (VFACTS) are never a source (D-117). |
| [Germany's vehicle registry, table FZ 12](https://www.kba.de/DE/Statistik/Produktkatalog/produkte/Fahrzeuge/fz12_b_uebersicht.html) | A segment for each model series registered in Germany. | © Kraftfahrt-Bundesamt, Flensburg. [Data licence Germany, attribution, version 2.0](https://www.govdata.de/dl-de/by-2-0). The words are quoted in German; the reading into our classes is ours. |
| [CarSensor](https://www.carsensor.net/catalog/) and [Gulliver](https://221616.com/catalog/), and [Toyota's own](https://toyota.jp/ucar/catalog/) for one model | The body style under which Japan's catalogues of used cars list a model. CarSensor's grade pages also print each version's model code, mass and seats. | One line quoted per model, in the page's own Japanese words. CarSensor's have a translation beside them, and Gulliver's few headings are read below. |
| Euro NCAP, the US Environmental Protection Agency (its fuel economy table, and through Energy Star), and the motoring press (AA New Zealand, Australian Car Reviews, Auto Express, Autotrader, CarExpert, carsales, CarsGuide, Driven Car Guide, EVDB New Zealand, GoAuto, What Car?) | A category or a description of the model. | One line quoted, with the address of the one that decides. |
| ADAC, Germany's motoring club | What a version sold in Europe weighs. | One figure quoted, in the note of a correction. |
| [ISO 3833](https://cdn.standards.iteh.ai/samples/9389/8bdd39d509914b09a530d9b3ece0af63/SIST-ISO-3833-2000.pdf), Road vehicles, types (the sample its seller shows) | What a limousine is. | One phrase quoted. |
| Wikipedia | What an old or rare model was, where no list has it. | A short quotation, linked to the article (CC BY-SA). |

Gulliver's headings read: セダン saloon; ミニバン/ワゴン/１ＢＯＸ minivan, wagon or one-box; ステーションワゴン estate; クーペ/オープン coupe or open
car; コンパクト/ハッチバック compact or hatchback; SUV/クロカン SUV or off-roader.

## Field notes that will bite you

**Country of origin** is where the vehicle was *principally manufactured*.
NZTA's own guidance: a vehicle assembled in NZ from a Japanese CKD kit
records Japan. So a Thai-built Hilux records Thailand, not Japan. This
field is **not** brand nationality — that comes from `brand_registry.csv`.
Label them "Built in" and "Brand owned from" in the UI, never "origin".

**Country of previous registration** is only meaningful for used imports.

**Import status** has four values, not two: `NEW`, `USED`, `RE-REG` and
`SCRATCH`. Only `NEW` and `USED` are entries to the fleet. `RE-REG` is a
vehicle returning to the register (mostly trailers) and `SCRATCH` is
home-built. `import_status_map.csv` records how each is treated.

**Motive power** is the primary fuel, in NZTA's own spellings (`PLUGIN`,
not `PLUG-IN`). Two petrol hybrid codes are in concurrent use, not a
rename. The hybrid codes do not say whether a hybrid is mild or full.
`mild_hybrid_models.csv` classifies hybrid nameplates as mild, full or
unresolved, each with its basis (manufacturer specification, not verified
row by row) and a confidence. It applies only to vehicles NZTA records
under a hybrid code, keys on the make and model after brand aliases and
model overrides, and can narrow a row with the same match columns as
`model_registry.csv`. A row's `override_value` replaces the motive power
before the powertrain lookup: mild petrol hybrids move to
`PETROL MILD HYBRID`, and full hybrids recorded as `DIESEL HYBRID` (which
maps to Mild hybrid) move to a key that maps to Hybrid. The snapshot archive
keeps NZTA's code. Identification by nameplate is incomplete, so the
manifest publishes `mild_hybrid_identification_coverage` and the category is
labelled *Mild hybrid (identified)* until coverage is high (`METRICS.md`). A second fuel, where present, is in `ALTERNATIVE_MOTIVE_POWER`:
about 0.1% of in-scope rows, mostly petrol vehicles also running LPG or
CNG. The powertrain dimension uses the primary fuel only, so a dual-fuel
vehicle counts under its primary fuel. The pipeline reports how many rows
carry a different alternative fuel rather than dropping that fact.

**Make, model and submodel are all free text.** NZTA's field descriptions
mark MAKE and MODEL as free text. NZTA has cleaned them algorithmically,
but about 165,000 distinct MODEL strings remain across the register, and
22,666 distinct make-and-model pairs in scope. Sub-brands are sometimes
recorded as models (MODEL = ORA under MAKE = GWM); `model_registry.csv`
corrects the known cases. Some models are recorded cut short or under
another model's name (the Corolla Cross as `COROLLA`), which only another
field gives away; `name_corrections.csv` corrects those, mostly by the maker's
model code (D-196). Never aggregate on submodel.

**Vehicle year** changed meaning in 2007, and the data confirms it. NZTA's
field description page says "year of manufacture or model year – if
unknown, year of first registration", which matches the pre-2007 records,
not later ones. For NZ-new vehicles first registered from 2007 it equals
the registration year on all but 504 of 2.2 million in-scope rows, and it
is not model year (checked against VIN model-year codes). For used imports
it is a year from the vehicle's life overseas, with no break at 2007.
Before 2007, NZ-new records mix manufacture year, model year and
registration year across several regimes. Any chart that includes NZ-new
vehicles and spans the boundary must render a visible break marker.
Details: `MODEL_AND_AGE.md` §1.

**Undefined values** are common. Some attributes are not captured at first
registration and are updated later, so an "undefined" bucket is legitimate
and must be shown, not silently dropped.

What counts as undefined is data, not code. `sentinels.csv` lists, per
field, the raw values that become `__UNDEFINED__`: blanks, `NOT KNOWN`, a
GVM of 0, and so on. `OTHER` is a real category, not a sentinel.
`CC_RATING` has no sentinel because 0 is meaningful for a vehicle with no
engine; engine size bands decide that from `has_combustion_engine` in
`powertrain_map.csv`.

**History is not frozen.** Vehicles are added and removed retrospectively
and a registration date can be updated after the fact. Prior months will
move between snapshots. Store every monthly snapshot and never overwrite;
restatement is a feature of the data, not a bug in the pipeline.

**The register only holds survivors.** The service exposes only the
current snapshot of vehicles still registered. A count by first-registration
month is therefore a count of survivors (`registrations_surviving`), not of
registrations: older months shrink with every snapshot as vehicles are
scrapped. Each run commits a small aggregate of the snapshot, never raw
rows, to `data/snapshots/YYYY-MM.parquet`. Differencing consecutive
snapshots gives new registrations and scrappage from our own observations,
and is the input to cohort survival.

**The first-read files keep the snapshot month at a finer grain, in git.** Beside the aggregate, each run commits the vehicles first
registered in the snapshot month, counted by import status, vehicle type, NZTA's class, make, model, body type, gross vehicle mass, seats,
vehicle year, motive power, country of manufacture and the two model codes, to `data/first_read/YYYY-MM.parquet`, once: NZTA restates a
month afterwards and only downwards, and the file keeps the month as it first read (`docs/CUBE_SCHEMA.md`, First-read files; D-186). The
class, the seats and the country are in every file after 2026-11's (D-194). No owner field, place or `VIN11` is in it.

**The register archive keeps the whole snapshot, outside git.** The
committed aggregate holds five dimensions; everything finer is gone once
NZTA refreshes. So after a month is built, a second job
(`archive` in `monthly-build.yml`, `pipeline/archive.py`) pulls the
register again and keeps it as one Parquet file, one row per vehicle:

- **Fields:** every field of `pipeline/expected_schema.json` except those
  in `register_archive.never_pulled` in `config/pipeline.json`:
  `CHASSIS7` and `ENGINE_NUMBER`, which are never asked for. The row id is
  pulled for paging and left out of the file. Values are as NZTA records
  them; nothing is normalised.
- **`VIN11` and `POSTCODE` are kept here and nowhere else** (D-076). The
  build's own pull does not take them, so neither reaches the cube, the
  committed aggregate or any published file. `VIN11` itself is never
  published; what is derived from it may be, once it has been checked
  against the data. Postcode figures are not published for now (the user,
  2026-11-16, D-096); if ever, only as area totals above a minimum count. NZTA records the
  postcode as a number, so one that starts with zero arrives without it:
  in the 2026-10 file 152 postcodes, holding 885,064 vehicles, are below
  1000.
- **A pull saved by hand** can be written to the same file with
  `pipeline archive --from-pull`, but only if it took every archive
  field. The pulls saved before D-076 did not take `VIN11` or `POSTCODE`
  and are refused.
- **October 2026 has two files**, because a month's file is never
  replaced: `mvr-2026-10.parquet` at 35 fields, written before D-076, and
  `mvr-2026-10-vin11-postcode.parquet`, the same register at 37 fields
  (5,926,990 rows, 55,125,916 bytes, pulled and uploaded by hand on
  2026-11-13). The two do not line up row for row: neither keeps a row
  id. Later months have one file at 37 fields.
- **Where:** a release `snapshot-YYYY-MM` holding `mvr-YYYY-MM.parquet`
  in a **private** repository, `nzta-register-archive`. The file holds
  vehicle rows with their owner's district and postcode and the first 11
  characters of the VIN, so it is never published,
  never committed here and never uploaded as an artifact of this public
  repository.
- **Only the register that was built.** The job goes ahead only while the
  live register has the row count and digest of the last good build. If
  NZTA has refreshed since, it fails and says the month can no longer be
  archived.
- **Never replaced.** If the month's file is already there the job stops
  without pulling.
- **When it fails** (an expired token is the likely cause; the job says
  so), the month's build and commit stand and the run is red. Fix the
  cause, then start the workflow by hand with `archive` ticked: it
  archives the last built snapshot. It builds nothing unless NZTA has
  refreshed since; then it builds the new month and archives that one,
  and the month whose archive failed is lost.
- The job refuses to upload unless the archive repository is private, and
  counts a month as archived only if its file finished uploading.
- A release keeps no history and can be deleted by hand. A second copy
  somewhere backed up is the maintainer's to keep.

**Region** is not a field. The register records `TLA`: the territorial
authority where the registered owner lives *as at the snapshot*, from their
most recent address. It is not where the vehicle is used, and not where the
owner lived when the vehicle was first registered. Region is derived through
`tla_region.csv`. Seven districts straddle regional boundaries; each is
assigned to the region holding most of its residents, and the `straddles`
column names the others. Rental and lease fleets distort this badly.

**Registration is not sale.** Repeat this on the Method page.
