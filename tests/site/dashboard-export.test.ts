// The dashboard export (D-179): no export asks for a field that identifies a vehicle or where its owner lives, and the
// bundler puts the config into the browser script once, giving a script that parses.
//   node --test "tests/site/dashboard-export.test.ts"
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
// @ts-expect-error a plain module with no types
import { bundle } from "../../scripts/dashboard-export/bundle.mjs";

const read = (path: string) => readFileSync(new URL(`../../${path}`, import.meta.url), "utf8");
const configText = read("config/dashboard_exports.json");
const config = JSON.parse(configText) as {
  forbidden_fields: string[];
  exports: Record<string, { fields: string[]; filters: { field: string; in?: string[]; not_in?: string[] }[] }>;
};

test("the vehicle's identity and the owner's address are forbidden", () => {
  for (const f of ["VEHICLE_ID", "VIN - First 11", "Physical post code", "Physical town"]) {
    assert.ok(config.forbidden_fields.includes(f), `${f} is not in forbidden_fields`);
  }
});

test("no export names a forbidden field, as a column or as a filter", () => {
  for (const [id, spec] of Object.entries(config.exports)) {
    for (const f of [...spec.fields, ...spec.filters.map((x) => x.field)]) {
      assert.ok(!config.forbidden_fields.includes(f), `export ${id} names ${f}`);
    }
  }
});

test("an export that names where the owner lives names no kind of owner beside it", () => {
  const where = ["Territorial authority", "Region"];
  const who = ["Owner Type", "Vehicle usage"];
  for (const [id, spec] of Object.entries(config.exports)) {
    // The store's form carries the district only so `pipeline supply` can check and drop it (private_columns).
    if (id === "store") continue;
    if (spec.fields.some((f) => where.includes(f))) {
      assert.deepEqual(spec.fields.filter((f) => who.includes(f)), [], `export ${id} puts the kind of owner beside a place`);
    }
  }
});

test("each filter has exactly one of in and not_in, with values", () => {
  for (const [id, spec] of Object.entries(config.exports)) {
    for (const f of spec.filters) {
      const kinds = [f.in, f.not_in].filter(Boolean);
      assert.equal(kinds.length, 1, `export ${id}, filter on ${f.field}`);
      assert.ok(kinds[0]!.length > 0, `export ${id}, filter on ${f.field} has no values`);
    }
  }
});

test("the bundle holds the config once and parses", () => {
  const out = bundle(configText, read("scripts/dashboard-export/browser.js")) as string;
  assert.ok(!out.includes("__VCORE_EXPORT_CONFIG__"));
  assert.ok(out.includes(JSON.stringify(config.forbidden_fields)));
  assert.doesNotThrow(() => new Function(out)); // compiles without running
  assert.throws(() => bundle(configText, "x(__VCORE_EXPORT_CONFIG__, __VCORE_EXPORT_CONFIG__)"), /exactly once/);
});
