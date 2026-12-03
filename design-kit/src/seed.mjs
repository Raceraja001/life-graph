// A style seed: the few choices a design kit is generated from. Validated and filled with defaults here;
// life_graph/services/design/kit.py validates the same shape before calling the CLI.
import { allowed } from "./fonts.mjs";

export const FEELS = ["balanced", "calm", "vivid", "muted", "playful", "mono"];
export const DENSITIES = ["compact", "comfortable", "spacious"];
export const RADII = ["none", "sm", "md", "lg", "full"];
export const MODES = ["light", "dark"];
const HEX = /^#[0-9a-fA-F]{6}$/;

export class SeedError extends Error {}

function pick(value, options, field, fallback) {
  if (value === undefined || value === null || value === "") return fallback;
  if (!options.includes(value)) throw new SeedError(`${field} is one of ${options.join(", ")}`);
  return value;
}

/** {seed, notes}: the normalised seed and what was changed on the way (font replacements). */
export function normaliseSeed(raw) {
  if (!raw || typeof raw !== "object" || Array.isArray(raw)) throw new SeedError("seed must be an object");
  const known = new Set(["name", "brand", "feel", "density", "radius", "fonts", "modes"]);
  const extra = Object.keys(raw).filter((k) => !known.has(k));
  if (extra.length) throw new SeedError(`seed has unknown keys: ${extra.sort().join(", ")}`);
  const brand = (Array.isArray(raw.brand) ? raw.brand : [raw.brand]).filter((v) => v !== undefined);
  if (!brand.length || brand.length > 3) throw new SeedError("brand is 1-3 hex colours (#rrggbb)");
  for (const c of brand) if (typeof c !== "string" || !HEX.test(c)) throw new SeedError(`brand colour ${c} is not #rrggbb`);
  const name = raw.name === undefined ? "Untitled" : String(raw.name).trim().slice(0, 60) || "Untitled";
  const fontsIn = raw.fonts && typeof raw.fonts === "object" ? raw.fonts : {};
  const notes = [];
  const fonts = {};
  for (const role of ["heading", "body", "mono"]) {
    const asked = fontsIn[role] ?? (role === "heading" ? fontsIn.body : undefined);
    const got = allowed(asked, role);
    if (got.replaced) {
      notes.push({ kind: "font_replaced", role, from: got.replaced, to: got.family,
        why: "not a Google Fonts (OFL / Apache / UFL) family" });
    }
    fonts[role] = got.family;
  }
  let modes = raw.modes === undefined ? [...MODES] : raw.modes;
  if (!Array.isArray(modes) || !modes.length || modes.some((m) => !MODES.includes(m))) {
    throw new SeedError("modes is a non-empty list of light, dark");
  }
  modes = MODES.filter((m) => modes.includes(m));
  return {
    seed: {
      name,
      brand: brand.map((c) => c.toLowerCase()),
      feel: pick(raw.feel, FEELS, "feel", "balanced"),
      density: pick(raw.density, DENSITIES, "density", "comfortable"),
      radius: pick(raw.radius, RADII, "radius", "md"),
      fonts,
      modes,
    },
    notes,
  };
}
