# Checkpoint

Last updated by claude on 2026-12-10 (#215 merged, #212 closed, industry analysis on November; the preview waits on the user)

## Where we left off

PR 1 (#206), PR 2 (#207), 2b (#209) and PR 3 (#215, batch 4) are merged. November was built on 3 December. The industry analysis
is rebuilt on November (private, sent to the user). The preview is not: the development copy serves gemini's UX waves on engine v2
data (see `STATE.md`), so which preview to rebuild is the user's call (question 1). PR 4 is blocked: it must change
`pipeline/reference.py`, `pipeline/normalise.py` and `config/pipeline.json`, which gemini's open #213 and #214 change too; the user
said on 10 December to wait on those.

## Open pull requests

- These notes (`claude/notes-2026-12-10`), docs only, to merge on the user's word.
- #213, #214 (gemini): waiting, on the user's word of 10 December ("wait").

## The queue: six pull requests, in order (each high risk, one independent review)

1. **The month as first read, frozen.** Merged: #206.
2. **The class rulings, one nameplate list.** Merged: #207. It does not settle the Jeep Gladiator (232 of 233 are recorded as
   station wagons); vstat's October light commercial is still to be set beside ours (2,805 new; the MIA's is 2,805).
   **2b. A utility-bodied SUV stays an SUV**: merged (#209, D-191).
3. **Batch 4.** Merged (#215). Left for a later pass: 19 rows whose quote the article words differently, 35 rows of
   14 makes the brand registry lacks (Saab, Pontiac and the like), and the makers' pages that blocked the reader (Ioniq, Mirage,
   MINI Hatch, Fortuner, RS5 and S5).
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

**Alongside:** the preview on November, once the user picks the source (question 1); re-pin its October checks if they move.
vcore.co.nz is promoted only on the user's word. The industry analysis is done for November.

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

1. **Which preview to rebuild on November.** (a) Gemini's UX waves with the 7 December fixes, on `main`'s November data, fixing what
   assumes engine v2 (recommended; in a copy of the preview, the uncommitted files left alone; development copy only); (b) the
   3 December UI before the waves on November; (c) wait for #213 and #214. Default: (c).
2. **#213 and #214**: waiting on the user (10 December). When they are settled, PR 4 can start.

## Decided for the user (unreviewed)

- D-148 to D-185, as in those records and their pull requests.
- 2 December: the steering review's queue adopted on the user's "I agree with it".
- 10 December (batch 4): rows left out rather than guessed where the quote is not word for word, the make is not in the
  brand registry, or the review found the name mixed in kind; the i30 at medium from Hyundai's worldwide page.
- 3 December: D-186 (the first-read file's grain and privacy), D-187 (one series from two sources), D-188 (the preview is the
  product), D-189 (the older class fields leave the cube in PR 6), D-190 (how the class rulings are built), D-191 (how the
  utility-bodied SUV is built: only the class SUV, within the row's bounds; the Grenadier bounded by body; the Land Cruiser 70 deferred).

## Prompt for the next session

/start. Read `docs/CHECKPOINT.md`. If the user has answered question 1, rebuild the preview's development copy that way (a
dry build of `main` on the November pull in the `nzta-batch4` worktree feeds it). If #213 and #214 are settled, PR 4 (the model-code
bound) on `claude/model-code-bound` from `main`. Sub-agents: Sonnet by default, Haiku for bulk, Opus for the one review.
