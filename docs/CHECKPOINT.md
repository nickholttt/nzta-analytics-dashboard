# Checkpoint

Last updated by claude on 2026-12-02 (the steering review adopted as the queue; #204 and #205 wait on the user's word)

## Where we left off

A steering review (Fable 5.2, medium effort, advice only; `steering-2026-12-02.md` in the scratch folders on F:) was run on
2 December. The user: "I havent read fully but I agree with it". Its six pull requests below replace the earlier queue and the
Lanes table. Its central finding: the headline new-vehicle figures come from the dashboard export (no seats, model code or
submodel), and NZTA restates months after first read. Freezing each month as first read from the register (PR 1) fixes both.

## Open pull requests

#204 (notes) and #205 (batch 3, D-185; contains #204's commits and these notes; checks passed; one review and re-check).
Neither is merged: a merge needs "merge 204, 205" in the session. #204 first, then #205; `--merge`, no `--delete-branch`.

## The queue: six pull requests, in order (each high risk, one independent review)

1. **The month as first read, frozen.** A wider committed aggregate at its own path, written by the Action. Grain: make, model,
   body, weight class, vehicle year, motive power code, `INDUSTRY_MODEL_CODE`, `MVMA_MODEL_CODE`; no owner, place or VIN field.
   A self-check that can stop a month; a privacy record (many single-vehicle groups); no site change. First confirm whether the
   private archive keeps more than the Action's 24 fields. Done when a dry run of the October pull gives 15,117 new, 11,832
   passenger, 2,805 light commercial, 480 heavy (D-167), and a test holds a frozen month byte-identical under a later pull.
   November's refresh is expected 3 to 9 December; if it builds first, force nothing: the series starts a month later.
2. **The class rulings, one nameplate list** (contract change). Every ute Commercial in `section_map.csv` (settles the
   Gladiator); classes Passenger car, SUV, People mover with Sports a tag column (the 63 Sports rows take car unless the maker
   says SUV, listed in the PR); delete `model_segment.csv`, Market type reads the one list; one golden diff. Done when SUV by
   Market type equals SUV by Segment every month, moved figures are listed, October's light commercial is set beside vstat's and the MIA's.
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

**Alongside:** re-pin the preview's 14 checks to NZTA's restated October with a one-line note. No promotion of vcore.co.nz
until PR 2 has merged.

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

## Questions for the user (recommended yes to all; "I agree with it" read as yes, to confirm)

1. **One series from two sources:** from the first frozen month, new-vehicle counts from the register as first read, the
   dashboard for buyer type and earlier history, the seam marked. No answer: PRs 1-4 go ahead, PR 5 waits.
2. **Is the preview the product?** Yes: drop the rebuild in `src/`; the preview's source into a private repository. No answer: nothing changes.
3. **Market type, Vehicle type, Vehicle class, Passenger-or-commercial out of the published cube** once Section and Segment
   carry the split (PR 6)? No answer: they stay, fed from the one list.

Standing: Web Analytics on the development copy; the Existing fleet file and its licence line.

## Decided for the user (unreviewed)

- D-148 to D-185, as in those records and their pull requests.
- 2 December: the steering review's queue adopted on the user's "I agree with it".

## Prompt for the next session

/start. Read `docs/CHECKPOINT.md` (and `steering-2026-12-02.md` on F: if unclear). Check the Monthly build (2 December's
06:17 UTC slot had not started by 07:13 UTC). Ask once for "merge 204, 205" and yes/no on the three questions; merge #204,
then #205. Then PR 1 on `claude/first-read-frozen` from `main`: confirm the private archive's field list first, then build
to its done-when. If the register has refreshed to November, rebuild the preview first and re-pin its 14 checks.
Sub-agents: Sonnet by default, Haiku for bulk, Opus for the one review.
