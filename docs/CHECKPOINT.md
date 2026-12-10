# Checkpoint

Last updated by claude on 2026-12-11 (item A ruled; B's classification part is #218; B1, the engine, next)

## Where we left off

PRs 1, 2, 2b and 3 (#206, #207, #209, #215) are merged; November was built on 3 December. A private classification study
(10 December; its sources and findings stay private on the user's ruling) set the queue. From the register: 5 to 9 new NZ-new
nameplates a month, none Unknown since January 2024; used imports about 1,000 Unknown in the trailing 12 months (759 with #218).
The user's answers (10 December): yes to set-and-forget; keep what is worth keeping of #213/#214; a tentative yes to the model
code flagging new variants, and "a sure fire way of making a true classification ... and handles new entrants".

Item A (a measurable classification rule, tested privately) is done. The user's ruling (11 December) on its recommendation:
1, yes: the maker's word stays the class of record for car against SUV (D-177); a provisional class from register fields for
nameplates with no row, only where the body settles it (saloon, sports or convertible: car; minibus or van with more than
five seats: people mover; wagons and hatchbacks stay Unknown until read); no measured cross-check. 2, (a): no footprint size
field now. 3: #216 merged. B was mapped commit by commit (11 December); its classification part is #218 (D-193).

## Open pull requests

- These notes (`claude/notes-2026-12-11`, #217), docs only, to merge on the user's word.
- #218 (`claude/provisional-class`, D-193): an unlisted saloon, sports car or convertible is a Passenger car; the CR-V alias;
  vstat's light commercial set beside the section Commercial. One review done; to merge on the user's word.
- #213, #214 (gemini): closed with a note once B1 is merged.

## The queue, in order

**B1. #213's engine (next), on a `claude/` branch from `main`, one review (Opus).** Carry db747cf, e40bc5c and a950cb1 (not
25ee6dd, the first-read fields: question 2). Fix what the map found: count from `weight` with no fallback to 1 (the synthetic
test tables gain it); NULL-safe hidden-cell inserts; `scripts/segment_coverage.py` and `scripts/unmatched_hybrids.py` (flag
columns, weights); `CUBE_SCHEMA.md`'s supplied store and `docs/plans/dry-run-speed.md`. Done when every staged file of a dry
run on the November pull equals `main`'s (staged in the `nzta-batch4` worktree), the manifest's warning order aside, and peak
memory of the in-memory database and 16-page ingest is measured (else keep `main`'s disk database and page-at-a-time ingest).
**B-van (after question 2):** a passenger van with more than five seats is a People mover: seats in the first-read files and a
`derive.py` change so a test a source may lack keeps the segment on `new_registrations` (D-193).
**C. Set-and-forget (the user: yes), three pull requests, each one review:**
1. A classification queue written by the Monthly build (`data/state/classification_queue.json`): every nameplate and new
   model code with no class (`passenger_class` empty, not Unknown: D-193), NZ-new and used apart, counts for the month and
   trailing 12 months (about 10 to 20 a month).
2. An evidence agent after each build: drafts each queued row from the maker's page (quote checked word for word, as batch
   4), one pull request a month for the user to merge; the maker's word stays the rule (the user, 11 December).
3. Guards beside `coverage_guards`: used-import coverage (warn, then stop), a nameplate over 0.2% of a month Unknown for two
   builds, a queue three times its median.
**D. The rest of the six-PR queue:** PR 4 (a model-code bound on a nameplate row: Corolla, Crown, Caddy, NV200, BMW 2 Series,
Lexus LM, Land Cruiser 70; after B); PR 5 (new registrations from the first-read register from the seam on); PR 6 (retire what
the sections replace: `market_type`, `segment`, `segment_group`, `trade_group`; the under-10 hiding).

**Alongside:** the preview on November (question 1); vcore.co.nz promoted only on the user's word; batch 4's leftovers; a batch
read of the ORA in 2026 (its body does not split hatch from SUV), Holden's 2015-20 nameplates, the used-import Hilux wagon.

**Dropped:** the seat bound (D-184); a monthly outside check; publishing from the VIN. **Parked (trigger):** dry-run speed (B1);
changes of ownership (PRs 1-5); preview features (experts ask); the NZTA email (a month within 0.05%); the industry report.

## Housekeeping (the user's word for every deletion)

Safe to remove: worktrees `nzta-audit`, `-firstload`, `-lane-a`, `-b`, `-c`, `-lane-b-site`, `-suv`, `-lane-e`, `-notes`; look first at `nzta-screens`, `-segments`, `-wt-buyer`, `-seat-bound`.
About 60 merged remote branches; the preview's `backup/` and `dist-*` copies, keeping `dist-verified` and `dist-before-promote-2026-12-02`.

## Questions for the user

1. **Which preview to rebuild on November**: (a) gemini's UX waves on `main`'s November data (recommended); (b) the 3 December
   UI on November; (c) wait for item B. Default: (c).
2. **The first-read files gain NZTA's class, seats and country of manufacture from December 2026?** Fixed per month once frozen,
   so it must merge before the first January build. (a) all three (recommended: the van rule needs seats, and PR 5's new-vehicle
   counts need the country for Built in); (b) seats only; (c) none, the van rule waits. Default: (c).

## Decided for the user (unreviewed)

- D-148 to D-191, as in those records; the steering review's queue (2 December).
- 10 December: item A before B and C (the rule the evidence agent applies should be settled first); what B keeps and drops
  follows private measurements; nothing of the private study is written in the repository.
- 11 December: the ORA row is read again, not changed now; Holden's 2015 to 2020 nameplates and the used-import Hilux
  station wagon go to a batch read. B in separate pull requests (#218, B1, B-van); how D-193 is built (its Status).

## Prompt for the next session

/start. Read `docs/CHECKPOINT.md` and Claude's private notes (their location is in Claude's memory, not here). Do B1 on a
`claude/` branch from `main`, proven file by file against `main`'s dry run; one review (Opus). Then B-van if question 2 allows,
then C. Sub-agents: Sonnet by default.
