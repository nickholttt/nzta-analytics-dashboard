# Checkpoint

Last updated by claude on 2026-12-02 (#193 to #195 merged; these notes in their own pull request)

## Lanes (work order 3, `docs/brief/WORK_ORDER.md` §2; lane E and items 1 to 13: `docs/brief/WORK_ORDER_3_ADDITIONS.md`)

Take only a lane that is free or your own. Write your line here, on `main`, before you start. On the web: A, C or E's site work.

| Lane | Branch | Held by | Status |
|---|---|---|---|
| A: finish the canvas | none | closed into F | No further polish of the current screens: what is left of A is built in lane F's new UI |
| B: the accuracy guard and the datasets | `claude/dashboard-export` | claude | D-177 (#184), D-178 (#185) and the maker pages (#186) merged. Maker pages read for 41 of the 177 nameplates with no address; 136 left. Next: the site reading `section` |
| C: public readiness | none | the user | vcore.co.nz shows the preview from a Pages project of its own (D-166): open, not for search results. The site in `src/` is not public |
| D: December refresh | none yet | the computer only | the dashboard holds November 2026 (seen 1 December); whether the register has moved on is not checked |
| E: classification, the latest month, findability | none | free | the next classification batch can start |
| F: the new UI for vcore.co.nz | none | claude, in the preview (outside the repository) | vcore.co.nz holds the build of D-174. The development copy is ahead of it (uploaded 1 December): a brand's true figure under All, the use card, Brands by area, and the refined sections and controls. Waiting for the user's "promote". The rebuild in `src/` starts after the experts' session |

## Open pull requests

**`claude/notes-2026-12-02`**: these notes only. Merged on 1 and 2 December on the user's word ("Merge when ready"): #193 notes; #194 November 2026 into the store (27,206 vehicles, the engine's own total); #195 the monthly run checks first, tried on the 1st to the 20th (D-181). Merged on 1 December on the user's word: #188, #189 (squash), #190 (squash), #191, #192 (39 passenger rows to high from makers' NZ pages read in the owner's browser; MINI Convertible to Sports; 15 VIN-series rows).

## The queue (plans are kept outside the repository, on the computer; each B item is a high-risk pull request with one independent review)

**Next, first: the dashboard export by saved script (the user's "1, yes", 1 December).** A read-only check of NZTA's dashboard (a Claude session in the user's browser) found GVM group splits at 3,500 kg, and owner type sits on the same rows: October 2026 new light commercial 2,800 (ours 2,805, vstat 2,806), heavy 479 (ours 480), its buyers Company 2,210, Individual 510, Other 80. Limits: 12 fields; month, import status, vehicle type and GVM group are filters that use no field; no cell limit stated; E1 is 6,614 rows a month. Months held: January 2021 to November 2026 (a rolling five years). Steps, with the user present, never on a timer:
1. **Done, in its pull request** (`claude/dashboard-export`, D-179). The script's October `store` file passed `pipeline supply`. November 2026's `store` month is on `main` (#194); it waits for the register's November build (the register was still at 2026-10-31 on 30 November). Next in this item: the history retaken as E1 with GVM group in the store (a data-contract pull request with one review). The dashboard drops an idle session: reload and paste again.
2. E1 for October 2026, checked against the figures above; then November 2026.
3. The backfill from January 2021 before old months leave the dashboard.
The exports: **E1 market** (import status, vehicle type, body, make, model, motive power, GVM group, owner type, vehicle usage, vehicle year, country of origin, vehicle status); **E2 classification**, light only (adds submodel and MVMA model code for car or SUV, CC group, power); **E3 places** (region, district, postcode; no owner field, no model; postcode asked before use); **E4 heavy** (GVM group breakdown, axle type and code); **E5 used imports** (country of previous registration, vehicle year). Motive power category is not used (3,689 "Unknown" in October).
**The NZTA email waits** (the user: "only when we prove something that we sent to nzta"): the licence (the data page says CC BY 4.0, NZTA's site terms say personal use, CC BY-NC 4.0), a data service for the dashboard, owner type on the register.

**Now: the user has said the current work is to be finished to a clean slate, and that new ideas then come as direct instructions.** What is left of the current work, in the preview, each to the development copy first and to vcore.co.nz only on the user's "promote":
1. **The sections of D-176: built in the preview, on the development copy, waiting for "promote".** The user rejected a side-menu mock on 1 December ("It looks like we have 1:1 cloned vstat"; keep vcore as published, refine its sections and controls). Built: the pills New vehicles, Used imports, Other vehicle types (a Heavy or Motorcycles switch); the New/Used/All tiles replaced by a link to the other section; one Vehicles control (Passenger and commercial, Passenger, Commercial) in place of the Class filter; a one-line scope; the filter's rare fields behind "More fields"; buyer type greyed with its reason unless Passenger is chosen. No figure on 22 page states changed (742 rows compared).
2. **The map:** a chosen place's makeup beside the map, for a region, a district, a postcode and chosen postcodes. Two more postcode tables, by calendar year: passenger or commercial for new and for used; powertrain for new and for used. Rare brands named in place of "Other makes".
3. **Brand logos:** 82 cleared from Wikimedia Commons and cleaned, initials for the rest.
Afterwards: what each expert called out; a wrong figure first.

**Testing the preview:** only the suites that cover a change; the full run (about 45 minutes) once per round; build with no `VCORE_AREAS` (the default, `whole`). One heavy job at a time.

**B, set and forget (D-164, in the form D-167 leaves), in this order.**
1. **The month as first read**, frozen, in a wider committed aggregate at a path of its own (model, body, a weight class, the motive power code as recorded; no owner field), built by the Action; the privacy tests cover the new file; a self-check that can stop a month. It starts at November 2026 unless question 2 says October.
2. **The MIA's powertrain groups** as a lookup on the motive power code as NZTA recorded it. Done when: the build, not the raw pull, gives October's 4,722 hybrids.
3. **Passenger, commercial and heavy on the first-read figures**: 3,500 kg. Done when: October 2026 gives light commercial 2,805 and heavy 480. The sections of D-176 read these.
4. **Brands and models with no hand work**: Honda CRV with CR-V; GWM as registered (D-165); `SUBMODEL` bound so the Corolla Cross and Prado are told by a derived key.
5. Item 8's build side (a classification review file on `/status`); vstat's buyer mix in the guard (warn only); averages from the register; where used imports came from.
6. **Location and small counts (the user, 26 to 30 November; D-176).** For the site, pull requests each with a privacy record: (a) the hiding of counts under 10 removed (D-127, D-135 code); (b) district on the register; (c) new registrations by district; (d) postcode counts by calendar year.
7. Changes of registered person (`ownership_changes`, approved 2026-11-26). **Its counts are not committed until the licence line on NZTA's page is read (the user parked that).**
8. The 136 passenger nameplates with no maker's page: Mercedes-Benz, Audi, MINI, Ford, Honda, Tesla, Peugeot, MG, Volvo and Bentley refuse automated readers and BMW's model pages time out; they wait for pages the user saves. E2's MVMA model code may shrink the list.

**F, after the feedback** (D-163 over D-162; `PRODUCT.md`, `DESIGN.md`, `.impeccable/surfaces/`). One pull request each: foundations; the card over `src/lib/canvas.ts` and the rule table; the six renderers to one set of marks; the sections of D-176; brand, model and powertrain pages with brand against brand; search; the full editor; the data pages.

**D.** November's build and archive; its figures; the usage-column check (D-134).

**Idea, the user's of 1 December (not started): a lookup of VIN and vehicle specifications** for definitions the register and the dashboard do not give directly (body style, drive, the maker's own segment, trim). The likely shape is a reference file keyed on the VIN's maker and model part (the first characters of `VIN11`), joined in the build like the nameplate lists (invariant 4's coverage guard). The limits are already set: `VIN11` stays in the private archive and is never published; a field derived from it may be published once checked against the data (CLAUDE.md, non-goals; D-076). Where the specifications come from (a maker's decoder, a public VIN database, the user's sources) is the user's call before anything is fetched.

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
- D-181 (#195): the monthly run checks first and runs the tests only before a build; tried on the 1st to the 20th, not every day (the user: "a daily run from nzta is unnessasary"); the window, not one fixed day, is Claude's.
- 2 December: the preview keeps the 28 November data for October; a refresh that only carried NZTA's later restatement of October was built, checked and not uploaded (STATE).

## Prompt for the next session

/start. If the register has refreshed to November: check the Monthly build, then rebuild the preview's data with November and its checks (the preview keeps October as first published until then; STATE). Fix the preview's `test/artifact.mjs` (it looks for the old Motorcycles tab) and plant 40 of `review/round3/brand-areas-plant.mjs` (its text no longer applies). Lane B item 1, the month as first read and frozen, is what keeps a restated month (October's Atto 2s) from moving published figures. Then classification: the VIN-series proposals still held back (siblings low or mixed; re-run `scripts/vin_series.py` on the private register file), the #192 review's follow-ups (coupé and cabriolet bodies under C, E and S variant names; seats of passenger-registered Vitos; Golf rows that may hold Tourans), and makers' pages not yet read (Bentley, Audi A3 and RS models, Mercedes-Benz EQ, Honda e:N1) in the owner's browser when they are present. Do not raise the NZTA email until the figures are proven. Sub-agents on Sonnet or Haiku; one reviewer for a change to published figures.
