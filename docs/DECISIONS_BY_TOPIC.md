# Decisions by topic

The same records as [`docs/DECISIONS.md`](DECISIONS.md), which lists them by number, sorted here by what
they are about. A record can sit under more than one topic. Each line gives the record's number, its
date and what was decided, in at most 110 characters; the number is the link to the record. Within a
topic the newest record is first. Where a later record replaced, changed, confirmed or added to one, its
line ends with "Later:" and that record's number: read that one too.
[Which record changed which](#which-record-changed-which) lists every such change.

Written by hand: when a record is added, add its line under each topic it belongs to (the steps
head `docs/DECISIONS.md`).

Topics:

- [The pipeline, its guardrails and the monthly run](#the-pipeline-its-guardrails-and-the-monthly-run)
- [Data sources and datasets](#data-sources-and-datasets)
- [The data contract and published files](#the-data-contract-and-published-files)
- [Reference data and classification](#reference-data-and-classification)
- [Measures, fields and the data map](#measures-fields-and-the-data-map)
- [Privacy, owner fields and small counts](#privacy-owner-fields-and-small-counts)
- [Location: regions, districts, postcodes and maps](#location-regions-districts-postcodes-and-maps)
- [Accuracy against published figures](#accuracy-against-published-figures)
- [The site: Explore, the canvas, shapes and design](#the-site-explore-the-canvas-shapes-and-design)
- [Words on screen](#words-on-screen)
- [The events layer](#the-events-layer)
- [Hosting, deploy and going public](#hosting-deploy-and-going-public)
- [The stakeholder preview](#the-stakeholder-preview)
- [How the work is done](#how-the-work-is-done)

## The pipeline, its guardrails and the monthly run

Stages, the checks that stop a build, the GitHub Action, snapshots and state, the raw archive.

- [D-195](decisions/D-195.md) 2026-12-22 — A vehicle's class rests on published definitions and independent lists, in one order with the maker's word last, and every build is held to known answers. Later: [D-196](decisions/D-196.md), [D-197](decisions/D-197.md)
- [D-181](decisions/D-181.md) 2026-12-01 — The monthly run checks first, tests only before a build, and is tried on the 1st to the 20th
- [D-167](decisions/D-167.md) 2026-11-27 — The set-and-forget design after review: its figures hold, and four of its six changes cannot be built
- [D-161](decisions/D-161.md) 2026-11-26 — Market type is built on the register datasets: an ordered-rules derive kind, a seventh value, a coverage guard. Later: [D-177](decisions/D-177.md)
- [D-153](decisions/D-153.md) 2026-11-24 — A source restating its own figure by 5% or more warns and does not stop the build; a gap to ours still does
- [D-150](decisions/D-150.md) 2026-11-24 — A passenger, commercial or total figure 5% or more from ours stops a build; two labels added. Later: [D-153](decisions/D-153.md)
- [D-149](decisions/D-149.md) 2026-11-23 — The accuracy guard: published figures in two files, a reconciliation step, `reconciliation.json`. Later: [D-150](decisions/D-150.md), [D-151](decisions/D-151.md)
- [D-146](decisions/D-146.md) 2026-11-18 — The deploy finds the newest cube past the first hundred releases, and fails before upload past host limits
- [D-134](decisions/D-134.md) 2026-11-18 — The user's answers of 18 November: October rebuilt, first owner table is the fleet by usage as it is today
- [D-127](decisions/D-127.md) 2026-11-17 — The small-cell rule: the `region` slice hides cells under 10 vehicles, with a second rule for totals. Later: [D-130](decisions/D-130.md), [D-134](decisions/D-134.md), [D-135](decisions/D-135.md), [D-176](decisions/D-176.md)
- [D-120](decisions/D-120.md) 2026-11-17 — The user's answers of 17 November: trade lists a private check, class labels supplied, hybrid line stands. Later: [D-121](decisions/D-121.md), [D-126](decisions/D-126.md), [D-127](decisions/D-127.md)
- [D-113](decisions/D-113.md) 2026-11-17 — True registrations on the wider scope: a second dataset, passenger-or-commercial, seven brand rows. Later: [D-118](decisions/D-118.md), [D-149](decisions/D-149.md), [D-158](decisions/D-158.md)
- [D-112](decisions/D-112.md) 2026-11-17 — A build's warnings reach someone: the Monthly build's summary page lists them worst first
- [D-110](decisions/D-110.md) 2026-11-17 — A mild split flip is announced, the split is judged on whole counts, the stricter coverage figure is stated. Later: [D-112](decisions/D-112.md)
- [D-108](decisions/D-108.md) 2026-11-16 — The audit's pipeline findings: hybrid nameplates, mild split threshold, model cap ties, scope refusal. Later: [D-110](decisions/D-110.md)
- [D-097](decisions/D-097.md) 2026-11-16 — The two supplied stores are committed to the repository, so GitHub's builds make both datasets. Later: [D-108](decisions/D-108.md)
- [D-094](decisions/D-094.md) 2026-11-15 — `registrations_cars_long_run` is built: Stats NZ's series as a second supplied source, from January 1961. Later: [D-097](decisions/D-097.md)
- [D-092](decisions/D-092.md) 2026-11-14 — `registrations_flow` is built: a `supply` command, a local store, run through the register's own code. Later: [D-097](decisions/D-097.md)
- [D-088](decisions/D-088.md) 2026-11-14 — The pipeline's small follow-ups: clearer aborts and three workflow hardenings
- [D-084](decisions/D-084.md) 2026-11-14 — NZTA's registrations dashboard becomes a source: true registrations from January 2021, from hand exports. Later: [D-158](decisions/D-158.md)
- [D-076](decisions/D-076.md) 2026-11-13 — `VIN11` and `POSTCODE` are kept in the private archive only and neither is published. Later: [D-176](decisions/D-176.md)
- [D-073](decisions/D-073.md) 2026-11-13 — The user's word on the merges: #37, #38 and #39 into main, the site stack into ui/explore
- [D-071](decisions/D-071.md) 2026-11-13 — D-063 as built: the archive job pulls for itself; the file, its name, and what happens when it fails. Later: [D-076](decisions/D-076.md)
- [D-070](decisions/D-070.md) 2026-11-13 — D-064 as built: what the daily run decides, and the choices D-064 left open
- [D-069](decisions/D-069.md) 2026-11-13 — The user's answers: the archive token is stored, the backup is off the disk, the fact table may merge
- [D-067](decisions/D-067.md) 2026-11-13 — The archive's repository, token and secret: the names the setup steps use. Later: [D-069](decisions/D-069.md), [D-071](decisions/D-071.md)
- [D-066](decisions/D-066.md) 2026-11-13 — Stage 0 answers: October is built, the gate has passed, the freeze is lifted; D-063 to D-065 accepted. Later: [D-076](decisions/D-076.md)
- [D-064](decisions/D-064.md) 2026-11-13 — The monthly run: try every day, build each month once, fail loudly when a month is missed (proposed). Later: [D-066](decisions/D-066.md), [D-070](decisions/D-070.md), [D-181](decisions/D-181.md)
- [D-063](decisions/D-063.md) 2026-11-13 — The archive: keep each month's whole snapshot, every field, as one file outside git (proposed). Later: [D-066](decisions/D-066.md), [D-071](decisions/D-071.md), [D-076](decisions/D-076.md)
- [D-061](decisions/D-061.md) 2026-10-22 — What the independent review of the fact table and the question builder changed. Later: [D-062](decisions/D-062.md)
- [D-048](decisions/D-048.md) 2026-10-22 — Pull requests run the pipeline tests on the runner the monthly build uses
- [D-047](decisions/D-047.md) 2026-10-22 — Pair slices: one schema, the whole month as denominator, listed per dataset in pipeline.json
- [D-043](decisions/D-043.md) 2026-10-21 — Frozen-path work may be built on branches before the gate, kept off main until it passes. Later: [D-066](decisions/D-066.md)
- [D-019](decisions/D-019.md) 2026-09-12 — POST_GATE Part A ordering
- [D-013](decisions/D-013.md) 2026-09-12 — Freeze until the unattended-run gate; deferred work lives in POST_GATE.md. Later: [D-066](decisions/D-066.md)
- [D-012](decisions/D-012.md) 2026-09-12 — GitHub Actions moved to Node 24 versions
- [D-008](decisions/D-008.md) 2026-09-11 — Trailing-12-month unmapped guards for make and powertrain
- [D-007](decisions/D-007.md) 2026-09-11 — Monthly GitHub Actions run on the 8th, committing snapshot and state
- [D-006](decisions/D-006.md) 2026-09-11 — Pipeline design: Python + DuckDB, staged, publish only if every guardrail passes

## Data sources and datasets

Where data comes from and what each dataset counts: the register, NZTA's dashboard, Stats NZ, the fleet, changes of ownership.

- [D-187](decisions/D-187.md) 2026-12-02 — New-vehicle counts come from the register as first read, from the first frozen month on
- [D-180](decisions/D-180.md) 2026-12-01 — The dashboard store keeps the gross vehicle mass; New registrations gain section and segment
- [D-179](decisions/D-179.md) 2026-12-01 — NZTA's dashboard is exported by a saved script in the user's browser, counts only
- [D-167](decisions/D-167.md) 2026-11-27 — The set-and-forget design after review: its figures hold, and four of its six changes cannot be built
- [D-159](decisions/D-159.md) 2026-11-26 — Buyer type is published on New registrations in full; never put beside where the owner lives
- [D-158](decisions/D-158.md) 2026-11-25 — One dataset, "New registrations": five vehicle types, new and used; both older datasets retired
- [D-157](decisions/D-157.md) 2026-11-25 — The vehicles still registered count the five vehicle types of the wider scope
- [D-152](decisions/D-152.md) 2026-11-24 — A Scoop link is kept only where no news page gives the same MIA figure: 35 of 41 rows moved
- [D-151](decisions/D-151.md) 2026-11-24 — The MIA's figures come only from what it releases publicly: 53 figures from releases and news. Later: [D-152](decisions/D-152.md)
- [D-140](decisions/D-140.md) 2026-11-18 — Vehicle use in two forms: "Current use" over today's register, and "Registered as", use at first registration
- [D-135](decisions/D-135.md) 2026-11-18 — The vehicles registered today: a stock dataset (`fleet`) of usage by vehicle type, and a pair rule. Later: [D-141](decisions/D-141.md)
- [D-134](decisions/D-134.md) 2026-11-18 — The user's answers of 18 November: October rebuilt, first owner table is the fleet by usage as it is today
- [D-118](decisions/D-118.md) 2026-11-17 — The wider scope of true registrations on the site: Build, two Explore charts, a guard, /differences. Later: [D-124](decisions/D-124.md), [D-157](decisions/D-157.md)
- [D-113](decisions/D-113.md) 2026-11-17 — True registrations on the wider scope: a second dataset, passenger-or-commercial, seven brand rows. Later: [D-118](decisions/D-118.md), [D-149](decisions/D-149.md), [D-158](decisions/D-158.md)
- [D-098](decisions/D-098.md) 2026-11-16 — The long-run cars and completeness by vehicle type are on the site: three charts, one more completeness chart
- [D-097](decisions/D-097.md) 2026-11-16 — The two supplied stores are committed to the repository, so GitHub's builds make both datasets. Later: [D-108](decisions/D-108.md)
- [D-096](decisions/D-096.md) 2026-11-16 — The user's answers to parked questions: where supplied counts live, About page, privacy classes, owner rule. Later: [D-106](decisions/D-106.md), [D-126](decisions/D-126.md), [D-159](decisions/D-159.md)
- [D-094](decisions/D-094.md) 2026-11-15 — `registrations_cars_long_run` is built: Stats NZ's series as a second supplied source, from January 1961. Later: [D-097](decisions/D-097.md)
- [D-093](decisions/D-093.md) 2026-11-15 — True registrations on the site: an Explore group, what Build counts, a ranking for any month, completeness
- [D-092](decisions/D-092.md) 2026-11-14 — `registrations_flow` is built: a `supply` command, a local store, run through the register's own code. Later: [D-097](decisions/D-097.md)
- [D-087](decisions/D-087.md) 2026-11-14 — `registrations_flow` is defined: what it counts, what Vehicle Status means, and that usage is today's
- [D-084](decisions/D-084.md) 2026-11-14 — NZTA's registrations dashboard becomes a source: true registrations from January 2021, from hand exports. Later: [D-158](decisions/D-158.md)
- [D-077](decisions/D-077.md) 2026-11-13 — The user's answers on the dashboard, the ui/explore merges and the queue; the fact table held for a question
- [D-075](decisions/D-075.md) 2026-11-13 — NZTA's registrations dashboard, read from one hand export: whether it becomes a source (proposed). Later: [D-084](decisions/D-084.md)
- [D-065](decisions/D-065.md) 2026-11-13 — True registration totals from Stats NZ's Infoshare series now (drafted for the user to accept). Later: [D-066](decisions/D-066.md)
- [D-029](decisions/D-029.md) 2026-10-19 — model-leaderboard waits on step 1b again; the league renderer stays
- [D-004](decisions/D-004.md) 2026-09-11 — The snapshot measures survivors, so it is named registrations_surviving

## The data contract and published files

The cube and fact-table schema, slices, the golden test, the manifest, size limits on published data.

- [D-197](decisions/D-197.md) 2026-12-23 — Every passenger model's class is read again from the sources in their order, with the source's words on the row
- [D-196](decisions/D-196.md) 2026-12-23 — A vehicle recorded under another model's name is shown under its own, mostly by the maker's model code. Later: [D-197](decisions/D-197.md)
- [D-194](decisions/D-194.md) 2026-12-22 — The first-read files gain NZTA's class, the number of seats and the country of manufacture, from December 2026's file on
- [D-193](decisions/D-193.md) 2026-12-11 — A nameplate with no row takes a class from its body where the body settles it: a saloon, sports car or convertible is a Passenger car. Later: [D-195](decisions/D-195.md)
- [D-191](decisions/D-191.md) 2026-12-03 — The owner's two answers on utes: a utility-bodied SUV stays an SUV, and a goods-registered ute over 3,500 kg stays Heavy
- [D-190](decisions/D-190.md) 2026-12-03 — The owner's class rulings, and one nameplate list: every passenger-registered ute is Commercial and a Ute, Sports is a tag, and Market type reads the list Segment reads
- [D-189](decisions/D-189.md) 2026-12-02 — Market type and the three older class fields leave the published cube once Section and Segment carry the split
- [D-186](decisions/D-186.md) 2026-12-02 — The month as first read is kept in the repository at a grain of single vehicles, with no owner, place or VIN field. Later: [D-194](decisions/D-194.md)
- [D-183](decisions/D-183.md) 2026-12-02 — A row of the passenger nameplate list may be bounded by NZTA body type, so one name can be two classes
- [D-185](decisions/D-185.md) 2026-12-02 — The maker's Australian page counts as the maker's own classification. Later: [D-195](decisions/D-195.md)
- [D-182](decisions/D-182.md) 2026-12-02 — The buyer table carries section and segment, so buyer type can be crossed with them
- [D-177](decisions/D-177.md) 2026-11-30 — Sections and segments the trade's way, beside Market type: two dimensions, a nameplate list, one rule file. Later: [D-195](decisions/D-195.md)
- [D-159](decisions/D-159.md) 2026-11-26 — Buyer type is published on New registrations in full; never put beside where the owner lives
- [D-158](decisions/D-158.md) 2026-11-25 — One dataset, "New registrations": five vehicle types, new and used; both older datasets retired
- [D-157](decisions/D-157.md) 2026-11-25 — The vehicles still registered count the five vehicle types of the wider scope
- [D-153](decisions/D-153.md) 2026-11-24 — A source restating its own figure by 5% or more warns and does not stop the build; a gap to ours still does
- [D-149](decisions/D-149.md) 2026-11-23 — The accuracy guard: published figures in two files, a reconciliation step, `reconciliation.json`. Later: [D-150](decisions/D-150.md), [D-151](decisions/D-151.md)
- [D-144](decisions/D-144.md) 2026-11-18 — Colour is bound, and it sits in a second, narrower fact table of its own, not in the wide one
- [D-136](decisions/D-136.md) 2026-11-18 — Each build writes how strongly every pair of a dataset's dimensions moves together, and marks non-findings
- [D-135](decisions/D-135.md) 2026-11-18 — The vehicles registered today: a stock dataset (`fleet`) of usage by vehicle type, and a pair rule. Later: [D-141](decisions/D-141.md)
- [D-133](decisions/D-133.md) 2026-11-18 — Two follow-ups to D-130: the reserved-value test must compare, and a ratio's second dataset is checked. Later: [D-139](decisions/D-139.md)
- [D-128](decisions/D-128.md) 2026-11-17 — Power in bands and the gearbox in four groups: two fields recorded for NZ-new vehicles only
- [D-127](decisions/D-127.md) 2026-11-17 — The small-cell rule: the `region` slice hides cells under 10 vehicles, with a second rule for totals. Later: [D-130](decisions/D-130.md), [D-134](decisions/D-134.md), [D-135](decisions/D-135.md), [D-176](decisions/D-176.md)
- [D-124](decisions/D-124.md) 2026-11-17 — Hybrids, full or mild, as one figure: the powertrain group as a roll-up dimension
- [D-116](decisions/D-116.md) 2026-11-17 — Three register fields bound on the wide fact table: the assembly flag, NZTA's class code, and seats in bands. Later: [D-121](decisions/D-121.md), [D-122](decisions/D-122.md), [D-144](decisions/D-144.md)
- [D-094](decisions/D-094.md) 2026-11-15 — `registrations_cars_long_run` is built: Stats NZ's series as a second supplied source, from January 1961. Later: [D-097](decisions/D-097.md)
- [D-092](decisions/D-092.md) 2026-11-14 — `registrations_flow` is built: a `supply` command, a local store, run through the register's own code. Later: [D-097](decisions/D-097.md)
- [D-078](decisions/D-078.md) 2026-11-13 — Fact table leaves out the owner's region until the Stage 2 privacy review; #42 and #36 merge; D-058 corrected
- [D-077](decisions/D-077.md) 2026-11-13 — The user's answers on the dashboard, the ui/explore merges and the queue; the fact table held for a question
- [D-059](decisions/D-059.md) 2026-10-22 — The user approves D-058's three rule changes
- [D-058](decisions/D-058.md) 2026-10-22 — Free exploration: one fact table the browser aggregates, and a question builder over it (proposed). Later: [D-059](decisions/D-059.md), [D-077](decisions/D-077.md), [D-078](decisions/D-078.md)
- [D-053](decisions/D-053.md) 2026-10-22 — The site serves filtered datasets and preset filters from pair slices, built against a dry-run cube
- [D-051](decisions/D-051.md) 2026-10-22 — The golden build reads frozen events, so adding an event is not a contract change
- [D-047](decisions/D-047.md) 2026-10-22 — Pair slices: one schema, the whole month as denominator, listed per dataset in pipeline.json
- [D-006](decisions/D-006.md) 2026-09-11 — Pipeline design: Python + DuckDB, staged, publish only if every guardrail passes

## Reference data and classification

Brands and their owners, models, powertrains and mild hybrids, segments, market type, SUV or car, vehicle scope, display names.

- [D-197](decisions/D-197.md) 2026-12-23 — Every passenger model's class is read again from the sources in their order, with the source's words on the row
- [D-196](decisions/D-196.md) 2026-12-23 — A vehicle recorded under another model's name is shown under its own, mostly by the maker's model code. Later: [D-197](decisions/D-197.md)
- [D-195](decisions/D-195.md) 2026-12-22 — A vehicle's class rests on published definitions and independent lists, in one order with the maker's word last, and every build is held to known answers. Later: [D-196](decisions/D-196.md), [D-197](decisions/D-197.md)
- [D-193](decisions/D-193.md) 2026-12-11 — A nameplate with no row takes a class from its body where the body settles it: a saloon, sports car or convertible is a Passenger car. Later: [D-195](decisions/D-195.md)
- [D-191](decisions/D-191.md) 2026-12-03 — The owner's two answers on utes: a utility-bodied SUV stays an SUV, and a goods-registered ute over 3,500 kg stays Heavy
- [D-190](decisions/D-190.md) 2026-12-03 — The owner's class rulings, and one nameplate list: every passenger-registered ute is Commercial and a Ute, Sports is a tag, and Market type reads the list Segment reads
- [D-183](decisions/D-183.md) 2026-12-02 — A row of the passenger nameplate list may be bounded by NZTA body type, so one name can be two classes
- [D-180](decisions/D-180.md) 2026-12-01 — The dashboard store keeps the gross vehicle mass; New registrations gain section and segment
- [D-177](decisions/D-177.md) 2026-11-30 — Sections and segments the trade's way, beside Market type: two dimensions, a nameplate list, one rule file. Later: [D-195](decisions/D-195.md)
- [D-165](decisions/D-165.md) 2026-11-27 — The user confirms GWM as one brand; the stakeholder preview goes to a Cloudflare Pages project of its own. Later: [D-166](decisions/D-166.md)
- [D-161](decisions/D-161.md) 2026-11-26 — Market type is built on the register datasets: an ordered-rules derive kind, a seventh value, a coverage guard. Later: [D-177](decisions/D-177.md)
- [D-157](decisions/D-157.md) 2026-11-25 — The vehicles still registered count the five vehicle types of the wider scope
- [D-155](decisions/D-155.md) 2026-11-25 — Market type: the owner's answers to D-154 (motor caravans, special purpose, "Not yet classified"). Later: [D-161](decisions/D-161.md)
- [D-154](decisions/D-154.md) 2026-11-25 — Market type: an ordered rule table for Passenger, SUV, Light commercial, Heavy commercial and Other, not built. Later: [D-155](decisions/D-155.md)
- [D-145](decisions/D-145.md) 2026-11-18 — SUV or car per nameplate: third slice of `model_segment.csv`, #84 leftovers, next nameplates, retries. Later: [D-196](decisions/D-196.md)
- [D-128](decisions/D-128.md) 2026-11-17 — Power in bands and the gearbox in four groups: two fields recorded for NZ-new vehicles only
- [D-124](decisions/D-124.md) 2026-11-17 — Hybrids, full or mild, as one figure: the powertrain group as a roll-up dimension
- [D-123](decisions/D-123.md) 2026-11-17 — SUV or car, per nameplate: the second slice of `model_segment.csv`, 25 rows raised to `high` on makers' pages. Later: [D-145](decisions/D-145.md)
- [D-121](decisions/D-121.md) 2026-11-17 — NZTA's vehicle class labels: the supplied table is checked against the register and put in `class_map.csv`
- [D-119](decisions/D-119.md) 2026-11-17 — Where the line between mild and full hybrid is drawn, and Subaru's hybrids classed under it. Later: [D-120](decisions/D-120.md)
- [D-117](decisions/D-117.md) 2026-11-17 — SUV or car, per nameplate: the first slice of `model_segment.csv`, the maker's own categorisation as its rule. Later: [D-123](decisions/D-123.md), [D-145](decisions/D-145.md)
- [D-116](decisions/D-116.md) 2026-11-17 — Three register fields bound on the wide fact table: the assembly flag, NZTA's class code, and seats in bands. Later: [D-121](decisions/D-121.md), [D-122](decisions/D-122.md), [D-144](decisions/D-144.md)
- [D-115](decisions/D-115.md) 2026-11-17 — Mild hybrid rows raised to high confidence only where a maker's or distributor's own page states it. Later: [D-119](decisions/D-119.md)
- [D-113](decisions/D-113.md) 2026-11-17 — True registrations on the wider scope: a second dataset, passenger-or-commercial, seven brand rows. Later: [D-118](decisions/D-118.md), [D-149](decisions/D-149.md), [D-158](decisions/D-158.md)
- [D-110](decisions/D-110.md) 2026-11-17 — A mild split flip is announced, the split is judged on whole counts, the stricter coverage figure is stated. Later: [D-112](decisions/D-112.md)
- [D-108](decisions/D-108.md) 2026-11-16 — The audit's pipeline findings: hybrid nameplates, mild split threshold, model cap ties, scope refusal. Later: [D-110](decisions/D-110.md)
- [D-106](decisions/D-106.md) 2026-11-16 — The user's answers of 16 November: a total on the trade's basis, the code's licence, who runs the site
- [D-105](decisions/D-105.md) 2026-11-16 — The site's figures set beside published ones: what was measured, and three statements corrected. Later: [D-106](decisions/D-106.md), [D-118](decisions/D-118.md), [D-149](decisions/D-149.md)
- [D-095](decisions/D-095.md) 2026-11-15 — NZTA's vehicle type becomes a dimension, so completeness shows by vehicle type and against Stats NZ's count. Later: [D-098](decisions/D-098.md)
- [D-062](decisions/D-062.md) 2026-11-13 — CLAUDE.md for the next stage: the goal, generated narrative, model-level lookups, explicit sub-agent models
- [D-011](decisions/D-011.md) 2026-09-12 — Brand ownership is "as at today", not versioned; as_at records verification
- [D-010](decisions/D-010.md) 2026-09-12 — Mild hybrids identified by nameplate in their own reference file
- [D-009](decisions/D-009.md) 2026-09-11 — Brand promotions: recording artefacts in every year, genuine splits from the split year
- [D-008](decisions/D-008.md) 2026-09-11 — Trailing-12-month unmapped guards for make and powertrain
- [D-003](decisions/D-003.md) 2026-09-11 — Reference maps keyed on NZTA's actual spellings; no SUV segment

## Measures, fields and the data map

What a measure or a field means, its coverage and what it may be used for.

- [D-177](decisions/D-177.md) 2026-11-30 — Sections and segments the trade's way, beside Market type: two dimensions, a nameplate list, one rule file. Later: [D-195](decisions/D-195.md)
- [D-161](decisions/D-161.md) 2026-11-26 — Market type is built on the register datasets: an ordered-rules derive kind, a seventh value, a coverage guard. Later: [D-177](decisions/D-177.md)
- [D-144](decisions/D-144.md) 2026-11-18 — Colour is bound, and it sits in a second, narrower fact table of its own, not in the wide one
- [D-140](decisions/D-140.md) 2026-11-18 — Vehicle use in two forms: "Current use" over today's register, and "Registered as", use at first registration
- [D-136](decisions/D-136.md) 2026-11-18 — Each build writes how strongly every pair of a dataset's dimensions moves together, and marks non-findings
- [D-132](decisions/D-132.md) 2026-11-18 — Build offers power and the gearbox as breakdowns, starting narrowed to where each is recorded
- [D-129](decisions/D-129.md) 2026-11-17 — What `NUMBER_OF_AXLES` records: axles on heavy vehicles, zero or two on light ones, so the field is withdrawn
- [D-128](decisions/D-128.md) 2026-11-17 — Power in bands and the gearbox in four groups: two fields recorded for NZ-new vehicles only
- [D-126](decisions/D-126.md) 2026-11-17 — Region slice takes the small-cell rule now; pinned link loads its snapshot's cube; axles field checked first. Later: [D-127](decisions/D-127.md), [D-131](decisions/D-131.md), [D-134](decisions/D-134.md)
- [D-122](decisions/D-122.md) 2026-11-17 — The three fields of D-116 as breakdowns of Build: a class is not crossed with the type it rolls up to. Later: [D-137](decisions/D-137.md)
- [D-121](decisions/D-121.md) 2026-11-17 — NZTA's vehicle class labels: the supplied table is checked against the register and put in `class_map.csv`
- [D-119](decisions/D-119.md) 2026-11-17 — Where the line between mild and full hybrid is drawn, and Subaru's hybrids classed under it. Later: [D-120](decisions/D-120.md)
- [D-116](decisions/D-116.md) 2026-11-17 — Three register fields bound on the wide fact table: the assembly flag, NZTA's class code, and seats in bands. Later: [D-121](decisions/D-121.md), [D-122](decisions/D-122.md), [D-144](decisions/D-144.md)
- [D-109](decisions/D-109.md) 2026-11-17 — One rule for months with nothing counted, a ranking's precision floor, reserved values in Build, the load gate
- [D-107](decisions/D-107.md) 2026-11-16 — The audit's site-side fixes: shared ranks for ties, what the guards do, and wording that matches the site. Later: [D-109](decisions/D-109.md)
- [D-095](decisions/D-095.md) 2026-11-15 — NZTA's vehicle type becomes a dimension, so completeness shows by vehicle type and against Stats NZ's count. Later: [D-098](decisions/D-098.md)
- [D-090](decisions/D-090.md) 2026-11-14 — The data map is finished: config/data_map.json, privacy classes proposed for the user, two roll-ups dropped. Later: [D-096](decisions/D-096.md), [D-136](decisions/D-136.md)
- [D-087](decisions/D-087.md) 2026-11-14 — `registrations_flow` is defined: what it counts, what Vehicle Status means, and that usage is today's
- [D-079](decisions/D-079.md) 2026-11-13 — VIN11 checked: no model year for used imports, one for about four in ten NZ-new; nothing derived
- [D-033](decisions/D-033.md) 2026-10-19 — METRICS.md's April 2020 case and threshold figures are re-measured against the cube
- [D-031](decisions/D-031.md) 2026-10-19 — /method restates METRICS.md in plain words, with its thresholds read from config
- [D-018](decisions/D-018.md) 2026-09-12 — Derived measures render through the existing five shapes via a registry
- [D-015](decisions/D-015.md) 2026-09-12 — The share measure has two suppression guards
- [D-005](decisions/D-005.md) 2026-09-11 — Age measures scoped to used imports
- [D-004](decisions/D-004.md) 2026-09-11 — The snapshot measures survivors, so it is named registrations_surviving

## Privacy, owner fields and small counts

Owner fields, buyer type and usage, small counts, what is never published or pulled.

- [D-194](decisions/D-194.md) 2026-12-22 — The first-read files gain NZTA's class, the number of seats and the country of manufacture, from December 2026's file on
- [D-186](decisions/D-186.md) 2026-12-02 — The month as first read is kept in the repository at a grain of single vehicles, with no owner, place or VIN field. Later: [D-194](decisions/D-194.md)
- [D-179](decisions/D-179.md) 2026-12-01 — NZTA's dashboard is exported by a saved script in the user's browser, counts only
- [D-176](decisions/D-176.md) 2026-11-30 — The user's rules of 30 November: sections the trade's way, a place's makeup on the map, no count left out
- [D-174](decisions/D-174.md) 2026-11-30 — The user's answers of 29 November: true brand figures under All, a card of recorded use, old uploads removed. Later: [D-176](decisions/D-176.md)
- [D-173](decisions/D-173.md) 2026-11-29 — The user lifts the rule that the kind of owner is never shown beside a place. Later: [D-174](decisions/D-174.md), [D-176](decisions/D-176.md)
- [D-171](decisions/D-171.md) 2026-11-28 — The map's second round, reviewed: a 12-month brand period that broke "by calendar year only" is dropped
- [D-170](decisions/D-170.md) 2026-11-28 — The user confirms the narrower form of the location rule by putting that build on vcore.co.nz
- [D-169](decisions/D-169.md) 2026-11-28 — On the development copy the location tables use the narrower form of the rule; brands open on the top five. Later: [D-170](decisions/D-170.md)
- [D-168](decisions/D-168.md) 2026-11-28 — Location figures are shown in the preview: regions, districts and postcodes, with brands by year. Later: [D-169](decisions/D-169.md), [D-171](decisions/D-171.md), [D-172](decisions/D-172.md), [D-173](decisions/D-173.md)
- [D-160](decisions/D-160.md) 2026-11-26 — A canvas chart broken down by buyer type starts on new vehicles
- [D-159](decisions/D-159.md) 2026-11-26 — Buyer type is published on New registrations in full; never put beside where the owner lives
- [D-144](decisions/D-144.md) 2026-11-18 — Colour is bound, and it sits in a second, narrower fact table of its own, not in the wide one
- [D-142](decisions/D-142.md) 2026-11-18 — Two follow-ups to D-139: a share on a hidden line total says so, a one-period ranking shows all
- [D-141](decisions/D-141.md) 2026-11-18 — The user approves publishing the first owner table: "Current use", alone and by vehicle type
- [D-140](decisions/D-140.md) 2026-11-18 — Vehicle use in two forms: "Current use" over today's register, and "Registered as", use at first registration
- [D-139](decisions/D-139.md) 2026-11-18 — The site draws a table under the small-cell rule with hidden cells hidden, and offers the fleet. Later: [D-141](decisions/D-141.md), [D-142](decisions/D-142.md)
- [D-135](decisions/D-135.md) 2026-11-18 — The vehicles registered today: a stock dataset (`fleet`) of usage by vehicle type, and a pair rule. Later: [D-141](decisions/D-141.md)
- [D-134](decisions/D-134.md) 2026-11-18 — The user's answers of 18 November: October rebuilt, first owner table is the fleet by usage as it is today
- [D-133](decisions/D-133.md) 2026-11-18 — Two follow-ups to D-130: the reserved-value test must compare, and a ratio's second dataset is checked. Later: [D-139](decisions/D-139.md)
- [D-131](decisions/D-131.md) 2026-11-17 — A pinned link reads its own snapshot's figures where the deploy has kept that snapshot's cube. Later: [D-146](decisions/D-146.md)
- [D-130](decisions/D-130.md) 2026-11-18 — The site never turns a hidden count into a number: a slice with a hidden cell is refused, questions blocked. Later: [D-133](decisions/D-133.md), [D-139](decisions/D-139.md)
- [D-127](decisions/D-127.md) 2026-11-17 — The small-cell rule: the `region` slice hides cells under 10 vehicles, with a second rule for totals. Later: [D-130](decisions/D-130.md), [D-134](decisions/D-134.md), [D-135](decisions/D-135.md), [D-176](decisions/D-176.md)
- [D-126](decisions/D-126.md) 2026-11-17 — Region slice takes the small-cell rule now; pinned link loads its snapshot's cube; axles field checked first. Later: [D-127](decisions/D-127.md), [D-131](decisions/D-131.md), [D-134](decisions/D-134.md)
- [D-120](decisions/D-120.md) 2026-11-17 — The user's answers of 17 November: trade lists a private check, class labels supplied, hybrid line stands. Later: [D-121](decisions/D-121.md), [D-126](decisions/D-126.md), [D-127](decisions/D-127.md)
- [D-097](decisions/D-097.md) 2026-11-16 — The two supplied stores are committed to the repository, so GitHub's builds make both datasets. Later: [D-108](decisions/D-108.md)
- [D-096](decisions/D-096.md) 2026-11-16 — The user's answers to parked questions: where supplied counts live, About page, privacy classes, owner rule. Later: [D-106](decisions/D-106.md), [D-126](decisions/D-126.md), [D-159](decisions/D-159.md)
- [D-090](decisions/D-090.md) 2026-11-14 — The data map is finished: config/data_map.json, privacy classes proposed for the user, two roll-ups dropped. Later: [D-096](decisions/D-096.md), [D-136](decisions/D-136.md)
- [D-084](decisions/D-084.md) 2026-11-14 — NZTA's registrations dashboard becomes a source: true registrations from January 2021, from hand exports. Later: [D-158](decisions/D-158.md)
- [D-082](decisions/D-082.md) 2026-11-14 — Work order 1: what claude may do without asking, what it never does, and one report at the end. Later: [D-120](decisions/D-120.md), [D-147](decisions/D-147.md)
- [D-079](decisions/D-079.md) 2026-11-13 — VIN11 checked: no model year for used imports, one for about four in ten NZ-new; nothing derived
- [D-078](decisions/D-078.md) 2026-11-13 — Fact table leaves out the owner's region until the Stage 2 privacy review; #42 and #36 merge; D-058 corrected
- [D-077](decisions/D-077.md) 2026-11-13 — The user's answers on the dashboard, the ui/explore merges and the queue; the fact table held for a question
- [D-076](decisions/D-076.md) 2026-11-13 — `VIN11` and `POSTCODE` are kept in the private archive only and neither is published. Later: [D-176](decisions/D-176.md)
- [D-075](decisions/D-075.md) 2026-11-13 — NZTA's registrations dashboard, read from one hand export: whether it becomes a source (proposed). Later: [D-084](decisions/D-084.md)
- [D-071](decisions/D-071.md) 2026-11-13 — D-063 as built: the archive job pulls for itself; the file, its name, and what happens when it fails. Later: [D-076](decisions/D-076.md)
- [D-067](decisions/D-067.md) 2026-11-13 — The archive's repository, token and secret: the names the setup steps use. Later: [D-069](decisions/D-069.md), [D-071](decisions/D-071.md)
- [D-066](decisions/D-066.md) 2026-11-13 — Stage 0 answers: October is built, the gate has passed, the freeze is lifted; D-063 to D-065 accepted. Later: [D-076](decisions/D-076.md)
- [D-063](decisions/D-063.md) 2026-11-13 — The archive: keep each month's whole snapshot, every field, as one file outside git (proposed). Later: [D-066](decisions/D-066.md), [D-071](decisions/D-071.md), [D-076](decisions/D-076.md)
- [D-015](decisions/D-015.md) 2026-09-12 — The share measure has two suppression guards

## Location: regions, districts, postcodes and maps

Figures by where the owner lives, boundaries, market areas.

- [D-176](decisions/D-176.md) 2026-11-30 — The user's rules of 30 November: sections the trade's way, a place's makeup on the map, no count left out
- [D-174](decisions/D-174.md) 2026-11-30 — The user's answers of 29 November: true brand figures under All, a card of recorded use, old uploads removed. Later: [D-176](decisions/D-176.md)
- [D-173](decisions/D-173.md) 2026-11-29 — The user lifts the rule that the kind of owner is never shown beside a place. Later: [D-174](decisions/D-174.md), [D-176](decisions/D-176.md)
- [D-172](decisions/D-172.md) 2026-11-29 — The preview's Areas map shows one place at a time: country by region, region by district, district by postcode. Later: [D-173](decisions/D-173.md)
- [D-171](decisions/D-171.md) 2026-11-28 — The map's second round, reviewed: a 12-month brand period that broke "by calendar year only" is dropped
- [D-170](decisions/D-170.md) 2026-11-28 — The user confirms the narrower form of the location rule by putting that build on vcore.co.nz
- [D-169](decisions/D-169.md) 2026-11-28 — On the development copy the location tables use the narrower form of the rule; brands open on the top five. Later: [D-170](decisions/D-170.md)
- [D-168](decisions/D-168.md) 2026-11-28 — Location figures are shown in the preview: regions, districts and postcodes, with brands by year. Later: [D-169](decisions/D-169.md), [D-171](decisions/D-171.md), [D-172](decisions/D-172.md), [D-173](decisions/D-173.md)
- [D-166](decisions/D-166.md) 2026-11-27 — vcore.co.nz shows the preview to the experts from a Pages project of its own; open, and not for search results. Later: [D-173](decisions/D-173.md)
- [D-078](decisions/D-078.md) 2026-11-13 — Fact table leaves out the owner's region until the Stage 2 privacy review; #42 and #36 merge; D-058 corrected
- [D-054](decisions/D-054.md) 2026-10-22 — The map: Stats NZ's coastline-clipped region outlines, refreshed by a script, offered on the Build page only. Later: [D-057](decisions/D-057.md)
- [D-024](decisions/D-024.md) 2026-09-13 — Reasons for the canon cut in D-020

## Accuracy against published figures

The MIA, the MTA's vstat and Stats NZ beside ours, reconciliation, known gaps, older months.

- [D-187](decisions/D-187.md) 2026-12-02 — New-vehicle counts come from the register as first read, from the first frozen month on
- [D-172](decisions/D-172.md) 2026-11-29 — The preview's Areas map shows one place at a time: country by region, region by district, district by postcode. Later: [D-173](decisions/D-173.md)
- [D-167](decisions/D-167.md) 2026-11-27 — The set-and-forget design after review: its figures hold, and four of its six changes cannot be built
- [D-164](decisions/D-164.md) 2026-11-27 — A working preview comes first, light vehicles by default; three rules: set and forget, every brand apart. Later: [D-165](decisions/D-165.md), [D-167](decisions/D-167.md), [D-176](decisions/D-176.md)
- [D-155](decisions/D-155.md) 2026-11-25 — Market type: the owner's answers to D-154 (motor caravans, special purpose, "Not yet classified"). Later: [D-161](decisions/D-161.md)
- [D-154](decisions/D-154.md) 2026-11-25 — Market type: an ordered rule table for Passenger, SUV, Light commercial, Heavy commercial and Other, not built. Later: [D-155](decisions/D-155.md)
- [D-153](decisions/D-153.md) 2026-11-24 — A source restating its own figure by 5% or more warns and does not stop the build; a gap to ours still does
- [D-152](decisions/D-152.md) 2026-11-24 — A Scoop link is kept only where no news page gives the same MIA figure: 35 of 41 rows moved
- [D-151](decisions/D-151.md) 2026-11-24 — The MIA's figures come only from what it releases publicly: 53 figures from releases and news. Later: [D-152](decisions/D-152.md)
- [D-150](decisions/D-150.md) 2026-11-24 — A passenger, commercial or total figure 5% or more from ours stops a build; two labels added. Later: [D-153](decisions/D-153.md)
- [D-149](decisions/D-149.md) 2026-11-23 — The accuracy guard: published figures in two files, a reconciliation step, `reconciliation.json`. Later: [D-150](decisions/D-150.md), [D-151](decisions/D-151.md)
- [D-148](decisions/D-148.md) 2026-11-23 — Work order 3: four lanes worked in parallel, the accuracy guard, and Build folded into the canvas
- [D-118](decisions/D-118.md) 2026-11-17 — The wider scope of true registrations on the site: Build, two Explore charts, a guard, /differences. Later: [D-124](decisions/D-124.md), [D-157](decisions/D-157.md)
- [D-117](decisions/D-117.md) 2026-11-17 — SUV or car, per nameplate: the first slice of `model_segment.csv`, the maker's own categorisation as its rule. Later: [D-123](decisions/D-123.md), [D-145](decisions/D-145.md)
- [D-108](decisions/D-108.md) 2026-11-16 — The audit's pipeline findings: hybrid nameplates, mild split threshold, model cap ties, scope refusal. Later: [D-110](decisions/D-110.md)
- [D-106](decisions/D-106.md) 2026-11-16 — The user's answers of 16 November: a total on the trade's basis, the code's licence, who runs the site
- [D-105](decisions/D-105.md) 2026-11-16 — The site's figures set beside published ones: what was measured, and three statements corrected. Later: [D-106](decisions/D-106.md), [D-118](decisions/D-118.md), [D-149](decisions/D-149.md)
- [D-104](decisions/D-104.md) 2026-11-16 — The engine comes first and must be right; the public site waits; figures are checked against outside sources
- [D-098](decisions/D-098.md) 2026-11-16 — The long-run cars and completeness by vehicle type are on the site: three charts, one more completeness chart
- [D-095](decisions/D-095.md) 2026-11-15 — NZTA's vehicle type becomes a dimension, so completeness shows by vehicle type and against Stats NZ's count. Later: [D-098](decisions/D-098.md)
- [D-093](decisions/D-093.md) 2026-11-15 — True registrations on the site: an Explore group, what Build counts, a ranking for any month, completeness
- [D-087](decisions/D-087.md) 2026-11-14 — `registrations_flow` is defined: what it counts, what Vehicle Status means, and that usage is today's
- [D-075](decisions/D-075.md) 2026-11-13 — NZTA's registrations dashboard, read from one hand export: whether it becomes a source (proposed). Later: [D-084](decisions/D-084.md)
- [D-065](decisions/D-065.md) 2026-11-13 — True registration totals from Stats NZ's Infoshare series now (drafted for the user to accept). Later: [D-066](decisions/D-066.md)
- [D-033](decisions/D-033.md) 2026-10-19 — METRICS.md's April 2020 case and threshold figures are re-measured against the cube
- [D-032](decisions/D-032.md) 2026-10-19 — Shares on survivors data are skewed by uneven scrappage, and the site says so
- [D-030](decisions/D-030.md) 2026-10-19 — Caveats 1 and 7 say only what the data shows. Later: [D-105](decisions/D-105.md)
- [D-028](decisions/D-028.md) 2026-10-19 — Gemini's extras become one internal /sense-check page; the international benchmark is deleted

## The site: Explore, the canvas, shapes and design

Pages in `src/`, presets, the six shapes, chart rules, design tokens, accessibility, page speed.

- [D-176](decisions/D-176.md) 2026-11-30 — The user's rules of 30 November: sections the trade's way, a place's makeup on the map, no count left out
- [D-163](decisions/D-163.md) 2026-11-27 — The user accepts the new UI's design and structure, for building
- [D-162](decisions/D-162.md) 2026-11-27 — The public site's UI is designed again, as pages the visitor can re-ask; Impeccable joins the repository. Later: [D-163](decisions/D-163.md)
- [D-160](decisions/D-160.md) 2026-11-26 — A canvas chart broken down by buyer type starts on new vehicles
- [D-158](decisions/D-158.md) 2026-11-25 — One dataset, "New registrations": five vehicle types, new and used; both older datasets retired
- [D-156](decisions/D-156.md) 2026-11-25 — The canvas's first chart is held to 3.0 s: a byte limit and a timed check that both fail a pull request
- [D-148](decisions/D-148.md) 2026-11-23 — Work order 3: four lanes worked in parallel, the accuracy guard, and Build folded into the canvas
- [D-147](decisions/D-147.md) 2026-11-20 — Work order 2: lean process rules, the canvas page's rules in CLAUDE.md, and D-001 to D-140 moved to an archive. Later: [D-148](decisions/D-148.md), [D-175](decisions/D-175.md)
- [D-142](decisions/D-142.md) 2026-11-18 — Two follow-ups to D-139: a share on a hidden line total says so, a one-period ranking shows all
- [D-139](decisions/D-139.md) 2026-11-18 — The site draws a table under the small-cell rule with hidden cells hidden, and offers the fleet. Later: [D-141](decisions/D-141.md), [D-142](decisions/D-142.md)
- [D-138](decisions/D-138.md) 2026-11-18 — The user's end state for the site: a self-serve analytics canvas, noted for later, nothing changed now
- [D-137](decisions/D-137.md) 2026-11-18 — Four site follow-ups: missing-value links told so, one-line field notes, wider lint, pinned line
- [D-133](decisions/D-133.md) 2026-11-18 — Two follow-ups to D-130: the reserved-value test must compare, and a ratio's second dataset is checked. Later: [D-139](decisions/D-139.md)
- [D-132](decisions/D-132.md) 2026-11-18 — Build offers power and the gearbox as breakdowns, starting narrowed to where each is recorded
- [D-131](decisions/D-131.md) 2026-11-17 — A pinned link reads its own snapshot's figures where the deploy has kept that snapshot's cube. Later: [D-146](decisions/D-146.md)
- [D-130](decisions/D-130.md) 2026-11-18 — The site never turns a hidden count into a number: a slice with a hidden cell is refused, questions blocked. Later: [D-133](decisions/D-133.md), [D-139](decisions/D-139.md)
- [D-126](decisions/D-126.md) 2026-11-17 — Region slice takes the small-cell rule now; pinned link loads its snapshot's cube; axles field checked first. Later: [D-127](decisions/D-127.md), [D-131](decisions/D-131.md), [D-134](decisions/D-134.md)
- [D-125](decisions/D-125.md) 2026-11-17 — "My questions": a saved question is a Build link kept in the browser; a pin holds a window, not a snapshot. Later: [D-131](decisions/D-131.md), [D-137](decisions/D-137.md)
- [D-124](decisions/D-124.md) 2026-11-17 — Hybrids, full or mild, as one figure: the powertrain group as a roll-up dimension
- [D-122](decisions/D-122.md) 2026-11-17 — The three fields of D-116 as breakdowns of Build: a class is not crossed with the type it rolls up to. Later: [D-137](decisions/D-137.md)
- [D-118](decisions/D-118.md) 2026-11-17 — The wider scope of true registrations on the site: Build, two Explore charts, a guard, /differences. Later: [D-124](decisions/D-124.md), [D-157](decisions/D-157.md)
- [D-114](decisions/D-114.md) 2026-11-17 — The sixth shape: `matrix` has a renderer, and Build gets a second breakdown. Later: [D-118](decisions/D-118.md)
- [D-112](decisions/D-112.md) 2026-11-17 — A build's warnings reach someone: the Monthly build's summary page lists them worst first
- [D-111](decisions/D-111.md) 2026-11-17 — The question builder: ranking chosen values, conditions as removable lines, and the file of figures
- [D-109](decisions/D-109.md) 2026-11-17 — One rule for months with nothing counted, a ranking's precision floor, reserved values in Build, the load gate
- [D-107](decisions/D-107.md) 2026-11-16 — The audit's site-side fixes: shared ranks for ties, what the guards do, and wording that matches the site. Later: [D-109](decisions/D-109.md)
- [D-101](decisions/D-101.md) 2026-11-16 — Pull requests also run the site's tests, its typecheck and the query service prototype's tests
- [D-100](decisions/D-100.md) 2026-11-16 — The chart rules: one table in config says which shapes fit a question, and Build and the resolver read it. Later: [D-120](decisions/D-120.md)
- [D-099](decisions/D-099.md) 2026-11-16 — First load: code and processor work trimmed, Explore fetches its first chart only; 3 second target not met
- [D-098](decisions/D-098.md) 2026-11-16 — The long-run cars and completeness by vehicle type are on the site: three charts, one more completeness chart
- [D-093](decisions/D-093.md) 2026-11-15 — True registrations on the site: an Explore group, what Build counts, a ranking for any month, completeness
- [D-091](decisions/D-091.md) 2026-11-14 — The query service: question format and checks specified, a local prototype measured, one hosting way proposed
- [D-089](decisions/D-089.md) 2026-11-14 — The site's small follow-ups: visitor wording moves onto the dimensions, a filter narrows markers in part
- [D-086](decisions/D-086.md) 2026-11-14 — Three public pages, their words in config, and a corrections log as data. Later: [D-105](decisions/D-105.md)
- [D-083](decisions/D-083.md) 2026-11-14 — A sixth shape, `matrix`, is approved. Later: [D-114](decisions/D-114.md)
- [D-074](decisions/D-074.md) 2026-11-13 — What the screenshots called for: October figures recomputed, plain words on /caveats, phone ranking table
- [D-061](decisions/D-061.md) 2026-10-22 — What the independent review of the fact table and the question builder changed. Later: [D-062](decisions/D-062.md)
- [D-060](decisions/D-060.md) 2026-10-22 — The question builder: what it asks, and the choices inside it. Later: [D-061](decisions/D-061.md)
- [D-059](decisions/D-059.md) 2026-10-22 — The user approves D-058's three rule changes
- [D-058](decisions/D-058.md) 2026-10-22 — Free exploration: one fact table the browser aggregates, and a question builder over it (proposed). Later: [D-059](decisions/D-059.md), [D-077](decisions/D-077.md), [D-078](decisions/D-078.md)
- [D-057](decisions/D-057.md) 2026-10-22 — What the independent review of the six pushed branches changed
- [D-054](decisions/D-054.md) 2026-10-22 — The map: Stats NZ's coastline-clipped region outlines, refreshed by a script, offered on the Build page only. Later: [D-057](decisions/D-057.md)
- [D-053](decisions/D-053.md) 2026-10-22 — The site serves filtered datasets and preset filters from pair slices, built against a dry-run cube
- [D-052](decisions/D-052.md) 2026-10-22 — "Change this chart" opens an Explore chart on the Build page, and every renderer shares one readout
- [D-050](decisions/D-050.md) 2026-10-22 — Manufacturer group is high cardinality, so a 12-month window ranks it
- [D-046](decisions/D-046.md) 2026-10-21 — Reserved values keep their own line on a capped mix chart (supersedes the fold)
- [D-045](decisions/D-045.md) 2026-10-21 — A 12-month ranking in the time row, wherever the breakdown ranks. Later: [D-050](decisions/D-050.md)
- [D-044](decisions/D-044.md) 2026-10-21 — The Build page: a sentence of what the cube can honestly answer, share only for now. Later: [D-046](decisions/D-046.md), [D-060](decisions/D-060.md)
- [D-042](decisions/D-042.md) 2026-10-21 — One row of time options per chart, and visitor wording in a public_copy block. Later: [D-089](decisions/D-089.md)
- [D-041](decisions/D-041.md) 2026-10-21 — The Explore page is built for visitors now, local only until the 8 November gate; diagnostics move to /status. Later: [D-042](decisions/D-042.md)
- [D-039](decisions/D-039.md) 2026-10-21 — Event marker labels are laid out in pixels and kept inside the frame
- [D-037](decisions/D-037.md) 2026-10-21 — brand-share shows its make-scoped events
- [D-036](decisions/D-036.md) 2026-10-21 — The concentration note says what a falling top-5 share can mean, not only one cause
- [D-035](decisions/D-035.md) 2026-10-19 — A mix chart without top_n draws every group with vehicles in its drawn window
- [D-029](decisions/D-029.md) 2026-10-19 — model-leaderboard waits on step 1b again; the league renderer stays
- [D-028](decisions/D-028.md) 2026-10-19 — Gemini's extras become one internal /sense-check page; the international benchmark is deleted
- [D-027](decisions/D-027.md) 2026-10-19 — UI work on ui/explore returns to Claude; agents may push their own branches
- [D-024](decisions/D-024.md) 2026-09-13 — Reasons for the canon cut in D-020
- [D-021](decisions/D-021.md) 2026-09-13 — Design system: Source Serif 4 + IBM Plex Sans, 8-colour line palette
- [D-020](decisions/D-020.md) 2026-09-13 — UI work continues on ui/explore with a hard boundary; canon cut from 26 to 9. Later: [D-024](decisions/D-024.md), [D-066](decisions/D-066.md)
- [D-018](decisions/D-018.md) 2026-09-12 — Derived measures render through the existing five shapes via a registry
- [D-017](decisions/D-017.md) 2026-09-12 — Mix-chart defaults are driven by config
- [D-016](decisions/D-016.md) 2026-09-12 — Every preset carries status and requires; the UI cross-checks them
- [D-014](decisions/D-014.md) 2026-09-12 — A local reference UI before the gate

## Words on screen

Generated sentences and templates, labels and names shown to a reader, caveats and method text.

- [D-142](decisions/D-142.md) 2026-11-18 — Two follow-ups to D-139: a share on a hidden line total says so, a one-period ranking shows all
- [D-137](decisions/D-137.md) 2026-11-18 — Four site follow-ups: missing-value links told so, one-line field notes, wider lint, pinned line
- [D-132](decisions/D-132.md) 2026-11-18 — Build offers power and the gearbox as breakdowns, starting narrowed to where each is recorded
- [D-125](decisions/D-125.md) 2026-11-17 — "My questions": a saved question is a Build link kept in the browser; a pin holds a window, not a snapshot. Later: [D-131](decisions/D-131.md), [D-137](decisions/D-137.md)
- [D-122](decisions/D-122.md) 2026-11-17 — The three fields of D-116 as breakdowns of Build: a class is not crossed with the type it rolls up to. Later: [D-137](decisions/D-137.md)
- [D-111](decisions/D-111.md) 2026-11-17 — The question builder: ranking chosen values, conditions as removable lines, and the file of figures
- [D-107](decisions/D-107.md) 2026-11-16 — The audit's site-side fixes: shared ranks for ties, what the guards do, and wording that matches the site. Later: [D-109](decisions/D-109.md)
- [D-105](decisions/D-105.md) 2026-11-16 — The site's figures set beside published ones: what was measured, and three statements corrected. Later: [D-106](decisions/D-106.md), [D-118](decisions/D-118.md), [D-149](decisions/D-149.md)
- [D-089](decisions/D-089.md) 2026-11-14 — The site's small follow-ups: visitor wording moves onto the dimensions, a filter narrows markers in part
- [D-086](decisions/D-086.md) 2026-11-14 — Three public pages, their words in config, and a corrections log as data. Later: [D-105](decisions/D-105.md)
- [D-074](decisions/D-074.md) 2026-11-13 — What the screenshots called for: October figures recomputed, plain words on /caveats, phone ranking table
- [D-062](decisions/D-062.md) 2026-11-13 — CLAUDE.md for the next stage: the goal, generated narrative, model-level lookups, explicit sub-agent models
- [D-042](decisions/D-042.md) 2026-10-21 — One row of time options per chart, and visitor wording in a public_copy block. Later: [D-089](decisions/D-089.md)
- [D-036](decisions/D-036.md) 2026-10-21 — The concentration note says what a falling top-5 share can mean, not only one cause
- [D-034](decisions/D-034.md) 2026-10-19 — /method explains event markers, "All other" and the labels for values with no name
- [D-032](decisions/D-032.md) 2026-10-19 — Shares on survivors data are skewed by uneven scrappage, and the site says so
- [D-031](decisions/D-031.md) 2026-10-19 — /method restates METRICS.md in plain words, with its thresholds read from config
- [D-030](decisions/D-030.md) 2026-10-19 — Caveats 1 and 7 say only what the data shows. Later: [D-105](decisions/D-105.md)

## The events layer

`events.csv`, mechanisms, markers on charts.

- [D-089](decisions/D-089.md) 2026-11-14 — The site's small follow-ups: visitor wording moves onto the dimensions, a filter narrows markers in part
- [D-051](decisions/D-051.md) 2026-10-22 — The golden build reads frozen events, so adding an event is not a contract change
- [D-049](decisions/D-049.md) 2026-10-22 — A brand renaming is a measurement event, even where the registry hides the step
- [D-039](decisions/D-039.md) 2026-10-21 — Event marker labels are laid out in pixels and kept inside the frame
- [D-038](decisions/D-038.md) 2026-10-21 — EVENTS_LAYER.md's rendering rules describe the code as it runs
- [D-037](decisions/D-037.md) 2026-10-21 — brand-share shows its make-scoped events
- [D-034](decisions/D-034.md) 2026-10-19 — /method explains event markers, "All other" and the labels for values with no name

## Hosting, deploy and going public

Cloudflare Pages, releases, vcore.co.nz, search indexing, licence and attribution.

- [D-166](decisions/D-166.md) 2026-11-27 — vcore.co.nz shows the preview to the experts from a Pages project of its own; open, and not for search results. Later: [D-173](decisions/D-173.md)
- [D-165](decisions/D-165.md) 2026-11-27 — The user confirms GWM as one brand; the stakeholder preview goes to a Cloudflare Pages project of its own. Later: [D-166](decisions/D-166.md)
- [D-146](decisions/D-146.md) 2026-11-18 — The deploy finds the newest cube past the first hundred releases, and fails before upload past host limits
- [D-141](decisions/D-141.md) 2026-11-18 — The user approves publishing the first owner table: "Current use", alone and by vehicle type
- [D-131](decisions/D-131.md) 2026-11-17 — A pinned link reads its own snapshot's figures where the deploy has kept that snapshot's cube. Later: [D-146](decisions/D-146.md)
- [D-106](decisions/D-106.md) 2026-11-16 — The user's answers of 16 November: a total on the trade's basis, the code's licence, who runs the site
- [D-099](decisions/D-099.md) 2026-11-16 — First load: code and processor work trimmed, Explore fetches its first chart only; 3 second target not met
- [D-096](decisions/D-096.md) 2026-11-16 — The user's answers to parked questions: where supplied counts live, About page, privacy classes, owner rule. Later: [D-106](decisions/D-106.md), [D-126](decisions/D-126.md), [D-159](decisions/D-159.md)
- [D-091](decisions/D-091.md) 2026-11-14 — The query service: question format and checks specified, a local prototype measured, one hosting way proposed
- [D-088](decisions/D-088.md) 2026-11-14 — The pipeline's small follow-ups: clearer aborts and three workflow hardenings
- [D-086](decisions/D-086.md) 2026-11-14 — Three public pages, their words in config, and a corrections log as data. Later: [D-105](decisions/D-105.md)
- [D-081](decisions/D-081.md) 2026-11-14 — The user's second answers: #46 merges; hard rules 7 and 8 reworded; October forced only if source unchanged. Later: [D-120](decisions/D-120.md)
- [D-080](decisions/D-080.md) 2026-11-14 — The user's answers: #45 merges; ui/explore into main asked for by number; nothing public without asking
- [D-072](decisions/D-072.md) 2026-11-13 — The Cloudflare upload is a job of its own behind the environment `production`, switched on by a variable
- [D-070](decisions/D-070.md) 2026-11-13 — D-064 as built: what the daily run decides, and the choices D-064 left open
- [D-057](decisions/D-057.md) 2026-10-22 — What the independent review of the six pushed branches changed
- [D-056](decisions/D-056.md) 2026-10-22 — Deploy by D-055's option (C), without the internal pages. Later: [D-057](decisions/D-057.md)
- [D-055](decisions/D-055.md) 2026-10-22 — Deploying to Cloudflare Pages: how the cube reaches the site (proposed). Later: [D-056](decisions/D-056.md)
- [D-054](decisions/D-054.md) 2026-10-22 — The map: Stats NZ's coastline-clipped region outlines, refreshed by a script, offered on the Build page only. Later: [D-057](decisions/D-057.md)

## The stakeholder preview

The preview built outside the repository: what it shows, its rules, what went to vcore.co.nz.

- [D-188](decisions/D-188.md) 2026-12-02 — The preview is the product; the site in `src/` is not rebuilt
- [D-174](decisions/D-174.md) 2026-11-30 — The user's answers of 29 November: true brand figures under All, a card of recorded use, old uploads removed. Later: [D-176](decisions/D-176.md)
- [D-173](decisions/D-173.md) 2026-11-29 — The user lifts the rule that the kind of owner is never shown beside a place. Later: [D-174](decisions/D-174.md), [D-176](decisions/D-176.md)
- [D-172](decisions/D-172.md) 2026-11-29 — The preview's Areas map shows one place at a time: country by region, region by district, district by postcode. Later: [D-173](decisions/D-173.md)
- [D-171](decisions/D-171.md) 2026-11-28 — The map's second round, reviewed: a 12-month brand period that broke "by calendar year only" is dropped
- [D-170](decisions/D-170.md) 2026-11-28 — The user confirms the narrower form of the location rule by putting that build on vcore.co.nz
- [D-169](decisions/D-169.md) 2026-11-28 — On the development copy the location tables use the narrower form of the rule; brands open on the top five. Later: [D-170](decisions/D-170.md)
- [D-168](decisions/D-168.md) 2026-11-28 — Location figures are shown in the preview: regions, districts and postcodes, with brands by year. Later: [D-169](decisions/D-169.md), [D-171](decisions/D-171.md), [D-172](decisions/D-172.md), [D-173](decisions/D-173.md)
- [D-166](decisions/D-166.md) 2026-11-27 — vcore.co.nz shows the preview to the experts from a Pages project of its own; open, and not for search results. Later: [D-173](decisions/D-173.md)
- [D-165](decisions/D-165.md) 2026-11-27 — The user confirms GWM as one brand; the stakeholder preview goes to a Cloudflare Pages project of its own. Later: [D-166](decisions/D-166.md)
- [D-164](decisions/D-164.md) 2026-11-27 — A working preview comes first, light vehicles by default; three rules: set and forget, every brand apart. Later: [D-165](decisions/D-165.md), [D-167](decisions/D-167.md), [D-176](decisions/D-176.md)

## How the work is done

Work orders, lanes, reviews, tests and CI, sub-agents, branches and merges, the docs themselves.

- [D-178](decisions/D-178.md) 2026-11-30 — The pipeline tests run in parallel with pytest-xdist, and DuckDB's threads are shared between the workers
- [D-175](decisions/D-175.md) 2026-11-30 — Every decision record is a file of its own, with an index by number and an index by topic
- [D-164](decisions/D-164.md) 2026-11-27 — A working preview comes first, light vehicles by default; three rules: set and forget, every brand apart. Later: [D-165](decisions/D-165.md), [D-167](decisions/D-167.md), [D-176](decisions/D-176.md)
- [D-162](decisions/D-162.md) 2026-11-27 — The public site's UI is designed again, as pages the visitor can re-ask; Impeccable joins the repository. Later: [D-163](decisions/D-163.md)
- [D-156](decisions/D-156.md) 2026-11-25 — The canvas's first chart is held to 3.0 s: a byte limit and a timed check that both fail a pull request
- [D-148](decisions/D-148.md) 2026-11-23 — Work order 3: four lanes worked in parallel, the accuracy guard, and Build folded into the canvas
- [D-147](decisions/D-147.md) 2026-11-20 — Work order 2: lean process rules, the canvas page's rules in CLAUDE.md, and D-001 to D-140 moved to an archive. Later: [D-148](decisions/D-148.md), [D-175](decisions/D-175.md)
- [D-138](decisions/D-138.md) 2026-11-18 — The user's end state for the site: a self-serve analytics canvas, noted for later, nothing changed now
- [D-120](decisions/D-120.md) 2026-11-17 — The user's answers of 17 November: trade lists a private check, class labels supplied, hybrid line stands. Later: [D-121](decisions/D-121.md), [D-126](decisions/D-126.md), [D-127](decisions/D-127.md)
- [D-104](decisions/D-104.md) 2026-11-16 — The engine comes first and must be right; the public site waits; figures are checked against outside sources
- [D-101](decisions/D-101.md) 2026-11-16 — Pull requests also run the site's tests, its typecheck and the query service prototype's tests
- [D-085](decisions/D-085.md) 2026-11-14 — Six sub-agent definitions, each naming its model, and a test on every pull request
- [D-082](decisions/D-082.md) 2026-11-14 — Work order 1: what claude may do without asking, what it never does, and one report at the end. Later: [D-120](decisions/D-120.md), [D-147](decisions/D-147.md)
- [D-081](decisions/D-081.md) 2026-11-14 — The user's second answers: #46 merges; hard rules 7 and 8 reworded; October forced only if source unchanged. Later: [D-120](decisions/D-120.md)
- [D-080](decisions/D-080.md) 2026-11-14 — The user's answers: #45 merges; ui/explore into main asked for by number; nothing public without asking
- [D-073](decisions/D-073.md) 2026-11-13 — The user's word on the merges: #37, #38 and #39 into main, the site stack into ui/explore
- [D-069](decisions/D-069.md) 2026-11-13 — The user's answers: the archive token is stored, the backup is off the disk, the fact table may merge
- [D-068](decisions/D-068.md) 2026-11-13 — What claude may do without asking again: merges under a reviewer, one forced run, the archive repository. Later: [D-069](decisions/D-069.md), [D-081](decisions/D-081.md)
- [D-066](decisions/D-066.md) 2026-11-13 — Stage 0 answers: October is built, the gate has passed, the freeze is lifted; D-063 to D-065 accepted. Later: [D-076](decisions/D-076.md)
- [D-062](decisions/D-062.md) 2026-11-13 — CLAUDE.md for the next stage: the goal, generated narrative, model-level lookups, explicit sub-agent models
- [D-057](decisions/D-057.md) 2026-10-22 — What the independent review of the six pushed branches changed
- [D-048](decisions/D-048.md) 2026-10-22 — Pull requests run the pipeline tests on the runner the monthly build uses
- [D-043](decisions/D-043.md) 2026-10-21 — Frozen-path work may be built on branches before the gate, kept off main until it passes. Later: [D-066](decisions/D-066.md)
- [D-041](decisions/D-041.md) 2026-10-21 — The Explore page is built for visitors now, local only until the 8 November gate; diagnostics move to /status. Later: [D-042](decisions/D-042.md)
- [D-040](decisions/D-040.md) 2026-10-21 — README describes the repo as it is; CLAUDE.md keeps its plan and says where the repo departs from it
- [D-027](decisions/D-027.md) 2026-10-19 — UI work on ui/explore returns to Claude; agents may push their own branches
- [D-026](decisions/D-026.md) 2026-10-19 — Adopt docs/CHECKPOINT.md; keep decisions in this one file. Later: [D-175](decisions/D-175.md)
- [D-025](decisions/D-025.md) 2026-09-13 — UI work on ui/explore handed to Gemini. Later: [D-027](decisions/D-027.md)
- [D-023](decisions/D-023.md) 2026-09-13 — Shared agent protocol for Claude Code and Gemini
- [D-022](decisions/D-022.md) 2026-09-13 — GitHub API access through the gh CLI only
- [D-020](decisions/D-020.md) 2026-09-13 — UI work continues on ui/explore with a hard boundary; canon cut from 26 to 9. Later: [D-024](decisions/D-024.md), [D-066](decisions/D-066.md)
- [D-019](decisions/D-019.md) 2026-09-12 — POST_GATE Part A ordering
- [D-014](decisions/D-014.md) 2026-09-12 — A local reference UI before the gate
- [D-013](decisions/D-013.md) 2026-09-12 — Freeze until the unattended-run gate; deferred work lives in POST_GATE.md. Later: [D-066](decisions/D-066.md)
- [D-002](decisions/D-002.md) 2026-09-11 — LF line endings everywhere; parquet is binary
- [D-001](decisions/D-001.md) 2026-09-11 — The starter kit is the specification

## Which record changed which

Taken from what each record says of earlier records, by number. The newest record is first. A record
that only builds on another is not listed.

- [D-197](decisions/D-197.md) extends [D-195](decisions/D-195.md): the list's rows are re-read under its order, with how to read a list that pools models or gives only a size; seven more gaps close
- [D-197](decisions/D-197.md) extends [D-196](decisions/D-196.md): 27 more corrections, 26 of them for a source with no model code
- [D-197](decisions/D-197.md) supersedes [D-177](decisions/D-177.md), [D-185](decisions/D-185.md): what the list's rows rest on; its three classes and its columns stand
- [D-196](decisions/D-196.md) extends [D-195](decisions/D-195.md): 14 of its 26 gaps close; the answers and the order of sources stand
- [D-196](decisions/D-196.md) supersedes [D-145](decisions/D-145.md): its four bounded Corolla rows only: the Corolla is one row, and a Corolla Cross has its own name
- [D-195](decisions/D-195.md) supersedes [D-177](decisions/D-177.md): which source decides car or SUV only: independent published lists in one order, the maker's word last
- [D-195](decisions/D-195.md) supersedes [D-185](decisions/D-185.md): the maker's page, New Zealand's or Australia's, now comes last
- [D-195](decisions/D-195.md) extends [D-193](decisions/D-193.md): the ruling of 11 December that kept the maker's word is replaced; the rule on an unlisted name's body stands
- [D-194](decisions/D-194.md) extends [D-186](decisions/D-186.md): three more fields in the first-read files from 2026-12 on; 2026-11's file is unchanged
- [D-183](decisions/D-183.md) extends [D-177](decisions/D-177.md): a row of the nameplate list may be bounded by body type; no row, class or published figure but the Polestar 4's changes
- [D-185](decisions/D-185.md) amends [D-177](decisions/D-177.md): the maker's Australian page counts as its own; another market's and Wikipedia stay medium
- [D-181](decisions/D-181.md) supersedes [D-064](decisions/D-064.md): the schedule only: tried on the 1st to the 20th; tests only before a build
- [D-177](decisions/D-177.md) extends [D-161](decisions/D-161.md): a second model class file and two dimensions built the same way; Market type unchanged
- [D-176](decisions/D-176.md) confirms [D-174](decisions/D-174.md): its two open questions: single vehicles stay at every level, every count on the use card
- [D-176](decisions/D-176.md) extends [D-173](decisions/D-173.md): the brief no longer states that a kind of owner is never beside a place
- [D-176](decisions/D-176.md) supersedes [D-164](decisions/D-164.md): the form of its third rule: light vehicles the default becomes sections for new and used
- [D-176](decisions/D-176.md) lifts a rule of [D-127](decisions/D-127.md): hiding counts under 10: to be removed from the code in a pull request of its own
- [D-176](decisions/D-176.md) narrows [D-076](decisions/D-076.md): POSTCODE rows stay unpublished; counts by postcode and calendar year are published
- [D-175](decisions/D-175.md) supersedes [D-147](decisions/D-147.md): its point 4 only: the archive of D-001 to D-140 and the index of them
- [D-175](decisions/D-175.md) supersedes [D-026](decisions/D-026.md): its choice to keep every decision in one file; the other parts of D-026 stand
- [D-174](decisions/D-174.md) extends [D-173](decisions/D-173.md): the spread test is judged per brand-year, so a brand shows its true figure under All
- [D-173](decisions/D-173.md) extends [D-172](decisions/D-172.md): publishes what the usage field shows for vehicles with no postcode, which D-172 held back
- [D-173](decisions/D-173.md) lifts a rule of [D-168](decisions/D-168.md): the buyer-group test on brand lines; kind of owner may be shown beside a place
- [D-173](decisions/D-173.md) lifts a rule of [D-166](decisions/D-166.md): the plan that the kind of owner is never shown beside where an owner lives, in the preview
- [D-172](decisions/D-172.md) extends [D-168](decisions/D-168.md): the postcode map is drawn one place at a time instead of the whole country at once
- [D-171](decisions/D-171.md) corrects [D-168](decisions/D-168.md): the 12-month brand period is dropped; brands beside a place are calendar years only
- [D-170](decisions/D-170.md) confirms [D-169](decisions/D-169.md): the narrower form, which D-169 left as a reading of the user's answer
- [D-169](decisions/D-169.md) extends [D-168](decisions/D-168.md): chooses the narrower form D-168 left to the user, on the development copy only
- [D-167](decisions/D-167.md) corrects [D-164](decisions/D-164.md): lane B's set-and-forget queue replaced by the corrected forms
- [D-166](decisions/D-166.md) extends [D-165](decisions/D-165.md): answers what D-165 left open: who may open it, and the domain on a second project
- [D-165](decisions/D-165.md) confirms [D-164](decisions/D-164.md): GWM as one brand, as NZTA registers it, which D-164 left unreviewed
- [D-163](decisions/D-163.md) confirms [D-162](decisions/D-162.md): the user accepts the design and structure it left unreviewed
- [D-161](decisions/D-161.md) extends [D-155](decisions/D-155.md): builds the field from its rules; adds rules 16 to 18 for the nine types outside the five
- [D-159](decisions/D-159.md) narrows [D-096](decisions/D-096.md): owner type and usage at registration leave the owner-field rule
- [D-158](decisions/D-158.md) supersedes [D-113](decisions/D-113.md): registrations_flow_wider retired and replaced by new_registrations
- [D-158](decisions/D-158.md) supersedes [D-084](decisions/D-084.md): registrations_flow retired; an old link opens as New registrations, two types
- [D-157](decisions/D-157.md) narrows [D-118](decisions/D-118.md): survivors no longer listed in never_charted_with for the wider dataset
- [D-155](decisions/D-155.md) supersedes [D-154](decisions/D-154.md): replaces its twelve rules and its two questions; D-154 itself is unchanged
- [D-153](decisions/D-153.md) narrows [D-150](decisions/D-150.md): a restating source warns, not stops, once its row keeps the old figure
- [D-152](decisions/D-152.md) extends [D-151](decisions/D-151.md): moves 35 of the 41 Scoop-linked rows to news pages
- [D-151](decisions/D-151.md) supersedes [D-149](decisions/D-149.md): its rule that trade-press MIA figures are left out, for the MIA
- [D-150](decisions/D-150.md) extends [D-149](decisions/D-149.md): adds a single-figure stop limit, added_up_from and data_basis columns
- [D-149](decisions/D-149.md) supersedes [D-113](decisions/D-113.md): hand comparison as the standing check
- [D-149](decisions/D-149.md) supersedes [D-105](decisions/D-105.md): hand comparison as the standing check
- [D-148](decisions/D-148.md) extends [D-147](decisions/D-147.md): keeps its process rules; adds lanes and folds Build into the canvas
- [D-147](decisions/D-147.md) supersedes [D-082](decisions/D-082.md): what claude may do under work order 1
- [D-146](decisions/D-146.md) extends [D-131](decisions/D-131.md): takes its leftovers: newest-cube paging and the host limits check
- [D-145](decisions/D-145.md) extends [D-123](decisions/D-123.md): takes its leftovers: review of #84, next nameplates, medium rows
- [D-145](decisions/D-145.md) extends [D-117](decisions/D-117.md): third slice of the SUV or car file
- [D-144](decisions/D-144.md) extends [D-116](decisions/D-116.md): colour goes in a narrow table, not a column of the wide one
- [D-142](decisions/D-142.md) extends [D-139](decisions/D-139.md): hidden-total share reason; ranking of one period shows every value
- [D-141](decisions/D-141.md) confirms [D-139](decisions/D-139.md): the site may draw the ranking and the grid
- [D-141](decisions/D-141.md) confirms [D-135](decisions/D-135.md): the fleet table and its pair by vehicle type may be published
- [D-139](decisions/D-139.md) narrows [D-133](decisions/D-133.md): the blanket refusal of tables with hidden cells
- [D-139](decisions/D-139.md) narrows [D-130](decisions/D-130.md): the blanket refusal of tables with hidden cells
- [D-137](decisions/D-137.md) extends [D-125](decisions/D-125.md): the pinned line learns the first month the chart loads
- [D-137](decisions/D-137.md) extends [D-122](decisions/D-122.md): notices for a link naming a value the data does not hold
- [D-136](decisions/D-136.md) extends [D-090](decisions/D-090.md): builds the pairwise association measure D-090 chose but nothing computed
- [D-135](decisions/D-135.md) supersedes [D-127](decisions/D-127.md): its refusal of a pair with an owner field; the data map's test now gates every pair
- [D-134](decisions/D-134.md) supersedes [D-127](decisions/D-127.md): its limit that the release was published before the rule
- [D-134](decisions/D-134.md) supersedes [D-126](decisions/D-126.md): reading 2: the October release left unhidden; it is rebuilt under the small-cell rule
- [D-133](decisions/D-133.md) corrects [D-130](decisions/D-130.md): reserved-value test now compares; ratio dataset checked for the same fields
- [D-131](decisions/D-131.md) extends [D-126](decisions/D-126.md): builds item 2: a pinned link loads its snapshot's cube
- [D-131](decisions/D-131.md) supersedes [D-125](decisions/D-125.md): item 2: a pin holds a window, never a past snapshot's figures, where a snapshot is kept
- [D-130](decisions/D-130.md) extends [D-127](decisions/D-127.md): site side of the small-cell rule: refuses hidden cells and blocks protected dimensions
- [D-127](decisions/D-127.md) extends [D-126](decisions/D-126.md): builds the small-cell rule the user asked for on the region slice
- [D-127](decisions/D-127.md) supersedes [D-120](decisions/D-120.md): item 4 reading: slice takes the floor only when the first owner table is published
- [D-126](decisions/D-126.md) supersedes [D-120](decisions/D-120.md): reading 4: region slice takes the floor only when the first owner table is published
- [D-126](decisions/D-126.md) supersedes [D-096](decisions/D-096.md): reading 4: the region slice stays exactly as it is
- [D-124](decisions/D-124.md) extends [D-118](decisions/D-118.md): builds the hybrid roll-up whose cost item 5 of D-118 described
- [D-123](decisions/D-123.md) extends [D-117](decisions/D-117.md): second slice: 25 rows raised to high, ten added, three classes changed
- [D-122](decisions/D-122.md) extends [D-116](decisions/D-116.md): makes its three fields breakdowns in Build, as its consequences list asked
- [D-121](decisions/D-121.md) supersedes [D-120](decisions/D-120.md): item 3 only: the class labels now used instead of codes
- [D-121](decisions/D-121.md) supersedes [D-116](decisions/D-116.md): item 5: class labels equal to the codes, meanings not read
- [D-120](decisions/D-120.md) confirms [D-119](decisions/D-119.md): the user accepts the hybrid line: full if the motor can move the car alone
- [D-120](decisions/D-120.md) confirms [D-100](decisions/D-100.md): the user keeps both readings of the chart rule
- [D-120](decisions/D-120.md) narrows [D-082](decisions/D-082.md): a second forced run is allowed for a change to supplied counts, for that case only
- [D-120](decisions/D-120.md) narrows [D-081](decisions/D-081.md): a supplied month may rebuild the current month without asking, for that case only
- [D-119](decisions/D-119.md) extends [D-115](decisions/D-115.md): settles the mild or full line D-115 left open; Subaru's hybrids classed full
- [D-118](decisions/D-118.md) extends [D-114](decisions/D-114.md): Adds the one-value wording on the grid D-114 left open
- [D-118](decisions/D-118.md) extends [D-113](decisions/D-113.md): Site half of the wider-scope dataset D-113 built
- [D-118](decisions/D-118.md) lifts a rule of [D-105](decisions/D-105.md): Reverses part of option 2: dated figures now stated on /differences
- [D-114](decisions/D-114.md) extends [D-083](decisions/D-083.md): Gives the approved matrix shape a renderer (HTML table) and Build's second breakdown
- [D-112](decisions/D-112.md) extends [D-110](decisions/D-110.md): Makes the split-flip warning reach a person via the run summary page
- [D-110](decisions/D-110.md) extends [D-108](decisions/D-108.md): Settles the four items D-108's review left open; stricter high-confidence count
- [D-109](decisions/D-109.md) extends [D-107](decisions/D-107.md): Rule D-107 set for rankings is now stated once and read by every windowed figure
- [D-108](decisions/D-108.md) supersedes [D-097](decisions/D-097.md): its consequence that any scope change refuses the store; D-097 itself unchanged
- [D-106](decisions/D-106.md) confirms [D-105](decisions/D-105.md): default scope stays; a total on the trade's basis is offered beside it
- [D-106](decisions/D-106.md) extends [D-096](decisions/D-096.md): answers the licence question left open (item 10): MIT
- [D-105](decisions/D-105.md) supersedes [D-086](decisions/D-086.md): the same statement as carried onto /differences
- [D-105](decisions/D-105.md) supersedes [D-030](decisions/D-030.md): the "delivered to buyers" statement on /caveats
- [D-098](decisions/D-098.md) corrects [D-095](decisions/D-095.md): March 2005 ex-overseas share is 15.9%, not 16.0% (rounding slip)
- [D-097](decisions/D-097.md) extends [D-094](decisions/D-094.md): the Stats NZ store is committed too
- [D-097](decisions/D-097.md) supersedes [D-092](decisions/D-092.md): store's home (option 3): committed to the repo, no longer gitignored
- [D-096](decisions/D-096.md) confirms [D-090](decisions/D-090.md): the data map's proposed privacy classes are approved and renamed
- [D-089](decisions/D-089.md) extends [D-042](decisions/D-042.md): Moves visitor wording from the public_copy block onto the dimensions
- [D-084](decisions/D-084.md) confirms [D-075](decisions/D-075.md): the user chooses D-075's option 3: the dashboard's history as source
- [D-081](decisions/D-081.md) corrects [D-068](decisions/D-068.md): a path from the user's computer replaced by a description
- [D-078](decisions/D-078.md) corrects [D-058](decisions/D-058.md): "no owner data" was wrong: region is where the owner lives
- [D-077](decisions/D-077.md) corrects [D-058](decisions/D-058.md): "no owner data" in D-058's risk is wrong: region is where the owner lives
- [D-076](decisions/D-076.md) supersedes [D-071](decisions/D-071.md): Archive field list, for VIN11 and POSTCODE only
- [D-076](decisions/D-076.md) supersedes [D-066](decisions/D-066.md): Item 9: POSTCODE is now kept in the private archive
- [D-076](decisions/D-076.md) supersedes [D-063](decisions/D-063.md): Archive field list, for VIN11 and POSTCODE only
- [D-071](decisions/D-071.md) extends [D-067](decisions/D-067.md): Settles whether a failed archive holds back the month
- [D-071](decisions/D-071.md) extends [D-063](decisions/D-063.md): Archive job pulls for itself; the file, its name and failure rules
- [D-070](decisions/D-070.md) extends [D-064](decisions/D-064.md): Settles the points D-064 left open
- [D-069](decisions/D-069.md) extends [D-068](decisions/D-068.md): The fact table's pull request may merge under the same rule
- [D-069](decisions/D-069.md) corrects [D-067](decisions/D-067.md): Token expires 13 November 2027, not 12 November
- [D-066](decisions/D-066.md) confirms [D-065](decisions/D-065.md): Accepted by option 2: the user exports the series by hand
- [D-066](decisions/D-066.md) confirms [D-064](decisions/D-064.md): Accepted: run every day, build each month once, missed month fails
- [D-066](decisions/D-066.md) confirms [D-063](decisions/D-063.md): Accepted, kept in a private repository; POSTCODE never archived
- [D-066](decisions/D-066.md) supersedes [D-043](decisions/D-043.md): The exception is no longer needed once the freeze is lifted
- [D-066](decisions/D-066.md) lifts a rule of [D-020](decisions/D-020.md): The freeze on frozen paths ends
- [D-066](decisions/D-066.md) lifts a rule of [D-013](decisions/D-013.md): The gate has passed and the freeze is lifted
- [D-062](decisions/D-062.md) supersedes [D-061](decisions/D-061.md): Chosen values may be ranked, labelled as ranked among those picked
- [D-061](decisions/D-061.md) extends [D-060](decisions/D-060.md): A number breakdown always draws lines; chosen values are never ranked
- [D-060](decisions/D-060.md) lifts a rule of [D-044](decisions/D-044.md): counts are now offered, which D-044 had withheld
- [D-059](decisions/D-059.md) confirms [D-058](decisions/D-058.md): User approves the three rule changes
- [D-057](decisions/D-057.md) corrects [D-056](decisions/D-056.md): Deploy could have started early on main; 404s held only in a preview
- [D-057](decisions/D-057.md) corrects [D-054](decisions/D-054.md): Outline file size is now 76,017 bytes, not 75,957
- [D-056](decisions/D-056.md) confirms [D-055](decisions/D-055.md): User accepts option (C): cube kept as a release, deploy from the newest
- [D-050](decisions/D-050.md) extends [D-045](decisions/D-045.md): answers the question D-045 left open: manufacturer group ranks over 12 months
- [D-046](decisions/D-046.md) supersedes [D-044](decisions/D-044.md): The fold of reserved values into All other; country built capped at 10
- [D-042](decisions/D-042.md) supersedes [D-041](decisions/D-041.md): public_dimension_note replaced by a public_copy block
- [D-027](decisions/D-027.md) supersedes [D-025](decisions/D-025.md): UI work on ui/explore returns from Gemini to Claude
- [D-024](decisions/D-024.md) extends [D-020](decisions/D-020.md): Gives the reasons for the cuts; brand-share and parent-group-share merge
