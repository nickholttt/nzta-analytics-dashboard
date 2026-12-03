# Vehicle classes: sections and segments

How a vehicle on the register is placed in a **section** (passenger, commercial, heavy, other) and a **segment** within it
(car, SUV, ute, truck and so on). Decided by the owner on 2026-11-30 as "the industry way, kept simple" (D-177). Added beside
Market type (D-154, D-155, D-161): the two splits answer different questions, but since D-190 they read the one nameplate list
(`passenger_segment.csv`), so a nameplate is an SUV in both or in neither.
Figures and edge cases are in `docs/METRICS.md`, "Section and segment"; the fields are in `docs/DATA_MAP.md`.

## From the register to a segment

```
NZTA vehicle type + body + gross vehicle mass (GVM)                    ->  section   (data/reference/section_map.csv)
NZTA type + class + body + GVM + seats -> nameplate list where needed  ->  segment   (data/reference/section_segment_map.csv,
                                                                                      data/reference/passenger_segment.csv)
```

Both are dimensions (`section`, `section_segment`) of the vehicles still registered, of the vehicles registered today and, since its
store gained the gross vehicle mass (D-180), of New registrations, by the same rule files. Every rule is a row of a file; the code names no type, body or class. On pre-seam `new_registrations` months whose dashboard export does not carry `CLASS` or `NUMBER_OF_SEATS`, those optional rules are skipped automatically and the vehicle falls straight through to the body rules and `passenger_segment.csv` (D-192).

## Section: pure NZTA register fields

| Section | The vehicle |
|---|---|
| Passenger | Registered as a passenger car or van, any weight, except a ute (`BODY_TYPE = UTILITY`). |
| Commercial | Registered as a goods van, truck or ute, a bus or a motor caravan, GVM 3,500 kg or less (the line is inclusive); a ute, cab-chassis or flat-deck goods vehicle with no recorded GVM; and any ute registered as a passenger car or van. |
| Heavy | The same three types (goods van/truck/ute, bus, motor caravan), GVM over 3,500 kg. |
| Other | Special purpose vehicles; a goods van, bus or motor caravan (other than ute/cab-chassis/flat-deck) with no recorded GVM; and, where every vehicle is counted (the fleet), the types outside scope: motorcycles, mopeds, all-terrain vehicles, trailers, tractors and machines. |

Since D-192, `section_map.csv` uses **pure NZTA statutory fields only** (7 rules, zero dependency on `passenger_segment.csv`): top-level Passenger, Commercial, Heavy, and Other counts never shift when a nameplate is added or edited. **Every ute is Commercial** (D-190), and a goods-registered ute over 3,500 kg stays **Heavy** (D-191).

No recorded GVM (NZTA writes 0) follows Market type: a ute, cab-chassis or flat-deck goods vehicle is Commercial by its body;
any other of the three types is Other, since neither side of the line can be applied (so a goods van with no recorded weight is section
Other but segment Van: the segment looks at the body, not the weight). Motorcycles are outside the registrations
datasets' scope (`vehicle_scope.csv`, `trade_scope`), so only the fleet counts them, in Other.

## Segment: NZTA-rule-first waterfall

- **Passenger section.** Evaluated in strict priority order in `section_segment_map.csv` (D-192), using NZTA's own statutory fields before falling back to `passenger_segment.csv`:
  1. Three-wheelers registered as a passenger vehicle are `Other`, and passenger-registered `UTILITY` bodies are `Ute`.
  2. **NZTA statutory `CLASS = MC`** (off-road passenger vehicle: 99.1% SUV across the register, 99.77% NZ-new) -> `SUV`, unless `passenger_segment.csv` explicitly classifies the nameplate as `Passenger car` or `People mover`.
  3. **Passenger vans and forward-control vans** (`BODY_TYPE` in `LIGHT VAN` / `HEAVY VAN` or `CLASS = MB`) -> `People mover` (97.0% / 95.9% pure on the register).
  4. **Unambiguous car bodies** (`SALOON`, `CONVERTIBLE`, `SPORTS CAR`: 99.8% pure) -> `Passenger car`.
  5. **Explicit SUV nameplates** in `passenger_segment.csv` -> `SUV` (checked ahead of the seat-count rule so 7-seat SUVs such as Everest, Sorento, and Tiggo 9 stay `SUV`).
  6. **Six or more seats** (`NUMBER_OF_SEATS >= 6` on remaining non-SUV passenger vehicles) -> `People mover`, cleanly separating 6- to 8-seat MPVs and used-import wagons from 5-seat variants per actual vehicle (e.g. a 7-seat Caddy Move vs a 5-seat Caddy California).
  7. **Remaining nameplates** (`MA` 5-seat `HATCHBACK` and `STATION WAGON`, plus pre-seam dashboard rows without `CLASS`/`NUMBER_OF_SEATS`) -> `passenger_segment.csv` (`Passenger car` or `People mover`). `HATCHBACK` is deliberately never defaulted to `Passenger car`, because over 65,000 crossover SUVs (C-HR, Stonic, XV, Vezel, Juke, Qashqai, Ignis, Jaecoo J5, Chery Tiggo 7/9) carry `HATCHBACK` in NZTA data; leaving unmapped 5-seat `MA` hatchbacks and wagons as **Unknown** preserves the Invariant #4 coverage guard for new SUV launches.
  8. A `tags` column in `passenger_segment.csv` may mark a nameplate **Sports**, a fact about it and not a class (D-190: a sports car takes the class the maker gives it, `Passenger car` unless the maker calls it an SUV; nothing publishes the tag yet).
- **Commercial, Heavy and Other.** From NZTA type, body and GVM (`section_segment_map.csv`): `Ute` (utility body, or a cab-chassis up to 3,500 kg, and any ute registered as a passenger vehicle), `Van`, `Truck` (truck bodies, and a cab-chassis over 3,500 kg), `Bus`, `Motor caravan`; in Other, `Special purpose`, and for the fleet `Motorcycle`, `Trailer` and `Machinery`.
- **Car or SUV: the maker decides.** Where NZTA's class and body do not settle the kind (`MA` 5-seat hatchbacks and station wagons), the maker's own classification decides, on its New Zealand or Australian page (D-185), not a trade body's list. Nothing is taken from any trade body's sales report (VFACTS or any other), and a test fails a row that names one. Where the maker places a model two ways, its page for that model outweighs a heading on its range or menu page (the Carnival is "our flagship MPV" on its own page and under "SUVs" in Kia's menu; the Jazz row settles the same way).

## Checked against the trade's own count

October 2026, vehicles first registered that month and still registered (snapshot 2026-10), new then used, with vstat's figures as
read on 2026-11-25 in brackets: Passenger 11,832 (11,824) and 8,285 (8,285); Commercial 2,805 (2,806) and 374 (374); Heavy 475 (474) and
64 (64). Special purpose vehicles over 3,500 kg are Other here; counted in Heavy they would make 480 and 67. In the last 12 months
99.70% of new passenger vehicles get a segment from the list (329 of 110,611 are Unknown); for used imports 9.1% do not. After
classification batch 1 (2 December, 94 rows for the largest new nameplates with none), `scripts/segment_coverage.py` on the dashboard
store gives 155 of 111,203 new passenger vehicles Unknown in the 12 months to November 2026 (99.86%), and 1,125 of 626,355 from 2021
(99.82%, against about 4.8% Unknown before the batch). After batch 2 (2 December, 164 rows for 191 used-import nameplates),
8,175 of 610,480 used-import passenger vehicles from 2021 are Unknown (1.34%, against 11.63% before it); 1,406 of 91,177 in the 12
months to November 2026 (1.54%).
After the owner's rulings of 2 December (D-190: every ute registered as a passenger vehicle is Commercial; Sports is a tag; one nameplate list),
October 2026 used imports are Passenger 8,281 and Commercial 378 (four utes moved from Passenger; the new vehicles do not move), and
new passenger vehicles of the 12 months to October have none Unknown (110,606 of 110,606 placed). After D-191 (a utility-bodied SUV
stays an SUV), 704 vehicles of the register move to Passenger and SUV; in October 2026 one used import does (Passenger 8,282, Commercial
377).
After D-192 (NZTA-rule-first section and segment waterfall, and `mta_vstat` New light commercial reconciled against `section = Commercial` at 1% tolerance), all 22 `mta_vstat` Light Commercial months (2025-01 to 2026-10) sit within **-0.36% to -0.06%** of vstat (Oct 2026: 2,800 vs 2,806, -0.21%), **387 of 389** reconciliation figures pass (MIA 59/59, Stats NZ 44/44, MTA vstat 284/286; the only 2 warnings are known dashboard restatements on Suzuki Fronx 2025-11 and BYD Atto 2 2026-10), trailing 12-month NZ-new segment coverage stays **100.0%** (0 Unknown), and across all 2021–2026 `registrations_surviving` vehicles (both new and used) only **2,631 of 1,457,230 (0.18%)** are Unknown. `docs/METRICS.md`, "Section and segment", has the rest.

## Where this platform improves on MIA and MTA (`vstat`) — and where limits remain

This platform reads the same underlying NZTA Motor Vehicle Register as MIA and MTA (`vstat`), but is engineered to be more transparent, more granular, and less distortion-prone in five concrete ways:

1. **Complete commercial, heavy, bus and motorhome classification (no unsegmented dump).** MIA places roughly 5% of heavy trucks into an unsegmented "Other" bucket and does not separate motor caravans cleanly; `vstat` changed its bus treatment in 2026 without restating earlier months. Every commercial, heavy, bus, motor caravan and special-purpose vehicle here is placed deterministically from NZTA's statutory `VEHICLE_TYPE`, `BODY_TYPE` and 3,500 kg `GROSS_VEHICLE_MASS` line, with zero unmapped rows across all 5.9M vehicles.
2. **Per-vehicle statutory accuracy instead of nameplate-wide marketing or retail-price buckets.** Trade reports rely on VFACTS retail price thresholds (which drift with inflation and exchange rates) or one label per nameplate. By reading NZTA's statutory `CLASS` (`MA`/`MB`/`MC`), `BODY_TYPE` and `NUMBER_OF_SEATS` per actual registered vehicle ahead of the nameplate list, multi-purpose nameplates are separated accurately vehicle by vehicle — for example, a commercial `NA` `LIGHT VAN` Ford Transit Courier stays `Commercial / Van` while a passenger `MA` Tourneo Courier is classified as a passenger vehicle, and a 7-seat people-mover variant is separated from a 5-seat wagon or 2-seat cargo van under the same badge.
3. **Full market depth across New, Used Imports and the entire 5.9M-vehicle Fleet.** MIA reports new vehicle sales (and splits out distributor-reported rentals); `vstat` publishes fixed headline monthly charts. This platform covers NZ-new, Used Imports, the full active Fleet (5.9M vehicles), Country of Build (`ORIGINAL_COUNTRY`), Used-Import Age at Registration, Powertrain (with 48V mild-hybrid visibility kept separate from raw NZTA motive power, which matches MIA to 0–1 vehicle/month), and free cross-filtering across dimensions.
4. **Open, auditable rules with automated public reconciliation and frozen first-read snapshots.** Every brand alias, hybrid override, and classification rule sits in plain-text versioned CSV/JSON tables checked by automated guardrails — never hidden behind proprietary trade codes. Every build reconciles 389 published MIA, MTA `vstat`, and Stats NZ figures automatically in `reconciliation.json`, and from the first frozen month onward `data/first_read/YYYY-MM.parquet` (SHA-256 verified) locks the month as NZTA first published it so later deregistrations or dashboard restatements (such as BYD Atto 2 dropping from 219 on first read to 189 on a later dashboard export) never silently rewrite history.
5. **No proprietary or paywalled lock-in.** Anyone can inspect the exact rule that placed any vehicle, reproduce the full 5.9M-row build in ~3 minutes, and trace every series back to NZTA's open register.

**Where hard NZTA source limits remain (be transparent about these):**

- **Release timing:** NZTA publishes the open register snapshot roughly 5–7 days after month-end; MIA and MTA receive distributor/direct feeds a few days earlier.
- **Owner / fleet channel splits:** NZTA's open register records broad usage/buyer classes (`Private`, `Business`, `Rental`, etc.) rather than MIA's distributor-reported Government or Lease fleet splits (D-182).
- **Retail price tiers:** The register contains no RRP or transaction price, so VFACTS price-band sub-segments (e.g. "SUV Medium <$60k vs >$60k") are not derivable from NZTA data.
- **Heavy SPV boundary convention:** MIA and `vstat` themselves disagree by ~5–6 vehicles/month on Heavy (in October 2026 MIA reports 480 by including Special Purpose Vehicles over 3,500 kg, while `vstat` reports 474 excluding them); our `section` follows `vstat`'s exclusion (475) and puts SPVs explicitly in `Other / Special purpose` so users can include or exclude them cleanly.

## Adding a passenger model each month

A new nameplate appears as Unknown. The build warns when the share of new passenger vehicles the list places falls below 75% and
stops making the segment live below 70% (an invariant 4 guard, as Market type's). To add one, in `passenger_segment.csv`:

1. One row: `make` (as in `brand_registry.csv`), `models` (canonical names, `|` between), `class` (one of the three), and `tags` (empty,
   or `Sports` for a two-door sports car, roadster or supercar: the class stays the maker's, Passenger car unless it calls it an SUV).
2. Evidence. Read the maker's New Zealand page (or its Japanese or global site for a used import) and put the address in
   `evidence_url`, the day you read it in `date_read`, and what it says in `basis`; confidence is `high` for a primary page
   covering most of the nameplate's vehicles, `medium` otherwise.
3. If nothing was read, the row may still be added: `confidence` is `low` and `basis` is "Claude's knowledge, not checked against a
   source" (or a recorded judgement), with no address and no date. Never invent either. Replace it when a page is read.
4. If one name covers two kinds, one row for each with `match_vehicle_year_min`/`max`, `match_gvm_min`/`max` or `match_body_types`
   (NZTA body types, `|` between, as the register spells them; empty means any body); a vehicle with no recorded body meets no row that
   bounds body. Two rows may not overlap in all three, and the build stops if they do (D-183). The Polestar 4 is the case: the
   maker's page names one version a coupé, which NZTA records as HATCHBACK (Passenger car), and the other an SUV, recorded as STATION
   WAGON. The repository holds no list of the register's body types, so a body no vehicle carries is not caught: it meets no vehicle.

`pipeline/tests/test_passenger_segment.py` checks the file's form; the golden contract builds from a frozen copy
(`pipeline/tests/fixtures/passenger_segment.csv`), so a batch of rows is a data edit and not a contract change. (The frozen copy gained the
empty column `match_body_types` when the column was added, D-183, so that the build can read it; no row of it changed.)

## Variant names and the VIN series

The register records many used imports under a variant name (a trim or engine code such as `CLA250`, `E250`, `118I`) instead of the
nameplate, so `passenger_segment.csv` has no row for them and they read Unknown. The maker's VIN groups them: a vehicle's **series
key** is the first three characters (the maker) and the next three (the model series), or the two characters at positions 7 and 8
where positions 4 to 6 are the filler a maker writes there. The positions, the filler and the VINs that carry no key (those NZ assigns
to a used import, which say nothing about the vehicle) are config: `vin_series` in `config/pipeline.json`.

`scripts/vin_series.py` (run by hand, never by the pipeline) reads the private register file that carries `VIN11`, builds `rows` with
the pipeline's own code (so "classified" means what the build means: the same canonical make and model, and the list's year and mass
bounds), and compares each Unknown passenger vehicle of the last N months (`--months`, 12) with the vehicles of the same series that
the list does classify, over every year. A series proposes a class when it has at least `--min-known` classified vehicles (20) and at
least `--min-agree` (95%) of them share one. The output, outside the repository, has one row for each canonical make, model as recorded
and series key: the Unknown vehicles by import status, the proposed class (blank when the series is mixed, has too few classified
vehicles or none), the agreement, the classified vehicles, the sibling nameplates that carry the series and the dominant body. It holds
counts and the series key only: no VIN, postcode or district is written or printed beyond the key, the register file and the output
may not be inside the repository, and a test checks both.

A proposal is not a row. It becomes a row of `passenger_segment.csv` only after review: `make` and `models` as the register records them,
`class` the proposed one, `confidence` `medium`, and `basis` "share a model series in the maker's VIN with <siblings>, classified from
<their basis>"; `evidence_url` and `date_read` are those of the sibling row the class rests on (the file's test asks a
`medium` row for both, and no page was read for the variant itself). Check a mixed or heavily weighted
series by hand first, and a proposal whose `own_model_known` is not 0 (the same nameplate is classified in other years or masses:
the new row would need its bounds).

**The series key is never written into the repository**: it is derived from `VIN11`, which stays private (`AGENTS.md`, D-076, D-096),
so it lives only in the private output. **A row reaches further than its proposal**: the proposal looks at the window's Unknown
vehicles that carry a key, but a row applies to the make and model in every year, every series and every vehicle with an NZ-assigned
VIN. Before adding one, check the nameplate's other generations and bodies (the first SX4 was a sedan and a hatch; a MINI Countryman
can be recorded as `COOPER S`), and bound the row by vehicle year or mass, or leave it out. A key can also be coarser than one model
for some makers (Nissan writes the same characters for different models), so a series is only as good as its classified siblings'
agreement.
