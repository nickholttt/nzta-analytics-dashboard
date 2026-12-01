// Prints the dashboard export script with config/dashboard_exports.json put in place, ready to paste into NZTA's
// registrations dashboard page (D-179, docs/playbooks/dashboard-export.md).
//   node scripts/dashboard-export/bundle.mjs > <a file outside the repository>
import { readFileSync } from "node:fs";

const TOKEN = "__VCORE_EXPORT_CONFIG__";

export function bundle(configText, browserText) {
  const config = JSON.parse(configText);
  const uses = browserText.split(TOKEN).length - 1;
  if (uses !== 1) throw new Error(`browser.js must hold ${TOKEN} exactly once; it holds it ${uses} times`);
  return browserText.replace(TOKEN, () => JSON.stringify(config));
}

if (process.argv[1]?.endsWith("bundle.mjs")) {
  const root = new URL("../../", import.meta.url);
  process.stdout.write(
    bundle(readFileSync(new URL("config/dashboard_exports.json", root), "utf8"), readFileSync(new URL("scripts/dashboard-export/browser.js", root), "utf8")),
  );
}
