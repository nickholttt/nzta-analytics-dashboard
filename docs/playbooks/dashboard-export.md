# Playbook: take an export from NZTA's registrations dashboard by script

The saved script of D-179 asks the dashboard's own engine for counts and saves them as a CSV in the hand export's
form. It runs only in the user's own Chrome, with the user present: never on a timer and never in the Action.
What the dashboard is and why it is read this way: `docs/DATA_SOURCES.md` section D.

## The exports (`config/dashboard_exports.json`)

| Export | Fields | Filter | For |
|---|---|---|---|
| `store` | the thirteen that `pipeline supply` reads (the exact `GVM` among them, D-180) | none | a month for the store, as `docs/playbooks/supply-dashboard-month.md` |
| `E1` | the store's without the district, with GVM group (bands) in place of the exact GVM | none | a smaller file for a quick look at light and heavy; the store itself keeps the exact GVM (D-180) |
| `E2` | make, model, submodel, MVMA model code, body, engine size group, power | light passenger vehicles | the nameplate list (D-177) |
| `E3` | region, district, vehicle type, GVM group, body, make, motive power | none | places; no owner field, no model |
| `E4` | the finer weight groups, axle type and code | over 3,500 kg (every vehicle has a GVM group, so none is dropped) | heavy vehicles |
| `E5` | country of previous registration, vehicle year | used imports | where used imports came from |

No export may name `VEHICLE_ID`, `VIN - First 11`, `Physical post code` or `Physical town`; the script refuses one
that does, and `tests/site/dashboard-export.test.ts` fails. Postcode is added only when the user asks.

## Steps

1. Make the script (Git Bash or PowerShell, repository root). Write it outside the repository:
   `node scripts/dashboard-export/bundle.mjs > <scratch folder>/vcore-export.js`
2. The user opens NZTA's page "Motor vehicle registrations – dashboard and open data" and its dashboard link, and
   waits until the dashboard has drawn.
3. Paste the file's whole text into the page (a Claude session's JavaScript tool, or the browser console). It
   answers `vcoreExport ready: store, E1, E2, E3, E4, E5`.
4. Run, for one month or a range:
   ```js
   r = await vcoreExport.run("store", ["2026-11"])
   r = await vcoreExport.run("E1", vcoreExport.range("2021-01", "2026-11"))
   ```
   Each month logs its rows and vehicles. A month with no vehicles (one the dashboard does not hold yet), or whose
   rows do not add to the engine's total, stops the run with the month named; a field the dashboard no longer has
   stops it with the field named (update the config). "Not connected" means the dashboard dropped an idle session:
   reload the page and paste the script again.
5. Look at `r.manifest` and `r.totals` before saving.
6. Save: `vcoreExport.download(r)` saves `nzta-dashboard-<export>-<months>.csv` to the browser's downloads (a
   session asks the user first, naming the file and its size: `r.csv.length` characters). `download(r, { all: true })`
   also saves the totals and the manifest, and Chrome may ask about multiple downloads.
7. Move the CSV into the gitignored `data/raw/nzta-dashboard/<YYYY-MM>/` (one month) or `history/` (a range), and
   write `r.totals` beside it as `totals.csv`. Neither is ever committed: the files hold owner columns.

For the `store` export, go on with `docs/playbooks/supply-dashboard-month.md` step 3 with this file, leaving out
`--month` (the file has a `Registration month` column) and adding `--replace <YYYY-MM>` for a month already in the
store. Its `--totals` check is then against the engine's own total, not a figure read off the dashboard's report.

## Sizes measured (October 2026, 1 December 2026)

`store` 13,409 rows (1.8 MB, 9 s) before GVM joined it, 16,000 a month on average after (the history of 2026-12-01: 1,136,025 rows over 71 months, 157 MB); E1 6,614 rows (0.9 MB); E2 1,913; E3 6,551; E4 556; E5 2,426. The whole
history of E1 (71 months) is about 64 MB in the page's memory, an estimate from October's size.
