# Checkpoint

Last updated by claude on 2026-12-23 (steps 1, 2 and 3a of the classification plan are merged; 3b is ready and waits for the user's word)

## Where we left off

On 22 December the user said "yes, merge 217 and 218 and start the plan", and on 23 December "yes, merge 219, 220, 221 and 223 and download the
register". All are merged, and the register is on the user's computer again. The plan is the classification audit's: a class rests on "facts of
the automotive industry" (the user, 22 December), not on earlier answers. Its definitions, method and order of sources are in
`docs/VEHICLE_CLASSES.md` (D-195). What the audit found, for passenger vehicles on the 30 November register with #218 counted as in:

| | registered in the last 12 months (201,766) | all (3,701,719) |
|---|---|---|
| the class stands | 199,304 (98.8%) | 3,524,876 (95.2%) |
| the class is wrong | 1,702 (0.8%) | 27,720 (0.7%) |
| no class | 760 | 149,123 |

Since then #221 has brought those with no class to 138 and 130,335, and #222 brings them to 49 and 16,221. In New registrations 63 of the last 12
months' vehicles whose model is named would have none (192 before #222).

## Merged on 23 December, and what is open

**Merged; they reach the published figures at the next build, first tried on 1 January:** #219 (D-194: seats, NZTA's class and the country built
join the frozen monthly file), #220 (D-195: the definitions, the order of sources, and 191 known answers every build is held to) and #221
(D-196: 65 corrections of a recorded name, by the maker's model code). These decisions and D-197 are Claude's and unreviewed, as are D-148 to D-193.

**Open: #222** (D-197), ready, waiting for the user's word: every name in the class list looked up again in the sources, and 31 more name
corrections. Reviewed, checked a second time, its figures counted again by readers who had not seen the work, and tried on the register pulled on 23
December (snapshot 2026-11, kept outside the repository): a trial build of it and one of `main` both finish with no known answer that stops a build. Its
figures are in D-197. Merge it before the first January build (first try 1 January), so that December is classed by it.

#213 and #214 (gemini): #213's first-read fields are in #219 and its engine is B1 below; #214's class rules are not carried (D-193). Both are
closed with a note once B1 is in.

## The queue, in order (one pull request each)

1. **Merge #222** (above), on the user's word.
2. **3c: vans, utes and trucks.** It closes the five gaps left in `known_classes.csv` (187 to 191: 4,367 vehicles). Counts are after #221.
   - A passenger-registered van with five seats or fewer is a **Van** (today 2,473 are people movers, 6,852 SUVs and 1,892 have no class); with
     more, a people mover (2,274 have no class). It is asked after the car and SUV names: 6,401 Honda CR-Vs are recorded as light vans. This
     also settles the names sold both ways (NV200, Vanette, Caddy, Tourneo) and the two Couriers.
   - A goods flat-deck with a bonnet is a **Ute** (Hilux: 2,260 flat-deck and 1,858 other truck; Land Cruiser: 633 and 1,033), a small cab-over
     a **Truck**. Goods station wagons (3,997) count as Other today.
   - NZTA's class MC with a station wagon body is an SUV (1,159 have no class).
   - The longest listed name at the front of a recorded name, for old vehicle years only: the share with no row is 58% for 1995, 5% for 1996.
   - A row that asks the seats or the class is never met in a dataset without the field. New registrations has neither, and shows five-seat
     Transits and Hiaces as people movers.
   - `brand_registry.csv` has no Saab, Daewoo, Hummer or Proton, so the list can hold no row for them, though ANCAP and Monash class them. The four
     `C4 PICASSO` with seven seats are C4 Grand Picassos: correction 48, which goes by the seats, reads only the name `C4`.
3. **Headline figures from the register as first read** (D-187), so the corrections reach them: the export has no model code, and four in
   five of the last year's wrong classes need it. The export's months stay as history. Waits on question 1 for buyer type.
4. **A monthly queue and an alarm** for names and model-code families with no class, drafted from the sources for the user to merge.
5. **Clean-up:** retire `market_type`, `segment`, `segment_group`, `trade_group` (D-189); GWM's four brands, Prado apart from Land Cruiser,
   engine codes as names, mild and full hybrids; one model under two names (New registrations since 2021: `CANNON` 1,400 beside `GWM CANNON`
   2,114, `STEPWGN` 387 beside `STEPWAGON` 651, Mazda `2`, `3` and `6` 659); then #213's engine (B1: every staged file equal to `main`'s dry run).
6. **Rebuild vcore.co.nz** after 2, on the development copy; promote only on the user's word.

The details of B1 and of the monthly queue (faults to fix, guards) are in this file at bb9b422.
**Dropped:** the seat bound (D-184); a monthly outside check; publishing from the VIN. **Parked:** variant text (`SUBMODEL`) as a lookup, for about
980 of the 5,743 used Legacys that cannot be told from Outbacks; dry-run speed; changes of ownership; preview features; the NZTA email.

## Housekeeping (the user's word for every deletion)

First, the preview's commits since 3 December go to its private repository. Check every local copy, worktree and saved pull against GitHub before
using it (Claude's private notes of 23 December say why). Then, safe to remove: worktrees `nzta-audit`, `-firstload`, `-lane-a`, `-b`, `-c`,
`-lane-b-site`, `-suv`, `-lane-e`, `-notes`; look first at `nzta-screens`, `-segments`, `-wt-buyer`, `-seat-bound`. About 60 merged remote branches;
the preview's `backup/` and `dist-*` copies, keeping `dist-verified` and `dist-before-promote-2026-12-02`.

## Questions for the user

1. **Buyer type when the export stops:** (a) keep its months as history and end it (recommended); (b) keep exporting for it alone. Default: (b).
2. **Merge #222?** Recommended: yes, before the first January build, so December's figures are classed by it. Default: it waits, and December is
   classed as `main` does it.

## Prompt for the next session

/start. Read `docs/CHECKPOINT.md` and Claude's private notes (their location is in Claude's memory, not here). Check the local copies first. Merge
what the user's word covers, one at a time, then take the queue from the top. One review (Opus) for each of 1 to 3. Sub-agents: Sonnet.
