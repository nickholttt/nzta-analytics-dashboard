# Checkpoint

Last updated by claude on 2026-12-22 (the classification audit is finished and its plan is the queue; nothing of it is built)

## Where we left off

On 22 December the user asked what is left for every vehicle to be classed as it actually is, and said their earlier classification
answers are not to be read as truth: "it needs to be based on facts of the automotive industry". Every rule was tested against published
definitions and independent model lists (a private study; its files are outside the repository). Passenger vehicles on the 30 November
register, with #218's rules counted as in:

| | registered in the last 12 months (201,766) | all (3,701,719) |
|---|---|---|
| the class stands | 199,304 (98.8%) | 3,524,876 (95.2%) |
| the class is wrong | 1,702 (0.8%) | 27,720 (0.7%) |
| no class today, and after the plan | 760, then 4 | 149,123, then 1,111 |

Reviewers who had not seen the answers classed the 680 largest names (99% of the last 12 months) and agreed on 673; of 300 vehicles
drawn at random from the rest, 294. They are AI and worked mostly from their own knowledge.

**The method.** 1, correct the recorded name from the model code, and at times seats, body, weight, engine or year (a used "Legacy" with the
Outback's code is an Outback): 114 small rules, ten of which fix nearly nine in ten of the last year's wrong classes. 2, class by that name
from one list, each row with a source. 3, no row: the longest listed name at the front of the recorded name, then plain facts (saloon,
sports car or convertible: car; NZ class MC station wagon: SUV; hatchback made before 2006 with five seats or fewer: car; passenger van with
more than five seats: people mover; with five or fewer: van). 4, else Unknown, and queued. A class belongs to a model or a named version,
never to one vehicle. No register field tells a car from an SUV: height is recorded for heavy goods vehicles only.
**The order of sources, the same for every model:** ANCAP, Monash University, the published definitions, then by majority Germany's registry,
Euro NCAP, the US EPA, the Japanese catalogues and trade press; the maker's word last. A trade body's sales tables stay a private check
(D-117, D-177).
**Limits:** 5,743 used Legacys (102 in the last 12 months) cannot be told from Outbacks with the fields pulled. Sources disagree on a few
models: Prius Alpha, Tourneo Courier, Arcfox T1, smart #3, Audi allroad, the first 3008 and the old RVR (cars here), Exiga Crossover 7 (SUV).

## Open pull requests

- #217 (these notes, docs only) and #218 (D-193: an unlisted saloon, sports car or convertible is a car; the CR-V alias; vstat's light
  commercial): both wait on the user's word.
- #213, #214 (gemini): #213's first-read fields and engine are carried below. #214's class rules are not (they give a passenger ute the
  class Passenger and read a seat rule the sources refuse). Both closed with a note once carried.

## The queue, in order (one pull request each)

1. **First-read fields, before the first January build:** seats, NZ class and country built in `data/first_read/` (25ee6dd carried). A month
   is frozen once, so a month built without them never gains them. Waits on question 2.
2. **Definitions:** a decision record for the method and the order above (it replaces "the maker's word decides", D-177), and a file of known
   answers every build must match.
3. **The list:** the name corrections in `model_registry.csv`; about 50 names that move class and 265 that gain one (the rest are small trims
   that step 3 settles); a source that may be cited on every row (names of about 47,000 vehicles lack one, mostly easy: Mark X, Falcon,
   Passo); "Van" and "Ute" for passenger-registered vans and pickups; a bonneted flat-deck is a Ute, a small cab-over is a Truck. High risk.
4. **Headline figures from the register as first read** (D-187), so the corrections reach them: the export has no model code, and four in
   five of the last year's wrong classes need it. The export's months stay as history. Waits on question 3 for buyer type.
5. **A monthly queue and an alarm** for names and model-code families with no class, drafted from the sources for the user to merge.
6. **Clean-up:** retire `market_type`, `segment`, `segment_group`, `trade_group`; GWM's four brands, Prado apart from Land Cruiser, engine
   codes as names, mild and full hybrids; then #213's engine (B1: every staged file equal to `main`'s dry run).
7. **Rebuild vcore.co.nz** after 3, on the development copy; promote only on the user's word.

The details of B1 and of the monthly queue (faults to fix, guards) are in this file at bb9b422.
**Dropped:** the seat bound (D-184); a monthly outside check; publishing from the VIN. **Parked (trigger):** variant text (`SUBMODEL`) as a
lookup, for about 980 of the used Legacys; dry-run speed; changes of ownership; preview features (experts ask); the NZTA email.

## Housekeeping (the user's word for every deletion)

Safe to remove: worktrees `nzta-audit`, `-firstload`, `-lane-a`, `-b`, `-c`, `-lane-b-site`, `-suv`, `-lane-e`, `-notes`; look first at `nzta-screens`, `-segments`, `-wt-buyer`, `-seat-bound`.
About 60 merged remote branches; the preview's `backup/` and `dist-*` copies, keeping `dist-verified` and `dist-before-promote-2026-12-02`.

## Questions for the user

1. **Merge #217 and #218, and start the queue?** Default: nothing is merged or built.
2. **Seats, NZ class and country built in the first-read files from the January build?** Recommended: yes. Default: no.
3. **Buyer type when the export stops:** (a) keep its months as history and end it (recommended); (b) keep exporting for it alone. Default: (b).

## Decided for the user (unreviewed)

- D-148 to D-193, as in those records. 22 December: the method and the order of sources above, in place of the 11 December ruling on the
  maker's word; the "Van" and "Ute" labels; the contested models as listed under Limits; #214's class rules not carried.

## Prompt for the next session

/start. Read `docs/CHECKPOINT.md` and Claude's private notes (their location is in Claude's memory, not here). Take the queue from the top, as
far as the user's answers allow. One review (Opus) for 1, 3 and 4. Sub-agents: Sonnet by default.
