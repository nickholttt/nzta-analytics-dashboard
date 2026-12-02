# Checkpoint

Last updated by claude on 2026-12-03 (#206 and #207 merged; PR 3 is next)

## Where we left off

The queue is the steering review's six pull requests (2 December; `steering-2026-12-02.md` in the scratch folders on F:). The
user gave Claude its three questions to decide: all three taken as recommended (D-187 to D-189, unreviewed). #204 and #205 are
merged. PR 1 (#206) and PR 2 (#207) were built, each with one independent review and a narrow re-check, and merged on
3 December on the user's word ("do the merges"). The first-read series starts with the next month the Action builds.

## Open pull requests

None but the notes.

## The queue: six pull requests, in order (each high risk, one independent review)

1. **The month as first read, frozen.** Merged: #206.
2. **The class rulings, one nameplate list.** Merged: #207. It does not settle the Jeep Gladiator (232 of 233 are recorded as
   station wagons); vstat's October light commercial is still to be set beside ours (2,805 new; the MIA's is 2,805).
   **2b. A utility-bodied SUV stays an SUV** (the user, 3 December: "SUV"): a passenger-registered vehicle with the body
   UTILITY whose nameplate the list calls an SUV (724 on the register) is Passenger and an SUV, not a Ute. A small pull
   request of its own, before PR 3, with the moved figures and a line in a decision record giving the user's two answers.
3. **Batch 4: 366 researched names** (`research_chunk{1,2,3}.csv`, `gemini-crosscheck` on F:). Re-read chunk 3's quotes verbatim
   (Haiku); Sports as class plus tag; UNSURE utes and vans fall to the section rule; brand-as-model rows stay Unknown; one
   pass of makers' pages: Ioniq, Mirage, CX-9, Baleno, MINI Hatch, Fortuner, i30, GR Yaris, GR Corolla, RS5, MG ZS, Land
   Cruiser, Solterra. Done when `scripts/segment_coverage.py` reports the new Unknown share and every row has quote, address, date.
4. **A model-code bound on a nameplate row**, read like D-183's body bound: Corolla, Crown, Caddy, NV200, BMW 2 Series,
   Lexus LM. Done when the used-import Unknowns for Corolla (715) and Crown (43) are zero and no other figure moves.
5. **New registrations from the first-read register, from the seam on** (question 1). Dashboard keeps buyer type and the
   history before; a measurement event at the seam; a store month after the snapshot trimmed with a warning. Done when an
   unattended build publishes a month equal to its first read, with buyer type, and the preview builds from the cube alone.
6. **Retire what the sections replace** (question 3): `market_type`, `segment`, `segment_group`, `trade_group`; the under-10
   hiding (D-176); the preview's private rules into reference files (MIA powertrain codes, CR-V, GWM as registered).

**Alongside:** no promotion of vcore.co.nz until #207 has merged and the preview is rebuilt on it. When the register refreshes
to November (expected 3 to 9 December): rebuild the preview, and re-pin its October checks if they move again.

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
utility-bodied SUV is an SUV (2b above); the private repository for the preview is made and holds its source.

Standing: Web Analytics on the development copy; the Existing fleet file and its licence line.

## Decided for the user (unreviewed)

- D-148 to D-185, as in those records and their pull requests.
- 2 December: the steering review's queue adopted on the user's "I agree with it".
- 3 December: D-186 (the first-read file's grain and privacy), D-187 (one series from two sources), D-188 (the preview is the
  product), D-189 (the older class fields leave the cube in PR 6), D-190 (how the class rulings are built).

## Prompt for the next session

/start. Read `docs/CHECKPOINT.md`. Check the Monthly build (no run since 30 November by 12:29 UTC on 2 December) and, once
November is built, that `data/first_read/2026-11.parquet` and its ledger were committed. Then 2b on `claude/suv-utility-body`
from `main`, then PR 3, batch 4, on `claude/classify-batch-4` (chunk 3's quotes re-read by Haiku first; Sports is now a tag).
If the register has refreshed to November, rebuild the preview first. Sub-agents: Sonnet by default, Haiku for bulk, Opus for
the one review.
