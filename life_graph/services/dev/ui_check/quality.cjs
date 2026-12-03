// Design-quality rules for ui_geometry's check (check.cjs), measured on the rendered page.
//
// Ported from Impeccable, https://github.com/pbakaus/impeccable at commit 33b3a1724d
// (Copyright 2025 Paul Bakaus, Apache License 2.0; IMPECCABLE-LICENSE.txt and
// IMPECCABLE-NOTICE.md next to this file). The rule ids, their thresholds and the gist of
// each detection follow Impeccable's rule registry (crates/foundation/src/registry.rs) and
// its checks (crates/html/src/quality.rs, crates/core/src/browser/quality.rs,
// crates/core/src/browser/page_checks.rs, crates/core/src/checks/rules.rs,
// crates/detect/src/regex_matchers.rs). Nothing of Impeccable's is run: this is a small
// reimplementation in JavaScript.
//
// Changed from the original (Apache-2.0 section 4(b)): reimplemented in JavaScript against
// the live DOM; most of Impeccable's per-site exemptions (mockups, legal fine print, CJK,
// corpus decisions) are left out; spacing is read from computed padding and gaps rather
// than from source text; the design-system rules read a design-kit tokens.json scale (the
// plan's `scale`) instead of DESIGN.md; bounce-easing and the reduced-motion rule read the
// CSSOM because the check freezes motion before it measures; and three rules are
// life-graph's own (off-scale-spacing, focus-not-visible, motion-without-reduced-motion).
//
// Every finding is `{check: "design:<rule>", key, element, size, detail}` with the same
// stable key scheme as check.cjs (window.__lgStableKey), so ui_geometry compares them base
// against head like every other finding.
"use strict";

/** Runs in the page: the design-quality findings for this render. Self-contained. */
function measureQuality(opts) {
  const on = new Set(opts.rules || []);
  const scale = opts.scale || {};
  const allow = opts.allow || [];
  const perRule = opts.perRule || 60;
  const vw = window.innerWidth;
  const phone = vw <= 480;
  const out = [];
  const dropped = {};
  const counts = {};

  // ── helpers ──
  const allowed = (el) => allow.some((sel) => { try { return el.closest(sel); } catch { return false; } });
  const describe = (el) => {
    let d = el.tagName.toLowerCase();
    if (el.id) d += `#${el.id}`;
    const cls = typeof el.className === "string" ? el.className.trim().split(/\s+/).filter(Boolean) : [];
    if (cls.length) d += `.${cls.slice(0, 2).join(".")}`;
    const label = (el.getAttribute("aria-label") || el.innerText || el.getAttribute("title") || "")
      .replace(/\s+/g, " ").trim().slice(0, 40);
    return label ? `${d} "${label}"` : d;
  };
  const sizeOf = (el) => { const r = el.getBoundingClientRect(); return `${Math.round(r.width)}x${Math.round(r.height)}px`; };
  const add = (rule, el, detail) => {
    counts[rule] = (counts[rule] || 0) + 1;
    if (counts[rule] > perRule) { dropped[rule] = (dropped[rule] || 0) + 1; return; }
    out.push({
      check: `design:${rule}`,
      key: `design:${rule}|${el ? window.__lgStableKey(el) : "page"}`,
      element: el ? describe(el) : "page",
      size: el ? sizeOf(el) : "",
      detail,
    });
  };
  const px = (v) => { const n = parseFloat(v); return Number.isFinite(n) ? n : 0; };
  const round = (n, d = 2) => Math.round(n * 10 ** d) / 10 ** d;
  const visible = (el, s, r) => {
    if (r.width < 1 || r.height < 1) return false;
    if (s.visibility === "hidden" || s.display === "none" || Number(s.opacity) === 0) return false;
    if (s.clip === "rect(0px, 0px, 0px, 0px)" || s.clipPath === "inset(50%)") return false;
    if (el.closest("[aria-hidden='true'],[hidden],[inert]")) return false;
    return true;
  };
  const directText = (el) => [...el.childNodes].filter((n) => n.nodeType === 3).map((n) => n.textContent).join("").replace(/\s+/g, " ").trim();
  const allText = (el) => (el.textContent || "").replace(/\s+/g, " ").trim();
  const HEADING = /^H[1-6]$/;

  // Colours: any CSS colour (rgb, oklch, lab, color-mix...) through a 1x1 canvas.
  const ctx = document.createElement("canvas").getContext("2d", { willReadFrequently: true });
  const colourCache = new Map();
  const rgba = (css) => {
    if (!css) return null;
    if (colourCache.has(css)) return colourCache.get(css);
    let v = null;
    if (css === "transparent" || css === "rgba(0, 0, 0, 0)") v = [0, 0, 0, 0];
    else if (ctx) {
      ctx.clearRect(0, 0, 1, 1);
      ctx.fillStyle = "rgba(0,0,0,0)";
      ctx.fillStyle = css;
      ctx.fillRect(0, 0, 1, 1);
      const d = ctx.getImageData(0, 0, 1, 1).data;
      v = [d[0], d[1], d[2], d[3] / 255];
    }
    colourCache.set(css, v);
    return v;
  };
  const hsl = ([r, g, b]) => {
    r /= 255; g /= 255; b /= 255;
    const max = Math.max(r, g, b), min = Math.min(r, g, b), l = (max + min) / 2;
    const s = max === min ? 0 : (l > 0.5 ? (max - min) / (2 - max - min) : (max - min) / (max + min));
    return { s, l };
  };
  const lum = ([r, g, b]) => {
    const f = (c) => { c /= 255; return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; };
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b);
  };
  /** The solid colour painted under *el* (its own fill composited over its ancestors'). */
  const surface = (el, includeSelf = true) => {
    const layers = [];
    for (let e = includeSelf ? el : el.parentElement; e; e = e.parentElement) {
      const c = rgba(getComputedStyle(e).backgroundColor);
      if (c && c[3] > 0) { layers.push(c); if (c[3] >= 1) break; }
    }
    let base = [255, 255, 255];
    for (let i = layers.length - 1; i >= 0; i--) {
      const [r, g, b, a] = layers[i];
      base = [r * a + base[0] * (1 - a), g * a + base[1] * (1 - a), b * a + base[2] * (1 - a)];
    }
    return base;
  };
  const sameColour = (a, b) => Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1]) + Math.abs(a[2] - b[2]) < 6;
  /** Box-shadow layers: [{x, y, blur, spread, inset, colour}] (computed form: colour first). */
  const shadows = (v) => {
    if (!v || v === "none") return [];
    const parts = []; let depth = 0, cur = "";
    for (const ch of v) {
      if (ch === "(") depth++;
      if (ch === ")") depth--;
      if (ch === "," && depth === 0) { parts.push(cur); cur = ""; } else cur += ch;
    }
    parts.push(cur);
    return parts.map((p) => {
      const colour = (p.match(/(rgba?|oklch|oklab|lab|lch|hsla?|color)\([^)]*\)|#[0-9a-f]{3,8}\b/i) || ["rgb(0,0,0)"])[0];
      const nums = p.replace(colour, "").match(/-?[\d.]+px|\b0\b/g) || [];
      const [x, y, blur, spread] = nums.map(px).concat([0, 0, 0, 0]);
      return { x, y, blur, spread, inset: /\binset\b/.test(p), colour: rgba(colour) || [0, 0, 0, 1] };
    });
  };
  const castsShadow = (s) => shadows(s.boxShadow).some((l) => !l.inset && l.colour[3] >= 0.05 && (l.x || l.y || l.blur || l.spread));
  const SIDES = ["Top", "Right", "Bottom", "Left"];
  const borderShows = (s, side) => {
    const w = px(s[`border${side}Width`]);
    const st = s[`border${side}Style`];
    const c = rgba(s[`border${side}Color`]);
    return w >= 0.5 && st !== "none" && st !== "hidden" && c && c[3] > 0.05;
  };
  const rounded = (s) => ["borderTopLeftRadius", "borderTopRightRadius", "borderBottomRightRadius", "borderBottomLeftRadius"].some((k) => px(s[k]) > 0);
  /** Text line boxes of *el*'s content: [{left, right, top, bottom}], fragments of one line merged. */
  const lines = (el) => {
    const range = document.createRange();
    range.selectNodeContents(el);
    const rects = [...range.getClientRects()].filter((r) => r.width > 0 && r.height > 0).sort((a, b) => a.top - b.top);
    const merged = [];
    for (const r of rects) {
      const mid = (r.top + r.bottom) / 2;
      const last = merged[merged.length - 1];
      if (last && mid >= last.top && mid <= last.bottom) {
        last.left = Math.min(last.left, r.left); last.right = Math.max(last.right, r.right);
      } else merged.push({ left: r.left, right: r.right, top: r.top, bottom: r.bottom });
    }
    return merged;
  };
  const onlyInline = (el) => [...el.querySelectorAll("*")].every((c) => /^inline/.test(getComputedStyle(c).display) || getComputedStyle(c).display === "none");
  const onScale = (v, list, tol = 0.5) => list.some((t) => Math.abs(t - v) <= tol);
  const fmt = (n) => `${round(n, 1)}px`;

  const INTERACTIVE = "a[href],button,input:not([type=hidden]),select,textarea,summary,[role=button],[role=link],[role=tab],[role=menuitem],[role=checkbox],[role=switch],[role=radio],[role=option]";
  const TINY_UI_CONTEXT = "button,a,label,summary,pre,[role=button],[role=link],[role=tab],[role=menuitem],[role=option],nav,footer,[class*=badge i],[class*=caption i],[class*=chip i],[class*=code i],[class*=label i],[class*=meta i],[class*=pill i],[class*=tag i]";
  const EXEMPT_CONTEXT = "pre,code,kbd,samp,var,svg,[class*=terminal i],[class*=console i],[class*=code i],[class*=editor i],[class*=syntax i],[class*=diff i]";
  const FURNITURE = "nav,[role=navigation],td,th,[role=gridcell],[role=cell],caption,figcaption,dt,dd,footer";
  const SAFE_TAGS = new Set(["BLOCKQUOTE", "NAV", "A", "INPUT", "TEXTAREA", "SELECT", "PRE", "CODE", "SPAN", "TH", "TD", "TR", "LI", "LABEL", "BUTTON", "HR", "HTML", "HEAD", "BODY", "IMG", "SVG", "VIDEO", "CANVAS", "PICTURE"]);
  const POPUP_ROLE = /\b(menu|listbox|tablist|radiogroup|toolbar|tooltip)\b/;

  const els = [];
  for (const el of document.body.querySelectorAll("*")) {
    if (el.closest("svg") && el.tagName.toLowerCase() !== "svg") continue;
    if (allowed(el)) continue;
    const s = getComputedStyle(el);
    const r = el.getBoundingClientRect();
    if (!visible(el, s, r)) continue;
    els.push({ el, s, r });
  }
  const styleOf = new Map(els.map((x) => [x.el, x]));

  // Card-like: rounded or shadowed, with an edge on 3+ sides or a fill of its own (page_checks.rs#is_card_like_dom).
  const cardCache = new Map();
  const cardLike = (el) => {
    if (cardCache.has(el)) return cardCache.get(el);
    let v = false;
    const s = (styleOf.get(el) || {}).s || getComputedStyle(el);
    if (!SAFE_TAGS.has(el.tagName) && (castsShadow(s) || rounded(s))) {
      const edges = SIDES.filter((side) => borderShows(s, side)).length + (castsShadow(s) ? 4 : 0);
      const own = rgba(s.backgroundColor);
      const fill = own && own[3] > 0.05 && !sameColour(surface(el), surface(el, false));
      v = edges >= 3 || fill;
    }
    cardCache.set(el, v);
    return v;
  };
  const docHeight = Math.max(document.documentElement.scrollHeight, document.documentElement.getBoundingClientRect().height);
  const pageFrame = (el) => { const r = el.getBoundingClientRect(); return r.left <= 1 && r.width >= vw - 1 && r.height >= docHeight * 0.75; };

  const typeSamples = [];
  const spacing = [];

  for (const { el, s, r } of els) {
    const tag = el.tagName;
    const fs = px(s.fontSize);
    const own = directText(el);
    const text = allText(el);
    const isHeading = HEADING.test(tag);
    const hasOwn = own.length > 10;

    // --- Type scale samples (flat-type-hierarchy) ---
    if (on.has("flat-type-hierarchy") && /^(H[1-6]|P|LI|TD|TH|DD|BLOCKQUOTE|FIGCAPTION)$/.test(tag) && text.length > 0 && fs >= 8 && fs < 200) {
      typeSamples.push({ role: isHeading ? tag.toLowerCase() : "body", size: round(fs, 1), weight: Number(s.fontWeight) || 400 });
    }

    // --- tight-leading: line-height under 1.3x on multi-line body text under 24px ---
    if (on.has("tight-leading") && hasOwn && text.length > 50 && !isHeading && fs > 0 && fs < 24 && s.lineHeight !== "normal") {
      const ratio = px(s.lineHeight) / fs;
      const caps = s.textTransform === "uppercase" && ratio >= 1 && text.length < 80;
      const code = el.closest("pre") || /mono/i.test(s.fontFamily);
      if (ratio > 0 && round(ratio) < 1.3 && !caps && !code && lines(el).length >= 2) {
        add("tight-leading", el, `line-height ${round(ratio)}x at ${fmt(fs)} (need >= 1.3)`);
      }
    }

    // --- tiny-text: body text under 12px ---
    if (on.has("tiny-text") && hasOwn && text.length > 20 && fs > 0 && fs < 12
      && !/^(SUB|SUP|CODE|KBD|SAMP|VAR|CAPTION|FIGCAPTION)$/.test(tag)
      && !el.closest(TINY_UI_CONTEXT) && s.textTransform !== "uppercase") {
      add("tiny-text", el, `${fmt(fs)} body text (use at least 14px; 16px is ideal)`);
    }

    // --- undersized-ui-text: functional text under 11px (10px for <small> print) ---
    if (on.has("undersized-ui-text") && own.length >= 2 && fs > 0 && fs < 11 && !/^(SUB|SUP|OPTION)$/.test(tag)
      && !el.closest("sub,sup") && !el.closest(EXEMPT_CONTEXT)) {
      const interactive = !!el.closest(INTERACTIVE);
      const floor = !interactive && el.closest("small") ? 10 : 11;
      if (fs + 0.1 < floor && (interactive || el.closest(FURNITURE) || own.length <= 20)) {
        add("undersized-ui-text", el, `${fmt(fs)} functional text "${own.slice(0, 40)}" (below ${floor}px)`);
      }
    }

    // --- all-caps-body: uppercase on 80+ characters of own text ---
    if (on.has("all-caps-body") && !isHeading && s.textTransform === "uppercase" && own.length >= 80) {
      add("all-caps-body", el, `text-transform: uppercase on ${own.length} chars of body text`);
    }

    // --- wide-tracking / extreme-negative-tracking ---
    if (hasOwn && text.length > 20 && fs > 0 && s.letterSpacing !== "normal") {
      const em = px(s.letterSpacing) / fs;
      const capsLabel = s.textTransform === "uppercase" || text.length <= 40
        || (text.length < 80 && /[A-Z]/.test(text) && text === text.toUpperCase());
      if (on.has("wide-tracking") && em > 0.05 && !capsLabel) {
        add("wide-tracking", el, `letter-spacing: ${round(em)}em on body text (keep it under 0.05em)`);
      }
      if (on.has("extreme-negative-tracking") && em < (fs >= 40 ? -0.09 : -0.07)) {
        add("extreme-negative-tracking", el, `letter-spacing: ${round(em)}em at ${fmt(fs)}`);
      }
    }

    // --- justified-text: justify without hyphens in a narrow column ---
    if (on.has("justified-text") && hasOwn && s.textAlign === "justify" && fs > 0 && s.hyphens !== "auto") {
      const perLine = r.width / (fs * 0.5);
      if (perLine <= 45 && own.length > perLine) {
        add("justified-text", el, `text-align: justify without hyphens: auto in a ~${Math.round(perLine)}-character column`);
      }
    }

    // --- line-length: 2+ rendered lines past ~85 characters ---
    if (on.has("line-length") && /^(P|LI|BLOCKQUOTE|DD|FIGCAPTION|DIV|SPAN|TD)$/.test(tag) && text.length > 80
      && (hasOwn || /^(P|LI|BLOCKQUOTE|DD)$/.test(tag)) && onlyInline(el)) {
      const ls = lines(el);
      const total = ls.reduce((a, l) => a + (l.right - l.left), 0);
      if (ls.length >= 2 && total > 0) {
        const chars = (l) => (text.length * (l.right - l.left)) / total;
        const long = ls.filter((l) => chars(l) > 85);
        if (long.length >= 2) {
          add("line-length", el, `~${Math.round(Math.max(...ls.map(chars)))} chars on ${long.length} of ${ls.length} lines (aim for under 80)`);
        }
      }
    }

    // --- body-text-viewport-edge: a paragraph within 12px (phone) / 16px of the window edge ---
    if (on.has("body-text-viewport-edge") && /^(P|LI)$/.test(tag) && text.length > 40 && r.width > vw / 2
      && !el.closest("nav,[role=navigation],header,dialog,[role=dialog]") && !/(absolute|fixed)/.test(s.position)) {
      const ls = lines(el);
      if (ls.length) {
        const floor = phone ? 12 : 16;
        const left = Math.min(...ls.map((l) => l.left));
        const right = Math.max(...ls.map((l) => l.right));
        const lc = left >= 0 && left < floor;
        const rc = right <= vw && right > vw - floor;
        if (lc || rc) {
          const where = [lc ? `left ${Math.round(left)}px` : "", rc ? `right ${Math.round(vw - right)}px` : ""].filter(Boolean).join(" / ");
          add("body-text-viewport-edge", el, `body text runs to the window edge (${where}; keep ${floor}px)`);
        }
      }
    }

    // --- cramped-padding: text flush against a visible border or fill ---
    if (on.has("cramped-padding") && hasOwn && !/^inline/.test(s.display) && !/^(INPUT|TEXTAREA|SELECT|CODE|PRE|TD|TH|TR|TABLE)$/.test(tag)) {
      const own2 = rgba(s.backgroundColor);
      const fill = own2 && own2[3] > 0.05 && !sameColour(surface(el), surface(el, false));
      const flush = [];
      const ls = lines(el);
      if (ls.length) {
        const tl = { left: Math.min(...ls.map((l) => l.left)), right: Math.max(...ls.map((l) => l.right)), top: Math.min(...ls.map((l) => l.top)), bottom: Math.max(...ls.map((l) => l.bottom)) };
        const inner = { Top: tl.top - r.top, Right: r.right - tl.right, Bottom: r.bottom - tl.bottom, Left: tl.left - r.left };
        // Above and below, the line box carries half the leading: glyphs sit that far in.
        const lh = s.lineHeight === "normal" ? fs * 1.2 : px(s.lineHeight);
        const halfLeading = Math.max(0, (lh - fs) / 2);
        for (const side of SIDES) {
          if (!(fill || borderShows(s, side))) continue;
          const gap = inner[side] - px(s[`border${side}Width`]) + (side === "Top" || side === "Bottom" ? halfLeading : 0);
          if (px(s[`padding${side}`]) <= 2 && gap <= 2) flush.push(side.toLowerCase());
        }
      }
      if (flush.length) add("cramped-padding", el, `text flush against its ${fill ? "fill" : "border"} on the ${flush.join("/")} (no inset)`);
    }

    // --- nested-cards: a card (border or shadow) inside another card ---
    if (on.has("nested-cards") && cardLike(el) && !/(absolute|fixed)/.test(s.position) && !POPUP_ROLE.test(el.getAttribute("role") || "")
      && !el.closest("dialog,[role=dialog],[role=alertdialog]") && text.length >= 10 && r.width >= 50 && r.height >= 30
      && (castsShadow(s) || SIDES.some((side) => borderShows(s, side))) && !/^(inline|contents)$/.test(s.display)
      && !(lines(el).length <= 1 && r.height < 48)) {
      for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) {
        if (!cardLike(p) || pageFrame(p)) continue;
        const pr = p.getBoundingClientRect();
        const sharesEdges = Math.abs(pr.left - r.left) <= 1 && Math.abs(pr.right - r.right) <= 1;
        if (!sharesEdges && !POPUP_ROLE.test(p.getAttribute("role") || "")) {
          el.__lgNested = true;
          break;
        }
        break;
      }
    }

    // --- side-tab / border-accent-on-rounded: one thick coloured edge ---
    if ((on.has("side-tab") || on.has("border-accent-on-rounded")) && !SAFE_TAGS.has(tag) && !el.closest("[role=tablist],[role=tab],[role=status],[role=alert]")) {
      const w = SIDES.map((side) => (s[`border${side}Style`] === "none" ? 0 : px(s[`border${side}Width`])));
      for (let i = 0; i < 4; i++) {
        const c = rgba(s[`border${SIDES[i]}Color`]);
        if (w[i] < 2 || !c || c[3] < 0.3 || hsl(c).s < 0.25) continue;
        const others = Math.max(...w.filter((_, j) => j !== i));
        if (!(others <= 1 || w[i] >= others * 2)) continue;
        const radius = rounded(s);
        if (i % 2 === 1 && (radius || w[i] >= 3)) {
          if (on.has("side-tab")) add("side-tab", el, `border-${SIDES[i].toLowerCase()}: ${w[i]}px accent bar${radius ? " on a rounded box" : ""}`);
        } else if (i % 2 === 0 && radius && on.has("border-accent-on-rounded")) {
          add("border-accent-on-rounded", el, `border-${SIDES[i].toLowerCase()}: ${w[i]}px accent on a rounded box`);
        }
      }
    }

    // --- gradient-text ---
    if (on.has("gradient-text") && text.length > 0 && /gradient/.test(s.backgroundImage)
      && (s.backgroundClip === "text" || s.webkitBackgroundClip === "text")) {
      add("gradient-text", el, "background-clip: text over a gradient (use a solid colour)");
    }

    // --- dark-glow / hard-offset-shadow ---
    if (on.has("dark-glow") || on.has("hard-offset-shadow")) {
      const dark = lum(surface(el, false)) < 0.1;
      const layers = [...shadows(s.boxShadow), ...shadows(s.textShadow)].filter((l) => !l.inset && l.colour[3] >= 0.15);
      const glow = layers.find((l) => l.blur >= 4 && hsl(l.colour).s >= 0.4 && hsl(l.colour).l > 0.15 && hsl(l.colour).l < 0.9
        && ((l.x === 0 && l.y === 0) || dark));
      if (glow && on.has("dark-glow")) add("dark-glow", el, `coloured glow shadow (blur ${glow.blur}px)${dark ? " on a dark surface" : ""}`);
      const hard = shadows(s.boxShadow).find((l) => !l.inset && l.colour[3] >= 0.3 && l.blur <= 1 && Math.hypot(l.x, l.y) >= 4);
      if (hard && on.has("hard-offset-shadow")) add("hard-offset-shadow", el, `unblurred shadow offset ${l2(hard)} (intended neobrutalism?)`);
    }

    // --- repeating-stripes-gradient ---
    if (on.has("repeating-stripes-gradient") && /repeating-(linear|radial)-gradient/.test(s.backgroundImage) && r.width >= 50 && r.height >= 30) {
      add("repeating-stripes-gradient", el, "repeating-gradient stripes as surface decoration");
    }

    // --- gray-on-color: neutral grey text on a saturated fill ---
    if (on.has("gray-on-color") && own.length > 3) {
      const c = rgba(s.color);
      const bg = surface(el);
      if (c && c[3] > 0.5) {
        const t = hsl(c), b = hsl(bg);
        if (t.s < 0.1 && t.l > 0.25 && t.l < 0.75 && b.s > 0.35 && b.l > 0.15 && b.l < 0.85) {
          add("gray-on-color", el, "grey text on a coloured background (use a shade of the background or near-white)");
        }
      }
    }

    // --- broken-image ---
    if (on.has("broken-image") && tag === "IMG") {
      const src = (el.getAttribute("src") || "").trim();
      if (!src || src === "#" || (el.complete && el.naturalWidth === 0)) add("broken-image", el, src ? "the image did not load" : "an <img> with no src");
    }

    // --- spacing samples (monotonous-spacing, off-scale-spacing) ---
    const vals = SIDES.map((side) => px(s[`padding${side}`]));
    if (/(flex|grid)/.test(s.display)) vals.push(px(s.rowGap), px(s.columnGap));
    const nonzero = vals.filter((v) => v > 0);
    spacing.push(...nonzero);
    if (on.has("off-scale-spacing") && scale.space && scale.space.length) {
      const off = [...new Set(nonzero.filter((v) => v > 2 && !onScale(v, scale.space)).map((v) => round(v, 1)))];
      if (off.length) add("off-scale-spacing", el, `padding/gap ${off.map(fmt).join(", ")} off the kit's spacing scale (${scale.space.map(fmt).join(", ")})`);
    }

    // --- design-system-radius / design-system-font-size / design-system-font ---
    if (on.has("design-system-radius") && scale.radius && scale.radius.length) {
      const radii = ["borderTopLeftRadius", "borderTopRightRadius", "borderBottomRightRadius", "borderBottomLeftRadius"].map((k) => px(s[k]));
      const pill = Math.min(r.width, r.height) / 2;
      const off = [...new Set(radii.filter((v) => v > 0 && v < pill - 0.5 && !onScale(v, scale.radius)).map((v) => round(v, 1)))];
      if (off.length) add("design-system-radius", el, `border-radius ${off.map(fmt).join(", ")} off the kit's radius scale (${scale.radius.map(fmt).join(", ")})`);
    }
    if (own.length > 0 && !el.closest(EXEMPT_CONTEXT)) {
      if (on.has("design-system-font-size") && scale.font_size && scale.font_size.length && !onScale(fs, scale.font_size)) {
        add("design-system-font-size", el, `font-size ${fmt(fs)} off the kit's type ramp (${scale.font_size.map(fmt).join(", ")})`);
      }
      if (on.has("design-system-font") && scale.font_family && scale.font_family.length) {
        const first = (s.fontFamily.split(",")[0] || "").replace(/["']/g, "").trim().toLowerCase();
        const generic = /^(serif|sans-serif|monospace|system-ui|ui-sans-serif|ui-serif|ui-monospace|-apple-system|cursive|emoji)$/.test(first);
        if (first && !generic && !scale.font_family.some((f) => f.toLowerCase() === first)) {
          add("design-system-font", el, `font "${first}" is not one of the kit's fonts (${scale.font_family.join(", ")})`);
        }
      }
    }
  }
  function l2(l) { return `${l.x}px ${l.y}px`; }

  // nested-cards: report the innermost card of each nest.
  if (on.has("nested-cards")) {
    const nested = els.map((x) => x.el).filter((el) => el.__lgNested);
    for (const el of nested) {
      if (!nested.some((o) => o !== el && el.contains(o))) add("nested-cards", el, "a card inside a card (flatten: use spacing, type and dividers)");
      delete el.__lgNested;
    }
  }

  // --- skipped-heading: h2 then h4 ---
  if (on.has("skipped-heading")) {
    let prev = 0, prevText = "";
    for (const h of document.querySelectorAll("h1,h2,h3,h4,h5,h6")) {
      const x = styleOf.get(h);
      if (!x) continue;
      const level = Number(h.tagName[1]);
      const t = allText(h).slice(0, 40);
      if (prev && level > prev + 1 && !h.closest("footer,[role=contentinfo]")) {
        add("skipped-heading", h, `<h${prev}> "${prevText}" followed by <h${level}> (missing h${prev + 1})`);
      }
      prev = level; prevText = t;
    }
  }

  // --- heading-rhythm: headings sit closer to the block above than to their own content ---
  if (on.has("heading-rhythm")) {
    const flow = (e) => { const x = styleOf.get(e); return x && !/(absolute|fixed|sticky)/.test(x.s.position) ? x : null; };
    let measured = 0, crowded = 0, first = null;
    for (const h of document.querySelectorAll("h1,h2,h3,h4,h5,h6")) {
      const hx = flow(h);
      if (!hx) continue;
      let prev = h.previousElementSibling; while (prev && !flow(prev)) prev = prev.previousElementSibling;
      let next = h.nextElementSibling; while (next && !flow(next)) next = next.nextElementSibling;
      if (!prev || !next) continue;
      const above = hx.r.top - prev.getBoundingClientRect().bottom;
      const below = next.getBoundingClientRect().top - hx.r.bottom;
      if (above < 0 || below < 0 || Math.abs(next.getBoundingClientRect().left - hx.r.left) > 200) continue;
      measured++;
      if (above <= below && below > 0) { crowded++; first = first || h; }
    }
    if (measured >= 2 && crowded / measured >= 0.5) {
      add("heading-rhythm", null, `${crowded} of ${measured} headings sit as close to the block above as to their own content (e.g. ${first ? describe(first) : "?"})`);
    }
  }

  // --- flat-type-hierarchy: no step of 1.25x between the dominant role sizes ---
  if (on.has("flat-type-hierarchy")) {
    const byRole = new Map();
    for (const t of typeSamples) { if (!byRole.has(t.role)) byRole.set(t.role, []); byRole.get(t.role).push(t.size); }
    const roles = [];
    for (const [role, sizes] of byRole) {
      const c = new Map(); for (const v of sizes) c.set(v, (c.get(v) || 0) + 1);
      const ranked = [...c].sort((a, b) => b[1] - a[1] || a[0] - b[0]);
      if (ranked.length > 1 && ranked[0][1] === ranked[1][1]) {
        if (role !== "h1") continue;
        roles.push([role, Math.max(...ranked.filter((x) => x[1] === ranked[0][1]).map((x) => x[0]))]);
      } else roles.push([role, ranked[0][0]]);
    }
    const h1 = roles.find((x) => x[0] === "h1"), body = roles.find((x) => x[0] === "body");
    if (roles.length >= 3 && !(h1 && body && h1[1] < body[1])) {
      const ladder = roles.map((x) => x[1]).sort((a, b) => a - b);
      let step = 1; for (let i = 1; i < ladder.length; i++) step = Math.max(step, ladder[i] / ladder[i - 1]);
      if (step < 1.25) {
        add("flat-type-hierarchy", null, `role sizes ${roles.sort((a, b) => b[1] - a[1]).map(([k, v]) => `${k} ${v}px`).join(", ")}: largest step ${round(step)}:1 (want at least one 1.25:1 step)`);
      }
    }
  }

  // --- monotonous-spacing: one spacing value is most of all of them ---
  if (on.has("monotonous-spacing")) {
    const rounded4 = spacing.filter((v) => v < 200).map((v) => Math.round(v / 4) * 4).filter((v) => v > 0);
    if (rounded4.length >= 10) {
      const c = new Map(); for (const v of rounded4) c.set(v, (c.get(v) || 0) + 1);
      const [dom, n] = [...c].sort((a, b) => b[1] - a[1])[0];
      if (n / rounded4.length > 0.6 && c.size <= 3) {
        add("monotonous-spacing", null, `~${dom}px is ${n} of ${rounded4.length} paddings and gaps (${Math.round((100 * n) / rounded4.length)}%): no rhythm`);
      }
    }
  }

  // --- bounce-easing / motion-without-reduced-motion: from the CSSOM (motion is frozen) ---
  if (on.has("bounce-easing") || on.has("motion-without-reduced-motion")) {
    let reducedQuery = false;
    const animated = [];
    const bouncy = [];
    const walk = (rules, inReduced) => {
      for (const rule of rules) {
        const cond = rule.conditionText || (rule.media && rule.media.mediaText) || "";
        const reduced = inReduced || /prefers-reduced-motion/.test(cond);
        if (/prefers-reduced-motion/.test(cond)) reducedQuery = true;
        if (rule.style && rule.selectorText) {
          const st = rule.style;
          const name = st.animationName;
          const timing = `${st.animationTimingFunction || ""} ${st.transitionTimingFunction || ""}`;
          const bounce = (name && /bounce|elastic|wobble|jello|rubber/i.test(name))
            || [...timing.matchAll(/cubic-bezier\(([^)]*)\)/g)].some((m) => {
              const [, y1, , y2] = m[1].split(",").map(Number);
              return y1 < -0.1 || y1 > 1.1 || y2 < -0.1 || y2 > 1.1;
            });
          const anim = name && name !== "none" && !reduced;
          if (anim || bounce) {
            let el = null;
            try { el = document.querySelector(rule.selectorText); } catch { el = null; }
            if (el && styleOf.has(el)) {
              if (anim) animated.push(el);
              if (bounce) bouncy.push([el, name && name !== "none" ? `animation: ${name}` : timing.trim()]);
            }
          }
        }
        if (rule.cssRules) walk(rule.cssRules, reduced);
      }
    };
    for (const sheet of document.styleSheets) {
      let rules = null;
      try { rules = sheet.cssRules; } catch { rules = null; }
      if (rules) walk(rules, false);
    }
    if (on.has("bounce-easing")) {
      const seen = new Set();
      for (const [el, what] of bouncy) { if (!seen.has(el)) { seen.add(el); add("bounce-easing", el, `bounce/elastic easing (${what.slice(0, 80)}); use an ease-out curve`); } }
    }
    if (on.has("motion-without-reduced-motion") && animated.length && !reducedQuery) {
      add("motion-without-reduced-motion", null, `${animated.length} animated element(s) (e.g. ${describe(animated[0])}) and no prefers-reduced-motion rule anywhere`);
    }
  }

  return { findings: out, dropped };
}

/** Runs in the page: a signature of how every focusable element looks unfocused. */
function recordUnfocused() {
  const sel = "a[href],button,input:not([type=hidden]),select,textarea,summary,[tabindex]:not([tabindex='-1'])";
  const sig = (e) => {
    if (!e) return "";
    const s = getComputedStyle(e);
    return [s.outlineStyle, s.outlineWidth, s.outlineColor, s.boxShadow, s.borderColor, s.borderWidth, s.backgroundColor, s.color, s.textDecorationLine].join("|");
  };
  window.__lgFocusSig = sig;
  window.__lgUnfocused = new Map();
  for (const e of document.querySelectorAll(sel)) {
    window.__lgUnfocused.set(e, [sig(e), sig(e.parentElement), sig(e.parentElement && e.parentElement.parentElement)]);
  }
}

/** Runs in the page after a Tab press: the focused element when its focus shows nothing. */
function focusedInvisibly() {
  const a = document.activeElement;
  if (!a || a === document.body || a === document.documentElement || a.tagName === "IFRAME") return { done: !a || a === document.body };
  const before = window.__lgUnfocused && window.__lgUnfocused.get(a);
  if (a.__lgSeen) return { done: true };
  a.__lgSeen = true;
  if (!before) return { done: false };
  const sig = window.__lgFocusSig;
  const now = [sig(a), sig(a.parentElement), sig(a.parentElement && a.parentElement.parentElement)];
  if (now.some((v, i) => v !== before[i])) return { done: false };
  let d = a.tagName.toLowerCase();
  if (a.id) d += `#${a.id}`;
  const label = (a.getAttribute("aria-label") || a.innerText || a.value || "").replace(/\s+/g, " ").trim().slice(0, 40);
  const r = a.getBoundingClientRect();
  return {
    done: false,
    finding: {
      check: "design:focus-not-visible",
      key: `design:focus-not-visible|${window.__lgStableKey(a)}`,
      element: label ? `${d} "${label}"` : d,
      size: `${Math.round(r.width)}x${Math.round(r.height)}px`,
      detail: "keyboard focus changes nothing visible (no outline, ring, border or fill change)",
    },
  };
}

/** Node side: Tab through up to *max* stops and collect the invisible ones. */
async function focusPass(page, max = 25) {
  const out = [];
  await page.evaluate(recordUnfocused);
  await page.evaluate(() => { if (document.activeElement && document.activeElement.blur) document.activeElement.blur(); });
  for (let i = 0; i < max; i++) {
    await page.keyboard.press("Tab");
    const res = await page.evaluate(focusedInvisibly);
    if (res.finding) out.push(res.finding);
    if (res.done) break;
  }
  return out;
}

module.exports = { measureQuality, focusPass, recordUnfocused, focusedInvisibly };
