// Seed -> contrast-solved light and dark palettes.
//
// 1. material-color-utilities (Apache-2.0, unmodified dependency) turns the brand colour into key colours for
//    each palette (primary, accent, neutral, danger) with the scheme the seed's feel names, so the neutrals carry
//    a hint of the brand hue and the accent is harmonised with it.
// 2. Adobe Leonardo (Apache-2.0, unmodified dependency) generates each palette as a 12-step scale whose steps are
//    defined by TARGET CONTRAST RATIOS against the mode's background, not by lightness. The 12 steps follow the
//    role semantics of Radix Colors (MIT; the idea only, no code): 1-2 backgrounds, 3-5 component backgrounds,
//    6-8 borders (8 = strong border / focus ring, 3:1), 9-10 solid fills, 11 secondary text, 12 primary text.
// 3. Semantic roles (shadcn/ui variable names) are picked from the scales, and every text/background pair in
//    pairs.json is checked. A failing pair raises the contrast target of the colour that should move and the
//    palette is generated again, until every pair passes AA. Each raise is reported as an adjustment.
import { BackgroundColor, Color, Theme } from "@adobe/leonardo-contrast-colors";
import {
  argbFromHex, hexFromArgb, Hct, SchemeExpressive, SchemeFidelity, SchemeMonochrome, SchemeNeutral,
  SchemeTonalSpot, SchemeVibrant,
} from "@material/material-color-utilities";
import { readFileSync } from "node:fs";
import { contrastRatio } from "./contrast.mjs";

export const PAIRS = JSON.parse(readFileSync(new URL("./pairs.json", import.meta.url), "utf8"));
export const SCALES = ["neutral", "primary", "accent", "danger", "success", "warning"];

// Contrast of each step against the mode's background (step 1 IS the background's hue at ratio 1).
const STEPS = {
  light: [1, 1.04, 1.08, 1.13, 1.2, 1.3, 1.5, 3.0, 4.8, 5.6, 6.2, 14],
  dark: [1, 1.06, 1.12, 1.19, 1.27, 1.38, 1.6, 3.0, 4.8, 5.6, 6.2, 14],
};
const LIGHTNESS = { light: 99, dark: 8 };
const SCHEMES = {
  balanced: SchemeFidelity, calm: SchemeTonalSpot, vivid: SchemeVibrant, muted: SchemeNeutral,
  playful: SchemeExpressive, mono: SchemeMonochrome,
};
const MAX_ROUNDS = 60;
const RAISE = 0.1;

// role -> [scale, step], or "on" (text on a solid fill: the mode's background colour).
export const ROLES = {
  background: ["neutral", 1], foreground: ["neutral", 12],
  card: ["neutral", 2], "card-foreground": ["neutral", 12],
  popover: ["neutral", 2], "popover-foreground": ["neutral", 12],
  primary: ["primary", 9], "primary-foreground": "on",
  secondary: ["neutral", 4], "secondary-foreground": ["neutral", 12],
  muted: ["neutral", 3], "muted-foreground": ["neutral", 11],
  accent: ["accent", 3], "accent-foreground": ["accent", 12],
  destructive: ["danger", 9], "destructive-foreground": "on",
  success: ["success", 9], "success-foreground": "on",
  warning: ["warning", 9], "warning-foreground": "on",
  border: ["neutral", 6], input: ["neutral", 8], ring: ["primary", 8], link: ["primary", 11],
  sidebar: ["neutral", 2], "sidebar-foreground": ["neutral", 12],
  "sidebar-primary": ["primary", 9], "sidebar-primary-foreground": "on",
  "sidebar-accent": ["neutral", 4], "sidebar-accent-foreground": ["neutral", 12],
  "sidebar-border": ["neutral", 6], "sidebar-ring": ["primary", 8],
  "chart-1": ["primary", 9], "chart-2": ["accent", 9], "chart-3": ["success", 9],
  "chart-4": ["warning", 9], "chart-5": ["danger", 9],
};

const hex = (hct) => hexFromArgb(hct.toInt());

/** Key colours for each scale from the seed (material-color-utilities). */
export function keyColours(seed) {
  const source = Hct.fromInt(argbFromHex(seed.brand[0]));
  const Scheme = SCHEMES[seed.feel] || SchemeFidelity;
  const s = new Scheme(source, false, 0);
  const accentPalette = seed.feel === "playful" ? s.tertiaryPalette : s.secondaryPalette;
  const accent = seed.brand[1]
    ? seed.brand[1]
    : seed.feel === "mono" ? hex(s.neutralPalette.keyColor) : hex(accentPalette.keyColor);
  // Status hues stay recognisable (green, amber) whatever the brand; chroma follows the feel.
  const statusChroma = seed.feel === "mono" || seed.feel === "muted" ? 36 : 52;
  return {
    neutral: hex(s.neutralPalette.keyColor),
    // The brand's own hue always; the feel sets its chroma (the scheme's primary chroma). "balanced" keeps the
    // brand colour exactly; Expressive would rotate the hue away from the brand, so only its chroma is used.
    primary: seed.feel === "balanced" ? seed.brand[0]
      : seed.feel === "mono" ? hex(s.primaryPalette.keyColor)
      : hex(Hct.from(source.hue, s.primaryPalette.chroma, 50)),
    accent,
    danger: hex(s.errorPalette.keyColor),
    success: hex(Hct.from(145, statusChroma, 50)),
    warning: hex(Hct.from(75, statusChroma, 62)),
  };
}

function generate(keys, mode, ratios) {
  const bg = new BackgroundColor({ name: "neutral", colorKeys: [keys.neutral], ratios: ratios.neutral, colorSpace: "OKLCH" });
  const colors = [bg, ...SCALES.slice(1).map((name) => new Color({
    name, colorKeys: [keys[name]], ratios: ratios[name], colorSpace: "OKLCH",
  }))];
  const theme = new Theme({ colors, backgroundColor: bg, lightness: LIGHTNESS[mode], contrast: 1, output: "HEX" });
  const [head, ...rest] = theme.contrastColors;
  const scales = {};
  for (const c of rest) scales[c.name] = Object.fromEntries(c.values.map((v, i) => [String(i + 1), v.value.toLowerCase()]));
  return { background: head.background.toLowerCase(), scales };
}

function roles(gen) {
  const out = {};
  for (const [role, src] of Object.entries(ROLES)) {
    out[role] = src === "on" ? gen.background : src[0] === "neutral" && src[1] === 1 ? gen.background : gen.scales[src[0]][String(src[1])];
  }
  return out;
}

export function checkPairs(colours) {
  return PAIRS.pairs.map(([fg, bg, kind]) => {
    const ratio = contrastRatio(colours[fg], colours[bg]);
    const min = PAIRS.thresholds[kind];
    return { fg, bg, kind, ratio, min, pass: ratio >= min };
  });
}

// Silence Leonardo's console notices (deprecation warnings) while generating: the CLI's stdout is JSON.
function quietly(fn) {
  const { log, warn } = console;
  console.log = () => {};
  console.warn = () => {};
  try {
    return fn();
  } finally {
    console.log = log;
    console.warn = warn;
  }
}

/** One mode: {background, scales, roles, pairs, adjustments}. */
export function solveMode(keys, mode) {
  const ratios = Object.fromEntries(SCALES.map((s) => [s, [...STEPS[mode]]]));
  const adjustments = [];
  for (let round = 0; round < MAX_ROUNDS; round += 1) {
    const gen = quietly(() => generate(keys, mode, ratios));
    const colours = roles(gen);
    const pairs = checkPairs(colours);
    const failing = pairs.filter((p) => !p.pass);
    if (!failing.length) return { ...gen, roles: colours, pairs, adjustments };
    const raised = new Set();
    for (const p of failing) {
      // Text on a solid fill: move the fill away from the background; otherwise move the foreground.
      const src = ROLES[p.fg] === "on" ? ROLES[p.bg] : ROLES[p.fg];
      if (src === "on" || (src[0] === "neutral" && src[1] === 1)) continue;
      const key = `${src[0]}.${src[1]}`;
      if (raised.has(key)) continue;
      raised.add(key);
      const i = src[1] - 1;
      ratios[src[0]][i] = Math.round((ratios[src[0]][i] + RAISE) * 100) / 100;
      adjustments.push({ mode, step: key, ratio: ratios[src[0]][i], for: `${p.fg} on ${p.bg} was ${p.ratio}` });
    }
    if (!raised.size) break;
  }
  const gen = quietly(() => generate(keys, mode, ratios));
  const colours = roles(gen);
  return { ...gen, roles: colours, pairs: checkPairs(colours), adjustments, unsolved: true };
}

/** The seed's palettes: {keys, light?, dark?}. */
export function palettes(seed) {
  const keys = keyColours(seed);
  const out = { keys };
  for (const mode of seed.modes) out[mode] = solveMode(keys, mode);
  return out;
}
