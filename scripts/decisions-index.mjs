// Keeps the two indexes of the decision records in step with the records (D-175).
//   node scripts/decisions-index.mjs          rewrites the index by number in docs/DECISIONS.md from the records
//   node scripts/decisions-index.mjs --check  changes nothing; exits 1 where an index and the records disagree
// A record is docs/decisions/D-NNN.md, and its first line is its heading: "## D-NNN YYYY-MM-DD — title".
// The index by topic, docs/DECISIONS_BY_TOPIC.md, is written by hand: this never changes it. It says which records
// that index leaves out and which it links that have no file, and exits 1 for either, with or without --check.
import { readFileSync, writeFileSync, readdirSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const docs = join(dirname(fileURLToPath(import.meta.url)), "..", "docs");
const folder = join(docs, "decisions"), byNumber = join(docs, "DECISIONS.md"), byTopic = join(docs, "DECISIONS_BY_TOPIC.md");
const START = "<!-- index by number: written by scripts/decisions-index.mjs -->";
const END = "<!-- end of the index by number -->";
const HEADING = /^## (D-\d{3}) \d{4}-\d{2}-\d{2} — .+$/;
const checkOnly = process.argv.includes("--check");
const problems = [];

const lines = [];
for (const file of readdirSync(folder).sort()) {
  if (!/^D-\d{3}\.md$/.test(file)) { problems.push(`docs/decisions/${file}: not a record's file name`); continue; }
  const text = readFileSync(join(folder, file), "utf8"), first = text.split("\n", 1)[0], found = HEADING.exec(first);
  if (text.includes("\r")) problems.push(`${file}: carriage returns`);
  if ((text.match(/^## D-\d{3}\b/gm) ?? []).length !== 1) problems.push(`${file}: a file holds exactly one record`);
  if (!found) { problems.push(`${file}: the first line is not a record heading`); continue; }
  if (`${found[1]}.md` !== file) { problems.push(`${file}: the heading is ${found[1]}'s`); continue; }
  lines.push(`- [${found[1]}](decisions/${file})${first.slice(3 + found[1].length)}`);
}

const index = readFileSync(byNumber, "utf8"), from = index.indexOf(START), to = index.indexOf(END);
if (from < 0 || to < from) problems.push("docs/DECISIONS.md: the two marker lines of the index by number are missing");
else {
  const next = `${index.slice(0, from)}${START}\n${lines.join("\n")}\n${index.slice(to)}`;
  if (next !== index) {
    if (checkOnly) problems.push("docs/DECISIONS.md: the index by number is not what the records give; run this script without --check");
    else writeFileSync(byNumber, next, "utf8");
  }
}

// Every record sits under at least one topic, and the index by topic links no record that does not exist.
const linked = new Set([...readFileSync(byTopic, "utf8").matchAll(/\]\(decisions\/(D-\d{3})\.md\)/g)].map((m) => m[1]));
const have = new Set(lines.map((l) => l.slice(3, 8)));
for (const id of have) if (!linked.has(id)) problems.push(`docs/DECISIONS_BY_TOPIC.md: ${id} is under no topic`);
for (const id of linked) if (!have.has(id)) problems.push(`docs/DECISIONS_BY_TOPIC.md: ${id} has no record`);

for (const p of problems) console.error(p);
console.log(`${lines.length} records; ${problems.length ? `${problems.length} to fix` : "the indexes and the records agree"}`);
process.exit(problems.length ? 1 : 0);
