// Runs inside NZTA's registrations dashboard page, never in Node and never on a timer (D-179). The bundler
// (bundle.mjs) puts config/dashboard_exports.json in place of the argument on the last line and prints one file to paste
// into the page. Everything here is generic: field names and values come only from that config (invariant 1).
//
// It asks the page's own Qlik engine for counts, through session objects that are destroyed afterwards. Every
// expression starts with the set {1<...>}, so whatever a visitor has selected on the page is ignored and nothing
// on the page changes; if the page's selections still narrowed a cube's rows, the sum check below would fail, so
// that check, not the set, is the guard. A month is accepted only when it has vehicles, the rows fetched equal the
// engine's row count, every cell has text, and the rows add to the engine's own total for the same set; otherwise
// it throws and nothing is returned.
(function (config) {
  "use strict";
  const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  const CELLS_PER_PAGE = 10000; // the engine's limit for one data page

  const monthText = (ym) => {
    const m = /^(\d{4})-(\d{2})$/.exec(ym);
    if (!m || +m[2] < 1 || +m[2] > 12) throw new Error(`"${ym}" is not a month in the form YYYY-MM`);
    return `${MONTHS[+m[2] - 1]} ${m[1]}`;
  };

  const monthRange = (from, to) => {
    monthText(from);
    monthText(to);
    const out = [];
    let [y, m] = from.split("-").map(Number);
    const [ty, tm] = to.split("-").map(Number);
    while (y < ty || (y === ty && m <= tm)) {
      out.push(`${y}-${String(m).padStart(2, "0")}`);
      if (++m > 12) { m = 1; y++; }
    }
    if (!out.length) throw new Error(`${from} is after ${to}`);
    return out;
  };

  const quoteValue = (v) => `'${String(v).replace(/'/g, "''")}'`;
  const fieldRef = (f) => `[${f.replace(/]/g, "]]")}]`;

  const setFor = (spec, month) => {
    const parts = [`${fieldRef(config.month_field)}={${quoteValue(monthText(month))}}`];
    for (const f of spec.filters) {
      if (f.in) parts.push(`${fieldRef(f.field)}={${f.in.map(quoteValue).join(",")}}`);
      else if (f.not_in) parts.push(`${fieldRef(f.field)}-={${f.not_in.map(quoteValue).join(",")}}`);
      else throw new Error(`filter on ${f.field} has neither "in" nor "not_in"`);
    }
    return `{1<${parts.join(",")}>}`;
  };

  const csvCell = (s) => (/[",\r\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s);

  function specFor(id) {
    const spec = config.exports[id];
    if (!spec) throw new Error(`no export "${id}"; the exports are ${Object.keys(config.exports).join(", ")}`);
    const named = [...spec.fields, ...spec.filters.map((f) => f.field)];
    const forbidden = config.forbidden_fields.map((f) => f.toLowerCase());
    const banned = named.filter((f) => forbidden.includes(f.toLowerCase()));
    if (banned.length) throw new Error(`export ${id} names a forbidden field: ${banned.join(", ")}`);
    if (new Set(spec.fields).size !== spec.fields.length) throw new Error(`export ${id} lists a field twice`);
    return spec;
  }

  async function engine() {
    if (typeof window.require !== "function" || !window.require.defined || !window.require.defined("qlik")) {
      throw new Error("this page has no Qlik API: open the registrations dashboard itself and wait for it to load");
    }
    const app = window.require("qlik").currApp();
    const model = app.model.enigmaModel;
    if (app.id !== config.app_id) throw new Error(`this page shows app ${app.id}, not the dashboard (${config.app_id})`);
    return model;
  }

  async function checkFields(model, spec) {
    const list = await model.createSessionObject({ qInfo: { qType: "vcore-fields" }, qFieldListDef: { qShowSystem: false } });
    try {
      const names = new Set((await list.getLayout()).qFieldList.qItems.map((i) => i.qName));
      const missing = [config.month_field, config.count_field, ...spec.fields, ...spec.filters.map((f) => f.field)].filter((f) => !names.has(f));
      if (missing.length) throw new Error(`the dashboard has no field ${missing.join(", ")}: it has changed, so stop and update config/dashboard_exports.json`);
    } finally {
      await model.destroySessionObject(list.id).catch(() => {}); // a session object is never saved with the app
    }
  }

  async function month(model, spec, ym) {
    const set = setFor(spec, ym);
    const measure = `Sum(${set} ${fieldRef(config.count_field)})`;
    const obj = await model.createSessionObject({
      qInfo: { qType: "vcore-export" },
      qHyperCubeDef: {
        qDimensions: spec.fields.map((f) => ({ qDef: { qFieldDefs: [f] } })),
        qMeasures: [{ qDef: { qDef: measure } }],
        qSuppressZero: true,
        qSuppressMissing: true,
      },
    });
    try {
      const layout = await obj.getLayout();
      const rowCount = layout.qHyperCube.qSize.qcy;
      const width = spec.fields.length + 1;
      const height = Math.floor(CELLS_PER_PAGE / width);
      const rows = [];
      for (let top = 0; top < rowCount; top += height) {
        const [page] = await obj.getHyperCubeData("/qHyperCubeDef", [{ qTop: top, qLeft: 0, qWidth: width, qHeight: Math.min(height, rowCount - top) }]);
        rows.push(...page.qMatrix);
      }
      const total = (await model.evaluateEx(measure)).qNumber;
      const sum = rows.reduce((s, r) => s + r[width - 1].qNum, 0);
      if (rows.length !== rowCount) throw new Error(`${ym}: fetched ${rows.length} rows of ${rowCount}`);
      if (!(total > 0)) throw new Error(`${ym}: the dashboard has no vehicles for this month and these filters; it may not hold the month yet`);
      if (!Number.isFinite(total) || sum !== total) throw new Error(`${ym}: the rows add to ${sum}, the dashboard's total is ${total}`);
      if (rows.some((r) => !Number.isInteger(r[width - 1].qNum))) throw new Error(`${ym}: a count is not a whole number`);
      if (rows.some((r) => r.slice(0, -1).some((c) => typeof c.qText !== "string"))) throw new Error(`${ym}: a cell came back with no text`);
      const text = monthText(ym);
      const lines = rows.map((r) => [text, ...r.slice(0, -1).map((c) => c.qText), String(r[width - 1].qNum)].map(csvCell).join(","));
      return { lines, rows: rows.length, vehicles: total };
    } finally {
      await model.destroySessionObject(obj.id).catch(() => {});
    }
  }

  // run("E1", ["2026-10"]) or run("E1", range("2021-01", "2026-11")). Returns the CSV, the totals CSV and a manifest;
  // nothing is downloaded until download() is called.
  async function run(id, months, { log = console.log } = {}) {
    const spec = specFor(id);
    if (!Array.isArray(months) || !months.length) throw new Error("give the months as a list of YYYY-MM");
    const model = await engine();
    await checkFields(model, spec);
    const appLayout = await model.getAppLayout();
    const header = [config.month_column, ...spec.fields, config.count_column].map(csvCell).join(",");
    const body = [];
    const perMonth = [];
    for (const ym of months) {
      const m = await month(model, spec, ym);
      body.push(...m.lines);
      perMonth.push({ month: ym, rows: m.rows, vehicles: m.vehicles });
      log(`${id} ${ym}: ${m.rows} rows, ${m.vehicles} vehicles`);
    }
    const name = `nzta-dashboard-${id}-${months[0]}${months.length > 1 ? `_to_${months[months.length - 1]}` : ""}`;
    return {
      name,
      csv: [header, ...body].join("\r\n") + "\r\n",
      totals: ["period,vehicles", ...perMonth.map((p) => `${p.month},${p.vehicles}`)].join("\n") + "\n",
      manifest: {
        export: id,
        fields: spec.fields,
        filters: spec.filters,
        app_id: config.app_id,
        app_title: appLayout.qTitle,
        app_last_reload: appLayout.qLastReloadTime,
        taken_at: new Date().toISOString(),
        months: perMonth,
      },
    };
  }

  function save(filename, text, type) {
    const url = URL.createObjectURL(new Blob([text], { type }));
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 10000);
  }

  // Saves the CSV only, unless all is true: a second download on one page can make Chrome ask about multiple
  // downloads, which a session cannot answer. The totals and the manifest are small enough to read from the result.
  function download(result, { all = false } = {}) {
    save(`${result.name}.csv`, result.csv, "text/csv");
    if (all) {
      save(`${result.name}-totals.csv`, result.totals, "text/csv");
      save(`${result.name}-manifest.json`, JSON.stringify(result.manifest, null, 2) + "\n", "application/json");
    }
    return `${result.name}.csv: ${result.csv.length} characters`;
  }

  window.vcoreExport = { run, download, range: monthRange, exports: Object.keys(config.exports) };
  return `vcoreExport ready: ${Object.keys(config.exports).join(", ")}`;
})(__VCORE_EXPORT_CONFIG__);
