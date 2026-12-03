// The design kit's guarantees: every generated text/background pair meets WCAG AA, and the same seed always
// gives byte-identical files.
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { existsSync, readFileSync } from "node:fs";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { handle } from "../bin/kit.mjs";
import { contrastRatio } from "../src/contrast.mjs";
import { allowed } from "../src/fonts.mjs";
import { palettes, PAIRS } from "../src/palette.mjs";
import { DENSITIES, FEELS, normaliseSeed, RADII, SeedError } from "../src/seed.mjs";

const GALLERY = fileURLToPath(new URL("../../life_graph/services/design/data/gallery.json", import.meta.url));
const KIT = fileURLToPath(new URL("../bin/kit.mjs", import.meta.url));

function hslHex(h, s, l) {
  const a = s * Math.min(l, 1 - l);
  const f = (n) => {
    const k = (n + h / 30) % 12;
    return Math.round(255 * (l - a * Math.max(-1, Math.min(k - 3, 9 - k, 1)))).toString(16).padStart(2, "0");
  };
  return `#${f(0)}${f(8)}${f(4)}`;
}

// 12 hues x 4 lightnesses x every feel, plus the extremes.
const BRANDS = ["#000000", "#ffffff", "#ffff00", "#00ffff", "#ff0000", "#808080"];
for (let h = 0; h < 360; h += 30) for (const l of [0.2, 0.45, 0.6, 0.85]) BRANDS.push(hslHex(h, 0.85, l));

function assertAA(seed, label) {
  const pal = palettes(normaliseSeed(seed).seed);
  for (const mode of ["light", "dark"]) {
    for (const [fg, bg, kind] of PAIRS.pairs) {
      const ratio = contrastRatio(pal[mode].roles[fg], pal[mode].roles[bg]);
      assert.ok(ratio >= PAIRS.thresholds[kind],
        `${label} ${mode}: ${fg} ${pal[mode].roles[fg]} on ${bg} ${pal[mode].roles[bg]} is ${ratio}:1 (< ${PAIRS.thresholds[kind]})`);
    }
  }
}

test("every generated pair meets AA across brand colours and feels", () => {
  for (const brand of BRANDS) for (const feel of FEELS) assertAA({ brand, feel }, `${brand}/${feel}`);
});

test("a second brand colour (accent) keeps every pair AA", () => {
  for (const [a, b] of [["#3b82f6", "#ffff00"], ["#111111", "#f0f0f0"], ["#e11d48", "#22c55e"]]) {
    assertAA({ brand: [a, b] }, `${a}+${b}`);
  }
});

test("every gallery seed generates an AA kit", { skip: !existsSync(GALLERY) && "no gallery.json" }, () => {
  const gallery = JSON.parse(readFileSync(GALLERY, "utf8"));
  assert.ok(gallery.styles.length > 0);
  for (const style of gallery.styles) assertAA(style.seed, style.id);
});

test("the same seed gives the same files (in-process)", async () => {
  const seed = { name: "Clean", brand: ["#3b82f6"], feel: "calm", density: "compact", radius: "lg",
    fonts: { heading: "Poppins", body: "Inter", mono: "JetBrains Mono" } };
  const a = await handle({ command: "generate", seed, house_rules: "- rule", house_rules_version: "1" });
  const b = await handle({ command: "generate", seed: structuredClone(seed), house_rules: "- rule", house_rules_version: "1" });
  assert.equal(JSON.stringify(a), JSON.stringify(b));
  assert.deepEqual(Object.keys(a.files), ["DESIGN.md", "SKILL.md", "tailwind-theme.css", "theme.css", "tokens.json"]);
});

test("the same seed gives the same bytes from two separate CLI runs", () => {
  const req = JSON.stringify({ command: "generate", seed: { brand: "#0d9488", feel: "vivid", radius: "full" } });
  const run = () => execFileSync(process.execPath, [KIT], { input: req, encoding: "utf8" });
  const first = run();
  assert.equal(JSON.parse(first).ok, true);
  assert.equal(run(), first);
});

test("every density and radius builds, and controls never go under 44px", async () => {
  for (const density of DENSITIES) for (const radius of RADII) {
    const out = await handle({ command: "generate", seed: { brand: "#7c3aed", density, radius } });
    const control = /--ds-size-control: (\d+)px;/.exec(out.files["theme.css"]);
    assert.ok(control && Number(control[1]) >= 44, `${density}: control ${control && control[1]}`);
    assert.match(out.files["theme.css"], /--ds-size-tap: 44px;/);
  }
});

test("the tailwind theme removes the default palette and maps every role", async () => {
  const out = await handle({ command: "generate", seed: { brand: "#3b82f6" } });
  const tw = out.files["tailwind-theme.css"];
  assert.match(tw, /--color-\*: initial;/);
  for (const role of ["background", "foreground", "primary", "primary-foreground", "muted-foreground", "ring"]) {
    assert.match(tw, new RegExp(`--color-${role}: var\\(--${role}\\);`));
  }
  assert.doesNotMatch(tw, /#[0-9a-f]{3,6}\b/i, "the Tailwind theme holds no literal colours");
  assert.match(out.files["theme.css"], /\.dark \{[\s\S]*color-scheme: dark;/);
  assert.match(out.files["theme.css"], /--ds-duration-fast: 100ms;/);
});

test("DESIGN.md follows the design.md format: front matter, then the spec's section order", async () => {
  const out = await handle({ command: "generate", seed: { name: "Habit", brand: "#16a34a" } });
  const md = out.files["DESIGN.md"];
  assert.ok(md.startsWith("---\nversion: \"alpha\"\nname: \"Habit\"\n"));
  const order = ["Overview", "Colors", "Typography", "Layout", "Elevation & Depth", "Shapes",
    "Motion & Micro-interaction", "Voice & Content Strategy", "Components", "Do's and Don'ts"];
  const found = [...md.matchAll(/^## (.+)$/gm)].map((m) => m[1]);
  assert.deepEqual(found, order);
  for (const key of ["colors:", "typography:", "rounded:", "spacing:", "motion:", "components:"]) {
    assert.ok(md.includes(`\n${key}\n`), key);
  }
});

test("SKILL.md carries the house rules it is given", async () => {
  const out = await handle({ command: "generate", seed: { brand: "#3b82f6" }, house_rules: "- Phone first.", house_rules_version: "7" });
  assert.match(out.files["SKILL.md"], /^---\nname: design-kit\n/);
  assert.match(out.files["SKILL.md"], /## House rules \(v7\)\n\n- Phone first\./);
});

test("seeds are validated", () => {
  assert.throws(() => normaliseSeed({ brand: "#12345" }), SeedError);
  assert.throws(() => normaliseSeed({ brand: "#123456", feel: "loud" }), SeedError);
  assert.throws(() => normaliseSeed({ brand: "#123456", colour: "x" }), SeedError);
  assert.throws(() => normaliseSeed({ brand: ["#111111", "#222222", "#333333", "#444444"] }), SeedError);
  assert.throws(() => normaliseSeed({ brand: "#123456", modes: [] }), SeedError);
  const { seed } = normaliseSeed({ brand: "#ABCDEF" });
  assert.deepEqual(seed, { name: "Untitled", brand: ["#abcdef"], feel: "balanced", density: "comfortable",
    radius: "md", fonts: { heading: "Inter", body: "Inter", mono: "JetBrains Mono" }, modes: ["light", "dark"] });
});

test("only Google Fonts families are allowed; others are replaced and noted", () => {
  const { seed, notes } = normaliseSeed({ brand: "#123456", fonts: { heading: "Helvetica Neue", body: "Lora", mono: "Menlo" } });
  assert.equal(seed.fonts.heading, "Inter");
  assert.equal(seed.fonts.body, "Lora");
  assert.equal(seed.fonts.mono, "JetBrains Mono");
  assert.deepEqual(notes.map((n) => n.from), ["Helvetica Neue", "Menlo"]);
  assert.equal(allowed("Ubuntu").licence, "UFL-1.0");
});

test("a light-only kit has no dark block", async () => {
  const out = await handle({ command: "generate", seed: { brand: "#3b82f6", modes: ["light"] } });
  assert.doesNotMatch(out.files["theme.css"], /\.dark/);
  assert.deepEqual(Object.keys(out.contrast), ["light"]);
});

// off-scale-spacing (ui_geometry) is enforced on kits from v2 up: the starter template must itself stay on the scale.
const TEMPLATE_SRC = fileURLToPath(new URL("../template/src/", import.meta.url));
const SPACING_CLASS = /(?<![\w-])-?(?:p|px|py|pt|pr|pb|pl|ps|pe|m|mx|my|mt|mr|mb|ml|ms|me|gap|gap-x|gap-y|space-x|space-y)-(\[[^\]]+\]|[\d.]+)(?![\w.-])/g;

test("tailwindSpaceSteps lists the Tailwind steps on the Open Props scale, with no 12px or 10px step", async () => {
  const { buildTokens, tailwindSpaceSteps, KIT_VERSION } = await import("../src/tokens.mjs");
  const { seed } = normaliseSeed({ brand: "#3b82f6" });
  const steps = tailwindSpaceSteps(buildTokens(seed).tokens);
  assert.deepEqual(steps, [1, 2, 4, 5, 6, 7, 8, 12, 16, 20]);
  assert.ok(Number(KIT_VERSION) >= 2, "off-scale-spacing enforcement keys on kit v2");
});

test("the starter template's padding, margin and gap classes are all on the kit's spacing scale", async () => {
  const { buildTokens, tailwindSpaceSteps } = await import("../src/tokens.mjs");
  const allowedSteps = new Set(tailwindSpaceSteps(buildTokens(normaliseSeed({ brand: "#3b82f6" }).seed).tokens));
  const { readdirSync } = await import("node:fs");
  const files = readdirSync(TEMPLATE_SRC, { recursive: true }).filter((f) => /\.(tsx|ts)$/.test(String(f)));
  assert.ok(files.some((f) => String(f).endsWith("button.tsx")), "template components found");
  const off = [];
  for (const f of files) {
    const text = readFileSync(`${TEMPLATE_SRC}${f}`, "utf8");
    for (const m of text.matchAll(SPACING_CLASS)) {
      const v = m[1];
      if (v.startsWith("[") || (Number(v) !== 0 && !allowedSteps.has(Number(v)))) off.push(`${f}: ${m[0]}`);
    }
  }
  assert.deepEqual(off, [], `off-scale spacing classes in the template: ${off.join(", ")}`);
});

test("SKILL.md and DESIGN.md name the allowed spacing steps", async () => {
  const out = await handle({ command: "generate", seed: { name: "Steps", brand: "#3b82f6" } });
  const skill = Object.entries(out.files).find(([k]) => k.endsWith("SKILL.md"))[1];
  assert.match(skill, /1, 2, 4, 5, 6, 7, 8, 12, 16, 20/);
  assert.match(skill, /never `p-3`, `gap-3`, `px-2\.5`/);
  assert.match(out.files["DESIGN.md"], /steps 1, 2, 4, 5, 6, 7, 8, 12, 16, 20/);
  assert.match(out.files["DESIGN.md"], /padding: "\{spacing\.3\}"/);
});
