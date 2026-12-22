# Decisions

The why behind choices the code alone does not show. Append-only: never edit or delete a record. If
a decision changes, add a new record that supersedes the old one and names it by number.

- **One record, one file:** `docs/decisions/D-NNN.md`. D-001 to D-174 were moved there unchanged on
  2026-11-30 at the user's word (D-175), out of this file and out of the archive that had held
  D-001 to D-140 since D-147. A record's text is as it was written; only where it lives changed. Where an
  older record says "this file", it means `docs/DECISIONS.md` as it was when the record was written.
- **Two indexes.** The list below gives every record by number, with its date and title.
  [`docs/DECISIONS_BY_TOPIC.md`](DECISIONS_BY_TOPIC.md) gives the same records by topic, each with a
  short line, and lists which record changed which. Read an index, and open a record only when the
  work touches it.
- D-102, D-103 and D-143 have no record. The numbers were taken by drafts that have not merged:
  D-102 and D-103 by the paused narrative and segment drafts of work order 1's package H, D-143 by
  the board proposal of #105, closed without merging (D-147). They are not reused.

**When to write a record** (work order 2, §2 rule 1): only when an invariant, the data contract, a
published figure or privacy changes, or when the user needs to see the choice. Everything else is
one line in the pull request description.

**To add a record:**

1. Write `docs/decisions/D-NNN.md` from the template below, with the next number.
2. Run `node scripts/decisions-index.mjs`. It adds the record's line to the list below.
3. In `docs/DECISIONS_BY_TOPIC.md`, add one line for it under each topic it belongs to, and under
   "Which record changed which" if it changes an earlier record.
4. `node scripts/decisions-index.mjs --check` says whether the two indexes and the records agree.

The template. The basis is a commit, a doc in this repo, the user's word with its date, or
"inferred — confirm".

```
## D-NNN YYYY-MM-DD — <decision in one line>
- Agent: claude | gemini | user
- Basis: ...
- Context: ...
- Decision: ...
- Consequences: ...
```

What this file said above its first record, kept because the records up to D-140 rely on it:

Every entry states its **basis**:

- **commit**: taken from that commit's message and the files it changed, read on 2026-09-13.
- **doc**: taken from the named file in this repo.
- **user (Claude memory)**: the user said it to Claude in an earlier session. It was recorded only in
  Claude's private memory and appears in the repo for the first time here. Treat it as true, but
  confirm with the user before relying on it for something irreversible.
- **inferred — confirm**: reconstructed from a commit subject alone, with no stated rationale.

---

## Index by number

<!-- index by number: written by scripts/decisions-index.mjs -->
- [D-001](decisions/D-001.md) 2026-09-11 — The starter kit is the specification
- [D-002](decisions/D-002.md) 2026-09-11 — LF line endings everywhere; parquet is binary
- [D-003](decisions/D-003.md) 2026-09-11 — Reference maps keyed on NZTA's actual spellings; no SUV segment
- [D-004](decisions/D-004.md) 2026-09-11 — The snapshot measures survivors, so it is named registrations_surviving
- [D-005](decisions/D-005.md) 2026-09-11 — Age measures scoped to used imports
- [D-006](decisions/D-006.md) 2026-09-11 — Pipeline design: Python + DuckDB, staged, publish only if every guardrail passes
- [D-007](decisions/D-007.md) 2026-09-11 — Monthly GitHub Actions run on the 8th, committing snapshot and state
- [D-008](decisions/D-008.md) 2026-09-11 — Trailing-12-month unmapped guards for make and powertrain
- [D-009](decisions/D-009.md) 2026-09-11 — Brand promotions: recording artefacts in every year, genuine splits from the split year
- [D-010](decisions/D-010.md) 2026-09-12 — Mild hybrids identified by nameplate in their own reference file
- [D-011](decisions/D-011.md) 2026-09-12 — Brand ownership is "as at today", not versioned; as_at records verification
- [D-012](decisions/D-012.md) 2026-09-12 — GitHub Actions moved to Node 24 versions
- [D-013](decisions/D-013.md) 2026-09-12 — Freeze until the unattended-run gate; deferred work lives in POST_GATE.md
- [D-014](decisions/D-014.md) 2026-09-12 — A local reference UI before the gate
- [D-015](decisions/D-015.md) 2026-09-12 — The share measure has two suppression guards
- [D-016](decisions/D-016.md) 2026-09-12 — Every preset carries status and requires; the UI cross-checks them
- [D-017](decisions/D-017.md) 2026-09-12 — Mix-chart defaults are driven by config
- [D-018](decisions/D-018.md) 2026-09-12 — Derived measures render through the existing five shapes via a registry
- [D-019](decisions/D-019.md) 2026-09-12 — POST_GATE Part A ordering
- [D-020](decisions/D-020.md) 2026-09-13 — UI work continues on ui/explore with a hard boundary; canon cut from 26 to 9
- [D-021](decisions/D-021.md) 2026-09-13 — Design system: Source Serif 4 + IBM Plex Sans, 8-colour line palette
- [D-022](decisions/D-022.md) 2026-09-13 — GitHub API access through the gh CLI only
- [D-023](decisions/D-023.md) 2026-09-13 — Shared agent protocol for Claude Code and Gemini
- [D-024](decisions/D-024.md) 2026-09-13 — Reasons for the canon cut in D-020
- [D-025](decisions/D-025.md) 2026-09-13 — UI work on ui/explore handed to Gemini
- [D-026](decisions/D-026.md) 2026-10-19 — Adopt docs/CHECKPOINT.md; keep decisions in this one file
- [D-027](decisions/D-027.md) 2026-10-19 — UI work on ui/explore returns to Claude; agents may push their own branches
- [D-028](decisions/D-028.md) 2026-10-19 — Gemini's extras become one internal /sense-check page; the international benchmark is deleted
- [D-029](decisions/D-029.md) 2026-10-19 — model-leaderboard waits on step 1b again; the league renderer stays
- [D-030](decisions/D-030.md) 2026-10-19 — Caveats 1 and 7 say only what the data shows
- [D-031](decisions/D-031.md) 2026-10-19 — /method restates METRICS.md in plain words, with its thresholds read from config
- [D-032](decisions/D-032.md) 2026-10-19 — Shares on survivors data are skewed by uneven scrappage, and the site says so
- [D-033](decisions/D-033.md) 2026-10-19 — METRICS.md's April 2020 case and threshold figures are re-measured against the cube
- [D-034](decisions/D-034.md) 2026-10-19 — /method explains event markers, "All other" and the labels for values with no name
- [D-035](decisions/D-035.md) 2026-10-19 — A mix chart without top_n draws every group with vehicles in its drawn window
- [D-036](decisions/D-036.md) 2026-10-21 — The concentration note says what a falling top-5 share can mean, not only one cause
- [D-037](decisions/D-037.md) 2026-10-21 — brand-share shows its make-scoped events
- [D-038](decisions/D-038.md) 2026-10-21 — EVENTS_LAYER.md's rendering rules describe the code as it runs
- [D-039](decisions/D-039.md) 2026-10-21 — Event marker labels are laid out in pixels and kept inside the frame
- [D-040](decisions/D-040.md) 2026-10-21 — README describes the repo as it is; CLAUDE.md keeps its plan and says where the repo departs from it
- [D-041](decisions/D-041.md) 2026-10-21 — The Explore page is built for visitors now, local only until the 8 November gate; diagnostics move to /status
- [D-042](decisions/D-042.md) 2026-10-21 — One row of time options per chart, and visitor wording in a public_copy block
- [D-043](decisions/D-043.md) 2026-10-21 — Frozen-path work may be built on branches before the gate, kept off main until it passes
- [D-044](decisions/D-044.md) 2026-10-21 — The Build page: a sentence of what the cube can honestly answer, share only for now
- [D-045](decisions/D-045.md) 2026-10-21 — A 12-month ranking in the time row, wherever the breakdown ranks
- [D-046](decisions/D-046.md) 2026-10-21 — Reserved values keep their own line on a capped mix chart (supersedes the fold)
- [D-047](decisions/D-047.md) 2026-10-22 — Pair slices: one schema, the whole month as denominator, listed per dataset in pipeline.json
- [D-048](decisions/D-048.md) 2026-10-22 — Pull requests run the pipeline tests on the runner the monthly build uses
- [D-049](decisions/D-049.md) 2026-10-22 — A brand renaming is a measurement event, even where the registry hides the step
- [D-050](decisions/D-050.md) 2026-10-22 — Manufacturer group is high cardinality, so a 12-month window ranks it
- [D-051](decisions/D-051.md) 2026-10-22 — The golden build reads frozen events, so adding an event is not a contract change
- [D-052](decisions/D-052.md) 2026-10-22 — "Change this chart" opens an Explore chart on the Build page, and every renderer shares one readout
- [D-053](decisions/D-053.md) 2026-10-22 — The site serves filtered datasets and preset filters from pair slices, built against a dry-run cube
- [D-054](decisions/D-054.md) 2026-10-22 — The map: Stats NZ's coastline-clipped region outlines, refreshed by a script, offered on the Build page only
- [D-055](decisions/D-055.md) 2026-10-22 — Deploying to Cloudflare Pages: how the cube reaches the site (proposed)
- [D-056](decisions/D-056.md) 2026-10-22 — Deploy by D-055's option (C), without the internal pages
- [D-057](decisions/D-057.md) 2026-10-22 — What the independent review of the six pushed branches changed
- [D-058](decisions/D-058.md) 2026-10-22 — Free exploration: one fact table the browser aggregates, and a question builder over it (proposed)
- [D-059](decisions/D-059.md) 2026-10-22 — The user approves D-058's three rule changes
- [D-060](decisions/D-060.md) 2026-10-22 — The question builder: what it asks, and the choices inside it
- [D-061](decisions/D-061.md) 2026-10-22 — What the independent review of the fact table and the question builder changed
- [D-062](decisions/D-062.md) 2026-11-13 — CLAUDE.md for the next stage: the goal, generated narrative, model-level lookups, explicit sub-agent models
- [D-063](decisions/D-063.md) 2026-11-13 — The archive: keep each month's whole snapshot, every field, as one file outside git (proposed)
- [D-064](decisions/D-064.md) 2026-11-13 — The monthly run: try every day, build each month once, fail loudly when a month is missed (proposed)
- [D-065](decisions/D-065.md) 2026-11-13 — True registration totals from Stats NZ's Infoshare series now (drafted for the user to accept)
- [D-066](decisions/D-066.md) 2026-11-13 — The user's answers to Stage 0: October is built, the gate has passed, the freeze is lifted; D-063 to D-065 accepted
- [D-067](decisions/D-067.md) 2026-11-13 — The archive's repository, token and secret: the names the setup steps use
- [D-068](decisions/D-068.md) 2026-11-13 — What claude may do without asking again: merge the pipeline stack and D-064 and D-063 under a reviewer, one forced run, the archive repository; and the user's three answers
- [D-069](decisions/D-069.md) 2026-11-13 — The user's answers after the pipeline stack: the archive token is stored, the backup is off the disk, the fact table may merge under D-068's rule
- [D-070](decisions/D-070.md) 2026-11-13 — D-064 as built: what the daily run decides, and the choices D-064 left open
- [D-071](decisions/D-071.md) 2026-11-13 — D-063 as built: the archive job pulls for itself; the file, its name, and what happens when it fails
- [D-072](decisions/D-072.md) 2026-11-13 — The Cloudflare upload is a job of its own behind the environment `production`, switched on by a variable
- [D-073](decisions/D-073.md) 2026-11-13 — The user's word on the merges: #37, #38 and #39 into `main`, the site stack into `ui/explore`; and the first archive run
- [D-074](decisions/D-074.md) 2026-11-13 — What the screenshots called for: the hand-written figures recomputed for October, plain words on `/caveats`, and the ranking table on a phone
- [D-075](decisions/D-075.md) 2026-11-13 — NZTA's registrations dashboard, read from one hand export: what it is, how it compares, and whether it becomes a source (proposed)
- [D-076](decisions/D-076.md) 2026-11-13 — `VIN11` and `POSTCODE` are kept in the private archive only and neither is published; October gets a second file
- [D-077](decisions/D-077.md) 2026-11-13 — The user's answers on the dashboard, the `ui/explore` merges and the queue; what the reviews changed; and the fact table held for a question
- [D-078](decisions/D-078.md) 2026-11-13 — The user's answers: the fact table leaves out the owner's region until the Stage 2 privacy review; #42 and #36 merge; the dashboard's first step waits for the user; and D-058's "no owner data" is corrected
- [D-079](decisions/D-079.md) 2026-11-13 — `VIN11` checked against the data: no model year for used imports, one for about four in ten NZ-new vehicles; nothing is derived from it
- [D-080](decisions/D-080.md) 2026-11-14 — The user's answers: #45 merges; `ui/explore` into `main` is reviewed and asked for by number; hard rules 7 and 8 are shown before they are reworded; October is forced only after a yes; nothing becomes public without asking
- [D-081](decisions/D-081.md) 2026-11-14 — The user's second answers: #46 merges; hard rules 7 and 8 are reworded as proposed; October is forced only if the daily run reports the source unchanged; no path from the user's computer stays in the docs
- [D-082](decisions/D-082.md) 2026-11-14 — Work order 1: what claude may do without asking, what it never does, and one report at the end
- [D-083](decisions/D-083.md) 2026-11-14 — A sixth shape, `matrix`, is approved
- [D-084](decisions/D-084.md) 2026-11-14 — NZTA's registrations dashboard becomes a source: true registrations from January 2021, from the user's hand exports
- [D-085](decisions/D-085.md) 2026-11-14 — Six sub-agent definitions, each naming its model, and a test on every pull request
- [D-086](decisions/D-086.md) 2026-11-14 — Three public pages (About, feedback and corrections, why figures differ), their words in config, and a corrections log as data
- [D-087](decisions/D-087.md) 2026-11-14 — `registrations_flow` is defined: what it counts, what the history adds, what Vehicle Status means, and that the register's usage is today's
- [D-088](decisions/D-088.md) 2026-11-14 — The pipeline's small follow-ups: clearer aborts, three workflow hardenings, and what is left until it can be tried on the runner
- [D-089](decisions/D-089.md) 2026-11-14 — The site's small follow-ups: visitor wording moves onto the dimensions, a filter narrows event markers only in part, and what is left
- [D-090](decisions/D-090.md) 2026-11-14 — The data map is finished: a new config file beside `dimensions.json`, privacy classes proposed for the user, two roll-ups dropped, and what "moves together" will mean
- [D-091](decisions/D-091.md) 2026-11-14 — The query service: its question format and checks are specified, a local prototype is measured, and one way of hosting it is proposed for the user
- [D-092](decisions/D-092.md) 2026-11-14 — `registrations_flow` is built: a maintainer's `supply` command, a local store, and the dataset run through the register's own code
- [D-093](decisions/D-093.md) 2026-11-15 — True registrations on the site: a group in Explore, a choice of what Build counts, a ranking for any month, and completeness as a chart of its own
- [D-094](decisions/D-094.md) 2026-11-15 — `registrations_cars_long_run` is built: Stats NZ's series as a second kind of supplied source, cars from January 1961
- [D-095](decisions/D-095.md) 2026-11-15 — NZTA's vehicle type becomes a dimension, so completeness can be shown by vehicle type and, for cars, set against Stats NZ's count
- [D-096](decisions/D-096.md) 2026-11-16 — The user's answers to the parked questions: where supplied counts live, the About page, the privacy classes and the owner rule
- [D-097](decisions/D-097.md) 2026-11-16 — The two supplied stores are committed to the repository, so GitHub's builds make `registrations_flow` and `registrations_cars_long_run`
- [D-098](decisions/D-098.md) 2026-11-16 — The long-run cars and completeness by vehicle type are on the site: a group of three charts, one more completeness chart, and a missing dataset said in words
- [D-099](decisions/D-099.md) 2026-11-16 — First load: the page's own code and processor work trimmed, Explore fetches only its first chart on load, the public build drops the internal pages' scripts; the 3 second target is not met and what is left is mostly the data files
- [D-100](decisions/D-100.md) 2026-11-16 — The chart rules: one table in config says which shapes fit a question, and Build and the resolver read it
- [D-101](decisions/D-101.md) 2026-11-16 — Pull requests also run the site's tests, its typecheck and the query service prototype's tests
- [D-104](decisions/D-104.md) 2026-11-16 — The user's direction: the engine comes first and must be right; the public site waits; figures are checked against outside sources
- [D-105](decisions/D-105.md) 2026-11-16 — The site's figures set beside published ones: what was measured, and three statements corrected
- [D-106](decisions/D-106.md) 2026-11-16 — The user's answers of the evening of 16 November: a total on the trade's basis, the code's licence, who runs the site
- [D-107](decisions/D-107.md) 2026-11-16 — The audit's site-side fixes: a rule for ties, what the guards do, and the wording that did not say what the site does
- [D-108](decisions/D-108.md) 2026-11-16 — The audit's pipeline findings: hybrid nameplates the dashboard spells differently, the mild split withheld under its threshold, the model cap's tie rule, a narrower scope refusal, and which unmapped rate is which
- [D-109](decisions/D-109.md) 2026-11-17 — Months in which nothing is counted: one rule for the windowed figures, a ranking's precision floor, reserved values in Build, the load gate, and the hybrid split said
- [D-110](decisions/D-110.md) 2026-11-17 — The four things D-108's review left open: a flip of the mild split is announced, the split is judged on the whole counts, the stricter coverage figure says what it counts, and the tie test tells byte order from a locale's
- [D-111](decisions/D-111.md) 2026-11-17 — The question builder, package F's site side: ranking the values a visitor chose, conditions as removable lines, and the file of figures
- [D-112](decisions/D-112.md) 2026-11-17 — A build's warnings reach someone who is not already looking: the Monthly build's summary page lists them, worst first, and the internal status page shows the manifest's
- [D-113](decisions/D-113.md) 2026-11-17 — True registrations on the wider scope: a second dataset, a passenger-or-commercial dimension, seven brand rows, and what was checked
- [D-114](decisions/D-114.md) 2026-11-17 — The sixth shape: `matrix` has a renderer, and Build gets a second breakdown
- [D-115](decisions/D-115.md) 2026-11-17 — Rows of the mild hybrid file raised to high confidence only where a maker's or its New Zealand distributor's own page states the system, and what was looked at and left
- [D-116](decisions/D-116.md) 2026-11-17 — Three register fields bound on the wide fact table: the assembly flag, NZTA's class code, and seats in bands
- [D-117](decisions/D-117.md) 2026-11-17 — SUV or car, per nameplate: the first slice of `model_segment.csv`, the maker's own categorisation as its rule, and nothing wired
- [D-118](decisions/D-118.md) 2026-11-17 — The wider scope of true registrations on the site: a third thing to count in Build, two charts in Explore, a list that keeps it off other datasets' charts, what `/differences` now says, and a note on hybrids
- [D-119](decisions/D-119.md) 2026-11-17 — Where the line between mild and full hybrid is drawn, and Subaru's hybrids classed under it
- [D-120](decisions/D-120.md) 2026-11-17 — The user's answers of 17 November: trade lists stay a private check, two CLAUDE.md sentences corrected, class labels supplied, the owner table shown first, a supplied month may rebuild the current month, the hybrid line stands
- [D-121](decisions/D-121.md) 2026-11-17 — NZTA's vehicle class labels: the table the owner supplied is checked against the register and put in `class_map.csv`
- [D-122](decisions/D-122.md) 2026-11-17 — The three fields of D-116 as breakdowns of Build: a class is not crossed with the type it rolls up to, a banded field's unknown band is "Not recorded", and a share says it is of all vehicles
- [D-123](decisions/D-123.md) 2026-11-17 — SUV or car, per nameplate: the second slice of `model_segment.csv`, 25 rows raised to `high` on makers' own pages, ten nameplates added, three classes changed, nothing wired
- [D-124](decisions/D-124.md) 2026-11-17 — Hybrids, full or mild, as one figure: the powertrain group as a roll-up dimension of every dataset that has the powertrain, named in plain words, and read beside two published October figures
- [D-125](decisions/D-125.md) 2026-11-17 — "My questions": a saved question is a Build link kept in the browser, and a pin holds a window, never a past snapshot's figures
- [D-126](decisions/D-126.md) 2026-11-17 — The user's three changes opening the eleventh session: the region slice takes the small-cell rule now, a pinned link is to load its snapshot's cube release, and the axles field is checked before it is offered
- [D-127](decisions/D-127.md) 2026-11-17 — The small-cell rule: the `region` slice hides cells under 10 vehicles, a second rule limits what a total gives away of a hidden cell, a month in which no cell would stay visible is not broken down, and the build reads the slice back before it publishes it
- [D-128](decisions/D-128.md) 2026-11-17 — Power in bands and the gearbox in four groups: the two register fields recorded for NZ-new vehicles only, bound on the wide fact table
- [D-129](decisions/D-129.md) 2026-11-17 — What `NUMBER_OF_AXLES` records: a count of axles on heavy vehicles, zero or two on light ones whatever the vehicle, so the field is withdrawn from every use for now
- [D-130](decisions/D-130.md) 2026-11-18 — The site never turns a hidden count into a number: a slice with a hidden cell is refused, and a question over a protected dimension is blocked before it loads
- [D-131](decisions/D-131.md) 2026-11-17 — A pinned link reads its own snapshot's figures where the deploy has kept that snapshot's cube
- [D-132](decisions/D-132.md) 2026-11-18 — Build offers power and the gearbox as breakdowns, and a question by a field recorded only for some vehicles starts narrowed to where it is recorded, says so, and lets the visitor take the condition away
- [D-133](decisions/D-133.md) 2026-11-18 — Two follow-ups to D-130: the reserved-value test must compare, and a ratio's second dataset is checked for the same fields as the first
- [D-134](decisions/D-134.md) 2026-11-18 — The user's answers of 18 November: October is forced and rebuilt, the first owner table is the fleet by usage as it is today, and what the dashboard's usage column records is settled before any table of usage at first registration
- [D-135](decisions/D-135.md) 2026-11-18 — The vehicles registered today: a stock dataset (`fleet`) of the usage the register records now, by vehicle type, built privately; and the rule for a table of two fields with an owner field
- [D-136](decisions/D-136.md) 2026-11-18 — Each build writes how strongly every pair of a dataset's dimensions moves together, and marks the pairs that are not findings
- [D-137](decisions/D-137.md) 2026-11-18 — Four site follow-ups: a link naming a value the data does not hold is told so, a field's note under a chart is one line with a link to the whole of it, the template lint reads My questions' words and those lines, and the pinned line learns the first month the chart loads
- [D-138](decisions/D-138.md) 2026-11-18 — The user's end state for the site: a self-serve analytics canvas, noted for when the UI work starts, with nothing changed now
- [D-139](decisions/D-139.md) 2026-11-18 — The site draws a table written under the small-cell rule, with its hidden cells hidden, and offers the vehicles registered today in Build
- [D-140](decisions/D-140.md) 2026-11-18 — Vehicle use in two forms: "Current use" over today's register, and "Registered as", the use at first registration, from the dashboard if it records it and from the archive from now on, with the changes between them tracked privately
- [D-141](decisions/D-141.md) 2026-11-18 — The user approves publishing the first owner table: "Current use" over today's register, alone and by vehicle type, with three wording fixes
- [D-142](decisions/D-142.md) 2026-11-18 — Two follow-ups to D-139: a share against a hidden line total says the total is hidden, and a ranking of a dataset of one period shows every value
- [D-144](decisions/D-144.md) 2026-11-18 — Colour is bound, and it sits in a second, narrower fact table of its own, not in the wide one
- [D-145](decisions/D-145.md) 2026-11-18 — SUV or car, per nameplate: the third slice of `model_segment.csv`, the review's leftovers from #84, the next nameplates without a row, and the `medium` rows retried
- [D-146](decisions/D-146.md) 2026-11-18 — The deploy finds the newest cube past the first hundred releases, and fails before the upload when the output passes the host's limits
- [D-147](decisions/D-147.md) 2026-11-20 — Work order 2: lean process rules, the canvas page's rules in CLAUDE.md, and D-001 to D-140 moved to an archive
- [D-148](decisions/D-148.md) 2026-11-23 — Work order 3: four lanes worked in parallel, the accuracy guard, and Build folded into the canvas
- [D-149](decisions/D-149.md) 2026-11-23 — The accuracy guard: published figures in two reference files, a reconciliation step in every build, and `reconciliation.json` in the contract
- [D-150](decisions/D-150.md) 2026-11-24 — One passenger, commercial or total figure 5% or more from ours stops a build, and the comparison says which figures were added up and what vstat is made from
- [D-151](decisions/D-151.md) 2026-11-24 — The MIA's figures come only from what it releases publicly: 53 figures from its media releases and from news reports that credit it, for January 2025 to September 2026
- [D-152](decisions/D-152.md) 2026-11-24 — A Scoop link is kept only where no news page gives the same MIA figure: 35 of 41 rows moved
- [D-153](decisions/D-153.md) 2026-11-24 — A source restating its own figure by 5% or more warns and does not stop the build; a gap between a source's figure and ours still does
- [D-154](decisions/D-154.md) 2026-11-25 — Market type: an ordered rule table for Passenger, SUV, Light commercial, Heavy commercial and Other, tested against the published figures, and not built
- [D-155](decisions/D-155.md) 2026-11-25 — Market type: the owner's two answers to D-154 (motor caravans and special purpose vehicles; "Not yet classified"), the table and the comparison re-run, still not built
- [D-156](decisions/D-156.md) 2026-11-25 — The canvas's first chart is held to 3.0 s: a byte limit and a timed check that both fail a pull request, and the drawing library asked for later
- [D-157](decisions/D-157.md) 2026-11-25 — The vehicles still registered count the five vehicle types of the wider scope
- [D-158](decisions/D-158.md) 2026-11-25 — One dataset of first registrations, "New registrations": five vehicle types, new and used, with vehicle type a filter; both older datasets are retired and an older link still opens
- [D-159](decisions/D-159.md) 2026-11-26 — Buyer type is published on New registrations in full, from the dashboard's owner type and usage at registration; a kind of owner is never put beside where the owner lives
- [D-160](decisions/D-160.md) 2026-11-26 — A canvas chart broken down by buyer type starts on new vehicles
- [D-161](decisions/D-161.md) 2026-11-26 — Market type is built on the register datasets: a generic ordered-rules derive kind, the SUV file joined onto every vehicle, a seventh value for the other types, a coverage guard, and no figure of an existing dimension moves
- [D-162](decisions/D-162.md) 2026-11-27 — The public site's UI is designed again, as pages the visitor can re-ask; the Impeccable skill and its context files join the repository
- [D-163](decisions/D-163.md) 2026-11-27 — The user accepts the new UI's design and structure, for building
- [D-164](decisions/D-164.md) 2026-11-27 — A working preview for the user and automotive experts comes first, counting light vehicles by default; the root cause of the gap to the MIA; three standing rules: set and forget, every brand apart, heavy vehicles and motorcycles on pages of their own
- [D-165](decisions/D-165.md) 2026-11-27 — The user confirms GWM as one brand, as NZTA registers it; the stakeholder preview is uploaded to a Cloudflare Pages project of its own, and vcore.co.nz is left alone
- [D-166](decisions/D-166.md) 2026-11-27 — vcore.co.nz shows the preview to the experts from a Pages project of its own; the first upload stays the development copy; open, and not for search results; maps of regions, districts and postcodes, a market-area tool and a controls clean-up are asked for
- [D-167](decisions/D-167.md) 2026-11-27 — The set-and-forget design after review: its figures hold, and four of its six changes cannot be built as first written
- [D-168](decisions/D-168.md) 2026-11-28 — Location figures are shown in the preview: regions, districts and postcodes, with brands by year; the rule that keeps the kind of owner from being placed is measured in three forms and its choice is the user's
- [D-169](decisions/D-169.md) 2026-11-28 — On the development copy the location tables use the narrower form of the rule, read from the user's answer, and a brand list opens on the largest five
- [D-170](decisions/D-170.md) 2026-11-28 — The user confirms the narrower form of the location rule by putting that build on vcore.co.nz; the preview is gone over with the Impeccable skill, and the map gets a second round
- [D-171](decisions/D-171.md) 2026-11-28 — The map's second round, reviewed: a 12-month brand period that broke "by calendar year only" is dropped from what the preview publishes; a map shaded by change takes two hues; a market area stays in the address
- [D-172](decisions/D-172.md) 2026-11-29 — The preview's Areas map shows one place at a time, drawn by its parts (the country by region, a region by its districts, a district by its postcodes); the vehicles with no postcode are investigated, and what the register can say about them is put on the page
- [D-173](decisions/D-173.md) 2026-11-29 — The user lifts the rule that the kind of owner is never shown beside a place; vcore.co.nz gets the map by one place at a time and an explanation of the vehicles with no postcode by use, month, district and vehicle type
- [D-174](decisions/D-174.md) 2026-11-30 — The user's answers of 29 November: a brand is shown with its true figure when All is chosen, a card of the use recorded on an area's vehicles, and the old uploads removed; brand figures by area and brand against brand go to vcore.co.nz; a page of brand share by area against the country is designed
- [D-175](decisions/D-175.md) 2026-11-30 — Every decision record is a file of its own, with an index by number and an index by topic
- [D-176](decisions/D-176.md) 2026-11-30 — The user's rules of 30 November: the site is divided the way the trade divides it, a place on the map shows its own makeup, and no count is left out for being small; the brief and the agent rules say so
- [D-177](decisions/D-177.md) 2026-11-30 — Vehicle sections and segments, the industry way: two dimensions beside Market type, a passenger nameplate list, and one short rule file for the rest
- [D-178](decisions/D-178.md) 2026-11-30 — The pipeline tests run in parallel with pytest-xdist, and DuckDB's threads are shared out between the workers
- [D-179](decisions/D-179.md) 2026-12-01 — The dashboard export is a saved script run in the user's browser, asking the dashboard's engine for counts only
- [D-180](decisions/D-180.md) 2026-12-01 — The dashboard store keeps the gross vehicle mass, so New registrations carry section and segment by the register's own rules
- [D-181](decisions/D-181.md) 2026-12-01 — The monthly run checks first and is tried on the 1st to the 20th: a day with nothing to build takes seconds
- [D-182](decisions/D-182.md) 2026-12-02 — The buyer table of New registrations carries section and segment, so buyer type can be crossed with them
- [D-183](decisions/D-183.md) 2026-12-02 — A row of the passenger nameplate list may be bounded by NZTA body type
- [D-185](decisions/D-185.md) 2026-12-02 — The maker's Australian page counts as the maker's own classification
- [D-186](decisions/D-186.md) 2026-12-02 — The month as first read is kept in the repository at a grain of single vehicles, with no owner, place or VIN field
- [D-187](decisions/D-187.md) 2026-12-02 — New-vehicle counts come from the register as first read, from the first frozen month on
- [D-188](decisions/D-188.md) 2026-12-02 — The preview is the product; the site in `src/` is not rebuilt
- [D-189](decisions/D-189.md) 2026-12-02 — Market type and the three older class fields leave the published cube once Section and Segment carry the split
- [D-190](decisions/D-190.md) 2026-12-03 — The owner's class rulings, and one nameplate list: every passenger-registered ute is Commercial and a Ute, Sports is a tag, and Market type reads the list Segment reads
- [D-191](decisions/D-191.md) 2026-12-03 — The owner's two answers on utes: a utility-bodied SUV stays an SUV, and a goods-registered ute over 3,500 kg stays Heavy
- [D-193](decisions/D-193.md) 2026-12-11 — A nameplate with no row takes a class from its body where the body settles it: a saloon, sports car or convertible is a Passenger car
- [D-194](decisions/D-194.md) 2026-12-22 — The first-read files gain NZTA's class, the number of seats and the country of manufacture, from December 2026's file on
- [D-195](decisions/D-195.md) 2026-12-22 — A vehicle's class rests on published definitions and independent lists, in one order with the maker's word last, and every build is held to known answers
- [D-196](decisions/D-196.md) 2026-12-23 — A vehicle recorded under another model's name is shown under its own, mostly by the maker's model code
- [D-197](decisions/D-197.md) 2026-12-23 — Every passenger model's class is read again from the sources in their order, with the source's words on the row
<!-- end of the index by number -->
