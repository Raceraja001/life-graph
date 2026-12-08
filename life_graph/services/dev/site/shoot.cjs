// Screenshots and plain checks of web pages, for the site flow (services/dev/site/shots.py).
//
// Runs in the verifier-ui image. Two uses, from the plan ($1, a JSON file):
//   - our own pages: the built folder is mounted read-only and served here, with no network;
//   - admired public sites: opened through the egress proxy, which refuses private addresses.
// Writes JPEGs to /out and prints one line: `SITE_SHOTS <json>`.
"use strict";

const fs = require("fs");
const http = require("http");
const path = require("path");
const { chromium } = require("playwright-core");

const TYPES = {
  ".html": "text/html; charset=utf-8", ".css": "text/css", ".js": "text/javascript",
  ".mjs": "text/javascript", ".json": "application/json", ".svg": "image/svg+xml",
  ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp",
  ".avif": "image/avif", ".gif": "image/gif", ".ico": "image/x-icon", ".woff2": "font/woff2",
  ".woff": "font/woff", ".ttf": "font/ttf", ".txt": "text/plain", ".xml": "application/xml",
};

/** The file a URL path names inside *root*, or null. */
function fileFor(root, url) {
  let rel;
  try {
    rel = decodeURIComponent(url.split(/[?#]/)[0]);
  } catch {
    return null;
  }
  const base = path.join(root, path.normalize(rel));
  if (base !== root && !base.startsWith(root + path.sep)) return null;
  for (const f of [base, path.join(base, "index.html"), `${base}.html`]) {
    if (fs.existsSync(f) && fs.statSync(f).isFile()) return f;
  }
  return null;
}

function serve(root) {
  const server = http.createServer((req, res) => {
    const file = fileFor(root, req.url);
    if (!file) return res.writeHead(404).end("not found");
    res.writeHead(200, { "content-type": TYPES[path.extname(file)] || "application/octet-stream" });
    fs.createReadStream(file).pipe(res);
  });
  return new Promise((ok) => server.listen(0, "127.0.0.1", () => ok(server)));
}

/** Runs in the page. */
function facts() {
  const doc = document.documentElement;
  const links = [...document.querySelectorAll("a[href]")].map((a) => a.href);
  const anchors = [...document.querySelectorAll('a[href^="#"]')]
    .map((a) => a.getAttribute("href").slice(1))
    .filter((id) => id && id !== "top" && !document.getElementById(decodeURIComponent(id)));
  const images = [...document.images].filter((i) => i.complete && !i.naturalWidth).map((i) => i.src);
  return {
    title: document.title, text: document.body.innerText.trim().length, height: doc.scrollHeight,
    overflow: Math.max(0, doc.scrollWidth - doc.clientWidth), links, anchors, images,
  };
}

async function shootPage(browser, plan, target, width, out) {
  const height = width < 600 ? 844 : 900;
  const context = await browser.newContext({
    viewport: { width, height }, deviceScaleFactor: 1, isMobile: width < 600, hasTouch: width < 600,
    colorScheme: "light", locale: "en-IN",
  });
  const page = await context.newPage();
  const result = { id: target.id, width, shots: [], errors: [], failed: [], bytes: 0 };
  page.on("pageerror", (e) => result.errors.push(String(e.message).slice(0, 200)));
  page.on("response", async (r) => {
    if (r.status() >= 400) result.failed.push(`${r.status()} ${r.url().slice(0, 200)}`);
    if (plan.root) result.bytes += (await r.body().catch(() => "")).length;
  });
  page.on("requestfailed", (r) => result.failed.push(`blocked ${r.url().slice(0, 200)}`));
  try {
    const res = await page.goto(target.url, { waitUntil: "load", timeout: 45000 });
    result.status = res ? res.status() : 0;
    await page.waitForTimeout(plan.root ? 800 : 4000);
    if (!plan.root) {
      // A cookie notice hides the page: refuse it, or else close it.
      for (const name of [/^(reject|decline|refuse|deny|no, |only necessary|necessary)/i, /^(accept|agree|allow|got it|ok$|close$)/i]) {
        const button = page.getByRole("button", { name }).first();
        if (await button.isVisible().catch(() => false)) {
          await button.click({ timeout: 2000 }).catch(() => {});
          await page.waitForTimeout(800);
          break;
        }
      }
    }
    // Scroll once from top to bottom, so content revealed or loaded on scroll is there.
    let total = await page.evaluate(() => document.documentElement.scrollHeight);
    for (let y = 0; y < Math.min(total, 15000); y += height * 0.7) {
      await page.evaluate((to) => window.scrollTo({ top: to, behavior: "instant" }), y);
      await page.waitForTimeout(150);
    }
    result.facts = await page.evaluate(facts);
    total = result.facts.height;
    const last = Math.max(0, total - height);
    const n = Math.max(1, Math.min(plan.positions, Math.ceil(total / height)));
    for (let i = 0; i < n; i++) {
      const y = n === 1 ? 0 : Math.round((last * i) / (n - 1));
      await page.evaluate((to) => window.scrollTo({ top: to, behavior: "instant" }), y);
      await page.waitForTimeout(700);
      const name = `${target.id}-${width}-${i + 1}.jpg`;
      await page.screenshot({ path: path.join(out, name), type: "jpeg", quality: 82 });
      result.shots.push(name);
    }
    if (plan.root && plan.axe) {
      await page.evaluate(() => window.scrollTo({ top: 0, behavior: "instant" }));
      // evaluate, not a script tag: a page's own content security policy would refuse the tag.
      await page.evaluate(fs.readFileSync(require.resolve("axe-core/axe.min.js"), "utf8"));
      result.axe = await page.evaluate(async () =>
        (await window.axe.run(document, { resultTypes: ["violations"] })).violations
          .filter((v) => ["serious", "critical"].includes(v.impact))
          .map((v) => `${v.help} (${v.nodes.length}): ${v.nodes[0].target.join(" ")}`.slice(0, 200)));
    }
  } catch (e) {
    result.error = String(e.message || e).slice(0, 300);
  }
  await context.close();
  return result;
}

async function main() {
  const plan = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
  const out = plan.out || "/out";
  const server = plan.root ? await serve(plan.root) : null;
  const origin = server ? `http://127.0.0.1:${server.address().port}` : "";
  const browser = await chromium.launch({
    args: ["--no-sandbox", "--disable-dev-shm-usage"],
    ...(plan.proxy ? { proxy: { server: plan.proxy } } : {}),
  });
  const pages = [];
  for (const t of plan.pages) {
    for (const width of plan.widths) {
      const target = { id: t.id, url: server ? origin + t.path : t.url };
      const r = await shootPage(browser, plan, target, width, out);
      if (r.facts) {
        const own = r.facts.links.filter((l) => server && l.startsWith(`${origin}/`));
        r.broken = [
          ...new Set(own.map((l) => l.slice(origin.length)).filter((p) => !fileFor(plan.root, p))),
          ...r.facts.anchors.map((a) => `#${a}`),
        ];
        r.facts.links = r.facts.links.length;
      }
      pages.push(r);
    }
  }
  await browser.close();
  if (server) server.close();
  process.stdout.write(`SITE_SHOTS ${JSON.stringify({ pages })}\n`);
}

main().catch((e) => {
  process.stderr.write(String(e.stack || e).slice(0, 1000));
  process.exit(1);
});
