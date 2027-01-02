import * as THREE from 'three';
import { OrbitControls } from './vendor/OrbitControls.js';
import { makeQuestion } from './quiz.js';

const W = window.WORLD;
const $ = (id) => document.getElementById(id);
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const fmt = (n) => n.toLocaleString('en-US');
$('sub').textContent = `${fmt(W.totals.loc)} lines · ${W.totals.files} files · ${W.districts.length} districts · ${W.totals.tables} tables · read from the code on ${W.generated}`;

// ---------- layout: districts in layered rows (front = what talks to the outside) ----------
const ROWS = [
  ['cli', 'api', '(root)', 'connectors', 'integrations'],
  ['services', 'autonomy', 'agents', 'kernel', 'self_improving'],
  ['extraction', 'scoring', 'llm', 'drivers', 'tools', 'cold_start', 'evals'],
  ['storage', 'models', 'core', 'config'],
  ['jobs', 'workers', 'watchers'],
];
const known = new Set(ROWS.flat());
const extra = W.districts.map((d) => d.id).filter((d) => !known.has(d));
if (extra.length) ROWS.push(extra);
const CELL = 2.6, PAD = 3.2, ROWGAP = 4.5;
const dById = Object.fromEntries(W.districts.map((d) => [d.id, d]));
const bByD = {};
W.buildings.forEach((b) => (bByD[b.d] ||= []).push(b));
Object.values(bByD).forEach((a) => a.sort((x, y) => y.loc - x.loc));

const plots = {}; // district -> {cx,cz,w,d}
let zCursor = 0;
const rowLayouts = ROWS.map((ids) => ids.filter((i) => dById[i]).map((i) => {
  const n = bByD[i].length, cols = Math.max(2, Math.ceil(Math.sqrt(n * 1.15)));
  const rows = Math.ceil(n / cols);
  return { id: i, cols, rows, w: cols * CELL, d: rows * CELL };
}));
const rowWidths = rowLayouts.map((r) => r.reduce((s, p) => s + p.w + PAD, -PAD));
const MAXW = Math.max(...rowWidths);
rowLayouts.forEach((row, ri) => {
  const depth = Math.max(...row.map((p) => p.d));
  let x = -rowWidths[ri] / 2;
  row.forEach((p) => {
    plots[p.id] = { ...p, cx: x + p.w / 2, cz: zCursor + depth / 2 };
    x += p.w + PAD;
  });
  zCursor += depth + ROWGAP;
});
const CENTER = new THREE.Vector3(0, 0, zCursor / 2);

// ---------- scene ----------
const renderer = new THREE.WebGLRenderer({ canvas: $('c'), antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene();
scene.background = new THREE.Color('#f3ead6');
scene.fog = new THREE.Fog('#f3ead6', 90, 260);
const camera = new THREE.PerspectiveCamera(48, 1, 0.5, 600);
const home = { pos: new THREE.Vector3(0, MAXW * 0.78, zCursor + MAXW * 0.5), tgt: new THREE.Vector3(0, 0, zCursor * 0.42) };
camera.position.copy(home.pos);
const controls = new OrbitControls(camera, renderer.domElement);
controls.target.copy(home.tgt);
controls.enableDamping = true;
controls.maxPolarAngle = Math.PI * 0.47;
controls.minDistance = 4; controls.maxDistance = 320;
scene.add(new THREE.HemisphereLight('#fff6e0', '#b5c98a', 1.15));
const sun = new THREE.DirectionalLight('#fff1d0', 1.7);
sun.position.set(-40, 70, -20 + zCursor * 0.3);
sun.target.position.copy(CENTER);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -MAXW * 0.6, right: MAXW * 0.6, top: zCursor * 0.7, bottom: -zCursor * 0.7, near: 1, far: 300 });
scene.add(sun, sun.target);

const ground = new THREE.Mesh(new THREE.PlaneGeometry(MAXW * 2.2, zCursor * 2.2), new THREE.MeshLambertMaterial({ color: '#bcd68f' }));
ground.rotation.x = -Math.PI / 2; ground.position.copy(CENTER); ground.position.y = -0.02; ground.receiveShadow = true;
scene.add(ground);

// ---------- districts ----------
const PALETTE = ['#e07a5f', '#6d8fd6', '#81b29a', '#e9a23b', '#b57edc', '#d9825b', '#5fa8a0', '#c9a227'];
const hash = (s) => [...s].reduce((a, c) => (a * 31 + c.charCodeAt(0)) >>> 0, 7);
const dColor = (d) => PALETTE[hash(d) % PALETTE.length];
Object.entries(plots).forEach(([id, p]) => {
  const m = new THREE.Mesh(new THREE.BoxGeometry(p.w + 1.2, 0.12, p.d + 1.2), new THREE.MeshLambertMaterial({ color: '#d9c99c' }));
  m.position.set(p.cx, 0.04, p.cz); m.receiveShadow = true; scene.add(m);
});

// ---------- buildings ----------
const unitBox = new THREE.BoxGeometry(1, 1, 1);
const unitRoof = new THREE.ConeGeometry(0.78, 1, 4); unitRoof.rotateY(Math.PI / 4);
const bodies = [], bPos = {}, bMesh = {};
const height = (loc) => Math.min(7, 0.7 + Math.log2(Math.max(loc, 8) / 8) * 0.55);
W.buildings.forEach((b) => {
  const p = plots[b.d]; if (!p) return;
  const idx = bByD[b.d].indexOf(b), col = idx % p.cols, row = Math.floor(idx / p.cols);
  const x = p.cx - p.w / 2 + CELL * (col + 0.5), z = p.cz - p.d / 2 + CELL * (row + 0.5);
  const folded = !!b.folded, h = folded ? 0.7 : height(b.loc), w = folded ? 2.0 : 1.6;
  const c = new THREE.Color(folded ? '#a89f8d' : dColor(b.d));
  const g = new THREE.Group(); g.position.set(x, 0, z);
  const body = new THREE.Mesh(unitBox, new THREE.MeshLambertMaterial({ color: c }));
  body.scale.set(w, h, folded ? 1.4 : w); body.position.y = h / 2; body.castShadow = body.receiveShadow = true;
  body.userData.bid = b.id; g.add(body);
  const roof = new THREE.Mesh(unitRoof, new THREE.MeshLambertMaterial({ color: c.clone().multiplyScalar(0.62) }));
  const rh = folded ? 0.4 : 0.75 + h * 0.08; roof.scale.set(w * 1.18, rh, folded ? 1.4 * 1.18 : w * 1.18);
  roof.position.y = h + rh / 2; roof.castShadow = true; roof.userData.bid = b.id; g.add(roof);
  scene.add(g); bodies.push(body, roof); bPos[b.id] = new THREE.Vector3(x, h + rh, z); bMesh[b.id] = { g, body, roof, h, base: c };
});
// ---------- roads between districts (top flows) + moving parcels ----------
const roadGroup = new THREE.Group(); scene.add(roadGroup);
const parcels = [];
const dc = (id) => new THREE.Vector3(plots[id].cx, 0.25, plots[id].cz);
[...W.dedges].filter(([a, b]) => plots[a] && plots[b]).sort((x, y) => y[2] - x[2]).slice(0, 34).forEach(([a, b, wgt], i) => {
  const A = dc(a), B = dc(b), mid = A.clone().lerp(B, 0.5); mid.y = 2.2 + A.distanceTo(B) * 0.06;
  const curve = new THREE.QuadraticBezierCurve3(A, mid, B);
  const tube = new THREE.Mesh(new THREE.TubeGeometry(curve, 24, 0.08 + Math.min(wgt, 80) * 0.004, 5), new THREE.MeshBasicMaterial({ color: '#c9a56b', transparent: true, opacity: 0.55 }));
  roadGroup.add(tube);
  const n = 1 + Math.min(3, Math.floor(wgt / 25));
  for (let k = 0; k < n; k++) {
    const s = new THREE.Mesh(new THREE.SphereGeometry(0.2, 10, 8), new THREE.MeshBasicMaterial({ color: '#e9a23b' }));
    roadGroup.add(s); parcels.push({ s, curve, t: (k / n + i * 0.13) % 1, v: 0.03 + Math.min(wgt, 100) / 3500 });
  }
});

// ---------- agents (people) ----------
const aColors = ['#e07a5f', '#81b29a', '#6d8fd6', '#b57edc', '#e9a23b', '#5fa8a0', '#d9825b', '#c9a227', '#6d8fd6', '#d62828'];
const people = W.agents.map((a, i) => {
  const anchor = bMesh[a.b]; if (!anchor) return null;
  const g = new THREE.Group(), col = new THREE.Color(aColors[i % aColors.length]);
  const bodyM = new THREE.Mesh(new THREE.CapsuleGeometry(0.2, 0.45, 4, 10), new THREE.MeshLambertMaterial({ color: col }));
  bodyM.position.y = 0.45; bodyM.castShadow = true;
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.2, 14, 10), new THREE.MeshLambertMaterial({ color: '#f6d7b0' }));
  head.position.y = 1.05; head.castShadow = true;
  const ring = new THREE.Mesh(new THREE.RingGeometry(0.45, 0.6, 28), new THREE.MeshBasicMaterial({ color: '#d62828', side: THREE.DoubleSide, transparent: true, opacity: 0 }));
  ring.rotation.x = -Math.PI / 2; ring.position.y = 0.06;
  bodyM.userData.agent = i; head.userData.agent = i;
  g.add(bodyM, head, ring);
  const dp = plots[W.buildings[a.b].d]; const sib = W.agents.slice(0, i).filter((o) => W.buildings[o.b].d === W.buildings[a.b].d).length;
  g.scale.setScalar(1.7); g.position.set(dp.cx - dp.w / 2 + 2 + sib * 2.4, 0.1, dp.cz + dp.d / 2 + 0.2);
  scene.add(g); bodies.push(bodyM, head);
  return { a, g, ring, col, status: 'no live data', bad: false, phase: i * 0.9 };
});

// ---------- labels ----------
const labels = $('labels');
const mk = (cls, html, style) => { const e = document.createElement('div'); e.className = 'lab ' + cls; e.innerHTML = html; if (style) e.style.cssText = style; labels.appendChild(e); return e; };
const dLabels = Object.entries(plots).map(([id, p]) => ({ el: mk('d', `${esc(id)}<small>${fmt(dById[id].loc)} lines · ${dById[id].files} files</small>`, `color:#3b2f1e;border-bottom:3px solid ${dColor(id)}`), pos: new THREE.Vector3(p.cx, 0.2, p.cz + p.d / 2 + 1.5) }));
const aLabels = people.map((p) => p && ({ p, el: mk('a', '', `--c:${'#' + p.col.getHexString()}`) }));
const bLabel = mk('b', ''); bLabel.style.display = 'none';
function setAgentLabel(l) {
  const p = l.p; l.el.className = 'lab a' + (p.bad ? ' bad' : '');
  l.el.innerHTML = `<span class="bub">${esc(p.status)}</span>${esc(p.a.name)}`;
}
aLabels.forEach((l) => l && setAgentLabel(l));
let showLabels = true;

// ---------- selection, links, notes ----------
let notes = {}; try { notes = JSON.parse(localStorage.getItem('lgworld.notes') || '{}') || {}; } catch { notes = {}; }
const flags = {};
function refreshFlags() {
  Object.entries(flags).forEach(([k, f]) => { scene.remove(f); f.geometry.dispose(); f.material.dispose(); delete flags[k]; });
  W.buildings.forEach((b) => {
    if (!notes[b.mod] || !bMesh[b.id]) return;
    const f = new THREE.Mesh(new THREE.ConeGeometry(0.22, 0.5, 4), new THREE.MeshBasicMaterial({ color: '#ffc400' }));
    f.position.copy(bPos[b.id]).add(new THREE.Vector3(0, 0.9, 0)); f.rotation.x = Math.PI; scene.add(f); flags[b.mod] = f;
  });
}
refreshFlags();
let tour = null; let quiz = null; let sel = null; const linkGroup = new THREE.Group(); scene.add(linkGroup);
const arc = (a, b, color) => {
  const mid = a.clone().lerp(b, 0.5); mid.y += 2 + a.distanceTo(b) * 0.18;
  const pts = new THREE.QuadraticBezierCurve3(a, mid, b).getPoints(28);
  return new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({ color }));
};
let heat = false; const HEAT = ['#d8d2c0', '#f2cc8f', '#e9a23b', '#e07a5f', '#c62828'];
const heatColor = (rc) => new THREE.Color(HEAT[rc === 0 ? 0 : rc <= 1 ? 1 : rc <= 3 ? 2 : rc <= 8 ? 3 : 4]);
function paintHouses() {
  W.buildings.forEach((b) => {
    const m = bMesh[b.id]; if (!m) return; m.body.material.emissive.set('#000000');
    const bad = people.some((p) => p && p.bad && p.a.b === b.id);
    m.body.material.color.copy(bad ? new THREE.Color('#d62828') : heat ? heatColor(b.rc || 0) : m.base);
    m.roof.material.color.copy(heat ? heatColor(b.rc || 0).multiplyScalar(0.7) : m.base.clone().multiplyScalar(0.62));
  });
}
function select(bid) {
  if (tour) endTour(false);
  if (quiz) quiz = null;
  sel = bid; linkGroup.clear();
  linkGroup.children.forEach((l) => { l.geometry.dispose(); l.material.dispose(); });
  paintHouses();
  if (bid == null) return renderPanel();
  const b = W.buildings[bid], m = bMesh[bid];
  m.body.material.emissive.set('#553300');
  const draw = (pairs, color) => [...new Set(pairs.map((q) => q[1]))].filter((x) => x !== bid).forEach((x) => bPos[x] && linkGroup.add(arc(bPos[bid], bPos[x], color)));
  draw(b.calls, '#3d6fd6'); draw(b.calledby, '#e07a5f');
  flyTo(bPos[bid]); renderPanel();
}
let fly = null;
function flyTo(target) {
  const dir = camera.position.clone().sub(controls.target).normalize();
  fly = { t: 0, from: controls.target.clone(), to: target.clone(), cf: camera.position.clone(), ct: target.clone().add(dir.multiplyScalar(Math.max(14, Math.min(30, camera.position.distanceTo(controls.target))))) };
}
const chipB = (q, cls) => `<span class="chip ${cls}" data-b="${q[1]}">${esc(q[0])}</span>`;
const more = (shown, total) => (total > shown ? `<span class="chip tb">+${total - shown} more</span>` : '');
function renderPanel() {
  updateScope();
  const P = $('panel');
  if (quiz) {
    P.innerHTML = quizCard();
    P.querySelectorAll('.qopt').forEach((e) => (e.onclick = () => answerQuiz(+e.dataset.i)));
    const nx = $('qnext'); if (nx) nx.onclick = nextQuestion; const sh = $('qshow'); if (sh) sh.onclick = () => flyTo(bPos[(quiz.q.kind === 'who' ? quiz.q.explainRight : quiz.q.bid)]);
    $('qend').onclick = endQuiz;
    return;
  }
  if (tour) {
    P.innerHTML = tourCard();
    $('tprev').onclick = () => goStep(tour.i - 1); $('tnext').onclick = () => goStep(tour.i + 1); $('tend').onclick = () => endTour(true);
    $('tall').onclick = () => { const pts = tour.t.steps.map((x) => bPos[x.b]); const c = pts.reduce((a, p) => a.add(p.clone()), new THREE.Vector3()).multiplyScalar(1 / pts.length); const r = Math.max(8, ...pts.map((p) => p.distanceTo(c))); const dir = new THREE.Vector3(0, 0.75, 1).normalize(); fly = { t: 0, from: controls.target.clone(), to: c, cf: camera.position.clone(), ct: c.clone().add(dir.multiplyScalar(r * 2.4 + 10)) }; };
    P.querySelector('[data-open]').onclick = (e) => { const b = +e.target.dataset.open; endTour(false); select(b); };
    return;
  }
  if (sel == null) {
    const top = [...W.buildings].filter((b) => !b.folded).sort((a, b) => b.loc - a.loc).slice(0, 8);
    P.innerHTML = `<h3>Welcome, owner</h3><p>This is life-graph, read straight from its code. Each <b>district</b> is a folder, each <b>house</b> is a file (a grey block groups many small files), taller = more lines (log scale: twice as tall is much more code). <b>People</b> are the agents. Roads are the busiest connections.</p>
    <h2>Test yourself</h2><p style="margin:4px 0"><button id="qstart"><b>? Quiz me</b></button> <span style="font-size:11.5px;opacity:.7">questions from the real code${'' }</span></p>
    <h2>Guided tours — start here</h2>${W.tours.map((t) => `<p style="margin:4px 0"><button data-tour="${t.id}"><b>▶ ${esc(t.title)}</b></button><br><span style="font-size:11.5px;opacity:.7">${esc(t.intro)} (${t.steps.length} stops)</span></p>`).join('')}
    <h2>Biggest houses</h2>${top.map((b) => `<span class="chip" data-b="${b.id}">${esc(b.d)}/${esc(b.name)} · ${fmt(b.loc)}</span>`).join('')}
    <h2>People (agents) — roles are written by hand; the files are real</h2>${W.agents.map((a, i) => `<span class="chip" data-a="${i}">${esc(a.name)}</span>`).join('')}
    <h2>Your notes</h2><p>${Object.keys(notes).length} written. Click any house and write what it means in your own words. A yellow flag marks it.</p><button id="exp">Export my notes</button>`;
  } else {
    const b = W.buildings[sel], mod = b.mod;
    P.innerHTML = `<h3>${esc(b.name)}</h3><div><span class="pill">${esc(b.d)}</span> <code>${esc(b.path)}</code></div>
    <p>${esc(b.doc || 'No description in the code yet.')}</p>
    ${b.last ? `<p style="font-size:12px;margin:2px 0"><b>${b.rc}</b> change${b.rc === 1 ? '' : 's'} in the last ${W.recent_days} days${b.folded ? ' (busiest file; ' + b.nch + ' files changed)' : ''} · latest ${esc(b.last)}: <i>${esc(b.msg)}</i></p>` : '<p style="font-size:12px;opacity:.6;margin:2px 0">No changes in the last 120 days.</p>'}
    <div class="stat"><div><b>${fmt(b.loc)}</b>lines (incl. blanks)</div><div><b>${b.ncalls}</b>uses</div><div><b>${b.ncalledby}</b>used by</div>${b.nroutes ? `<div><b>${b.nroutes}</b>routes</div>` : ''}</div>
    ${b.routes.length ? `<h2>Doors (API routes, with router prefix)</h2>${b.routes.map((r) => `<div><code>${esc(r)}</code></div>`).join('')}` : ''}
    ${b.defs.length ? `<h2>First parts in the file (line)</h2><ul class="defs">${b.defs.map((d) => `<li><span>${d[2] === 'class' ? '▣' : 'ƒ'} ${esc(d[0])}</span><span>:${d[1]}</span></li>`).join('')}</ul>` : ''}
    ${(b.tables.length || b.own_tables.length) ? `<h2>Tables (approximate)</h2><p style="margin:0 0 4px;font-size:11.5px;opacity:.7">${b.own_tables.length ? 'Defined here: ' + b.own_tables.map(esc).join(', ') + '. ' : ''}${b.tables.length ? 'Used via the models it imports:' : ''}</p>${b.tables.map((t) => `<span class="chip tb">${esc(t)}</span>`).join('')}` : ''}
    ${b.calledby.length ? `<h2><span style="color:#e07a5f">●</span> Used by</h2>${b.calledby.map((m) => chipB(m, 'up')).join('')}${more(b.calledby.length, b.ncalledby)}` : ''}
    ${b.calls.length ? `<h2><span style="color:#3d6fd6">●</span> Uses</h2>${b.calls.map((m) => chipB(m, 'down')).join('')}${more(b.calls.length, b.ncalls)}` : ''}
    ${b.folded ? `<h2>Files inside this block (${b.folded.length})</h2><p>${b.folded.map(esc).join(', ')}</p>` : ''}
    <h2>My note</h2><textarea id="note" placeholder="What is this, in your words?">${esc(notes[mod] || '')}</textarea>
    <p><button id="back">← back to overview</button></p>`;
    $('note').addEventListener('input', (e) => { const v = e.target.value.trim(); if (v) notes[mod] = v; else delete notes[mod]; localStorage.setItem('lgworld.notes', JSON.stringify(notes)); refreshFlags(); });
    $('back').onclick = () => select(null);
  }
  const qs = $('qstart'); if (qs) qs.onclick = startQuiz;
  P.querySelectorAll('[data-tour]').forEach((e) => (e.onclick = () => startTour(e.dataset.tour)));
  P.querySelectorAll('[data-b]').forEach((e) => (e.onclick = () => e.dataset.b !== '' && select(+e.dataset.b)));
  P.querySelectorAll('[data-a]').forEach((e) => (e.onclick = () => showAgent(+e.dataset.a)));
  const ex = $('exp'); if (ex) ex.onclick = () => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify(notes, null, 2)], { type: 'application/json' })); a.download = 'life-graph-world-notes.json'; a.click(); };
}
function showAgent(i) {
  if (tour) endTour(false); quiz = null; const p = people[i]; if (!p) return; const a = p.a; sel = null; linkGroup.clear(); paintHouses();
  flyTo(p.g.position.clone().add(new THREE.Vector3(0, 1, 0)));
  $('panel').innerHTML = `<h3>${esc(a.name)} <span class="pill">agent</span></h3><p>${esc(a.role)}</p><div><code>${esc(a.path)}</code></div>
  <h2>Right now</h2><p>${p.bad ? `<span class="sim">${esc(p.status)}</span>` : esc(p.status)}</p>
  ${p.sim ? `<h2 class="sim">SIMULATION — not real</h2><p class="sim">This only shows how an alert looks. With a live feed it would show the real event, file and line.</p>` : ((events[a.name] || []).length ? '' : '<p><span class="pill off">no live events yet</span> — start the page with <code>?live=URL</code> to watch real events.</p>')}
  ${(events[a.name] || []).length ? `<h2>Last events <span style="text-transform:none;font-weight:400">(who owns an event: by its source component, else by type — an editable guess, see SRC_OWNER)</span></h2><ul class="defs">${events[a.name].map((e) => `<li><span class="${e.bad ? 'sim' : ''}">${esc(e.type)}${e.src ? ' · ' + esc(e.src) : ''}</span><span>${new Date(e.ts).toLocaleTimeString()}</span></li>`).join('')}</ul>` : ''}
  <p><span class="chip" data-b="${a.b}">open its house</span></p><p><button id="back">← back</button></p>`;
  $('back').onclick = () => select(null);
  $('panel').querySelectorAll('[data-b]').forEach((e) => (e.onclick = () => select(+e.dataset.b)));
}
renderPanel();


// ---------- ask the local model (served by scripts/world_server.py) ----------
const fmtAns = (t) => esc(t).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/`([^`]+)`/g, '<code>$1</code>').replace(/^#+\s*(.*)$/gm, '<b>$1</b>').replace(/\n/g, '<br>');
function updateScope() { $('scope').textContent = sel != null ? 'Asking about: ' + W.buildings[sel].d + '/' + W.buildings[sel].name : 'Asking about: the whole code (I look for the matching files)'; }
let busy = false;
$('askf').addEventListener('submit', async (e) => {
  e.preventDefault(); const q = $('askq').value.trim(); if (!q || busy) return;
  busy = true; $('askb').disabled = true; $('ans').innerHTML = '<i>thinking… (local qwen4)</i>';
  const asked = sel != null ? W.buildings[sel].d + '/' + W.buildings[sel].name : 'the whole code';
  try {
    const ac = new AbortController(); const to = setTimeout(() => ac.abort(), 130000);
    const r = await fetch('../ask', { method: 'POST', signal: ac.signal, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ question: q, bid: sel }) });
    clearTimeout(to);
    const j = await r.json().catch(() => ({ error: 'unexpected reply from server (' + r.status + ')' }));
    if (!r.ok) throw new Error(j.error || r.status);
    const seen = new Set(); const src = j.sources.filter((x) => !seen.has(x[1]) && seen.add(x[1]));
    $('ans').innerHTML = `<div class="meta">Q: ${esc(q)} — about ${esc(asked)}</div><div>${fmtAns(j.answer)}</div><div class="meta">answered by ${esc(j.model)} on this machine in ${(j.ms / 1000).toFixed(1)}s · may be wrong — check the file</div>${src.length ? '<div>' + src.map((x) => `<span class="chip" data-b="${x[1]}">${esc(x[0])}</span>`).join('') + '</div>' : ''}`;
    $('ans').querySelectorAll('[data-b]').forEach((c) => (c.onclick = () => select(+c.dataset.b)));
  } catch (err) { $('ans').innerHTML = `<span class="sim">Could not answer: ${esc(err.message)}</span> — is world_server.py running?`; }
  busy = false; $('askb').disabled = false;
});


// ---------- guided tours ----------
const tourGroup = new THREE.Group(); scene.add(tourGroup); let tourLabels = [];
const LINK_TXT = { import: 'it imports it directly', http: 'it calls it over HTTP (not an import)', named: 'it names it by its dotted name in a list (not an import)', none: 'no direct link — connected another way', start: '' };
function dimOthers(keep) {
  W.buildings.forEach((b) => { const m = bMesh[b.id]; if (!m) return; const on = !keep || keep.has(b.id);
    [m.body, m.roof].forEach((x) => { x.material.transparent = !on; x.material.opacity = on ? 1 : 0.18; x.material.needsUpdate = true; x.castShadow = on; }); });
}
function startTour(id) {
  endTour(false); quiz = null; select(null);
  const t = W.tours.find((x) => x.id === id); if (!t) return;
  tour = { t, i: 0 };
  dimOthers(new Set(t.steps.map((st) => st.b)));
  roadGroup.visible = false;
  t.steps.forEach((st, k) => {
    if (st.frm != null) {
      const A = bPos[t.steps[st.frm].b], B = bPos[st.b], mid = A.clone().lerp(B, 0.5); mid.y += 2.5 + A.distanceTo(B) * 0.2;
      const tube = new THREE.Mesh(new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(A, mid, B), 32, 0.12, 6), new THREE.MeshBasicMaterial({ color: st.link === 'none' ? '#999999' : '#ffb300' }));
      tourGroup.add(tube);
      const dot = new THREE.Mesh(new THREE.SphereGeometry(0.3, 12, 10), new THREE.MeshBasicMaterial({ color: '#ff6d00' }));
      tourGroup.add(dot); tourGroup.userData.dots = [...(tourGroup.userData.dots || []), { dot, curve: new THREE.QuadraticBezierCurve3(A, mid, B), t: Math.random() }];
    }
    const el = mk('n', String(k + 1)); tourLabels.push({ el, pos: bPos[st.b].clone().add(new THREE.Vector3(0, 1.2, 0)), k });
  });
  goStep(0);
}
function endTour(back = true) {
  if (!tour) return; tour = null;
  tourGroup.children.forEach((c) => { c.geometry?.dispose(); c.material?.dispose(); }); tourGroup.clear(); tourGroup.userData.dots = [];
  tourLabels.forEach((l) => l.el.remove()); tourLabels = [];
  dimOthers(null); roadGroup.visible = $('bLinks').classList.contains('on');
  paintHouses(); if (back) select(null);
}
function goStep(i) {
  const t = tour.t; if (i < 0 || i >= t.steps.length) return; tour.i = i;
  sel = t.steps[i].b; linkGroup.clear(); paintHouses(); bMesh[sel].body.material.emissive.set('#775500');
  tourLabels.forEach((l) => l.el.classList.toggle('cur', l.k === i));
  flyTo(bPos[sel]); renderPanel();
}
function tourCard() {
  const { t, i } = tour, st = t.steps[i], b = W.buildings[st.b], n = t.steps.length;
  const from = st.frm != null ? W.buildings[t.steps[st.frm].b] : null;
  return `<h2>Tour · ${esc(t.title)}</h2><h3>${i + 1}. ${esc(b.d)}/${esc(b.name)}</h3><div><code>${esc(b.path)}</code></div>
  <p style="font-size:14px"><b>${esc(st.why)}</b></p>
  ${from ? `<p style="font-size:12px;opacity:.75">Reached from <b>${esc(from.name)}</b>: ${esc(LINK_TXT[st.link])}.</p>` : ''}
  <p style="font-size:12px">${esc(b.doc || '')}</p>
  <div class="stat"><div><b>${fmt(b.loc)}</b>lines</div><div><b>${b.ncalls}</b>uses</div><div><b>${b.ncalledby}</b>used by</div></div>
  <p><button id="tprev" ${i === 0 ? 'disabled' : ''}>← Back</button> <button id="tnext" class="on" ${i === n - 1 ? 'disabled' : ''}>Next →</button> <button id="tall">See whole route</button> <button id="tend">Leave tour</button></p>
  <p style="font-size:11px;opacity:.6">Step ${i + 1} of ${n} · arrow keys work · the Ask box below answers about this house</p>
  <p><span class="chip" data-open="${st.b}">open full details</span></p>`;
}


// ---------- quiz ----------
let qStats = {}; try { qStats = JSON.parse(localStorage.getItem('lgworld.quiz') || '{}') || {}; } catch { qStats = {}; }
const saveStats = () => localStorage.setItem('lgworld.quiz', JSON.stringify(qStats));
function startQuiz() { if (tour) endTour(false); sel = null; linkGroup.clear(); paintHouses(); quiz = { n: 0, right: 0, streak: 0, q: null, picked: null }; nextQuestion(); }
function nextQuestion() { quiz.q = makeQuestion(W, { notes, stats: qStats }); quiz.picked = null; quiz.n += quiz.q ? 1 : 0; renderPanel(); }
function endQuiz() { quiz = null; renderPanel(); }
function answerQuiz(i) {
  if (!quiz || quiz.picked != null) return; quiz.picked = i; const q = quiz.q, ok = i === q.answer;
  const st = (qStats[q.mod] ||= { right: 0, wrong: 0 }); ok ? st.right++ : st.wrong++; saveStats();
  quiz.right += ok; quiz.streak = ok ? quiz.streak + 1 : 0; renderPanel();
}
function quizCard() {
  const q = quiz.q, seen = Object.keys(qStats).length;
  if (!q) return '<h2>Quiz</h2><p>I could not build a question from the data.</p><p><button id="qend">Leave quiz</button></p>';
  const done = quiz.picked != null, b = W.buildings[q.bid];
  return `<h2>Quiz · question ${quiz.n} · ${quiz.right}/${quiz.n - (done ? 0 : 1)} right · streak ${quiz.streak}</h2>
  <p style="font-size:14px;white-space:pre-wrap"><b>${esc(q.prompt)}</b></p>
  ${q.options.map((o, i) => `<p style="margin:5px 0"><button class="qopt" data-i="${i}" style="width:100%;text-align:left;${done ? (i === q.answer ? 'background:#c8e6c9;' : i === quiz.picked ? 'background:#ffcdd2;' : 'opacity:.6;') : ''}">${'ABCD'[i]}. ${esc(o)}</button></p>`).join('')}
  ${done ? `<div style="margin-top:8px;font-size:12.5px"><b>${quiz.picked === q.answer ? 'Right.' : 'Not quite.'}</b> The answer is <b>${esc(q.options[q.answer])}</b>.<br>
  <code>${esc((q.kind === 'who' ? W.buildings[q.explainRight] : b).path)}</code><br>${esc(((q.kind === 'who' ? W.buildings[q.explainRight] : b).doc) || '')}</div>
  <p><button id="qnext" class="on">Next question →</button> <button id="qshow">Show it on the map</button></p>` : ''}
  <p style="font-size:11px;opacity:.6">Wrong answers come back more often. ${seen} houses seen so far. Questions come from the real code${Object.keys(notes).length ? ' and your notes' : ''}.</p>
  <p><button id="qend">Leave quiz</button></p>`;
}

// ---------- interaction ----------
const ray = new THREE.Raycaster(), mouse = new THREE.Vector2(); let down = null;
const pick = (ev) => { const r = renderer.domElement.getBoundingClientRect(); mouse.set(((ev.clientX - r.left) / r.width) * 2 - 1, -((ev.clientY - r.top) / r.height) * 2 + 1); ray.setFromCamera(mouse, camera); return ray.intersectObjects(bodies, false)[0]?.object.userData; };
renderer.domElement.addEventListener('pointerdown', (e) => (down = [e.clientX, e.clientY]));
renderer.domElement.addEventListener('pointerup', (e) => {
  if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 5) return;
  const u = pick(e); if (!u) return; if (u.agent !== undefined) showAgent(u.agent); else if (u.bid !== undefined) select(u.bid);
});
const tip = $('tip'); renderer.domElement.addEventListener('pointerleave', () => (tip.style.display = 'none'));
renderer.domElement.addEventListener('pointermove', (e) => {
  const u = pick(e); if (!u) { tip.style.display = 'none'; renderer.domElement.style.cursor = ''; return; }
  renderer.domElement.style.cursor = 'pointer'; tip.style.display = 'block'; tip.style.left = e.clientX + 14 + 'px'; tip.style.top = e.clientY + 12 + 'px';
  if (u.agent !== undefined) tip.textContent = people[u.agent].a.name + ' — ' + people[u.agent].status;
  else { const b = W.buildings[u.bid]; tip.textContent = `${b.name} · ${fmt(b.loc)} lines`; }
});
$('bLinks').onclick = (e) => { roadGroup.visible = !roadGroup.visible; e.target.classList.toggle('on', roadGroup.visible); };
$('bLabels').onclick = (e) => { showLabels = !showLabels; e.target.classList.toggle('on', showLabels); labels.style.display = showLabels ? '' : 'none'; };
$('bReset').onclick = () => { if (tour) endTour(false); quiz = null; select(null); fly = { t: 0, from: controls.target.clone(), to: home.tgt.clone(), cf: camera.position.clone(), ct: home.pos.clone() }; };
$('bHeat').onclick = (e) => { heat = !heat; e.target.classList.toggle('on', heat); $('legend').style.display = heat ? 'block' : 'none'; paintHouses(); };
let simOn = false;
$('bSim').onclick = (e) => {
  simOn = !simOn; e.target.classList.toggle('on', simOn);
  const i = W.agents.findIndex((a) => a.name === 'Stuck detector'), p = people[i]; if (!p) return;
  p.bad = simOn; p.sim = simOn; p.status = simOn ? 'SIMULATED alert' : 'no live data'; setAgentLabel(aLabels[i]);
  paintHouses(); if (simOn) showAgent(i);
};
// search
const q = $('q'), res = $('res');
q.addEventListener('input', () => {
  const t = q.value.trim().toLowerCase(); if (t.length < 2) { res.style.display = 'none'; return; }
  const hits = W.buildings.filter((b) => (b.mod + ' ' + b.doc + ' ' + (b.folded || []).join(' ')).toLowerCase().includes(t)).sort((a, b) => b.loc - a.loc).slice(0, 14);
  res.innerHTML = hits.map((b) => { const f = (b.folded || []).filter((n) => n.toLowerCase().includes(t)).slice(0, 2); return `<div data-b="${b.id}">${esc(b.name)}${f.length ? ' → ' + esc(f.join(', ')) : ''}<small>${esc(b.d)} · ${fmt(b.loc)}</small></div>`; }).join('') || '<div>nothing found</div>';
  res.style.display = 'block';
  res.querySelectorAll('[data-b]').forEach((e) => (e.onclick = () => { select(+e.dataset.b); res.style.display = 'none'; }));
});
addEventListener('keydown', (e) => {
  if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return;
  if (e.key === 'Escape') { if (quiz) endQuiz(); else if (tour) endTour(true); else select(null); res.style.display = 'none'; }
  if (tour && e.key === 'ArrowRight') goStep(tour.i + 1);
  if (tour && e.key === 'ArrowLeft') goStep(tour.i - 1);
});


// ---------- live feed (optional) ----------
// Events arrive as {type, ts, src} (the relay strips all content). The page never invents events; with no feed it stays "not connected".
// Which agent "owns" an event type is a plain, editable guess (see EVENT_OWNER) — correct it as you learn.
// 1) the component that emitted the event (the `source=` life-graph sets: counted in the code, dispatcher 28,
//    approvals 11, process_manager 6, ...) decides; 2) otherwise the event type. Both are readable guesses to edit.
const SRC_OWNER = {
  dispatcher: 'Dev runner', driver: 'Dev runner', runner: 'Dev runner', dev_tasks: 'Dev runner', product_deploy: 'Dev runner',
  approvals: 'Approver', delegation: 'Approver', autonomy_pipeline: 'Approver', shadow: 'Approver',
  watcher_framework: 'Watcher', pr_watch: 'Watcher', research_engine: 'Watcher',
  process_manager: 'Scheduler', scheduler: 'Scheduler', 'worker.tick_dev_automation': 'Dev automation',
  workflow_engine: 'Orchestrator', agent: 'Orchestrator', messaging: 'Orchestrator',
  api: 'MCP desk', preference_store: 'MCP desk',
};
const EVENT_OWNER = [
  [/^(approval:|driver:approval|autonomy:action)/, 'Approver'], [/^(driver:|dev:)/, 'Dev runner'], [/^watcher:/, 'Watcher'],
  [/^(kernel:(task|schedule)|worker:job)/, 'Scheduler'], [/^agent:/, 'Orchestrator'],
  [/^(memory|session|intention|contradiction|preference|evidence|capture|transcript):/, 'MCP desk'],
];
const BAD = /(failed|fail|timeout|error)/; // a human 'rejected' or a dissent is a normal outcome, not an error
const agentIdx = (name) => W.agents.findIndex((a) => a.name === name);
const events = {}; // agent name -> last events
function feed(ev) {
  const owner = SRC_OWNER[ev.src] || (EVENT_OWNER.find(([re]) => re.test(ev.type)) || [])[1]; if (!owner) return;
  const i = agentIdx(owner); const p = people[i]; if (!p) return;
  const bad = BAD.test(ev.type) || ev.bad === true, now = Date.now();
  (events[p.a.name] ||= []).unshift({ type: ev.type, ts: ev.ts || now, bad, src: ev.src || '' });
  p.lastEvent = now;
  events[p.a.name].length = Math.min(events[p.a.name].length, 10);
  p.stale = false; p.status = ev.type; p.bad = bad; p.badUntil = bad ? now + 60000 : 0; p.sim = false; setAgentLabel(aLabels[i]);
  paintHouses();
}
setInterval(() => { // errors fade after 60 s; with no events for 5 min a status is shown as stale, never as current
  const now = Date.now();
  people.forEach((p, i) => { if (p && p.lastEvent && !p.bad && !p.stale && now - p.lastEvent > 300000) { p.stale = true; p.status = 'quiet for 5+ min'; setAgentLabel(aLabels[i]); } });
  people.forEach((p, i) => { if (p && p.bad && p.badUntil && now > p.badUntil) { p.bad = false; p.badUntil = 0; setAgentLabel(aLabels[i]); paintHouses(); } });
}, 2000);
const liveParam = new URLSearchParams(location.search).get('live');
const liveDefault = location.hostname && !new URLSearchParams(location.search).get('selftest') ? (location.protocol === 'https:' ? `${location.origin}/feed` : `http://${location.hostname}:8498`) + '/events' : null;
let liveUrl = liveDefault;
if (liveParam) { try { liveUrl = new URL(liveParam, location.href).hostname === location.hostname ? liveParam : null; } catch { liveUrl = null; } if (!liveUrl) { $('live').textContent = 'live feed: blocked (other host)'; } }
if (new URLSearchParams(location.search).get('selftest')) { // developer check only: fake events, clearly labelled
  $('live').textContent = 'SELF-TEST: fake events'; $('live').className = 'pill sim';
  setTimeout(() => { feed({ type: 'watcher:completed', src: 'pr_watch' }); feed({ type: 'driver:verification:failed', src: 'dispatcher' }); showAgent(agentIdx('Dev runner')); }, 800);
}
if (liveUrl) {
  const pill = $('live'); const set = (t, cls) => { pill.textContent = t; pill.className = 'pill ' + cls; };
  set('live feed: connecting…', 'off');
  const es = new EventSource(liveUrl);
  es.onopen = () => set('live feed: connected', 'live');
  es.onerror = () => { set('live feed: lost, retrying…', 'off'); people.forEach((p, i) => { if (p && p.lastEvent) { p.stale = true; p.bad = false; p.status = 'feed lost'; setAgentLabel(aLabels[i]); } }); paintHouses(); };
  es.onmessage = (m) => { try { feed(JSON.parse(m.data)); } catch { /* ignore malformed */ } };
}

// ---------- loop ----------
function resize() { const w = innerWidth - 350, h = innerHeight; renderer.setSize(w, h, false); renderer.domElement.style.width = w + 'px'; camera.aspect = w / h; camera.updateProjectionMatrix(); }
addEventListener('resize', resize); resize();
const v = new THREE.Vector3(); const clock = new THREE.Clock();
const place = (el, pos, fadeNear = 0, fadeFar = 1e9) => {
  v.copy(pos).project(camera); const d = camera.position.distanceTo(pos);
  if (v.z > 1 || d > fadeFar || Math.abs(v.x) > 1.05 || Math.abs(v.y) > 1.05) { el.style.display = 'none'; return; }
  el.style.display = ''; el.style.left = ((v.x + 1) / 2) * (innerWidth - 350) + 'px'; el.style.top = ((1 - v.y) / 2) * innerHeight + 'px';
};
function frame() {
  const dt = Math.min(clock.getDelta(), 0.05), t = clock.elapsedTime;
  if (fly) { fly.t = Math.min(1, fly.t + dt * 1.6); const k = fly.t * fly.t * (3 - 2 * fly.t); controls.target.lerpVectors(fly.from, fly.to, k); camera.position.lerpVectors(fly.cf, fly.ct, k); if (fly.t >= 1) fly = null; }
  controls.update();
  parcels.forEach((p) => { p.t = (p.t + p.v * (p.boost || 1) * dt) % 1; if (p.boost && p.boost > 1) p.boost = Math.max(1, p.boost - dt * 0.5); p.s.position.copy(p.curve.getPoint(p.t)); });
  people.forEach((p) => { if (!p) return; p.g.children[0].position.y = 0.45 + (p.bad || !(events[p.a.name] || []).length ? 0 : Math.abs(Math.sin(t * 2 + p.phase)) * 0.08); p.g.children[1].position.y = p.g.children[0].position.y + 0.6; p.ring.material.opacity = p.bad ? 0.5 + 0.5 * Math.sin(t * 6) : 0; p.ring.scale.setScalar(p.bad ? 1 + 0.5 * Math.abs(Math.sin(t * 3)) : 1); });
  (tourGroup.userData.dots || []).forEach((d) => { d.t = (d.t + dt * 0.4) % 1; d.dot.position.copy(d.curve.getPoint(d.t)); });
  tourLabels.forEach((l) => place(l.el, l.pos));
  if (showLabels) {
    dLabels.forEach((l) => place(l.el, l.pos, 0, 190));
    aLabels.forEach((l) => l && place(l.el, l.p.g.position.clone().add(new THREE.Vector3(0, 2.9, 0)), 0, 120));
  }
  if (sel != null) { bLabel.style.display = ''; bLabel.textContent = W.buildings[sel].name; place(bLabel, bPos[sel].clone().add(new THREE.Vector3(0, 0.6, 0))); } else bLabel.style.display = 'none';
  renderer.render(scene, camera); requestAnimationFrame(frame);
}
frame();
const openQ = new URLSearchParams(location.search).get('open'); // deep link, e.g. ?open=drivers.dispatch_approvals
if (openQ) { const b = W.buildings.find((x) => x.mod.endsWith(openQ)); if (b) setTimeout(() => select(b.id), 300); }
const tq = new URLSearchParams(location.search).get('tour'); if (tq) setTimeout(() => { startTour(tq); const st = +(new URLSearchParams(location.search).get('step') || 0); if (st) goStep(st); }, 400);
if (new URLSearchParams(location.search).get('heat')) $('bHeat').click();
if (new URLSearchParams(location.search).get('quiz')) setTimeout(() => { startQuiz(); const pk = new URLSearchParams(location.search).get('qpick'); if (pk != null) answerQuiz(+pk); }, 400); // ?qpick=N answers option N (test aid)
window.__world = { select, showAgent, feed, startQuiz, W };
