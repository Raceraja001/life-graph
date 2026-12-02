// The mockup-first render (life_graph/services/dev/ui_mockup.py).
//
// Runs inside the verifier-ui image (docker/verifier-ui) with no network, on the agent's
// worktree mounted read-only. Two steps:
//
//   1. export: the project's own Astryx CLI renders the mockup page into ONE offline HTML file
//      (`astryx --json experimental export`). The experimental API is pinned: the plan names the
//      CLI version and JSON apiVersion it was tested with, and any other answer is refused, so a
//      patch release that changes the command cannot slip a different file through.
//   2. shoot: Chromium opens that file (file://, nothing else is reachable) at each width and
//      takes a screenshot plus the page's landmarks (headings, buttons, links, inputs, with their
//      boxes), which ui_geometry later compares with the implementation.
//
// Prints ONE line: `UI_MOCKUP_RESULT <json>` with the HTML and the PNGs as base64.
// The plan (JSON in $UI_MOCKUP_PLAN_FILE) is built by ui_mockup.py, never from the worktree.
"use strict";

const fs = require("fs");
const path = require("path");
const { spawnSync } = require("child_process");

const OUT_DIR = "/tmp/mockup";
const MAX_SHOT_HEIGHT = 2400;
const MAX_LANDMARKS = 60;

function emit(result) {
  process.stdout.write(`UI_MOCKUP_RESULT ${JSON.stringify(result)}\n`);
}

/** Runs in the page: what a person would name when comparing layouts. */
function landmarks(max) {
  const sel = "h1,h2,h3,h4,[role=heading],button,[role=button],a[href],input:not([type=hidden]),select,textarea,[role=tab],[role=switch]";
  const out = [];
  for (const el of document.querySelectorAll(sel)) {
    const r = el.getBoundingClientRect();
    if (r.width < 1 || r.height < 1) continue;
    const s = getComputedStyle(el);
    if (s.visibility === "hidden" || s.display === "none") continue;
    const text = (el.getAttribute("aria-label") || el.innerText || el.getAttribute("placeholder") || "")
      .replace(/\s+/g, " ").trim().slice(0, 60);
    if (!text) continue;
    const tag = el.tagName.toLowerCase();
    const role = el.getAttribute("role") || (/^h\d$/.test(tag) ? "heading" : tag === "a" ? "link" : tag);
    out.push({ role, text, x: Math.round(r.left), y: Math.round(r.top + window.scrollY), w: Math.round(r.width), h: Math.round(r.height) });
    if (out.length >= max) break;
  }
  return out;
}

function exportPage(plan) {
  fs.mkdirSync(OUT_DIR, { recursive: true });
  const out = path.join(OUT_DIR, "mockup.html");
  const args = [plan.cli, "--json", "experimental", "export", plan.page, "--out", out];
  if (plan.title) args.push("--title", plan.title);
  const proc = spawnSync("node", args, { cwd: plan.cwd, encoding: "utf8", timeout: 120000, maxBuffer: 16 * 1024 * 1024 });
  let res;
  try {
    res = JSON.parse(proc.stdout || "{}");
  } catch {
    return { error: `export printed no JSON (exit ${proc.status}): ${(proc.stderr || proc.stdout || "").slice(-400)}` };
  }
  if (res.apiVersion !== plan.api_version) {
    return { error: `astryx answered JSON apiVersion ${res.apiVersion}; this check is pinned to ${plan.api_version}` };
  }
  const cli = res.meta && res.meta.answeredBy && res.meta.answeredBy.cli;
  if (plan.cli_version && cli !== plan.cli_version) {
    return { error: `astryx CLI ${cli || "unknown"} answered; the experimental export is pinned to ${plan.cli_version}` };
  }
  if (res.error || res.type !== "render.page") {
    return { error: `export refused: ${res.code ? `${res.code}: ` : ""}${String(res.error || res.type).slice(0, 400)}` };
  }
  const d = res.data || {};
  const checks = d.checks || {};
  return {
    file: out,
    summary: {
      bytes: d.bytes,
      files: (d.files || []).length,
      warnings: (d.warnings || []).slice(0, 10),
      outside: (checks.outside || []).slice(0, 10),
      round_trip_exact: Boolean(checks.roundTrip && checks.roundTrip.exact),
      cli,
      api_version: res.apiVersion,
    },
  };
}

async function shoot(plan, file) {
  const { chromium } = require("playwright-core");
  // chromiumSandbox off: the container is the sandbox (no capabilities, no network).
  const browser = await chromium.launch({ chromiumSandbox: false, args: ["--disable-dev-shm-usage"] });
  const shots = [];
  const marks = {};
  const errors = [];
  try {
    for (const width of plan.widths || [390, 1440]) {
      const phone = width <= 480;
      const context = await browser.newContext({ viewport: { width, height: phone ? 844 : 900 }, colorScheme: plan.scheme || "dark", deviceScaleFactor: 1 });
      const page = await context.newPage();
      page.on("pageerror", (e) => errors.push(`${width}px: ${String(e && e.message ? e.message : e).slice(0, 200)}`));
      await page.goto(`file://${file}`, { waitUntil: "load", timeout: 30000 });
      await page.addStyleTag({ content: "*,*::before,*::after{animation:none!important;transition:none!important;caret-color:transparent!important}" });
      await page.waitForTimeout(plan.settle_ms ?? 600);
      const full = await page.evaluate(() => document.documentElement.scrollHeight);
      const height = Math.min(Math.max(full, 1), MAX_SHOT_HEIGHT);
      const png = await page.screenshot({ clip: { x: 0, y: 0, width, height }, fullPage: true });
      shots.push({ width, height, png: png.toString("base64") });
      marks[String(width)] = await page.evaluate(landmarks, MAX_LANDMARKS);
      await context.close();
    }
  } finally {
    await browser.close();
  }
  return { shots, landmarks: marks, errors: errors.slice(0, 10) };
}

async function main() {
  let plan;
  try {
    plan = JSON.parse(fs.readFileSync(process.env.UI_MOCKUP_PLAN_FILE, "utf8"));
  } catch (err) {
    emit({ ok: false, error: `bad plan: ${err}` });
    return;
  }
  const exp = exportPage(plan);
  if (exp.error) {
    emit({ ok: false, stage: "export", error: exp.error });
    return;
  }
  const html = fs.readFileSync(exp.file);
  const shot = await shoot(plan, exp.file);
  emit({ ok: true, export: exp.summary, html: html.toString("base64"), ...shot });
}

main().catch((err) => emit({ ok: false, stage: "shoot", error: String(err && err.stack ? err.stack : err).slice(0, 800) }));
