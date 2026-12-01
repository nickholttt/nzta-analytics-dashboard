# Vehicle classes: sections and segments

How a vehicle on the register is placed in a **section** (passenger, commercial, heavy, other) and a **segment** within it
(car, SUV, ute, truck and so on). Decided by the owner on 2026-11-30 as "the industry way, kept simple" (D-177). Added beside
Market type (D-154, D-155, D-161), which is unchanged: the two splits answer different questions and are not reconciled.
Figures and edge cases are in `docs/METRICS.md`, "Section and segment"; the fields are in `docs/DATA_MAP.md`.

## From the register to a segment

```
NZTA vehicle type + body + gross vehicle mass (GVM)   ->  section   (data/reference/section_map.csv)
section's vehicle + nameplate (canonical make, model)  ->  segment   (data/reference/section_segment_map.csv,
                                                                       data/reference/passenger_segment.csv)
```

Both are dimensions (`section`, `section_segment`) of the vehicles still registered, of the vehicles registered today and, since its
store gained the gross vehicle mass (D-180), of New registrations, by the same rule files. Every rule is a row of a file; the code names no type, body or class.

## Section: register fields only

| Section | The vehicle |
|---|---|
| Passenger | Registered as a passenger car or van, any body, any weight. |
| Commercial | Registered as a goods van, truck or ute, a bus or a motor caravan, GVM 3,500 kg or less (the line is inclusive). |
| Heavy | The same three types, GVM over 3,500 kg. |
| Other | Special purpose vehicles; a goods van, bus or motor caravan with no recorded GVM; and, where every vehicle is counted (the fleet), the types outside scope: motorcycles, mopeds, all-terrain vehicles, trailers, tractors and machines. |

No recorded GVM (NZTA writes 0) follows Market type: a ute, cab-chassis or flat-deck goods vehicle is Commercial by its body;
any other of the three types is Other, since neither side of the line can be applied (so a goods van with no recorded weight is section
Other but segment Van: the segment looks at the body, not the weight). Motorcycles are outside the registrations
datasets' scope (`vehicle_scope.csv`, `trade_scope`), so only the fleet counts them, in Other.

## Segment

- **Passenger section.** A nameplate list, `passenger_segment.csv`, keyed on canonical make and model (with optional vehicle-year
  and GVM bounds where one name changed kind): Passenger car, SUV, People mover or Sports. A nameplate with no row is **Unknown**,
  never guessed. A three-wheeler registered as a passenger vehicle is Other. **A people mover is a wagon or van body with more than five
  seats** (the seven-seat Sienta is one; the five-seat Spade, Porte and Solio are Passenger cars).
- **Commercial, Heavy and Other.** From type and body (`section_segment_map.csv`): Ute (utility body, or a cab-chassis up to the
  line), Van, Truck (truck bodies, and a cab-chassis over the line), Bus, Motor caravan; in Other, Special purpose, and for the
  fleet Motorcycle, Trailer and Machinery.
- **Car or SUV: the maker decides.** The owner's ruling: for car against SUV, the maker's own New Zealand classification
  decides, not a trade body's list. Nothing is taken from any trade body's sales report (VFACTS or any other), and a test
  fails a row that names one.

## Checked against the trade's own count

October 2026, vehicles first registered that month and still registered (snapshot 2026-10), new then used, with vstat's figures as
read on 2026-11-25 in brackets: Passenger 11,832 (11,824) and 8,285 (8,285); Commercial 2,805 (2,806) and 374 (374); Heavy 475 (474) and
64 (64). Special purpose vehicles over 3,500 kg are Other here; counted in Heavy they would make 480 and 67. In the last 12 months
99.70% of new passenger vehicles get a segment from the list (329 of 110,611 are Unknown); for used imports 9.1% do not.
`docs/METRICS.md`, "Section and segment", has the rest.

## Adding a passenger model each month

A new nameplate appears as Unknown. The build warns when the share of new passenger vehicles the list places falls below 75% and
stops making the segment live below 70% (an invariant 4 guard, as Market type's). To add one, in `passenger_segment.csv`:

1. One row: `make` (as in `brand_registry.csv`), `models` (canonical names, `|` between), `class` (one of the four).
2. Evidence. Read the maker's New Zealand page (or its Japanese or global site for a used import) and put the address in
   `evidence_url`, the day you read it in `date_read`, and what it says in `basis`; confidence is `high` for a primary page
   covering most of the nameplate's vehicles, `medium` otherwise.
3. If nothing was read, the row may still be added: `confidence` is `low` and `basis` is "Claude's knowledge, not checked against a
   source" (or a recorded judgement), with no address and no date. Never invent either. Replace it when a page is read.
4. If one name covers two kinds, one row for each with `match_vehicle_year_min`/`max` or `match_gvm_min`/`max`; two rows may not
   overlap in both, and the build stops if they do.

`pipeline/tests/test_passenger_segment.py` checks the file's form; the golden contract builds from a frozen copy
(`pipeline/tests/fixtures/passenger_segment.csv`), so a batch of rows is a data edit and not a contract change.
