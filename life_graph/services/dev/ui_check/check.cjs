// ui_geometry's in-container check (life_graph/services/dev/ui_geometry.py).
//
// Runs inside the verifier-ui image (docker/verifier-ui) with no network: the
// project's dev server is already listening on the container's loopback. It
// renders each route of the plan at each width and colour scheme, measures the
// rendered geometry and prints ONE line: `UI_CHECK_RESULT <json>`.
//
// Checks (docs: race-app docs/research/2026-12-01-ui-design-capability):
//   overflow     the page scrolls sideways (documentElement.scrollWidth > innerWidth)
//   offscreen    a visible element sticks out of the viewport, with no scroll container
//                between it and the page (fixed popovers included)
//   tap_target   an interactive element under 44px on a phone-width render
//   clipped_text text cut off by its box (scroll size > client size, overflow not visible),
//                except intended ellipses and line clamps
//   axe          axe-core serious/critical violations (axe-core, MPL-2.0, unmodified), plus
//                label-content-name-mismatch, which axe leaves off by default: a control whose
//                accessible name does not contain its visible label (race-app 2026-12-02 study:
//                the 5 label/name mismatches the agents missed)
//   console      console errors and uncaught page errors
//   design:<rule> design-quality rules ported from Impeccable (quality.cjs), only those the
//                plan's `quality.rules` names; capped per rule, their overflow is reported
//                apart (`design_dropped`), so it never makes the geometry checks inconclusive
//
// Loopback only: the browser starts with no proxy and resolver rules that resolve nothing
// but localhost, every browser context blocks service workers, and a route guard aborts any
// request (and WebSocket) whose host is not loopback -- the project's own dev server. The
// verifier runs with no network at all; the in-run `ui-check` (ui_check/cli.py) runs in the
// agent's container, whose only exit is the egress proxy, so there this guard is the line.
// Refused requests are counted in each render's `blocked` (hosts only, never full URLs).
//
// The plan (JSON in the file $UI_CHECK_PLAN_FILE, or in $UI_CHECK_PLAN) is built by ui_geometry.py from the project
// registry's ui_recipe, never from the worktree.
//
// Every finding carries `key`: its identity across the base commit and the change, which
// ui_geometry.py compares by key and count. The key is built from the check, the axe rule,
// the element's tag and role and its stable attributes (id, data-testid, name, type: only
// values without digits) and its nearest landmark -- never text, aria-label text, dates,
// classes or positions, which a change (or the clock) moves without the problem changing.
// `element` stays the human description. Both runs use the same caps; a render past them
// reports `dropped`, and ui_geometry.py then refuses to compare (fail-closed).
"use strict";

const quality = require("./quality.cjs");

const PHONE_MAX = 480;
const MIN_TAP = 44;
const MAX_FINDINGS_PER_RENDER = 400;
const MAX_AXE_NODES_PER_RULE = 100;
const NAV_TIMEOUT = 30000;
const STEP_TIMEOUT = 8000;
const MAX_ARIA_CHARS = 6000;
const MAX_SHOT_HEIGHT = 2400;
const LOOPBACK_HOSTS = new Set(["127.0.0.1", "localhost", "[::1]", "::1"]);
// Rules axe ships disabled that the check turns on (each stays an unmodified axe rule).
const EXTRA_AXE_RULES = { "label-content-name-mismatch": { enabled: true } };
// Chromium flags that keep the browser off every proxy and every name but localhost.
const LOOPBACK_ARGS = [
  "--no-proxy-server",
  "--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE localhost , EXCLUDE 127.0.0.1 , EXCLUDE [::1]",
  "--disable-background-networking",
  "--disable-component-update",
  "--disable-sync",
  "--no-pings",
];
let axeSource = null; // read in main(): requiring this file for its helpers needs no browser

/** Whether *url* goes to the container's own loopback (http/ws only): the dev server. */
function isLoopback(url) {
  let u;
  try { u = new URL(url); } catch { return false; }
  if (!["http:", "https:", "ws:", "wss:"].includes(u.protocol)) return false;
  return LOOPBACK_HOSTS.has(u.hostname);
}

/** The environment without proxy variables: nothing the browser starts may use the proxy. */
function noProxyEnv(env) {
  return Object.fromEntries(Object.entries(env || {}).filter(([k]) => !/_proxy$/i.test(k) && !/^all_proxy$/i.test(k)));
}

/** Install the loopback guard on a browser context; refused hosts go into *blocked*. */
async function guardContext(context, blocked) {
  const refuse = (url) => {
    let host = "?";
    try { host = new URL(url).host || url.slice(0, 40); } catch { host = String(url).slice(0, 40); }
    if (blocked.length < 50) blocked.push(host);
  };
  await context.route("**/*", (route) => {
    const url = route.request().url();
    if (isLoopback(url)) return route.continue();
    refuse(url);
    // The same error a request gets in the verifier's network-less container, so a
    // refused request reads the same in both (filtered from console findings below).
    return route.abort("internetdisconnected");
  });
  if (typeof context.routeWebSocket === "function") {
    await context.routeWebSocket((url) => !isLoopback(String(url)), (ws) => { refuse(ws.url()); ws.close(); });
  }
}

function emit(result) {
  process.stdout.write(`UI_CHECK_RESULT ${JSON.stringify(result)}\n`);
}

/** Runs in the page (installed as window.__lgStableKey): an element's stable identity. */
function stableKey(el) {
  if (!el || !el.tagName) return "?";
  const stable = (v) => typeof v === "string" && v.length > 0 && v.length <= 40 && /^[A-Za-z_-]+$/.test(v);
  const part = (e) => {
    let d = e.tagName.toLowerCase();
    for (const a of ["role", "id", "data-testid", "name", "type"]) {
      const v = e.getAttribute(a);
      if (stable(v)) d += `[${a}=${v}]`;
    }
    return d;
  };
  const landmarks = "header,nav,main,aside,footer,dialog,form,[role=dialog],[role=navigation],[role=main],[role=banner],[role=contentinfo],[role=complementary],[role=menu],[role=listbox],[role=tablist]";
  const ctx = el.parentElement && el.parentElement.closest ? el.parentElement.closest(landmarks) : null;
  return ctx ? `${part(ctx)} > ${part(el)}` : part(el);
}

/** A console message without its volatile parts (numbers, ports, ids, quoted values). */
function consoleKey(text) {
  return String(text).replace(/https?:\/\/[^\s)]+/g, "<url>").replace(/(["'`]).*?\1/g, "<str>")
    .replace(/[0-9a-f]{8,}/gi, "<id>").replace(/\d+/g, "#").replace(/\s+/g, " ").trim().slice(0, 160);
}

/** Runs in the page: every geometry finding for this render. */
function measure(opts) {
  const { phone, minTap, allow } = opts;
  const vw = window.innerWidth;
  const out = [];
  const allowed = (el) => allow.some((sel) => { try { return el.closest(sel); } catch { return false; } });
  const describe = (el) => {
    let d = el.tagName.toLowerCase();
    if (el.id) d += `#${el.id}`;
    const cls = typeof el.className === "string" ? el.className.trim().split(/\s+/).filter(Boolean) : [];
    if (cls.length) d += `.${cls.slice(0, 2).join(".")}`;
    const label = (el.getAttribute("aria-label") || el.innerText || el.getAttribute("title") || el.value || "")
      .replace(/\s+/g, " ").trim().slice(0, 40);
    return label ? `${d} "${label}"` : d;
  };
  const key = (check, el) => `${check}|${window.__lgStableKey(el)}`;
  const size = (r) => `${Math.round(r.width)}x${Math.round(r.height)}px`;
  const visible = (el, r) => {
    if (r.width < 1 || r.height < 1) return false;
    const s = getComputedStyle(el);
    if (s.visibility === "hidden" || s.display === "none" || Number(s.opacity) === 0) return false;
    // Visually-hidden helpers (sr-only): clipped to nothing on purpose.
    if (s.clip === "rect(0px, 0px, 0px, 0px)" || s.clipPath === "inset(50%)") return false;
    if (el.closest("[aria-hidden='true'],[hidden],[inert]")) return false;
    return true;
  };
  const scrollerBetween = (el) => {
    for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) {
      const s = getComputedStyle(p);
      if (/(auto|scroll|hidden|clip)/.test(s.overflowX)) return true;
    }
    return false;
  };
  const ownText = (el) =>
    [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim().length > 0);
  const interactive = "a[href],button,input:not([type=hidden]),select,textarea,summary,[role=button],[role=link],[role=tab],[role=menuitem],[role=checkbox],[role=switch],[role=radio]";

  if (document.documentElement.scrollWidth - vw > 1) {
    out.push({ check: "overflow", key: "overflow|html", element: "html", size: `${document.documentElement.scrollWidth}px wide in a ${vw}px viewport`,
      detail: `the page scrolls sideways by ${document.documentElement.scrollWidth - vw}px` });
  }

  const seen = new Set();
  for (const el of document.body.querySelectorAll("*")) {
    if (allowed(el)) continue;
    const r = el.getBoundingClientRect();
    if (!visible(el, r)) continue;
    const isInteractive = el.matches(interactive);

    // Off-screen: only elements the user should see (interactive or with own text).
    if ((isInteractive || ownText(el)) && (r.right > vw + 1 || r.left < -1) && !scrollerBetween(el)) {
      const parentOff = el.parentElement && seen.has(el.parentElement);
      if (!parentOff) {
        const side = r.left < -1 ? `${Math.round(-r.left)}px past the left edge` : `${Math.round(r.right - vw)}px past the right edge`;
        out.push({ check: "offscreen", key: key("offscreen", el), element: describe(el), size: size(r), detail: side });
      }
      seen.add(el);
    }

    // Tap targets on phones: the outermost interactive element, not inline links in prose.
    if (phone && isInteractive && !el.parentElement.closest(interactive)) {
      const s = getComputedStyle(el);
      const inlineLink = el.tagName === "A" && s.display === "inline" && el.parentElement && ownText(el.parentElement);
      const tinyInput = el.tagName === "INPUT" && /^(checkbox|radio)$/.test(el.type) && el.closest("label");
      if (!inlineLink && !tinyInput && (r.width < minTap || r.height < minTap)) {
        out.push({ check: "tap_target", key: key("tap_target", el), element: describe(el), size: size(r), detail: `under ${minTap}x${minTap}px on a phone` });
      }
    }

    // Clipped text: content larger than its box, cut by overflow, not an intended ellipsis.
    const s = getComputedStyle(el);
    // Per axis: a box that scrolls vertically and hides horizontally is cut only sideways.
    const cutX = /(hidden|clip)/.test(s.overflowX);
    const cutY = /(hidden|clip)/.test(s.overflowY);
    const intended = s.textOverflow === "ellipsis" || (s.webkitLineClamp && s.webkitLineClamp !== "none");
    if ((cutX || cutY) && !intended && el.textContent.trim()) {
      const dx = cutX ? el.scrollWidth - el.clientWidth : 0;
      const dy = cutY ? el.scrollHeight - el.clientHeight : 0;
      if (dx > 1 || dy > 2) {
        // The cut must hide text: this element's own text, or a text-bearing descendant
        // that reaches past the box (not a decorative child).
        const box = el.getBoundingClientRect();
        const hidesText = ownText(el) || [...el.querySelectorAll("*")].some((c) => {
          if (!ownText(c)) return false;
          const cr = c.getBoundingClientRect();
          return (cutY && cr.bottom > box.bottom + 2) || (cutX && cr.right > box.right + 1);
        });
        if (hidesText) {
          out.push({ check: "clipped_text", key: key("clipped_text", el), element: describe(el), size: size(r),
            detail: dy > 2 ? `text needs ${el.scrollHeight}px, box is ${el.clientHeight}px tall` : `text needs ${el.scrollWidth}px, box is ${el.clientWidth}px wide` });
        }
      }
    }
  }
  return out;
}

/** Runs in the page: headings and controls with their text and position, for the mockup
 * comparison (the same list ui_check/mockup.cjs takes from the approved mockup). */
function landmarks(max) {
  const sel = "h1,h2,h3,h4,[role=heading],button,[role=button],a[href],input:not([type=hidden]),select,textarea,[role=tab],[role=switch]";
  const out = [];
  for (const el of document.querySelectorAll(sel)) {
    const r = el.getBoundingClientRect();
    if (r.width < 1 || r.height < 1) continue;
    const s = getComputedStyle(el);
    if (s.visibility === "hidden" || s.display === "none") continue;
    const text = (el.getAttribute("aria-label") || el.innerText || el.getAttribute("placeholder") || "").replace(/\s+/g, " ").trim().slice(0, 60);
    if (!text) continue;
    const tag = el.tagName.toLowerCase();
    const role = el.getAttribute("role") || (/^h\d$/.test(tag) ? "heading" : tag === "a" ? "link" : tag);
    out.push({ role, text, y: Math.round(r.top + window.scrollY) });
    if (out.length >= max) break;
  }
  return out;
}

/** A full-page screenshot, cut at MAX_SHOT_HEIGHT (a mockup preview's shots). */
async function fullShot(page, width) {
  const full = await page.evaluate(() => document.documentElement.scrollHeight);
  const height = Math.min(Math.max(full, 1), MAX_SHOT_HEIGHT);
  return (await page.screenshot({ clip: { x: 0, y: 0, width, height }, fullPage: true })).toString("base64");
}

async function runSteps(page, steps) {
  for (const step of steps || []) {
    if (step.click) await page.locator(step.click).first().click({ timeout: STEP_TIMEOUT });
    else if (step.wait_for) await page.locator(step.wait_for).first().waitFor({ timeout: STEP_TIMEOUT });
    else if (step.press) await page.keyboard.press(step.press);
    else if (step.fill) await page.locator(step.fill).first().fill(String(step.value ?? ""), { timeout: STEP_TIMEOUT });
    if (step.wait) await page.waitForTimeout(Math.min(Number(step.wait) || 0, 5000));
  }
}

/**
 * Before measuring: the pointer on a spot that hovers nothing (a click step left it on a
 * row, whose hover style then moved findings between runs) and no focused control (a
 * focus ring or an open-on-focus popover). Focus inside an open dialog/menu stays: the
 * steps opened it to be measured.
 */
async function neutralize(page, width, height) {
  const point = await page.evaluate(({ w, h }) => {
    const hoverable = "a,button,input,select,textarea,summary,label,[role],[tabindex],tr,li,[onclick]";
    const spots = [[w - 2, h - 2], [2, h - 2], [Math.floor(w / 2), h - 2], [w - 2, 2], [2, 2]];
    const plain = spots.find(([x, y]) => {
      const e = document.elementFromPoint(x, y);
      return !e || e === document.body || e === document.documentElement;
    });
    return plain || spots.find(([x, y]) => {
      const e = document.elementFromPoint(x, y);
      return !e || !e.closest(hoverable);
    }) || spots[0];
  }, { w: width, h: height });
  await page.mouse.move(point[0], point[1]);
  await page.evaluate(() => {
    const a = document.activeElement;
    if (!a || a === document.body || a === document.documentElement) return;
    if (a.closest("dialog,[role=dialog],[role=alertdialog],[role=menu],[role=listbox]")) return;
    if (typeof a.blur === "function") a.blur();
  });
}

async function render(browser, plan, route, width, scheme) {
  const phone = width <= PHONE_MAX;
  const height = phone ? 844 : 900;
  const context = await browser.newContext({ viewport: { width, height }, colorScheme: scheme, deviceScaleFactor: 1, serviceWorkers: "block" });
  const blocked = [];
  await guardContext(context, blocked);
  const fill = (v) => String(v).replaceAll("{scheme}", scheme);
  const storage = Object.fromEntries(Object.entries(plan.local_storage || {}).map(([k, v]) => [k, fill(v)]));
  await context.addInitScript((pairs) => {
    for (const [k, v] of Object.entries(pairs)) localStorage.setItem(k, v);
  }, storage);
  if (plan.cookies && plan.cookies.length) {
    await context.addCookies(plan.cookies.map((c) => ({ url: plan.base_url, ...c, value: fill(c.value) })));
  }
  const page = await context.newPage();
  const errors = [];
  page.on("pageerror", (e) => errors.push(String(e && e.message ? e.message : e)));
  // The sandbox has no network on purpose: a request leaving the container fails there and
  // nowhere else, so that failure says nothing about the change.
  const offline = /net::ERR_(INTERNET_DISCONNECTED|NAME_NOT_RESOLVED|NETWORK_ACCESS_DENIED|ADDRESS_UNREACHABLE)/;
  page.on("console", (m) => { if (m.type() === "error" && !offline.test(m.text())) errors.push(m.text()); });
  const label = `${route.name} @ ${width}px ${scheme}`;
  const findings = [];
  let axeDropped = 0;
  let shot = null;
  let marks = null;
  let aria = null;
  const design = [];
  let designDropped = {};
  const qrules = (plan.quality && plan.quality.rules) || [];
  try {
    await page.goto(new URL(route.path || "/", plan.base_url).href, { waitUntil: "load", timeout: NAV_TIMEOUT });
    if (route.wait_for || plan.wait_for) await page.locator(route.wait_for || plan.wait_for).first().waitFor({ timeout: NAV_TIMEOUT });
    await page.addStyleTag({ content: "*,*::before,*::after{animation:none!important;transition:none!important;caret-color:transparent!important}" });
    await runSteps(page, route.steps);
    await neutralize(page, width, height);
    await page.waitForTimeout(plan.settle_ms ?? 500);
    if (plan.mode !== "shots") {
      await page.evaluate(`window.__lgStableKey = ${stableKey.toString()}`);
      const geo = await page.evaluate(measure, { phone, minTap: MIN_TAP, allow: plan.allow || [] });
      findings.push(...geo);
      if (qrules.length) {
        const q = await page.evaluate(quality.measureQuality, { rules: qrules, scale: plan.quality.scale || {}, allow: plan.allow || [] });
        design.push(...q.findings);
        designDropped = q.dropped || {};
      }
      await page.addScriptTag({ content: axeSource });
      const axe = await page.evaluate(async ([perRule, extraRules]) => {
        const res = await window.axe.run(document, { resultTypes: ["violations"], rules: extraRules });
        const find = (target) => {
          try {
            // A target inside a shadow root is a path of selectors; follow it.
            let root = document;
            let e = null;
            for (const sel of target) {
              e = root.querySelector(sel);
              if (!e) return null;
              root = e.shadowRoot || e;
            }
            return e;
          } catch { return null; }
        };
        return res.violations
          .filter((v) => v.impact === "serious" || v.impact === "critical")
          .flatMap((v) => v.nodes.slice(0, perRule).map((n) => {
            const e = find(n.target);
            const r = e ? e.getBoundingClientRect() : null;
            return {
              id: v.id, impact: v.impact, help: v.help, target: n.target.join(" "),
              key: `axe|${v.id}|${e ? window.__lgStableKey(e) : "?"}`,
              text: e ? (e.innerText || "").replace(/\s+/g, " ").trim().slice(0, 40) : "",
              size: r ? `${Math.round(r.width)}x${Math.round(r.height)}px` : "",
              summary: (n.failureSummary || "").split("\n").slice(1, 2).join(" ").trim(),
            };
          }))
          .concat(res.violations
            .filter((v) => (v.impact === "serious" || v.impact === "critical") && v.nodes.length > perRule)
            .map((v) => ({ dropped: v.nodes.length - perRule })));
      }, [MAX_AXE_NODES_PER_RULE, EXTRA_AXE_RULES]);
      for (const v of axe) {
        if (v.dropped) { axeDropped += v.dropped; continue; }
        findings.push({ check: "axe", key: v.key, element: v.text ? `${v.target} "${v.text}"` : v.target, size: v.size, detail: `${v.id} (${v.impact}): ${v.help}${v.summary ? ` — ${v.summary}` : ""}` });
      }
      for (const e of new Set(errors)) findings.push({ check: "console", key: `console|${consoleKey(e)}`, element: "console", size: "", detail: e.replace(/\s+/g, " ").slice(0, 300) });
    }
    if (plan.landmarks && phone) marks = await page.evaluate(landmarks, 200);
    // A scoped ARIA snapshot with boxes (ui-check --aria), once per route: the phone render
    // in the first scheme. Shows each control's accessible name next to its visible text.
    if (plan.aria && phone && scheme === (plan.schemes || ["dark"])[0]) {
      try {
        aria = (await page.locator(plan.aria).first().ariaSnapshot({ boxes: true, timeout: STEP_TIMEOUT })).slice(0, MAX_ARIA_CHARS);
      } catch (err) {
        aria = `(no ARIA snapshot: ${String(err && err.message ? err.message : err).split("\n")[0].slice(0, 200)})`;
      }
    }
    // A mockup preview (ui_mockup_preview.py) is shot at every width the plan names, full page
    // (capped); its plan sets shot_routes to [] so the phone-only shot below stays off.
    if (plan.shots && Array.isArray(plan.shot_widths) && plan.shot_widths.includes(width)) shot = await fullShot(page, width);
    if (plan.shots && phone && (!plan.shot_routes || plan.shot_routes.includes(route.name))) shot = (await page.screenshot({ fullPage: false })).toString("base64");
    // Last: tabbing moves focus and scroll. Keyboard focus is a desktop concern.
    if (plan.mode !== "shots" && !phone && qrules.includes("focus-not-visible")) {
      try {
        design.push(...await quality.focusPass(page));
      } catch { /* a page that navigates away on focus: no finding */ }
    }
  } catch (err) {
    findings.push({ check: "render", key: "render", element: route.path || "/", size: "", detail: `could not render: ${String(err && err.message ? err.message : err).split("\n")[0].slice(0, 300)}` });
  } finally {
    await context.close();
  }
  const where = { route: route.name, viewport: `${width}px ${scheme}` };
  const capped = findings.slice(0, MAX_FINDINGS_PER_RENDER).map((f) => ({ ...where, ...f })).concat(design.map((f) => ({ ...where, ...f })));
  return { label, route: route.name, width, scheme, findings: capped, dropped: axeDropped + Math.max(0, findings.length - MAX_FINDINGS_PER_RENDER), design_dropped: designDropped, shot, blocked, ...(aria !== null ? { aria } : {}), ...(marks ? { landmarks: marks } : {}) };
}

async function main() {
  let plan;
  try {
    const file = process.env.UI_CHECK_PLAN_FILE;
    plan = JSON.parse(file ? require("fs").readFileSync(file, "utf8") : process.env.UI_CHECK_PLAN || "{}");
  } catch (err) {
    emit({ ok: false, error: `bad plan: ${err}` });
    return;
  }
  const { chromium } = require("playwright-core");
  axeSource = require("fs").readFileSync(require.resolve("axe-core/axe.min.js"), "utf8");
  // chromiumSandbox off: the container is the sandbox (no capabilities, no network).
  const browser = await chromium.launch({ chromiumSandbox: false, args: ["--disable-dev-shm-usage", ...LOOPBACK_ARGS], env: noProxyEnv(process.env) });
  const renders = [];
  try {
    for (const route of plan.routes || []) {
      for (const width of plan.widths || [390, 1440]) {
        for (const scheme of plan.schemes || ["dark", "light"]) {
          const r = await render(browser, plan, route, width, scheme);
          renders.push(r);
        }
      }
    }
  } finally {
    await browser.close();
  }
  emit({ ok: true, renders });
}

if (require.main === module) {
  main().catch((err) => emit({ ok: false, error: String(err && err.stack ? err.stack : err).slice(0, 800) }));
} else {
  module.exports = { stableKey, consoleKey, isLoopback, noProxyEnv, LOOPBACK_ARGS, EXTRA_AXE_RULES };
}
