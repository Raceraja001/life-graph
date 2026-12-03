// The colour lint: no colour literal (hex, rgb(), hsl(), oklch(), ...) and no Tailwind palette class
// (bg-blue-500, text-white) in the app's own source. Colours come only from the design kit in src/design/,
// which this lint skips (it is generated). life-graph runs the same rule on every change (no_raw_colors).
import { readdirSync, readFileSync, statSync } from "node:fs"
import { extname, join, relative } from "node:path"

const ROOT = new URL("..", import.meta.url).pathname
const SKIP = new Set(["node_modules", "dist", "design", ".git"])
const EXT = new Set([".ts", ".tsx", ".js", ".jsx", ".css", ".html"])
const PALETTE =
  "slate|gray|zinc|neutral|stone|red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose"
const UTIL =
  "bg|text|border|border-[trblxy]|ring|ring-offset|fill|stroke|from|via|to|outline|decoration|divide|placeholder|caret|accent|shadow|inset-shadow"
const PATTERNS = [
  ["hex", /(?<![&\w])#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b/],
  ["colour function", /\b(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch|color-mix)\(/],
  ["tailwind palette class", new RegExp(`\\b(?:${UTIL})-(?:(?:${PALETTE})-(?:50|[1-9]00|950)|white|black)\\b`)],
]
const COMMENT = /^\s*(\/\/|\/\*|\*|<!--)/

function* files(dir) {
  for (const name of readdirSync(dir)) {
    if (SKIP.has(name)) continue
    const path = join(dir, name)
    if (statSync(path).isDirectory()) yield* files(path)
    else if (EXT.has(extname(name))) yield path
  }
}

const findings = []
for (const path of [...files(join(ROOT, "src")), join(ROOT, "index.html")]) {
  readFileSync(path, "utf8").split("\n").forEach((line, i) => {
    if (COMMENT.test(line)) return
    for (const [kind, re] of PATTERNS) {
      if (re.test(line)) findings.push(`${relative(ROOT, path)}:${i + 1}: ${kind}: ${line.trim().slice(0, 120)}`)
    }
  })
}
if (findings.length) {
  console.error(`Colour lint: ${findings.length} literal colour(s). Use the design kit's tokens (bg-primary, text-muted-foreground, var(--border)):`)
  for (const f of findings) console.error(`  ${f}`)
  process.exit(1)
}
console.log("Colour lint: no literal colours.")
