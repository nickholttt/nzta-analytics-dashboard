# Checkpoint

Last updated by claude on 2026-12-10 (a private classification study finished; the user's answers set the next three items)

## Where we left off

PR 1 (#206), PR 2 (#207), 2b (#209) and PR 3 (#215, batch 4) are merged; November was built on 3 December. On 10 December
Claude ran a private classification study outside the repository; on the user's ruling its sources and findings stay private
(Claude's notes, not here). From the register alone: new NZ-new nameplates arrive at 5 to 9 a month and, under `main`, none
has been Unknown since January 2024; used imports keep about 1,000 Unknown vehicles in the trailing 12 months, and no guard
watches them. #214's engine gives the same derived fields as `main`'s, much faster.

The user's answers (10 December): 1, yes to the set-and-forget pull requests; 2, keep what is worth keeping of #213/#214 and
drop the rest where the logic can be made better; 3, a tentative yes to using the register's model code to flag new
variants, and "a sure fire way of making a true classification ... across the board ... and handles new entrants".

## Open pull requests

- These notes (`claude/notes-2026-12-10`, #216), docs only, to merge on the user's word.
- #213, #214 (gemini): item B below decides what of them is kept.

## The queue, in order

**A. A measurable classification rule, tested (first; private, no repository change).** The FCAI publishes segmentation
criteria (footprint = length x width bands; an SUV = a wagon body with raised ride height, its 2WD variants with the 4WD).
NZTA's register holds none of those inputs; makers' spec sheets do. Read them for a stratified sample of model codes and test
the criteria privately (Claude's notes say how). Done when the user has a recommendation with numbers: a measurable rule
(body, ride height, seats) applied to makers' figures, in place of or beside the maker's word (D-177 changes only on the
user's ruling).
**B. #213 and #214: keep and drop.** Keep the faster engine (same derived fields) and the CR-V alias; drop the six-seat
people-mover rule (it over-calls) and passenger-registered utes as Passenger (against D-190); re-test the body fallback for
old Unknowns against A's rule. On a `claude/` branch from `main`, one review; #214 closed with a note once its parts are carried over.
**C. Set-and-forget (the user: yes), three pull requests, each one review:**
1. A classification queue written by the Monthly build (`data/state/classification_queue.json`): every nameplate and new
   model code with no class, NZ-new and used apart, counts for the month and trailing 12 months (about 10 to 20 a month).
2. An evidence agent after each build: drafts each queued row from the maker's page (quote checked word for word, as batch
   4), one pull request a month for the user to merge; it applies A's rule once adopted.
3. Guards beside `coverage_guards`: used-import coverage (warn, then stop), a nameplate over 0.2% of a month Unknown for two
   builds, a queue three times its median.
**D. The rest of the six-PR queue:** PR 4 (a model-code bound on a nameplate row: Corolla, Crown, Caddy, NV200, BMW 2 Series,
Lexus LM, Land Cruiser 70; after B); PR 5 (new registrations from the first-read register from the seam on); PR 6 (retire what
the sections replace: `market_type`, `segment`, `segment_group`, `trade_group`; the under-10 hiding).

**Alongside:** the preview on November (question 1); vcore.co.nz promoted only on the user's word; batch 4's leftovers.

**Dropped:** the seat bound (D-184); a monthly outside check (`published_figures.csv` stays 389); publishing from the VIN.
**Parked (trigger):** dry-run speed (B may settle it); changes of ownership (PRs 1-5 merged); preview features (experts ask);
the NZTA email (one unattended month within 0.05%); the industry report (the user asks).

## Housekeeping (the user's word for every deletion)

Safe to remove: worktrees `nzta-audit`, `-firstload`, `-lane-a`, `-b`, `-c`, `-lane-b-site`, `-suv`, `-lane-e`, `-notes`. Look
first: `nzta-screens`, `nzta-segments`, `nzta-wt-buyer`, `nzta-seat-bound` (until PR 4). About 60 merged remote branches. The
preview's `backup/` (1.7 GB) and `dist-*` copies, keeping `dist-before-promote-2026-12-02` and `dist-verified`.

## Questions for the user

1. **Which preview to rebuild on November**: (a) gemini's UX waves on `main`'s November data (recommended); (b) the 3 December
   UI on November; (c) wait for item B. Default: (c).
2. **After item A: the maker's word or a measured rule for car against SUV.** Asked with A's numbers; D-177 stands until then.

## Decided for the user (unreviewed)

- D-148 to D-191, as in those records; the steering review's queue (2 December).
- 10 December: item A before B and C (the rule the evidence agent applies should be settled first); what B keeps and drops
  follows private measurements; nothing of the private study is written in the repository.

## Prompt for the next session

/start. Read `docs/CHECKPOINT.md` and Claude's private notes (their location is in Claude's memory, not here). Do item A
privately and bring the user a recommendation with numbers in chat. Then B. Sub-agents: Sonnet by
default, Haiku for bulk spec reading, Opus for the one review.
