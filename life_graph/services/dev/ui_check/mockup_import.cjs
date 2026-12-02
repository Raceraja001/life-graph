// Give an approved mockup back as source (life_graph/services/dev/ui_mockup.py restore_source).
//
// Runs in the verifier-ui sandbox like mockup.cjs. `astryx --json experimental import` writes the
// page module embedded in the exported HTML back byte for byte, and names any text edited in the
// HTML after the render. The CLI version and JSON apiVersion are pinned as for the export.
// Prints ONE line: `UI_MOCKUP_RESULT {ok, source, edited, exact, edits}`.
"use strict";

const fs = require("fs");
const path = require("path");
const { spawnSync } = require("child_process");

function emit(result) {
  process.stdout.write(`UI_MOCKUP_RESULT ${JSON.stringify(result)}\n`);
}

function main() {
  let plan;
  try {
    plan = JSON.parse(fs.readFileSync(process.env.UI_MOCKUP_PLAN_FILE, "utf8"));
  } catch (err) {
    emit({ ok: false, error: `bad plan: ${err}` });
    return;
  }
  // The import writes into the current folder only: work in a scratch copy under /tmp.
  const dir = fs.mkdtempSync("/tmp/mockup-import-");
  fs.copyFileSync(plan.html, path.join(dir, "mockup.html"));
  const cli = path.resolve(plan.cwd, plan.cli);
  const proc = spawnSync("node", [cli, "--json", "experimental", "import", "mockup.html"], { cwd: dir, encoding: "utf8", timeout: 60000, maxBuffer: 16 * 1024 * 1024 });
  let res;
  try {
    res = JSON.parse(proc.stdout || "{}");
  } catch {
    emit({ ok: false, error: `import printed no JSON (exit ${proc.status}): ${(proc.stderr || "").slice(-300)}` });
    return;
  }
  if (res.apiVersion !== plan.api_version) {
    emit({ ok: false, error: `astryx answered JSON apiVersion ${res.apiVersion}; pinned to ${plan.api_version}` });
    return;
  }
  const d = res.data || {};
  if (res.error || res.type !== "render.reverse" || !d.output) {
    emit({ ok: false, error: `import refused: ${res.code ? `${res.code}: ` : ""}${String(res.error || res.type).slice(0, 300)}` });
    return;
  }
  if (plan.cli_version && d.renderedBy && d.renderedBy !== plan.cli_version) {
    emit({ ok: false, error: `the file was rendered by astryx ${d.renderedBy}; pinned to ${plan.cli_version}` });
    return;
  }
  const source = fs.readFileSync(path.join(dir, d.output), "utf8");
  emit({ ok: true, source, edited: Boolean(d.edited), exact: Boolean(d.exact), edits: (d.edits || []).slice(0, 10) });
}

try {
  main();
} catch (err) {
  emit({ ok: false, error: String(err && err.stack ? err.stack : err).slice(0, 500) });
}
