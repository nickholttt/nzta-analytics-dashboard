# Checkpoint

Last updated by gemini on 2026-12-03 (`gemini/engine-and-classification-v2` complete and verified, D-192; awaiting review/merge decision before PR 3)

## Where we left off

- **Gemini (`gemini/engine-and-classification-v2`, D-192):** Implemented the full data-engine optimisation and NZTA-rule-first classification overhaul requested by the user on 3 December (expanded `first_read` grain with `nzta_class`/`seats`/`original_country`; DuckDB engine optimisations cutting the 5.9M-row dry run to 3.15 min and full 3,742-test suite from 18m 06s to 2m 06s; NZTA-first `section` & `section_segment` waterfall; `mta_vstat` Light Commercial tightened to `section=Commercial` at 1% tolerance with 387/389 pass, 2 warn, 0 fail; `HONDA CR-V` alias; MIA/MTA advantages documented in `docs/VEHICLE_CLASSES.md`). High-risk pipeline branch: needs independent review and the user's word before merging to `main` (especially before November 2026 freezes `first_read` on 8–10 December).
- **Claude (`main` at `642f250`):** The queue is the steering review's six pull requests (2 December; D-187 to D-189). PR 1 (#206), PR 2 (#207) and 2b (#209, D-191) are merged on the user's word. vcore.co.nz promoted to `main`'s October build. November reaches open data on 8–10 December.

## Open pull requests

- These notes (#210), to merge on the user's word of 3 December. #209 and #211 merged that day; vcore.co.nz promoted.
- Makers' pages and the user, 3 December: XPeng G6 an SUV (as listed); e:N1 an SUV and the Transit Courier a van (the user; #211
  records both, classes unchanged); the Land Cruiser 70 wagon stays an SUV (the user: NZTA class MC, an off-road passenger vehicle).

## The queue: six pull requests, in order (each high risk, one independent review)

1. **The month as first read, frozen.** Merged: #206.
2. **The class rulings, one nameplate list.** Merged: #207. It does not settle the Jeep Gladiator (232 of 233 are recorded as
   station wagons); vstat's October light commercial is still to be set beside ours (2,805 new; the MIA's is 2,805).
   **2b. A utility-bodied SUV stays an SUV**: built (D-191), pull request open; 704 move on the register.
3. **Batch 4: 366 researched names** (`research_chunk{1,2,3}.csv`, `gemini-crosscheck` on F:). Re-read chunk 3's quotes verbatim
   (Haiku); Sports as class plus tag; UNSURE utes and vans fall to the section rule; brand-as-model rows stay Unknown; one
   pass of makers' pages: Ioniq, Mirage, CX-9, Baleno, MINI Hatch, Fortuner, i30, GR Yaris, GR Corolla, RS5, MG ZS, Land
   Cruiser, Solterra. Done when `scripts/segment_coverage.py` reports the new Unknown share and every row has quote, address, date.
4. **A model-code bound on a nameplate row**, read like D-183's body bound: Corolla, Crown, Caddy, NV200, BMW 2 Series,
   Lexus LM; and the Land Cruiser, so its utility-bodied 70-series pickups are Utes, its wagon (class MC) an SUV (D-191; try NZTA's
   class field before a model code; check the Defender's and Patrol's
   ute-bodied rows the same way). Done when the used-import Unknowns for Corolla (715) and Crown (43) are zero, the Land Cruiser 70
   pickups are Utes, and no other figure moves.
5. **New registrations from the first-read register, from the seam on** (question 1). Dashboard keeps buyer type and the
   history before; a measurement event at the seam; a store month after the snapshot trimmed with a warning. Done when an
   unattended build publishes a month equal to its first read, with buyer type, and the preview builds from the cube alone.
6. **Retire what the sections replace** (question 3): `market_type`, `segment`, `segment_group`, `trade_group`; the under-10
   hiding (D-176); the preview's private rules into reference files (MIA powertrain codes, CR-V, GWM as registered).

**Alongside:** vcore.co.nz is promoted only on the user's word, from the development copy once it is rebuilt on `main` with #207 and
#209. When the register refreshes to November (the 8th, 9th or 10th of December, the user): check the Monthly build ran (start it by
hand if not), rebuild the preview and the industry analysis on November, and re-pin the preview's October checks if they move again.

**Dropped:** the seat bound (D-184 not adopted; branch and worktree kept until PR 4); names with 1 to 4 vehicles; a monthly
MIA check (`published_figures.csv` stays a fixed 389); lane F's rebuild in `src/`; publishing anything from the VIN.
**Parked (trigger):** dry-run speed (after PR 5, if still over 15 minutes); changes of ownership (the user's file, PRs 1-5
merged); preview features (PR 5 merged and experts ask); the NZTA email (one unattended month within 0.05% of the MIA); the
industry report (the user asks).

## Housekeeping (the user's word for every deletion)

Safe to remove: worktrees `nzta-audit`, `nzta-firstload`, `nzta-lane-a`, `-b`, `-c`, `nzta-lane-b-site`, `nzta-suv`,
`nzta-lane-e`, `nzta-notes`. Look first: `nzta-screens` (8 uncommitted files), `nzta-segments` (untracked draft),
`nzta-wt-buyer` (until the November rebuild), `nzta-seat-bound` (until PR 4). About 60 merged remote branches. The preview's
`backup/` (1.7 GB) and `dist-*` copies, keeping `dist-before-promote-2026-12-02` and `dist-verified`.

## Questions for the user

None open. Answered on 3 December: a goods-registered ute over 3,500 kg is Heavy ("list as heavy", as built); a
utility-bodied SUV is an SUV (2b above); the private repository for the preview is made and holds its source. Standing: Web
Analytics on the development copy; the Existing fleet file and its licence line.

## Decided for the user (unreviewed)

- D-148 to D-185, as in those records and their pull requests.
- 2 December: the steering review's queue adopted on the user's "I agree with it".
- 3 December: D-186 (the first-read file's grain and privacy), D-187 (one series from two sources), D-188 (the preview is the
  product), D-189 (the older class fields leave the cube in PR 6), D-190 (how the class rulings are built), D-191 (how the
  utility-bodied SUV is built: only the class SUV, within the row's bounds; the Grenadier bounded by body; the Land Cruiser 70 deferred),
  D-192 (gemini: expanded `first_read` grain, DuckDB engine optimisations, NZTA-rule-first classification waterfall, tightened vstat light commercial reconciliation, `HONDA CR-V` alias — on `gemini/engine-and-classification-v2`, awaiting independent review).

## Prompt for the next session

/start. Read `docs/CHECKPOINT.md`. Check the
Monthly build (no scheduled run started on 1 to 3 December; November is due on the 8th to the 10th) and, once November is built, that `data/first_read/2026-11.parquet` and its ledger were committed.
Then PR 3, batch 4, on `claude/classify-batch-4` from `main` (chunk 3's quotes re-read by Haiku first; Sports is now a tag).
If the register has refreshed to November, rebuild the preview first. Sub-agents: Sonnet by default, Haiku for bulk, Opus for
the one review.
