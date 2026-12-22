# Vehicle classes: sections and segments

Every vehicle on the register gets a **section** (Passenger, Commercial, Heavy, Other) and a **segment** within it (passenger car,
SUV, people mover, ute, van, truck and so on). What a class means comes from published definitions. Which class a model is comes from
independent published lists, taken in one order that is the same for every model (D-195). It is not anyone's opinion, and the maker's
word comes last. A file of known answers holds every build to it.

This page says what each class means, which source decides, how the build places a vehicle, and how to add a model. The rules in full, the edge
cases and the measured counts are in `docs/METRICS.md`, "Section and segment"; the fields are in `docs/DATA_MAP.md`.

## What each class means

| Section | What is in it | Where the line comes from |
|---|---|---|
| Passenger | Vehicles registered as a passenger car or van, at any weight, except utes. | The type NZTA registers the vehicle under. |
| Commercial | Goods vans, trucks and utes, buses and motor caravans of 3,500 kg or less; and any ute registered as a passenger vehicle. | The [Land Transport Act 1998](https://www.legislation.govt.nz/act/public/1998/110/en/latest/), section 2: a light vehicle has "a gross vehicle mass of not more than 3,500 kg". New Zealand's vehicle statistics count [buses and motor caravans](https://figure.nz/chart/DHUkUSAAUtyxYz8V-D7MKPfTKqWEPFr2W) with the commercial vehicles. |
| Heavy | The same goods vehicles, buses and motor caravans over 3,500 kg. | The same line. |
| Other | Special purpose vehicles; and, where the whole fleet is counted, motorcycles, trailers, tractors and machines. | The type NZTA registers the vehicle under. |

| Segment | What it is | The published words |
|---|---|---|
| Passenger car | A hatchback, saloon or low wagon; a coupe, convertible or roadster. | "Hatch, sedan or wagon"; sports cars, "Car, coupe, convertible or roadster" |
| SUV | A wagon body that stands high off the road. A two-wheel-drive version goes with its model. | "a 2/4 door wagon body style and elevated ride height" |
| People mover | A wagon or van for people, with more than five seats, that is not an SUV. | "Wagon for passenger usage, seating capacity > 5 people" |
| Ute | A pick-up: a bonnet, a cab, and an open deck or a bare chassis behind it. | "normal control (bonnet), utility, cab chassis, one and a half cab and crew cab" |
| Van | A closed body with the driver and the load in one space. | "Blind/Window vans" |
| Truck | A vehicle built only to carry goods, with its load space apart from the cab. | "Vehicles designed for exclusive heavy commercial application" |
| Bus, Motor caravan, Special purpose, Motorcycle, Trailer, Machinery | As registered. | |
| Unknown | A passenger vehicle that no source or rule places yet. It is shown as Unknown and never guessed. | |

The published words are those of the Australian trade body's
[Segmentation Criteria](https://www.fcai.com.au/wp-content/uploads/2024/10/FCAI_Segmentation_doc.pdf) (FCAI), the only written definitions
found for this part of the world. The European Union's rule on vehicle types says what a van is in one line: "the compartment where the driver
is located and cargo area within a single unit"
([Regulation 2018/858](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:02018R0858-20240701), Annex I, part C). These are definitions
anyone can read. The Australian body's sales tables (VFACTS) are not, and are never a source here (D-117, D-177).

**No field on the register tells a car from an SUV.** The definitions say "elevated ride height" and give no figure, and the register
records a height for heavy goods vehicles only. So the class of a passenger model is looked up, by its name.

## Which source decides

The first of these that has the model decides it:

1. **[ANCAP](https://www.ancap.com.au/safety-ratings)**, which puts every model it rates in a category: Small Car, Medium SUV, People Mover,
   Utility, Van. Its newest category for a model counts for all the model's years, unless the body changed.
2. **Monash University's used car safety ratings**
   ([report 390](https://www.tmr.qld.gov.au/_/media/safety/vehicle-standards-and-modifications/vehicle-standards/used-car-safety-ratings/2026-evaluation-australian-and-new-zealand-crashes-1987-2024.pdf)),
   which puts the cars in Australian and New Zealand crashes in market groups.
3. **The definitions above**, where a plain fact settles it. A model with five seats or fewer is never a people mover. A passenger wagon or van
   with more than five is, unless the lists at 4 call it an SUV: the seats say nothing of the ride height.
4. **The majority of** Germany's vehicle registry (KBA), Euro NCAP, the US EPA, the Japanese used car catalogues and the trade press. Most used
   imports that were never sold new here are settled by this step.
5. **The maker's own word**, last, and only when none of the others has the model. No published definition makes it the test, and makers
   name their ranges to sell them.

How to read them:

- A class belongs to a model, or to a named version of one. It never belongs to one vehicle.
- Where 1 and 2 disagree on a model, the one that most of the lists at 4 agree with decides, and ANCAP where they settle nothing. Today this
  decides two models against ANCAP: the Suzuki S-Cross and the Smart #3 are SUVs.
- Where only one of 1 and 2 has the model, and at least three of the lists at 4 name it and none agrees, those lists decide: the Cadillac Lyriq, a
  Large car to Monash University, is an SUV.
- A line at 1 or 2 that pools several models counts for none of them when they are of different kinds: "Kia Rio (inc. Stonic)", a Small Car, says
  nothing of the Stonic, and "V70/XC70", a Large car, nothing of the XC70.
- A list at 1 or 2 that has the model comes before the count of seats: the Dodge Journey seats seven and is an SUV. But a people mover listing says
  nothing of a model whose vehicles here have five seats: the Skoda Roomster, a "Mini-van" in Germany's list, is a car.
- The seats that count are the model's, not those of a few records. The Citroen C8 was sold with seven seats or eight: it is a people mover, though
  the one here is recorded with five or fewer.
- A Japanese listing that says only 軽自動車 (kei car) gives the size and not the class, and is not counted.
- A model that no list has is a car when at least eight in ten of its vehicles are recorded as saloons, sports cars or convertibles, which is the
  published definition; six in ten are enough where the list had it as a car already, or where its only safety listing is for a ute of the
  same name. The model's hatchbacks and wagons are then cars too.
- A van that is also sold as a wagon for people is listed at 1 and 2 as a Van. One registered to carry passengers is a people mover by the
  definition when it has more than five seats, and a van when it has five or fewer.
- One name can be two kinds. The first Suzuki Ignis was a small car and the later one is an SUV, so each gets its own years. The Mercedes-Benz EQE
  saloon is a car and the EQE wagon an SUV, so each gets its own bodies.
- A wagon that was also sold as a pick-up under one name (the Land Rover Defender, the KGM Musso) is an SUV in every body but the pick-up, which
  is a ute.
- Where the sources disagree, the row says so in its note.

## How the build places a vehicle

```
recorded make + model                                 ->  the name  (data/reference/brand_registry.csv, model_registry.csv,
                                                                       name_corrections.csv)
NZTA vehicle type + body + gross vehicle mass (GVM)   ->  section   (data/reference/section_map.csv)
section's vehicle + nameplate (canonical make, model)  ->  segment   (data/reference/section_segment_map.csv,
                                                                       data/reference/passenger_segment.csv)
```

**The name** comes first, because the class is looked up by it. The register writes some models cut short, or as another model: every new Corolla
Cross is `COROLLA`, the Hilux Surf is `HILUX`. The section after next says how those are told apart (D-196).

Section and segment are dimensions (`section`, `section_segment`) of the vehicles still registered, of the vehicles registered today and, since its store gained
the GVM (D-180), of New registrations, by the same rule files. Every rule is a row of a file, read in order: the first a vehicle meets wins. The
code names no type, body or class. Market type (D-161) reads the same nameplate list, so a nameplate is an SUV in both or in neither (D-190).

**The section** comes from the registered type and the GVM.

- The line is inclusive: exactly 3,500 kg is Commercial.
- **Every ute is Commercial** (D-190). One registered as a passenger car or van is Commercial at any weight. One registered as a goods vehicle is
  Heavy over 3,500 kg, like any goods vehicle.
- **An SUV that the register gives a utility body stays an SUV** (D-191): some Land Cruisers, Cayennes and Patrols. This is the one place the section
  reads the nameplate list. A name that is also sold as a pick-up is bounded by body in its row (the Grenadier's Quartermaster is a Ute).
- With no recorded GVM, a goods ute, cab-chassis or flat deck is Commercial by its body, and any other goods vehicle, bus or motor caravan is Other.

**The segment of a passenger vehicle** comes from the nameplate list `passenger_segment.csv`: one row for a make and one or more models, with
year, mass or body bounds where one name is two kinds. A name with no row is a Passenger car when its body is a saloon, sports car or convertible
(D-193), and Unknown otherwise. A three-wheeler is Other. The column `tags` marks sports cars; they are Passenger cars and nothing publishes the tag yet
(D-190).

**The segment of every other vehicle** comes from its type and body (`section_segment_map.csv`): Ute, Van, Truck, Bus, Motor caravan and the rest.

## When the register has the wrong name

`data/reference/name_corrections.csv` gives a vehicle its own name when the register has it cut short or under another model's (D-196). It is read in
order, once the brand and model registries have been: the first row a vehicle meets gives the make and model it is shown under. The class, the
kind of hybrid and every count by model then use that name.

- **What a row can ask** is what the register records: the make and model, new or used, the body, the first letters of the maker's model code, the
  seats, the gross vehicle mass and the vehicle year. The code does most of the work: most models approved in Japan have a code
  of their own, so a `COROLLA` whose code begins `ZVG1` is a Corolla Cross.
- **A row must ask something besides the name.** A name that is always wrong is an alias, and belongs in `model_registry.csv`.
- **Where the register says too little, the recorded name stands.** 5,316 Legacys imported used have the code `BR9`, which the Outback has too, at the
  same mass and with the same body. Of the 1,247 whose variant October's register gives, 666 are Outbacks. All of them stay Legacy: nothing is guessed.
- **A field a dataset lacks corrects nothing there.** New registrations comes from NZTA's dashboard, which has no model code and no seats. It writes
  most of these models by their own names already, but not all.
- **28 rows are for vehicles with no code recorded** (D-197): the column `model_code_recorded` says `false` on them, and a
  vehicle that has a code never meets them. They serve New registrations: a used Impreza of 2012 to 2014 that weighs 1,655 to 1,740 kg is an XV. All
  but one were measured on the register, which has the code: of the vehicles that hold what the row asks and have a code, from 92% to all are the
  model it shows, and the row says how many. The one for the Exiga Crossover 7 goes by the catalogue's masses. Where another model under the recorded
  name weighs the same, the row asks only the masses its model has to itself (the Freed+, 1,695 and 1,705 kg), or its years end before the other. What
  still weighs the same as its plainer namesake keeps the recorded name: 100 of the 313 Corolla Crosses imported used are Corollas there.
- **Two models can share a code.** Then the seats tell them apart (the Freed+ has five), or the mass and the year: every Exiga Crossover 7 weighs 2,005 kg
  gross, and by the catalogue no other Exiga of 2015 with its code does.
- **A code can be mistyped.** Then another field may settle it: a wagon or hatchback called `MARKX` that weighs 1,860 kg gross or more is a Mark X Zio,
  since the Mark X is a saloon and no grade of it in the catalogue is over 1,855 kg.
- `rows` keeps the number of the row each vehicle met (`name_correction`, never published), and the build warns of a row no vehicle met. A row for
  vehicles with no code is not named in that warning while a vehicle recorded under its name, and shown as its model because of its code, holds the
  rest of what it asks.

**To add one:** find the code on a page that shows the model's codes, such as a grade page of the CarSensor catalogue or a list of Japan's transport
ministry. Write the make, the recorded models with `|` between, what the row asks, the name to show in capitals, and the source with its words,
address and the day it was read. Then see that the vehicles the row takes are described as that model in the register's own variant text, which is
looked at and never used in a rule. Give the name a row in `passenger_segment.csv` and, if it is sold as a hybrid, in
`mild_hybrid_models.csv`. Run `pipeline/tests/test_name_corrections.py` and `test_known_classes.py`.

## Known answers

`data/reference/known_classes.csv` holds vehicles whose class an independent source settles: the RAV4 is an SUV, the Corolla saloon a car, the
Serena a people mover, the Hilux a ute, the Hiace a van. Each row says which vehicles it means, by what the register records of them, the section and
segment they must get, and the source with its own words, its address and the day it was read.

Every build asks them of the whole register before it publishes anything (`pipeline/known_classes.py`), and every pull request asks them of made-up
vehicles (`pipeline/tests/test_known_classes.py`). The vehicles are named by what the register records, before any
correction, so an answer also tests that a wrong name is put right. A new row, rule or correction that moves a well-known model is caught at once.

- **A build stops** when more than one in 200 of the vehicles a row means, and at least ten of them, get another answer. Fewer warn: a few vehicles
  are recorded wrongly. The two limits are `stop_share` and `stop_vehicles` in `config/pipeline.json`, `known_classes`.
- **A row with a reason in `gap`** is an answer the rules do not give yet. It warns and never stops a build. A change that closes the gap empties the
  cell, and the test insists on it. The gaps are the list of what is known to be wrong today.
- **To add one:** a row with the next number; the vehicles, by the columns that name them (a make, models with `|` between, a type, a body, the first
  letters of the maker's model code, seats, mass, years); the two answers; and the source. Use a model many people know, and a source from the
  order above. A model the sources disagree on is not a known answer unless the order settles it. Run the test file.

## What the list rests on today

Every name was looked up again in the sources on 22 and 23 December 2026, in the order above (D-197); 11 names keep the row they had. The list has
1,324 rows for 2,320 names. A row quotes the line of the source that decides, and at times others that agree, with the address and the day it was
read, and every name that rests on that line is in it. 60 rows name sources that say otherwise.

| What decides | Names |
|---|---|
| ANCAP | 926 |
| Monash University (for two, against ANCAP) | 533 |
| The published definitions: by the body 285, by the seats 114 | 399 |
| The other lists and the motoring press | 417 |
| An encyclopedia's article, for an old or rare model that no list has | 40 |
| The maker's own page | 3 |
| A recorded judgement | 2 |

A name that is two kinds is counted once, by its first row. Two rows, for three names, are of low confidence: the two Ford Courier vans, which wait for
the rules on vans, and the GAC M8.

On the register of 30 November 2026 every new passenger vehicle of the last 12 months has a class, and all but 49 of the 90,669 used
imports. Of all 3.7 million passenger vehicles 16,221 have none. Most are of before 1996, when the
register wrote many models with their version in the name (`CORONA SED AUTO`). (Planned: the longest listed name at the front of such a name places it, in a pull request that follows.)

## Checked against the trade's own count

October 2026, vehicles first registered that month and still registered (snapshot 2026-10), new then used, with vstat's figures as
read on 2026-11-25 in brackets: Passenger 11,832 (11,824) and 8,285 (8,285); Commercial 2,805 (2,806) and 374 (374); Heavy 475 (474) and
64 (64). Special purpose vehicles over 3,500 kg are Other here; counted in Heavy they would make 480 and 67. On 30 November 2026
99.70% of the last 12 months' new passenger vehicles got a segment from the list (329 of 110,611 were Unknown); 9.1% of the used imports did not. After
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
   or `Sports` for a two-door sports car, roadster or supercar, which is still a Passenger car unless a source calls it an SUV).
   The name must be a model's. A maker's name, or a word such as `MISC`, gets a row only where every passenger vehicle sold under it, in the years or
   with the body the row gives, is of one class.
2. Evidence. Take the sources in the order above and stop at the first that has the model. Put its address in `evidence_url`, the day you
   read it in `date_read`, and what it says, in its own words, in `basis`. Confidence is `high` for ANCAP or Monash, and `medium` for any other
   source, the maker's page included. Name the sources that say otherwise in `note`.
3. If nothing was read, the row may still be added: `confidence` is `low` and `basis` is "Claude's knowledge, not checked against a
   source" (or a recorded judgement), with no address and no date. Never invent either. Replace it when a source is read.
4. If one name covers two kinds, one row for each with `match_vehicle_year_min`/`max`, `match_gvm_min`/`max` or `match_body_types`
   (NZTA body types, `|` between, as the register spells them; empty means any body); a vehicle with no recorded body meets no row that
   bounds body. Two rows may not overlap in all three, and the build stops if they do (D-183). The repository holds no list of the
   register's body types, so a body no vehicle carries is not caught: it meets no vehicle.
5. A model many people will look up gets a row in `known_classes.csv` as well.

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
