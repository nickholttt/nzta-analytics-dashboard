# Checkpoint

Last updated by claude on 2026-12-02 (#197 to #203 merged; the development copy rebuilt)

## Lanes (work order 3, `docs/brief/WORK_ORDER.md` §2; lane E and items 1 to 13: `docs/brief/WORK_ORDER_3_ADDITIONS.md`)

Take only a lane that is free or your own. Write your line here, on `main`, before you start. On the web: A, C or E's site work.

| Lane | Branch | Held by | Status |
|---|---|---|---|
| A: finish the canvas | none | closed into F | What is left of A is built in lane F's new UI |
| B: the accuracy guard and the datasets | none | claude | #197 merged (D-182). Next: the month as first read, frozen |
| C: public readiness | none | the user | vcore.co.nz shows the preview from a Pages project of its own (D-166). The site in `src/` is not public |
| D: December refresh | none yet | the computer only | the register was still at 2026-10-31 on 2 December; the run is tried on the 1st to the 20th (D-181) |
| E: classification, the latest month, findability | none | free | #201 and #202 merged (Carnival, Arcfox, D-183). Next: the MIA comparison's list of nameplates to read |
| F: the new UI for vcore.co.nz | none | claude, in the preview (outside the repository) | vcore.co.nz and the development copy serve the same build (promoted 2 December) |

## Open pull requests

These notes only (`claude/notes-2026-12-02e`). Merged on 2 December on the user's word: #197 to #199, then #200 to #203 (the
Carnival, Arcfox, D-183, and both notes). The development copy is rebuilt with them; vcore.co.nz is unchanged.

## The queue (plans are kept outside the repository, on the computer; a change to published figures is a high-risk pull request with one independent review)

**Next, first: lane B item 1, the month as first read (below).** Batches 1 and 2 leave 0.18% of new and 1.34% of used passenger vehicles
Unknown; most of their rows are low: read the makers' NZ pages (in the Chrome extension) for Ioniq, Mirage, CX-9, Baleno, MINI Hatch, Fortuner, i30.
- **From the MIA comparison** (`FINDINGS.md`, scratch folder on F:, internal): read makers' NZ pages for GR Yaris, GR Corolla, RS5 (Sports?),
  BMW i, MG ZS, Land Cruiser (split by body?), Solterra, KGM KR23. Idea: a monthly agreement check by nameplate against the MIA's export.
  **Gemini's check** of `vcore-classifications-2026-12-02.md` (industry-report folder on F:): when its findings come back, read each disputed row's maker page.
- Open judgements: the Jeep Gladiator and passenger-registered utes in general (no class fits); the Caddy (five or seven seats).
- **Changes of ownership (the user's "2, yes check", 2 December):** NZTA's "Existing fleet" extract (motor vehicle register
  statistics) counts vehicles with a change of registered person each month by vehicle type and sales type; the current edition
  is "Existing fleet 2017-2025". It is not on NZTA's open data portal; its pages return nothing to automated readers, so its
  sales-type values, format and licence are unread. Waits for the user to save the file and page into `data/raw/`.

**The preview:** promoted 2 December. When the register refreshes for November: check the Monthly build, rebuild the preview's data with November (the buyer table then comes from the same build again; retire `build/splice_buyer.py` and `nzta-wt-buyer`), and run its checks. Fix `test/artifact.mjs` (it looks for the old Motorcycles tab) and plant 40 of `review/round3/brand-areas-plant.mjs`. Then the map's makeup view with two postcode tables, rare brands named in place of "Other makes", brand logos. **Testing the preview:** only the suites that cover a change; the full run once per round; one heavy job at a time.

**The dashboard export (D-179):** the history retaken as E1 with GVM group is in the store (#189); E1 to E5 as described in `docs/playbooks/dashboard-export.md`; the backfill before old months leave the dashboard. With the user present, never on a timer. **The NZTA email waits** until figures are proven.

**B, set and forget (D-164, in the form D-167 leaves), in this order.**
1. **The month as first read**, frozen, in a wider committed aggregate at a path of its own (model, body, a weight class, the motive power code as recorded; no owner field), built by the Action; a self-check that can stop a month. It stops a restatement like October's (about 45 fewer new vehicles by 1 December) from moving published figures.
   **Then: faster dry runs, `docs/plans/dry-run-speed.md`** (the user, 2 December): measure one dry run stage by stage, then fix only a stage that is more than half the time, or close the plan; no figure may change (identical files, proved). The plan's checkboxes and progress log are kept in that file.
2. **The MIA's powertrain groups** as a lookup on the motive power code. Done when the build gives October's 4,722 hybrids.
3. **Passenger, commercial and heavy on the first-read figures** (3,500 kg). Done when October 2026 gives light commercial 2,805 and heavy 480.
4. **Brands and models with no hand work**: Honda CRV with CR-V; GWM as registered (D-165); `SUBMODEL` bound so the Corolla Cross and Prado are told by a derived key.
5. A classification review file on `/status`; vstat's buyer mix in the guard (warn only); averages from the register; where used imports came from.
6. **Location and small counts (D-176):** (a) the hiding of counts under 10 removed (D-127, D-135 code); (b) district on the register; (c) new registrations by district; (d) postcode counts by calendar year.
7. Changes of registered person (`ownership_changes`): not committed until the licence line on NZTA's page is read.
8. The passenger nameplates with no maker's page read: sites that refuse automated readers wait for pages the user saves.

**F, after the feedback** (D-163 over D-162). One pull request each: foundations; the card over `src/lib/canvas.ts` and the rule table (the preview's cross table is the model for a matrix with periods across); the six renderers to one set of marks; the sections of D-176; brand, model and powertrain pages; search; the full editor; the data pages.

**Idea, the user's of 1 December (not started):** a lookup of VIN and vehicle specifications for definitions the register does not give (body style, drive, the maker's segment, trim). `VIN11` stays private; where the specifications come from is the user's call.

## Parked until the user says otherwise

Detailed segments with price bands; colour's own table (D-144); further hybrid work (D-110, D-119); new segment schemes (D-103); the query service (D-091); the narrative engine (D-102); the Existing fleet table by make, model and district; industry class and road transport code; the use recorded by postcode.

## Questions for the user (none stops the work)

0. **Existing fleet:** save NZTA's "Existing fleet 2017-2025" file and its page (for the licence) into `data/raw/`; nothing is built until the user has seen its sales types and licence.
1. **Web Analytics** on the development copy: keep or turn off (tracking, the user's). **Old uploads:** deleting the oldest uploads on either project was refused by the permission check; the user's word to delete, or leave them.
2. **Lane B (D-167):** one series from two sources, the seam marked; rental from the register's usage; the wording of invariants 4 and 5 for an unmatched make and a catch-all value; one forced run so the series starts at October. Recommended: yes to the first three, no forced run.
3. Standing: Market type's coverage levels; D-158's two; the NZTA email.
4. **The preview's 14 checks pinned to October as first published** (11,824 new passenger vehicles and the like): update them to NZTA's restated October, or leave them failing until lane B item 1 freezes each month as first read. Recommended: leave them; lane B item 1 is next.

## Decided for the user (unreviewed; each is in its pull request or record)

- D-148 to D-181: as listed in those records and their pull requests.
- D-182: buyer type crossed with section and segment by adding them to the buyer table.
- 2 December: a model's own page outweighs a menu heading; Arcfox at medium; D-183's `match_body_types` (empty means any body).
- 2 December, in the preview (outside the repository): the preview keeps October as first published; the cross table's defaults (year to date, six columns, 12 rows before folding); buyer types read Private, Business, Rental, Other in a cross table; buyer type counted for light commercial and heavy from the dashboard's sections, so the Buyers page opens under Commercial; Market type with buyer type counted on the dashboard by the same lines, captioned.

## Prompt for the next session

/start. Check the Monthly build ran from 2 December (#195's schedule); if no slot has fired, look at the workflow. The two data
pull requests above wait on their checks and the user's word, in order. Then
lane B item 1, the month as first read and frozen (the queue); after it, `docs/plans/dry-run-speed.md`, ticking its boxes. If the register has refreshed to November, rebuild the preview with November first.
If the user has saved the Existing fleet file, report its sales types, months and licence before building anything. Do not raise
the NZTA email until the figures are proven. Sub-agents on Sonnet or Haiku.
