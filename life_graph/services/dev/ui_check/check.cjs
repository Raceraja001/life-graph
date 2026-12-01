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
//   axe          axe-core serious/critical violations (axe-core, MPL-2.0, unmodified)
//   console      console errors and uncaught page errors
//
// The plan (JSON in the file $UI_CHECK_PLAN_FILE, or in $UI_CHECK_PLAN) is built by ui_geometry.py from the project
// registry's ui_recipe, never from the worktree.
"use strict";

const { chromium } = require("playwright-core");
const axeSource = require("fs").readFileSync(require.resolve("axe-core/axe.min.js"), "utf8");

const PHONE_MAX = 480;
const MIN_TAP = 44;
const MAX_FINDINGS_PER_RENDER = 25;
const NAV_TIMEOUT = 30000;
const STEP_TIMEOUT = 8000;

function emit(result) {
  process.stdout.write(`UI_CHECK_RESULT ${JSON.stringify(result)}\n`);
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
    out.push({ check: "overflow", element: "html", size: `${document.documentElement.scrollWidth}px wide in a ${vw}px viewport`,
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
        out.push({ check: "offscreen", element: describe(el), size: size(r), detail: side });
      }
      seen.add(el);
    }

    // Tap targets on phones: the outermost interactive element, not inline links in prose.
    if (phone && isInteractive && !el.parentElement.closest(interactive)) {
      const s = getComputedStyle(el);
      const inlineLink = el.tagName === "A" && s.display === "inline" && el.parentElement && ownText(el.parentElement);
      const tinyInput = el.tagName === "INPUT" && /^(checkbox|radio)$/.test(el.type) && el.closest("label");
      if (!inlineLink && !tinyInput && (r.width < minTap || r.height < minTap)) {
        out.push({ check: "tap_target", element: describe(el), size: size(r), detail: `under ${minTap}x${minTap}px on a phone` });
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
          out.push({ check: "clipped_text", element: describe(el), size: size(r),
            detail: dy > 2 ? `text needs ${el.scrollHeight}px, box is ${el.clientHeight}px tall` : `text needs ${el.scrollWidth}px, box is ${el.clientWidth}px wide` });
        }
      }
    }
  }
  return out;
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

async function render(browser, plan, route, width, scheme) {
  const phone = width <= PHONE_MAX;
  const height = phone ? 844 : 900;
  const context = await browser.newContext({ viewport: { width, height }, colorScheme: scheme, deviceScaleFactor: 1 });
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
  let shot = null;
  try {
    await page.goto(new URL(route.path || "/", plan.base_url).href, { waitUntil: "load", timeout: NAV_TIMEOUT });
    if (route.wait_for || plan.wait_for) await page.locator(route.wait_for || plan.wait_for).first().waitFor({ timeout: NAV_TIMEOUT });
    await page.addStyleTag({ content: "*,*::before,*::after{animation:none!important;transition:none!important;caret-color:transparent!important}" });
    await runSteps(page, route.steps);
    await page.waitForTimeout(plan.settle_ms ?? 500);
    if (plan.mode !== "shots") {
      const geo = await page.evaluate(measure, { phone, minTap: MIN_TAP, allow: plan.allow || [] });
      findings.push(...geo);
      await page.addScriptTag({ content: axeSource });
      const axe = await page.evaluate(async () => {
        const res = await window.axe.run(document, { resultTypes: ["violations"] });
        return res.violations
          .filter((v) => v.impact === "serious" || v.impact === "critical")
          .flatMap((v) => v.nodes.slice(0, 5).map((n) => ({ id: v.id, impact: v.impact, help: v.help, target: n.target.join(" "), el: (() => { try { const e = document.querySelector(n.target[0]); if (!e) return null; const r = e.getBoundingClientRect(); return { text: (e.innerText || "").replace(/\s+/g, " ").trim().slice(0, 40), size: `${Math.round(r.width)}x${Math.round(r.height)}px` }; } catch { return null; } })(), summary: (n.failureSummary || "").split("\n").slice(1, 2).join(" ").trim() })));
      });
      for (const v of axe) {
        findings.push({ check: "axe", element: v.el && v.el.text ? `${v.target} "${v.el.text}"` : v.target, size: v.el ? v.el.size : "", detail: `${v.id} (${v.impact}): ${v.help}${v.summary ? ` — ${v.summary}` : ""}` });
      }
      for (const e of new Set(errors)) findings.push({ check: "console", element: "console", size: "", detail: e.replace(/\s+/g, " ").slice(0, 300) });
    }
    if (plan.shots && phone && (!plan.shot_routes || plan.shot_routes.includes(route.name))) shot = (await page.screenshot({ fullPage: false })).toString("base64");
  } catch (err) {
    findings.push({ check: "render", element: route.path || "/", size: "", detail: `could not render: ${String(err && err.message ? err.message : err).split("\n")[0].slice(0, 300)}` });
  } finally {
    await context.close();
  }
  const capped = findings.slice(0, MAX_FINDINGS_PER_RENDER).map((f) => ({ route: route.name, viewport: `${width}px ${scheme}`, ...f }));
  return { label, route: route.name, width, scheme, findings: capped, dropped: Math.max(0, findings.length - capped.length), shot };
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
  // chromiumSandbox off: the container is the sandbox (no capabilities, no network).
  const browser = await chromium.launch({ chromiumSandbox: false, args: ["--disable-dev-shm-usage"] });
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

main().catch((err) => emit({ ok: false, error: String(err && err.stack ? err.stack : err).slice(0, 800) }));
