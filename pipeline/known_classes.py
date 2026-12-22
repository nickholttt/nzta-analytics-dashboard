"""Known answers (D-195): vehicles whose section and segment an independent published source settles, asked of every build.

`data/reference/known_classes.csv` says which vehicles each row means by what the register records of them, before any name is
corrected, and what each dimension config lists must say about them. The build works the two dimensions out over the whole register
the way it does for every dataset and compares. So a rule, a list row or a name correction that moves a well-known model stops the
build before anything is published, whichever file it was made in (invariant 5). `tests/test_known_classes.py` asks the same of the
rules without the register, on every pull request.
"""

from __future__ import annotations

import re
from datetime import date

from . import derive, reference
from .contract import OTHER, UNDEFINED, UNMAPPED
from .errors import GuardrailError
from .reference import quote

URL = re.compile(r"https://[^\s;,)]*[^\s;,).:]")
# Answers named one by one in a warning, those with the most vehicles first; the rest are counted.
NAMED = 10


def problems(cfg, rows: list[dict[str, str]]) -> list[str]:
    """Everything wrong with the file, one line each, empty when it is well formed. The tests' cells are held to the rules of an
    ordered rule file (reference.rule_problems)."""
    spec = cfg.pipeline["known_classes"]
    if not rows:
        return []
    evidence = spec["evidence"]
    needed = [spec["name"], *spec["answers"], spec["gap"], *evidence.values()]
    absent = [f"the file has no column {c!r}" for c in needed if c not in rows[0]]
    if absent:
        return absent
    columns = list(spec["answers"])
    shape = {"order": spec["order"], "value": columns[0], "tests": spec["tests"]}
    found = reference.rule_problems(rows, shape, reference.rule_vocabularies(cfg, spec["tests"]), {UNDEFINED, UNMAPPED, OTHER})
    if found:
        return found
    dimensions = {d["id"]: d for d in cfg.dimensions["dimensions"]}
    known = {}
    for column, dim_id in spec["answers"].items():
        block = dimensions[dim_id]["derive"]
        known[column] = {r[block["value"]] for r in reference.read(cfg.reference(block["reference"]))}
    names: dict[str, str] = {}
    for row in rows:
        label = f"answer {row[spec['order']]} ({row[spec['name']]})"
        if not any(row[t["column"]] for t in spec["tests"]):
            found.append(f"{label}: no test is filled in, so it would mean every vehicle")
        for column in columns:
            if row[column] not in known[column]:
                found.append(f"{label}: {column} {row[column]!r} is not a value of the dimension {spec['answers'][column]}")
        if row[spec["name"]] != row[spec["name"]].strip() or not row[spec["name"]]:
            found.append(f"{label}: {spec['name']} must say in words which vehicles are meant")
        elif row[spec["name"]] in names:
            found.append(f"{label}: answer {names[row[spec['name']]]} has the same {spec['name']}")
        names.setdefault(row[spec["name"]], row[spec["order"]])
        found += [f"{label}: every answer needs a {evidence[k]}" for k in ("source", "words") if not row[evidence[k]].strip()]
        if not URL.fullmatch(row[evidence["url"]]):
            found.append(f"{label}: {evidence['url']} {row[evidence['url']]!r} is not a web address")
        try:
            date.fromisoformat(row[evidence["date"]])
        except ValueError:
            found.append(f"{label}: {evidence['date']} {row[evidence['date']]!r} is not a date (YYYY-MM-DD)")
    return found


def answers(cfg) -> list[dict[str, str]]:
    """The rows of the file, validated: a file that breaks a rule of `problems` stops the build, naming each fault."""
    spec = cfg.pipeline["known_classes"]
    rows = reference.read(cfg.reference(spec["file"]))
    found = problems(cfg, rows)
    if found:
        raise GuardrailError("reference", f"{spec['file']}: " + "; ".join(found))
    return rows


def compare(con, cfg, rows: list[dict[str, str]], snapshot_year: int) -> list[dict]:
    """For each answer: the vehicles of `rows` it means, how many of them are given another answer, and what those are given
    instead, most vehicles first. The dimensions are worked out once and every answer is counted in the same pass."""
    spec = cfg.pipeline["known_classes"]
    if not rows:
        return []
    dimensions = {d["id"]: d for d in cfg.dimensions["dimensions"]}
    derived = [derive.derive(con, cfg, dimensions[dim_id], i, snapshot_year) for i, dim_id in enumerate(spec["answers"].values())]
    given = [quote(f"given_{i}") for i in range(len(derived))]
    joins = " ".join(j for d in derived for j in d.joins)
    fields = ", ".join(f"r.{quote(f)}" for f in dict.fromkeys(t["field"] for t in spec["tests"]))
    counts = ", ".join(f"count(*) FILTER (WHERE {derive.rule_condition(row, spec['tests'])})" for row in rows)
    placed = con.execute(f"""
        SELECT {', '.join(given)}, {counts}
        FROM (SELECT {fields}, {', '.join(f'{d.expr} AS {g}' for d, g in zip(derived, given))} FROM rows r {joins}) r
        GROUP BY ALL ORDER BY ALL
    """).fetchall()
    results = []
    for i, row in enumerate(rows, start=len(given)):
        found = {group[:len(given)]: group[i] for group in placed if group[i]}
        wrong = {answer: n for answer, n in found.items() if answer != tuple(row[c] for c in spec["answers"])}
        instead = sorted(wrong.items(), key=lambda item: -item[1])[:3]
        results.append({"row": row, "vehicles": sum(found.values()), "wrong": sum(wrong.values()),
                        "instead": [(" / ".join(answer), n) for answer, n in instead]})
    return results


def check(con, cfg, snapshot_year: int) -> tuple[list[str], list[str]]:
    """What stops this build, one line for each answer it breaks, and what it warns of, one line for each kind: stray vehicles, the
    gaps the file admits, gaps that have closed, and answers that mean no vehicle."""
    spec = cfg.pipeline["known_classes"]
    file, name, gap, number = spec["file"], spec["name"], spec["gap"], spec["order"]
    results = compare(con, cfg, answers(cfg), snapshot_year)

    def told(r: dict) -> str:
        want = " / ".join(r["row"][c] for c in spec["answers"])
        got = ", ".join(f"{value} ({n:,})" for value, n in r["instead"])
        return f"{file} answer {r['row'][number]}: {r['row'][name]} should be {want}: {r['wrong']:,} of {r['vehicles']:,} vehicles are {got}"

    def named(rows: list[dict]) -> str:
        worst = sorted(rows, key=lambda r: -r["wrong"])[:NAMED]
        rest = f" and {len(rows) - NAMED} more" if len(rows) > NAMED else ""
        return "; ".join(f"{r['row'][name]} ({r['wrong']:,} of {r['vehicles']:,})" for r in worst) + rest

    def stops(r: dict) -> bool:
        return r["wrong"] > spec["stop_share"] * r["vehicles"] and r["wrong"] >= spec["stop_vehicles"]

    held = [r for r in results if not r["row"][gap]]
    gaps = [r for r in results if r["row"][gap]]
    aborts = [told(r) for r in held if stops(r)]
    warnings = []
    strays = [r for r in held if r["wrong"] and not stops(r)]
    if strays:
        warnings.append(f"{file}: {sum(r['wrong'] for r in strays):,} vehicles of {len(strays)} known answers are given another answer, too "
                        f"few of each to stop a build: {named(strays)}")
    still = [r for r in gaps if r["wrong"]]
    if still:
        warnings.append(f"{file}: {len(still)} of {len(results)} known answers are not given yet, as their rows say, on "
                        f"{sum(r['wrong'] for r in still):,} vehicles: {named(still)}")
    closed = [r["row"][number] for r in gaps if r["vehicles"] and not r["wrong"]]
    if closed:
        warnings.append(f"{file}: answers {', '.join(closed)} are now given, so their {gap} cell should be emptied")
    unmet = [r["row"][number] for r in results if not r["vehicles"]]
    if unmet:
        warnings.append(f"{file}: answers {', '.join(unmet)} mean no vehicle on the register")
    return aborts, warnings
