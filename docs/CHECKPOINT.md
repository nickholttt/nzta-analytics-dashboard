# Checkpoint

Last updated by claude on 2026-12-01 (#186 merged; the preview's sections and controls refined, on the development copy; #187 notes)

## Lanes (work order 3, `docs/brief/WORK_ORDER.md` §2; lane E and items 1 to 13: `docs/brief/WORK_ORDER_3_ADDITIONS.md`)

Take only a lane that is free or your own. Write your line here, on `main`, before you start. On the web: A, C or E's site work.

| Lane | Branch | Held by | Status |
|---|---|---|---|
| A: finish the canvas | none | closed into F | No further polish of the current screens: what is left of A is built in lane F's new UI |
| B: the accuracy guard and the datasets | none | claude | D-177 (#184), D-178 (#185) and the maker pages (#186) merged. Maker pages read for 41 of the 177 nameplates with no address; 136 left. Next: the site reading `section` |
| C: public readiness | none | the user | vcore.co.nz shows the preview from a Pages project of its own (D-166): open, not for search results. The site in `src/` is not public |
| D: December refresh | none yet | the computer only | waiting on NZTA: the daily runs to 25 November built nothing new |
| E: classification, the latest month, findability | none | free | the next classification batch can start |
| F: the new UI for vcore.co.nz | none | claude, in the preview (outside the repository) | vcore.co.nz holds the build of D-174. The development copy is ahead of it (uploaded 1 December): a brand's true figure under All, the use card, Brands by area, and the refined sections and controls. Waiting for the user's "promote". The rebuild in `src/` starts after the experts' session |

## Open pull request

**#187 `claude/notes-2026-12-01`**: these notes only. Merged on 30 November on the user's word: #183 to #186.

**Queue additions (30 November):** the 136 passenger nameplates still with no address: Mercedes-Benz, Audi, MINI, Ford, Honda, Tesla, Peugeot, MG, Volvo and Bentley refuse automated readers and BMW's model pages time out (two BMW rows were read through its newsroom), so they wait for pages the user saves or a reader that gets through; offer `section` on the site and in the preview (the UX review in the preview folder's `review/ux/`); optionally a monthly scheduled agent that drafts rows for new passenger nameplates (asked, not answered).

## The queue (plans are kept outside the repository, on the computer; each B item is a high-risk pull request with one independent review)

**Now: the user has said the current work is to be finished to a clean slate, and that new ideas then come as direct instructions.** What is left of the current work, in the preview, each to the development copy first and to vcore.co.nz only on the user's "promote":
1. **The sections of D-176: built in the preview, on the development copy, waiting for "promote".** The user rejected a side-menu mock on 1 December ("It looks like we have 1:1 cloned vstat"; keep vcore as published, refine its sections and controls). Built: the pills New vehicles, Used imports, Other vehicle types (a Heavy or Motorcycles switch); the New/Used/All tiles replaced by a link to the other section; one Vehicles control (Passenger and commercial, Passenger, Commercial) in place of the Class filter; a one-line scope; the filter's rare fields behind "More fields"; buyer type greyed with its reason unless Passenger is chosen. No figure on 22 page states changed (742 rows compared).
2. **The map:** a chosen place's makeup beside the map, for a region, a district, a postcode and chosen postcodes. Two more postcode tables, by calendar year: passenger or commercial for new and for used; powertrain for new and for used. Rare brands named in place of "Other makes".
3. **Brand logos:** 82 cleared from Wikimedia Commons and cleaned, initials for the rest.
Afterwards: what each expert called out; a wrong figure first.

**How much to test in the preview (claude, told to the user on 30 November):** its full run of 34 suites takes about 45 minutes. A piece of work runs only what covers its change; the full run happens once per round. One independent reviewer where figures or a privacy rule change; none for layout, where the screenshots are read. One heavy job at a time: three at once used up the session's allowance twice.

**B, set and forget (D-164, in the form D-167 leaves), in this order.**
1. **The month as first read**, frozen, in a wider committed aggregate at a path of its own (model, body, a weight
   class, the motive power code as recorded; no owner field), built by the Action; the privacy tests cover the
   new file; a self-check that can stop a month. It starts at November 2026 unless question 2 says October.
2. **The MIA's powertrain groups** as a lookup on the motive power code as NZTA recorded it. Done when: the
   build, not the raw pull, gives October's 4,722 hybrids.
3. **Passenger, commercial and heavy on the first-read figures**: 3,500 kg. Done when: October 2026 gives light
   commercial 2,805 and heavy 480. The sections of D-176 read these.
4. **Brands and models with no hand work**: Honda CRV with CR-V; GWM as registered (D-165); `SUBMODEL` bound so
   the Corolla Cross and Prado are told by a derived key.
5. Item 8's build side (a classification review file on `/status`); vstat's buyer mix in the guard (warn
   only); averages from the register; where used imports came from.
6. **Location and small counts (the user, 26 to 30 November; D-176).** For the site, pull requests each with a
   privacy record: (a) the hiding of counts under 10 removed (D-127, D-135 code); (b) district on the register;
   (c) new registrations by district; (d) postcode counts by calendar year.
7. Changes of registered person (`ownership_changes`, approved 2026-11-26). **Its counts are not committed
   until the licence line on NZTA's page is read (the user parked that).**

**F, after the feedback** (D-163 over D-162; `PRODUCT.md`, `DESIGN.md`, `.impeccable/surfaces/`). One pull request
each: foundations; the card over `src/lib/canvas.ts` and the rule table; the six renderers to one set of marks; the
sections of D-176; brand, model and powertrain pages with brand against brand; search; the full editor; the data pages.

**D.** November's build and archive; its figures; the usage-column check (D-134).

## Parked until the user says otherwise

Detailed segments with price bands; colour's own table (D-144); further hybrid work (D-110, D-119); new segment schemes (D-103); the query service (D-091); the narrative engine (D-102); #140's other findings; the Existing fleet table by make, model and district; industry class and road transport code; the use recorded by postcode.

## Questions for the user (none stops the work)

1. **"promote"** for the development copy's build (the refined sections and controls with the earlier unpromoted work). **Web Analytics:** Cloudflare adds its analytics script to the development copy's pages (switched on in that project's settings, not by the build); vcore.co.nz has none. Keep or turn off: the user's (tracking). **Old uploads:** the oldest upload on the development copy was not deleted (the delete was refused in the session); the user's word to delete it, or leave three.
2. **Lane B, before the piece that needs each is built (D-167):** one series from two sources, the seam marked; rental from the register's usage; the wording of invariants 4 and 5 for an unmatched make and a catch-all value; one forced run so the series starts at October. Recommended: yes to the first three, no forced run.
3. **The dashboard export**: still the only source of private against business buyers; nothing is fetched. Standing: Market type's coverage levels; D-158's two; the NZTA email.

## Decided for the user (unreviewed; each is in its pull request or record)

- D-148 to D-163; the choices listed in #142 to #176; #152's five low-confidence judgements; the location plan's three.
- D-164 to D-174: as listed in those records (the preview's counting, hosting, location rules and pages).
- D-175: a record's file is named by its number alone; the extra index is by topic, kept by hand, with a script's check.
- D-176: new or used is a section, not a switch; a field a section's source does not hold is not offered there; the makeup sits beside the map; a postcode figure stays by year; the rule on small counts also ends "Other makes" for rare brands. The reading of the user's sentence on small counts is Claude's, and the record says so.
- 1 December, in the preview (no record: outside the repository): Other vehicle types opens on New; an old "All" link opens on New with a notice (the canvas keeps All); "older months read low" moved to How this is counted; the controls check allows 36 controls (one more, for Vehicles); buyer type and the MIA's groups pause unless Passenger is chosen; a Motorcycles question by buyer type or the MIA's groups is refused (it answered with the whole dashboard's figure).
- D-177 (the user's rulings in it: the maker decides car or SUV; VFACTS used privately only) and D-178: as listed in those records.

## Prompt for the next session

/start. The user wants sub-agents on Sonnet or Haiku and tests only where needed. Keep vcore's look: refine, never copy vstat's layout. If the user said "promote", upload the development copy's build (the preview folder's `dist-next`, checked by checksum) to vcore.co.nz and run the live checks there; then queue item 2, the map's makeup view.
