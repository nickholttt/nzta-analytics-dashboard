# Vehicle classes: sections and segments

How a vehicle on the register is placed in a **section** (passenger, commercial, heavy, other) and a **segment** within it
(car, SUV, ute, truck and so on). Decided by the owner on 2026-11-30 as "the industry way, kept simple" (D-177). Added beside
Market type (D-154, D-155, D-161): the two splits answer different questions, but since D-190 they read the one nameplate list
(`passenger_segment.csv`), so a nameplate is an SUV in both or in neither.
Figures and edge cases are in `docs/METRICS.md`, "Section and segment"; the fields are in `docs/DATA_MAP.md`.

## From the register to a segment

```
NZTA vehicle type + body + gross vehicle mass (GVM)   ->  section   (data/reference/section_map.csv)
section's vehicle + nameplate (canonical make, model)  ->  segment   (data/reference/section_segment_map.csv,
                                                                       data/reference/passenger_segment.csv)
```

Both are dimensions (`section`, `section_segment`) of the vehicles still registered, of the vehicles registered today and, since its
store gained the gross vehicle mass (D-180), of New registrations, by the same rule files. Every rule is a row of a file; the code names no type, body or class.

## Section: register fields, and the nameplate list for one exception

| Section | The vehicle |
|---|---|
| Passenger | Registered as a passenger car or van, any weight, except a ute; but a ute whose nameplate the list calls an SUV is Passenger. |
| Commercial | Registered as a goods van, truck or ute, a bus or a motor caravan, GVM 3,500 kg or less (the line is inclusive); and a ute registered as a passenger car or van, at any weight, unless the list calls its nameplate an SUV. |
| Heavy | The same three types, GVM over 3,500 kg. |
| Other | Special purpose vehicles; a goods van, bus or motor caravan with no recorded GVM; and, where every vehicle is counted (the fleet), the types outside scope: motorcycles, mopeds, all-terrain vehicles, trailers, tractors and machines. |

**Every ute is Commercial** (the owner's ruling of 2 December 2026, D-190): a ute registered as a passenger car or van is Commercial at
any weight, and its segment is Ute; the body is read for this and for nothing else a passenger vehicle is asked. **A utility-bodied SUV
stays an SUV** (the owner's answer of 3 December 2026, D-191): a ute registered as a passenger car or van whose nameplate
`passenger_segment.csv` calls an SUV (within the bounds of its row) is Passenger and an SUV, in Market type too. The register records
some Land Cruisers, Cayennes and Patrols with a utility body; NZTA's body is not always a ute. A nameplate that also comes as a pickup is bounded by
body where the body tells the two apart (the Grenadier's Quartermaster is a Ute). This is the one place the section reads the
nameplate list, and only for the class SUV: a passenger-registered ute whose nameplate is a car, a people mover or has no row stays
Commercial and a Ute. A ute registered as a goods vehicle is placed by its weight like the other goods vehicles (over the line it is
Heavy), whatever its nameplate.

No recorded GVM (NZTA writes 0) follows Market type: a ute, cab-chassis or flat-deck goods vehicle is Commercial by its body;
any other of the three types is Other, since neither side of the line can be applied (so a goods van with no recorded weight is section
Other but segment Van: the segment looks at the body, not the weight). Motorcycles are outside the registrations
datasets' scope (`vehicle_scope.csv`, `trade_scope`), so only the fleet counts them, in Other.

## Segment

- **Passenger section.** A nameplate list, `passenger_segment.csv`, keyed on canonical make and model (with optional vehicle-year,
  GVM and body-type bounds where one name changed kind or is two kinds by body): Passenger car, SUV or People mover, and a `tags` column that may mark a nameplate **Sports**, a fact about it and not a class (the owner's
  ruling of 2 December 2026, D-190: a sports car takes the class the maker gives it, a Passenger car unless the maker calls it an SUV; nothing
  publishes the tag yet). A nameplate with no row is a **Passenger car** when its body is a saloon, sports car or convertible, a
  provisional class from the body alone (the owner's ruling of 11 December 2026, D-193), and **Unknown** otherwise: a station wagon,
  hatchback or van with no row is never guessed, since it could be any of the three. The nameplate rules come first, so the
  maker's word decides wherever the list has a row. A three-wheeler registered as a passenger vehicle is Other, with no list asked, and a ute registered as one is a Ute unless the list calls its nameplate an SUV (above). **A people mover is a wagon or van body with more than five
  seats** (the seven-seat Sienta is one; the five-seat Spade, Porte and Solio are Passenger cars). The seat count separates a people
  mover from a passenger car only: a seven-seat vehicle its maker calls an SUV (Everest, Sorento, Tiggo 9) stays an SUV, and one its
  maker calls an MPV or people mover (the eight-seat Carnival) is a People mover.
- **Commercial, Heavy and Other.** From type and body (`section_segment_map.csv`): Ute (utility body, or a cab-chassis up to the
  line, and any ute registered as a passenger vehicle that the list does not call an SUV), Van, Truck (truck bodies, and a cab-chassis over the line), Bus, Motor caravan; in Other, Special purpose, and for the
  fleet Motorcycle, Trailer and Machinery.
- **Car or SUV: the maker decides.** The owner's ruling: for car against SUV, the maker's own classification decides, on its
  New Zealand or Australian page (the two markets carry the same makes and models; D-185), not a trade body's list. Nothing is taken from any trade body's sales report (VFACTS or any other), and a test
  fails a row that names one. Where the maker places a model two ways, its page for that model outweighs a heading on its
  range or menu page (the Carnival is "our flagship MPV" on its own page and under "SUVs" in Kia's menu; the Jazz
  row settles the same way).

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
377). `docs/METRICS.md`, "Section and segment", has the rest.

## Adding a passenger model each month

A new nameplate appears as Unknown, or as a Passenger car when its body is a saloon, sports car or convertible (a provisional class
from the body, D-193), which the segment's guard counts as placed. The build warns when the share of new passenger vehicles placed
falls below 75% and stops making the segment live below 70% (an invariant 4 guard, as Market type's, which still counts the list
alone). To add one, in `passenger_segment.csv`:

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
nameplate, so `passenger_segment.csv` has no row for them and they read Unknown (a Passenger car, provisionally, when the body is a
saloon, sports car or convertible, D-193). The maker's VIN groups them: a vehicle's **series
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
