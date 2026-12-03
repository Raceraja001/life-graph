// SKILL.md: the kit as rules any coding agent can follow (Claude skill format: YAML name/description front
// matter, then Markdown). Model-neutral: plain rules and lookup tables, no tool names a model must have.
import { EXTENSION, KIT_VERSION, tailwindSpaceSteps } from "./tokens.mjs";

const COMPONENTS = [
  ["Button", "src/components/ui/button.tsx", "variants default, secondary, outline, ghost, destructive, link"],
  ["Card", "src/components/ui/card.tsx", "Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter"],
  ["Input", "src/components/ui/input.tsx", "text inputs; pair every one with a Label"],
  ["Label", "src/components/ui/label.tsx", "the visible name of a control"],
  ["Skeleton", "src/components/ui/skeleton.tsx", "loading placeholders shaped like the content"],
  ["Alert", "src/components/ui/alert.tsx", "error and notice messages (variant destructive)"],
];

export function skillMd(dictionary, tokens, { houseRules = "", houseRulesVersion = "" } = {}) {
  const ext = tokens.$extensions[EXTENSION];
  const seed = ext.seed;
  const colourRoles = Object.keys(tokens.color[seed.modes[0]]).filter((k) => k !== "scale");
  const names = (prefix) => dictionary.allTokens.filter((t) => t.name.startsWith(prefix)).map((t) => t.name.slice(prefix.length));
  const lines = [
    "---",
    "name: design-kit",
    `description: Use for ANY change to this app's UI. The only colours, fonts, sizes, radii and motion allowed are the "${seed.name}" kit's tokens; the only components are those in src/components/ui; the house rules apply.`,
    "---",
    "",
    `# ${seed.name} design kit (v${KIT_VERSION})`,
    "",
    "The design lives in the kit, not in your judgement: build every screen from these tokens and components.",
    "DESIGN.md explains the intent; `src/design/tokens.json` is the source; `src/design/theme.css` holds the variables.",
    "",
    "## Rules",
    "",
    "1. Colours: only the Tailwind classes of the roles below (`bg-primary`, `text-primary-foreground`,",
    "   `border-border`, `text-muted-foreground`, ...) or `var(--<role>)` in CSS. Never a colour literal (hex, rgb(),",
    "   hsl(), oklch(), named colours) and never a Tailwind palette class (`bg-blue-500`, `text-white`): they do not",
    "   exist in this theme, and `npm run check` fails on them.",
    "2. Pair every background with its own foreground role (`bg-card text-card-foreground`, `bg-primary",
    "   text-primary-foreground`). Those pairs are contrast-checked; other combinations are not.",
    "3. Type: `font-heading` for headings, `font-sans` (body) for everything else, `font-mono` for code. Sizes",
    `   \`text-${names("ds-text-").join("`, `text-")}\`; body text is never below \`text-md\` on a phone.`,
    "4. Spacing: `gap-gap` between items, `p-inset` inside cards and at the page edge, `gap-section` between",
    "   sections; controls are `h-control`, anything tappable is at least `min-h-tap min-w-tap` (44px). Any other",
    `   padding, gap or margin uses only the scale's steps: ${tailwindSpaceSteps(tokens).join(", ")} (\`p-4\`, \`gap-2\`).`,
    "   There is no 12px or 10px step: never `p-3`, `gap-3`, `px-2.5` or an arbitrary `p-[13px]`.",
    `5. Radii: \`rounded-${names("ds-radius-").join("`, `rounded-")}\`. Motion: \`ease-standard\`, \`ease-enter\`,`,
    "   `ease-exit` with `duration-100`/`200`/`300`; animate transform and opacity only.",
    "6. Components: use the ones below. Need another? Add the shadcn/ui component to src/components/ui and keep it",
    "   on these tokens (no literal colours, 44px targets). Never style a raw element to look like a component.",
    "7. Do not edit `src/design/*`: it is generated. To change the look, change the seed and regenerate.",
    "",
    "## Colour roles",
    "",
    `${colourRoles.map((r) => `\`${r}\``).join(", ")}.`,
    "",
    "Scales for tints: `neutral-1` ... `neutral-12` (also primary, accent, danger, success, warning): 1-2 app",
    "backgrounds, 3-5 component backgrounds (normal, hover, pressed), 6-8 borders, 9-10 solid fills, 11-12 text.",
    "",
    "## Components",
    "",
    "| Component | File | Use |",
    "|---|---|---|",
    ...COMPONENTS.map(([n, f, u]) => `| ${n} | \`${f}\` | ${u} |`),
    "",
  ];
  if (houseRules.trim()) {
    lines.push(`## House rules${houseRulesVersion ? ` (v${houseRulesVersion})` : ""}`, "", houseRules.trim(), "");
  } else {
    lines.push("## House rules", "", "See AGENTS.md (the owner's house rules apply to every change).", "");
  }
  lines.push(
    "## Before you finish",
    "",
    "- Run `npm run check` (types and the colour lint) and fix what it reports.",
    "- Run `ui-check` when it is available and fix every finding it marks new.",
    "",
  );
  return lines.join("\n");
}
