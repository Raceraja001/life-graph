// Font licences: only Google Fonts families (OFL-1.1, or the few Apache-2.0 / UFL-1.0 ones) are allowed.
// The list is data from google/fonts at a pinned sha (data/google-fonts.json).
import { readFileSync } from "node:fs";

const DATA = JSON.parse(readFileSync(new URL("../data/google-fonts.json", import.meta.url), "utf8"));
const LICENCE = new Map();
for (const [licence, slugs] of Object.entries(DATA.licences)) for (const s of slugs) LICENCE.set(s, licence);

export const FONTS_SHA = DATA.sha;
export const DEFAULTS = { sans: "Inter", serif: "Source Serif 4", mono: "JetBrains Mono" };

const SERIF = new Set([
  "lora", "merriweather", "playfairdisplay", "librebaskerville", "sourceserif4", "ptserif", "crimsontext",
  "ebgaramond", "cormorantgaramond", "notoserif", "dmserifdisplay", "dmseriftext", "fraunces", "newsreader",
  "literata", "bitter", "robotoslab", "zillaslab", "spectral", "cardo", "alegreya", "domine", "gelasio",
  "instrumentserif", "youngserif", "abrilfatface", "arvo", "vollkorn", "ibmplexserif", "frankruhllibre",
]);

export function slug(family) {
  return String(family).toLowerCase().replace(/[^a-z0-9]/g, "");
}

/** The first family named in a CSS font stack ("Inter, sans-serif" -> "Inter"). */
export function firstFamily(stack) {
  return String(stack).split(",")[0].trim().replace(/^["']|["']$/g, "");
}

export function licenceOf(family) {
  return LICENCE.get(slug(family)) || null;
}

export function category(family) {
  const s = slug(family);
  if (/mono|code|courier|consol/.test(s)) return "mono";
  if (SERIF.has(s) || (/serif|slab|garamond|baskerville|georgia|times/.test(s) && !/sans/.test(s))) {
    return "serif";
  }
  return "sans";
}

const FALLBACK = {
  sans: ["ui-sans-serif", "system-ui", "sans-serif"],
  serif: ["ui-serif", "Georgia", "serif"],
  mono: ["ui-monospace", "SFMono-Regular", "Menlo", "monospace"],
};

/** [family, ...generic fallbacks] for a CSS font stack. */
export function stack(family) {
  return [family, ...FALLBACK[category(family)]];
}

/**
 * The family if it is a Google Fonts family, else the default of its category.
 * Returns {family, licence, replaced?: original}.
 */
export function allowed(family, role) {
  const name = firstFamily(family || "");
  const lic = name ? licenceOf(name) : null;
  if (lic) return { family: name, licence: lic };
  const cat = role === "mono" ? "mono" : name ? category(name) : "sans";
  const fallback = DEFAULTS[cat];
  return { family: fallback, licence: licenceOf(fallback), ...(name ? { replaced: name } : {}) };
}

/** The @fontsource package for a family ("Source Serif 4" -> "@fontsource/source-serif-4"). */
export function fontsourcePackage(family) {
  return `@fontsource/${String(family).toLowerCase().trim().replace(/[^a-z0-9]+/g, "-")}`;
}
