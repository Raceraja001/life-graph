// The skills benchmark's label-in-name counter (life-graph services/skills/graders.py).
// Counts WCAG 2.5.3 label-in-name offenders in <root>/apps/web/src/**/*.tsx with race-app's own
// scanner (scripts/label-in-name/scan.ts, staged beside this file from a pinned race-app commit),
// so the same checker grades every base commit. Prints one line: LG_LABEL_OFFENDERS=<n>.
import { readFileSync } from "node:fs";
import { join, relative } from "node:path";
import { Glob } from "bun";
import { scanSource } from "./label-in-name/scan";

const root = process.argv[2] ?? "/work";
const src = join(root, "apps/web/src");
let n = 0;
for (const f of new Glob("**/*.tsx").scanSync(src)) {
  if (f.endsWith(".test.tsx")) continue;
  const path = join(src, f);
  n += scanSource(relative(root, path), readFileSync(path, "utf8")).length;
}
console.log(`LG_LABEL_OFFENDERS=${n}`);
