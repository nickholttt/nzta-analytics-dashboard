# Checkpoint

Last updated by claude on 2026-12-02 (#197 waits on the user's merge; batch 1 in progress)

## Lanes (work order 3, `docs/brief/WORK_ORDER.md` §2; lane E and items 1 to 13: `docs/brief/WORK_ORDER_3_ADDITIONS.md`)

Take only a lane that is free or your own. Write your line here, on `main`, before you start. On the web: A, C or E's site work.

| Lane | Branch | Held by | Status |
|---|---|---|---|
| A: finish the canvas | none | closed into F | What is left of A is built in lane F's new UI |
| B: the accuracy guard and the datasets | `claude/buyer-by-segment` | claude | #197: the buyer table gains section and segment (D-182). Next: the month as first read, frozen |
| C: public readiness | none | the user | vcore.co.nz shows the preview from a Pages project of its own (D-166). The site in `src/` is not public |
| D: December refresh | none yet | the computer only | the register was still at 2026-10-31 on 2 December; the run is tried on the 1st to the 20th (D-181) |
| E: classification, the latest month, findability | `claude/classify-batch-1` | claude | batch 1: the top 100 new passenger nameplates with no row in `passenger_segment.csv` (the user's go, 2 December) |
| F: the new UI for vcore.co.nz | none | claude, in the preview (outside the repository) | the development copy is ahead of vcore.co.nz (sections, Brands by area, the cross table); waiting for "promote" |

## Open pull requests

**#197 `claude/buyer-by-segment`** (D-182; the user said on 2 December to merge it once its checks pass; they passed on 6349049, and the merge was refused by the permission check, so it waits for the user's merge): the buyer table of New registrations gains `section` and `section_segment`; one review, nothing to fix. #196 (notes only) is merged into it and closes with it. Merged on 1 and 2 December on the user's word: #188 to #195.

## The queue (plans are kept outside the repository, on the computer; a change to published figures is a high-risk pull request with one independent review)

**Next, first: classification batch 1 (lane E, the user's "do 1", 2 December).** "Car or SUV, not yet told apart" is a passenger nameplate with no row in `data/reference/passenger_segment.csv`.
- Scope: the top 100 new-vehicle nameplates with no row, by vehicles 2021 to 2026: about 99% of 41,700 new vehicles. The largest: GWM Haval H6 and Jolion, Hyundai Ioniq and i30, Mitsubishi Mirage, Mazda CX-9, Suzuki Baleno, MINI Hatch, Toyota Fortuner, GWM Tank, Kia Rio, Volkswagen T-Cross.
- Rule (D-177): the maker's own New Zealand classification decides car or SUV, with its address and date read; for a model the maker no longer lists, its archived NZ page (proposed on 2 December, to go in the batch's record). Rows with weaker evidence carry medium or low confidence.
- Find the list from the dry run's names (canonical make and model), not the raw store, which over-counts by naming differences. Sub-agents on Sonnet may draft rows; every row is checked before commit.
- Started 2 December: the list is in STATE; drafts from sub-agents in the session's scratchpad (lost with it: redo the research if they are gone).
- Done when: the batch's rows are in; a dry run shows new "not yet told apart" falling to under 1% of new passenger vehicles in each year 2021 to 2026; one review; the preview re-spliced and on the development copy.
- **Batch 2**: the top 200 used-import nameplates (about 85% of 80,600 vehicles), mostly Japanese-market models with no NZ maker page; the evidence is the Japanese maker's own classification or the body.

**The preview, waiting:** "promote" for the development copy's build. When the register refreshes for November: check the Monthly build, rebuild the preview's data with November (the buyer table then comes from the same build again; retire `build/splice_buyer.py` and `nzta-wt-buyer`), and run its checks. Fix `test/artifact.mjs` (it looks for the old Motorcycles tab) and plant 40 of `review/round3/brand-areas-plant.mjs`. Then the map's makeup view with two postcode tables, rare brands named in place of "Other makes", brand logos. **Testing the preview:** only the suites that cover a change; the full run once per round; one heavy job at a time.

**The dashboard export (D-179):** the history retaken as E1 with GVM group is in the store (#189); E1 to E5 as described in `docs/playbooks/dashboard-export.md`; the backfill before old months leave the dashboard. With the user present, never on a timer. **The NZTA email waits** until figures are proven.

**B, set and forget (D-164, in the form D-167 leaves), in this order.**
1. **The month as first read**, frozen, in a wider committed aggregate at a path of its own (model, body, a weight class, the motive power code as recorded; no owner field), built by the Action; a self-check that can stop a month. It stops a restatement like October's (about 45 fewer new vehicles by 1 December) from moving published figures.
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

1. **"promote"** for the development copy's build (sections and controls, Brands by area, the cross table). **Web Analytics** on the development copy: keep or turn off (tracking, the user's). **Old uploads:** deleting the two oldest on the development copy was refused in the session; the user's word to delete, or leave them.
2. **Lane B (D-167):** one series from two sources, the seam marked; rental from the register's usage; the wording of invariants 4 and 5 for an unmatched make and a catch-all value; one forced run so the series starts at October. Recommended: yes to the first three, no forced run.
3. Standing: Market type's coverage levels; D-158's two; the NZTA email.

## Decided for the user (unreviewed; each is in its pull request or record)

- D-148 to D-181: as listed in those records and their pull requests.
- D-182: buyer type crossed with section and segment by adding them to the buyer table.
- 2 December, in the preview (outside the repository): the preview keeps October as first published; the cross table's defaults (year to date, six columns, 12 rows before folding); buyer types read Private, Business, Rental, Other in a cross table; buyer type counted for light commercial and heavy from the dashboard's sections, so the Buyers page opens under Commercial; Market type with buyer type counted on the dashboard by the same lines, captioned.

## Prompt for the next session

/start. If #197 is not merged: its checks, then the user's word. Then classification batch 1 (the queue, "Next, first") on `claude/classify-batch-1`: the top 100 new passenger nameplates with no row in `passenger_segment.csv`, each from the maker's NZ classification with its address. If the register has refreshed to November, check the Monthly build and rebuild the preview with November first. Do not raise the NZTA email until the figures are proven. Sub-agents on Sonnet or Haiku; one reviewer for a change to published figures.
