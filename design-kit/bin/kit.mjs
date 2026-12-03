#!/usr/bin/env node
// lg-design-kit: one JSON request on stdin, one JSON answer on stdout. Called by
// life_graph/services/design/kit.py; nothing else is printed to stdout.
//
//   {"command": "generate", "seed": {...}, "house_rules": "...", "house_rules_version": "1"}
//     -> {"ok": true, "seed": {...normalised}, "notes": [...], "adjustments": [...],
//         "contrast": {"light": [...pairs], "dark": [...]}, "files": {"DESIGN.md": "...", ...}}
//   {"command": "normalise", "seed": {...}} -> {"ok": true, "seed": {...}, "notes": [...]}
//   any failure -> {"ok": false, "error": "..."} and exit code 2 (bad seed) or 1 (anything else)
import { buildFiles } from "../src/build.mjs";
import { normaliseSeed, SeedError } from "../src/seed.mjs";
import { buildTokens } from "../src/tokens.mjs";

export async function handle(req) {
  const { seed, notes } = normaliseSeed(req.seed);
  if (req.command === "normalise") return { ok: true, seed, notes };
  if (req.command !== "generate") throw new SeedError(`unknown command: ${req.command}`);
  const { tokens, report, adjustments } = buildTokens(seed, notes);
  const files = await buildFiles(tokens, {
    houseRules: typeof req.house_rules === "string" ? req.house_rules : "",
    houseRulesVersion: typeof req.house_rules_version === "string" ? req.house_rules_version : "",
  });
  return { ok: true, seed, notes, adjustments, contrast: report, files };
}

// --serve: one JSON request per stdin line, one JSON answer per stdout line, until stdin closes. Loading the
// libraries takes seconds on a slow disk; kit.py keeps one server process instead of paying that per request.
async function serve() {
  const { createInterface } = await import("node:readline");
  const rl = createInterface({ input: process.stdin, crlfDelay: Infinity });
  for await (const line of rl) {
    if (!line.trim()) continue;
    let answer;
    try {
      answer = await handle(JSON.parse(line));
    } catch (err) {
      answer = { ok: false, error: String(err && err.message ? err.message : err),
        kind: err instanceof SeedError || err instanceof SyntaxError ? "seed" : "internal" };
    }
    process.stdout.write(`${JSON.stringify(answer)}\n`);
  }
}

async function main() {
  const chunks = [];
  for await (const chunk of process.stdin) chunks.push(chunk);
  let code = 0;
  let answer;
  try {
    answer = await handle(JSON.parse(Buffer.concat(chunks).toString("utf8") || "{}"));
  } catch (err) {
    code = err instanceof SeedError || err instanceof SyntaxError ? 2 : 1;
    answer = { ok: false, error: String(err && err.message ? err.message : err) };
  }
  process.stdout.write(`${JSON.stringify(answer)}\n`);
  process.exitCode = code;
}

if (import.meta.url === `file://${process.argv[1]}` || process.argv[1]?.endsWith("kit.mjs")) {
  await (process.argv.includes("--serve") ? serve() : main());
}
