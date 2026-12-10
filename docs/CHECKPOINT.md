# Checkpoint

Last updated by claude on 2026-12-10 (PR 3, batch 4, open after one review; November built 3 December; gemini's #213 and #214 open)

## Where we left off

PR 1 (#206), PR 2 (#207) and 2b (#209) are merged. The register reached November early: the Monthly build of 3 December built
`cube-2026-11` and froze `data/first_read/2026-11.parquet`. PR 3 (batch 4) is built on `claude/classify-batch-4`, reviewed once
(Opus; 8 findings fixed, 2 refuted), re-checked, and open. Gemini opened #213 (engine speed) and #214 (an NZTA-rule-first class
waterfall, D-192) on 3 December; both are green and wait on the user (see the questions).

## Open pull requests

- **PR 3, batch 4** (`claude/classify-batch-4`): to merge on the user's word. 269 rows; quotes checked word for word against
  Wikipedia's article text (`quote_check.py` in `gemini-crosscheck` on F:); 7 rows raised from makers' pages.
- **#212** (notes of 3 December, docs only, green): to merge on the user's word, or close as superseded by these notes.
- **#213, #214** (gemini): the user's decision; Claude reviews them only if asked.

## The queue: six pull requests, in order (each high risk, one independent review)

1. **The month as first read, frozen.** Merged: #206.
2. **The class rulings, one nameplate list.** Merged: #207. It does not settle the Jeep Gladiator (232 of 233 are recorded as
   station wagons); vstat's October light commercial is still to be set beside ours (2,805 new; the MIA's is 2,805).
   **2b. A utility-bodied SUV stays an SUV**: merged (#209, D-191).
3. **Batch 4.** Built and open (above). Left for a later pass: 19 rows whose quote the article words differently, 35 rows of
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

**Alongside:** November is built (3 December). Still to do: rebuild the development copy of the preview and the industry analysis
on November (after PR 3 merges, so batch 4 is in it), re-pin the preview's October checks if they move. vcore.co.nz is promoted
only on the user's word.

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

1. **#213 and #214 (gemini).** #214's `section_map.csv` makes every passenger-registered vehicle Passenger, against D-190 and D-192's
   own text; it adds the six-seat people-mover rule parked on 2 December; and November froze before #213's wider first-read grain.
   Recommended: do not merge #214 as it is; #213 after one independent review. Default: Claude leaves both untouched.
2. **#212**: merge, or close as superseded by these notes. Default: left open.

## Decided for the user (unreviewed)

- D-148 to D-185, as in those records and their pull requests.
- 2 December: the steering review's queue adopted on the user's "I agree with it".
- 10 December (batch 4): rows left out rather than guessed where the quote is not word for word, the make is not in the
  brand registry, or the review found the name mixed in kind; the i30 at medium from Hyundai's worldwide page.
- 3 December: D-186 (the first-read file's grain and privacy), D-187 (one series from two sources), D-188 (the preview is the
  product), D-189 (the older class fields leave the cube in PR 6), D-190 (how the class rulings are built), D-191 (how the
  utility-bodied SUV is built: only the class SUV, within the row's bounds; the Grenadier bounded by body; the Land Cruiser 70 deferred).

## Prompt for the next session

/start. Read `docs/CHECKPOINT.md`. If the user has said to merge PR 3, merge it, then rebuild the preview's development copy and
the industry analysis on November. Then PR 4 (the model-code bound) on `claude/model-code-bound` from `main`, unless the user's
answer on #214 changes the class rules first. Sub-agents: Sonnet by default, Haiku for bulk, Opus for the one review.
