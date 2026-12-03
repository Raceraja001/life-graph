// DESIGN.md in Google's design.md format (google-labs-code/design.md@db977b3c1d docs/spec.md, Apache-2.0;
// the format is followed, no code is copied): YAML front matter with the tokens, then the prose sections in the
// spec's order (Overview, Colors, Typography, Layout, Elevation & Depth, Shapes, Motion, Voice & Content
// Strategy, Components, Do's and Don'ts). The prose is written from the seed by rules, not by a model.
import { EXTENSION, tailwindSpaceSteps } from "./tokens.mjs";

const FEEL = {
  balanced: "Balanced and dependable: the brand colour leads every primary action, and the neutrals stay quiet so content reads first.",
  calm: "Calm and soft: colour is used at low intensity, surfaces differ gently, and nothing competes for attention.",
  vivid: "Vivid and energetic: the brand colour is used at full strength for actions and highlights, on quiet neutrals.",
  muted: "Muted and serious: colour is close to neutral, so content and data lead and colour is kept for status.",
  playful: "Playful and warm: an expressive accent sits beside the brand colour; shapes may be rounder and friendlier.",
  mono: "Monochrome: greys only. Hierarchy comes from type size, weight and spacing, and colour is kept for status.",
};
const DENSITY = {
  compact: "Compact: tight gaps for information-dense screens, but every control is still at least 44px tall.",
  comfortable: "Comfortable: medium gaps and 48px controls; the default for most apps.",
  spacious: "Spacious: generous gaps and 52px controls, for calm reading and few items per screen.",
};
const RADIUS = {
  none: "Square: no rounded corners on any element.",
  sm: "Slightly rounded: small radii that soften corners without looking soft.",
  md: "Rounded: small radii on controls, larger on cards and sheets.",
  lg: "Very rounded: generous radii on controls and cards.",
  full: "Pill-shaped: controls are fully rounded; cards use large radii.",
};

const q = (s) => JSON.stringify(String(s));
const dim = (v) => (typeof v === "object" ? `${v.value}${v.unit}` : String(v));
const val = (tok) => tok.$value;

function yaml(obj, indent = 0) {
  const pad = " ".repeat(indent);
  const out = [];
  for (const [k, v] of Object.entries(obj)) {
    const key = /^[A-Za-z0-9_-]+$/.test(k) ? k : q(k);
    if (v && typeof v === "object" && !Array.isArray(v)) {
      out.push(`${pad}${key}:`, yaml(v, indent + 2));
    } else {
      out.push(`${pad}${key}: ${typeof v === "number" ? v : q(v)}`);
    }
  }
  return out.join("\n");
}

function colourMap(group) {
  const out = {};
  for (const [role, tok] of Object.entries(group)) if (role !== "scale") out[role] = val(tok);
  return out;
}

export function designMd(_resolved, tokens) {
  const ext = tokens.$extensions[EXTENSION];
  const seed = ext.seed;
  const modes = seed.modes;
  const first = tokens.color[modes.includes("light") ? "light" : modes[0]];
  const fam = (role) => seed.fonts[role];
  const size = (k) => dim(val(tokens.font.size[k]));
  const lh = (k) => val(tokens.font.lineHeight[k]);
  const w = (k) => val(tokens.font.weight[k]);
  const front = {
    version: "alpha",
    name: seed.name,
    description: `${FEEL[seed.feel].split(":")[0]} design kit generated from the brand colour ${seed.brand[0]}.`,
    colors: {
      primary: val(first.primary),
      secondary: val(first.scale.accent["9"]),
      neutral: val(first.background),
      error: val(first.destructive),
      ...Object.fromEntries(modes.map((m) => [m, colourMap(tokens.color[m])])),
    },
    typography: {
      "headline-lg": { fontFamily: fam("heading"), fontSize: size("3xl"), fontWeight: w("bold"), lineHeight: lh("tight") },
      "headline-md": { fontFamily: fam("heading"), fontSize: size("2xl"), fontWeight: w("semibold"), lineHeight: lh("tight") },
      "headline-sm": { fontFamily: fam("heading"), fontSize: size("xl"), fontWeight: w("semibold"), lineHeight: lh("tight") },
      "body-lg": { fontFamily: fam("body"), fontSize: size("lg"), fontWeight: w("regular"), lineHeight: lh("normal") },
      "body-md": { fontFamily: fam("body"), fontSize: size("md"), fontWeight: w("regular"), lineHeight: lh("normal") },
      "label-md": { fontFamily: fam("body"), fontSize: size("md"), fontWeight: w("medium"), lineHeight: lh("tight") },
      "label-sm": { fontFamily: fam("body"), fontSize: size("xs"), fontWeight: w("medium"), lineHeight: lh("tight") },
      code: { fontFamily: fam("mono"), fontSize: size("md"), fontWeight: w("regular"), lineHeight: lh("normal") },
    },
    rounded: Object.fromEntries(Object.entries(tokens.radius).map(([k, tok]) => [k, dim(val(tok))])),
    spacing: Object.fromEntries(
      [...Object.entries(tokens.space), ["tap", tokens.size.tap], ["control", tokens.size.control]].map(([k, tok]) => [k, dim(val(tok))]),
    ),
    motion: {
      "state-change": { duration: dim(val(tokens.motion.duration.fast)), delay: "0ms", timingFunction: `cubic-bezier(${val(tokens.motion.easing.standard).join(", ")})` },
      "surface-enter": { duration: dim(val(tokens.motion.duration.normal)), delay: "0ms", timingFunction: `cubic-bezier(${val(tokens.motion.easing.enter).join(", ")})` },
      "surface-exit": { duration: dim(val(tokens.motion.duration.fast)), delay: "0ms", timingFunction: `cubic-bezier(${val(tokens.motion.easing.exit).join(", ")})` },
    },
    components: {
      "button-primary": { backgroundColor: "{colors.primary}", textColor: `{colors.${modes[0]}.primary-foreground}`, rounded: "{rounded.md}", height: "{spacing.control}", padding: "{spacing.3}" },
      "button-secondary": { backgroundColor: `{colors.${modes[0]}.secondary}`, textColor: `{colors.${modes[0]}.secondary-foreground}`, rounded: "{rounded.md}", height: "{spacing.control}" },
      card: { backgroundColor: `{colors.${modes[0]}.card}`, textColor: `{colors.${modes[0]}.card-foreground}`, rounded: "{rounded.lg}", padding: "{spacing.inset}" },
      input: { backgroundColor: `{colors.${modes[0]}.background}`, textColor: `{colors.${modes[0]}.foreground}`, rounded: "{rounded.md}", height: "{spacing.control}" },
      "list-item": { textColor: `{colors.${modes[0]}.foreground}`, height: "{spacing.tap}", padding: "{spacing.gap}" },
    },
  };
  const minRatio = Math.min(...modes.flatMap((m) => (ext.contrast?.[m] || []).map((p) => p.ratio)).filter(Number.isFinite));
  const body = [
    "---",
    yaml(front),
    "---",
    "",
    `# ${seed.name}`,
    "",
    "## Overview",
    "",
    FEEL[seed.feel],
    "",
    "Phone first: every screen is designed at 390px wide before it is widened. The tokens above are the only colours,",
    "fonts, sizes, radii and motion this app uses; components come from `src/components/ui` and are themed by them.",
    "",
    "## Colors",
    "",
    `- **Primary (${val(first.primary)}):** the one most important action per screen, links and focus rings. Built from the brand colour ${seed.brand[0]}.`,
    `- **Secondary (${val(first.scale.accent["9"])}):** the accent palette; its light steps tint hover and selected states (the \`accent\` role).`,
    `- **Neutral (${val(first.background)}):** the page background; cards and sheets sit one step above it.`,
    `- **Error (${val(first.destructive)}):** destructive actions and error messages only. Success and warning have their own roles.`,
    "",
    `${modes.length > 1 ? "Light and dark palettes are" : "The palette is"} generated by contrast target, not by lightness: every text/background pair the`,
    "components use meets WCAG AA (4.5:1 for text, 3:1 for input borders and focus rings)" +
      (Number.isFinite(minRatio) ? `; the lowest pair in this kit is ${minRatio}:1.` : "."),
    "Each palette also has a 12-step scale (`neutral-1` ... `neutral-12`, and the same for primary, accent, danger,",
    "success and warning): 1-2 backgrounds, 3-5 component backgrounds, 6-8 borders, 9-10 solid fills, 11-12 text.",
    "",
    "## Typography",
    "",
    `- **Headlines:** ${fam("heading")}, semibold or bold, tight line height.`,
    `- **Body and labels:** ${fam("body")}, regular for reading, medium for labels and buttons.`,
    `- **Code and numbers that must align:** ${fam("mono")}.`,
    "",
    "Body text is never smaller than 1rem on a phone; `label-sm` is for captions and badges only.",
    "",
    "## Layout",
    "",
    DENSITY[seed.density],
    "Use `spacing.gap` between items, `spacing.inset` inside cards and at the page edge, `spacing.section` between",
    "sections. One column on phones; add columns only from tablet width up. Every other padding, gap and margin is a",
    `step of the spacing scale above (Tailwind \`p-*\`/\`gap-*\` steps ${tailwindSpaceSteps(tokens).join(", ")}); there is no 12px or`,
    "10px step, so not `p-3`, `gap-3` or `px-2.5`.",
    "",
    "## Elevation & Depth",
    "",
    "Depth comes from tonal layers (background, then card) and a 1px `border`, not from heavy shadows.",
    "",
    "## Shapes",
    "",
    RADIUS[seed.radius],
    "",
    "## Motion & Micro-interaction",
    "",
    "State changes are quick (`state-change`), surfaces that enter decelerate (`surface-enter`) and leave faster",
    "(`surface-exit`). Animate only transform and opacity, and honour `prefers-reduced-motion`.",
    "",
    "## Voice & Content Strategy",
    "",
    "- **Tone of voice:** plain and direct. Short sentences, everyday words, no jargon.",
    "- **Capitalization:** sentence case everywhere: headings, buttons, labels, menus.",
    "- **Button and action labels:** a verb naming the outcome (\"Add habit\", \"Save changes\"), never \"OK\" or \"Submit\".",
    "- **Empty, loading, and error states:** an empty list says what belongs there and offers the action that adds it;",
    "  loading shows where content will appear; an error says what failed and what to do next.",
    "",
    "## Components",
    "",
    "Components live in `src/components/ui` (shadcn/ui, themed only by these tokens). Use them; do not restyle raw",
    "elements. Buttons and inputs use `spacing.control` height; anything tappable is at least `spacing.tap` (44px).",
    "",
    "## Do's and Don'ts",
    "",
    "- Do use only the tokens in this file (Tailwind classes such as `bg-primary`, `text-muted-foreground`).",
    "- Don't write colour literals (hex, rgb(), hsl(), oklch()) or Tailwind palette classes (`bg-blue-500`).",
    "- Do keep every text/background pair at WCAG AA; pick the `-foreground` role that belongs to a background.",
    "- Don't make a tap target smaller than 44px, or put the main action more than one tap away.",
    "- Do give every list an empty, a loading and an error state.",
    "",
  ];
  return body.join("\n");
}
