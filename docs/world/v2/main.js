import * as THREE from 'three';
import { OrbitControls } from '../v1/vendor/OrbitControls.js';
import { makeQuestion } from '../v1/quiz.js';
import { EffectComposer } from './vendor/postprocessing/EffectComposer.js';
import { RenderPass } from './vendor/postprocessing/RenderPass.js';
import { UnrealBloomPass } from './vendor/postprocessing/UnrealBloomPass.js';
import { OutputPass } from './vendor/postprocessing/OutputPass.js';
import { makeEnv, rng } from './env.js';
import { planTown, buildTown } from './town.js';
import { makePerson } from './people.js';
import { initVoice } from './voice.js';
let voice = null;
import { buildInterior } from './interior.js';

const W = window.WORLD, $ = (id) => document.getElementById(id), P = new URLSearchParams(location.search);
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])), fmt = (n) => n.toLocaleString('en-US');
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), store = (k) => { try { return JSON.parse(localStorage.getItem(k) || '{}') || {}; } catch { return {}; } };
$('sub').textContent = `${fmt(W.totals.loc)} lines, ${W.totals.files} files, read from the code on ${W.generated}`;

// ---------- scene ----------
const canvas = $('c'), renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.92;
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(55, 1, 0.25, 3200), plan = planTown(W), env = makeEnv(scene, { hx: plan.hx, hz: plan.hz }), town = buildTown(scene, W, plan, env); env.build();
const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4 })), rp = new RenderPass(scene, camera), bloom = new UnrealBloomPass(new THREE.Vector2(256, 256), 0.32, 0.55, 0.92);
composer.addPass(rp); composer.addPass(bloom); composer.addPass(new OutputPass());
let panelEdge = 1, quality = { high: 2, medium: 1, low: 0 }[P.get('q')] ?? 2; // 2 glow + shadows, 1 shadows, 0 plain
const orbit = new OrbitControls(camera, canvas); Object.assign(orbit, { enableDamping: true, dampingFactor: 0.08, maxPolarAngle: Math.PI * 0.485, minDistance: 8, maxDistance: 620, zoomToCursor: true });
const HOME = { pos: V(plan.hx * 0.42, 150, plan.hz + 175), tgt: V(0, 0, plan.hz * 0.18) };
function resize() { const w = innerWidth, h = innerHeight, pr = Math.min(devicePixelRatio, quality ? 1.75 : 1); renderer.setPixelRatio(pr); renderer.setSize(w, h, false); composer.setPixelRatio(pr); composer.setSize(w, h); camera.aspect = w / h; camera.fov = w < h ? 70 : 55; const pad = w > 820 && !$('panel').classList.contains('min') ? 176 : 0; camera.setViewOffset(w, h, pad, 0, w, h); camera.updateProjectionMatrix(); panelEdge = pad ? 1 - (2 * 420) / w : 1; }
function setQuality(q) { quality = q; renderer.shadowMap.enabled = q > 0; env.sun.castShadow = q > 0; scene.traverse((o) => o.material && (o.material.needsUpdate = true)); resize(); }
addEventListener('resize', resize); setQuality(quality);

// ---------- time of day: the real clock unless you move the slider ----------
let hour = null; const realHour = () => { const d = new Date(); return d.getHours() + d.getMinutes() / 60; }; const curHour = () => hour ?? realHour();
function applyHour() { const h = curHour(); env.setHour(h); town.setGlow(env.night); $('hour').value = h; $('clock').textContent = `${String(Math.floor(h) % 24).padStart(2, '0')}:${String(Math.floor((h % 1) * 60)).padStart(2, '0')}`; $('bNow').classList.toggle('on', hour == null); }
$('hour').oninput = (e) => { hour = +e.target.value; applyHour(); }; $('bNow').onclick = () => { hour = null; applyHour(); }; if (P.get('hour') != null) hour = +P.get('hour'); applyHour(); setInterval(() => hour == null && applyHour(), 20000);

// ---------- labels ----------
const mk = (cls, html, c = '') => { const el = document.createElement('div'); el.className = 'lab ' + cls; el.innerHTML = `<span style="--c:${c}">${html}</span>`; $('labels').appendChild(el); return el; };
const pv = V(), placeLab = (el, pos, far = 1e9) => { pv.copy(pos).project(camera); const d = camera.position.distanceTo(pos), hide = pv.z > 1 || d > far || Math.abs(pv.y) > 1 || pv.x < -1 || pv.x > panelEdge; el.style.display = hide ? 'none' : ''; if (!hide) { el._x = ((pv.x + 1) / 2) * innerWidth; el._y = ((1 - pv.y) / 2) * innerHeight; el.style.transform = `translate(${el._x.toFixed(1)}px,${el._y.toFixed(1)}px)`; el.style.zIndex = Math.max(0, 1000 - (d | 0)); } return !hide; };
const COL = ['#ff9477', '#8fb2ff', '#7fd08a', '#f0b648', '#d3a4ee', '#7fd0c8'];
const dLabs = W.districts.filter((d) => plan.plots[d.id]).map((d, i) => { const p = plan.plots[d.id]; return { el: mk('d', `${esc(d.id === '(root)' ? 'front desk (root)' : d.id)}<small>${d.files} files, ${fmt(d.loc)} lines</small>`, COL[i % 6]), pos: V(p.cx, 13, p.cz), w: d.loc, p }; }).sort((a, b) => b.w - a.w);
const hLabs = Array.from({ length: 9 }, () => mk('h', '')), selLab = mk('h', '');

// ---------- agents: the real roles, standing at their real houses. Only live events change what they show. ----------
const COATS = ['#c0473a', '#3f7a78', '#4f6d8f', '#7a5278', '#d98a3a', '#5d7a4a', '#a8433a', '#2f5d62', '#4a5fa0', '#8a2f2a'], events = {};
const people = W.agents.map((a, i) => {
  const h = town.houses[a.b]; if (!h) return null; const g = makePerson({ coat: COATS[i % 10], skin: i, hat: ['#3a2a1c', '#2b3a55', null, '#e0b13a', '#e0b13a', null, '#22262e', '#3c5a3a', null, '#7c2320'][i % 10], scale: 1.2 });
  const homePos = V(h.doorX + 2.1, 0, h.front + 1.7); g.position.copy(homePos); g.rotation.y = 0.3; scene.add(g);
  const ring = new THREE.Mesh(new THREE.RingGeometry(0.6, 0.78, 32).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#f0b648', transparent: true, opacity: 0.75, depthWrite: false })); ring.position.y = 0.05; g.add(ring);
  return { a, i, g, ring, h, homePos, el: mk('a', ''), status: 'no live data', bad: false, busyUntil: 0 };
});
const paintPerson = (p) => { p.el.className = 'lab a' + (p.bad ? ' bad' : ''); p.el.firstChild.innerHTML = `<em>${esc(p.status)}</em>${esc(p.a.name)}`; p.ring.material.color.set(p.bad ? '#ff3b2f' : p.lastEvent && !p.stale ? '#7fd08a' : '#f0b648'); }; people.forEach((p) => p && paintPerson(p));

// ---------- townsfolk: scenery only, they carry no information ----------
const R = rng(77), folk = []; const allPlots = Object.values(plan.plots);
for (let i = 0; i < 26; i++) {
  const g = makePerson({ coat: ['#8a7a5c', '#6f7f6a', '#7b6a78', '#5f7382', '#94705a'][i % 5], skin: i * 3 + 1, hair: ['#2a1d14', '#4b3420', '#8a6a3c', '#bdb6aa'][i % 4], hat: i % 3 === 0 ? '#6b5236' : null, scale: 1.05 + R() * 0.15 }); let a, b;
  if (i % 2) { const z = plan.avenues[i % plan.avenues.length] + (R() - 0.5) * 5; a = V(-plan.hx + 14, 0, z); b = V(plan.hx - 14, 0, z); } else { const p = allPlots[(i * 5) % allPlots.length], z = p.z0 + ((R() * p.rows) | 0) * 15 + 15 - 2.4; a = V(p.x0 - 3, 0, z); b = V(p.x0 + p.w + 3, 0, z); }
  scene.add(g); folk.push({ g, a, b, t: R(), dir: R() < 0.5 ? 1 : -1, v: 1.1 + R() * 0.7, len: a.distanceTo(b) });
}

// ---------- fire and smoke on a house whose agent reported a failure ----------
const puffTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), q = g.createRadialGradient(32, 32, 0, 32, 32, 32); q.addColorStop(0, 'rgba(255,255,255,1)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
const fires = new Map();
function setFire(h, on, smoke = false) { // smoke alone: a failure you were not here to see
  if (on && fires.has(h) && fires.get(h).smoke !== smoke) setFire(h, false);
  if (on && !fires.has(h)) { const g = new THREE.Group(), bits = Array.from({ length: 34 }, (_, i) => { const fire = !smoke && i < 18, s = new THREE.Sprite(new THREE.SpriteMaterial({ map: puffTex, transparent: true, depthWrite: false, color: fire ? '#ff8a2a' : '#3a3634', blending: fire ? THREE.AdditiveBlending : THREE.NormalBlending })); s.userData = { fire, t: Math.random(), x: (Math.random() - 0.5) * h.w * 0.8, z: (Math.random() - 0.5) * h.d * 0.8 }; g.add(s); return s; }); const l = new THREE.PointLight('#ff7a2a', smoke ? 0 : 90, 30, 1.6); l.position.y = 2; g.add(l); g.position.set(h.x, h.h - 1.4, h.z); scene.add(g); fires.set(h, { g, bits, l, smoke }); }
  if (!on && fires.has(h)) { const f = fires.get(h); scene.remove(f.g); f.bits.forEach((b) => b.material.dispose()); fires.delete(h); }
}
const missed = new Set(); // houses with a failure from while you were away, until you press Got it
const syncFires = () => { const bad = new Set(people.filter((p) => p && p.bad).map((p) => p.h)); [...fires.keys()].forEach((h) => bad.has(h) || missed.has(h) || setFire(h, false)); missed.forEach((h) => bad.has(h) || setFire(h, true, true)); bad.forEach((h) => setFire(h, true)); };

// ---------- selection: a light pillar, plus arcs to what it uses and what uses it ----------
const pillar = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 60, 16, 1, true).translate(0, 30, 0), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, vertexShader: 'varying float h; void main(){ h=position.y/60.; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'varying float h; void main(){ gl_FragColor=vec4(1.,.76,.3,.55*pow(1.-h,2.)); }' })); pillar.visible = false; scene.add(pillar);
const halo = new THREE.Mesh(new THREE.RingGeometry(0.93, 1, 4, 1).rotateX(-Math.PI / 2).rotateY(Math.PI / 4), new THREE.MeshBasicMaterial({ color: '#ffb52e', transparent: true, opacity: 0.9, depthWrite: false, side: THREE.DoubleSide })); halo.visible = false; scene.add(halo);
const links = new THREE.Group(), tourG = new THREE.Group(); scene.add(links, tourG); let dots = [], tourDots = [];
const topOf = (id) => { const h = town.houses[id]; return V(h.x, h.h + 0.4, h.z); };
const beamMat = (color) => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { c: { value: new THREE.Color(color) } }, vertexShader: 'varying float d; void main(){ vec4 p=modelViewMatrix*vec4(position,1.); d=length(p.xyz); gl_Position=projectionMatrix*p; }', fragmentShader: 'varying float d; uniform vec3 c; void main(){ gl_FragColor=vec4(c,.75*smoothstep(12.,34.,d)); }' }); // fades out close to the eye
const arc = (grp, list, a, b, color, r = 0.06) => { const m = a.clone().lerp(b, 0.5); m.y += 5 + a.distanceTo(b) * 0.22; const c = new THREE.QuadraticBezierCurve3(a, m, b); grp.add(new THREE.Mesh(new THREE.TubeGeometry(c, 36, r, 6), beamMat(color))); const d = new THREE.Mesh(new THREE.SphereGeometry(r * 3, 10, 8), new THREE.MeshBasicMaterial({ color: '#fff3d0' })); grp.add(d); list.push({ d, c, t: Math.random() }); };
const wipe = (g) => { g.children.forEach((c) => { c.geometry.dispose(); c.material.dispose(); }); g.clear(); };
let notes = store('lgworld.notes'), qStats = store('lgworld.quiz'), sel = null, who = null, tour = null, quiz = null, mode = 'fly', inside = null, fly = null, away = null, showAway = false;
const flags = new THREE.Group(); scene.add(flags);
function drawFlags() { wipe(flags); W.buildings.forEach((b) => { if (!notes[b.mod] || !town.houses[b.id]) return; const h = town.houses[b.id]; const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 2.4, 6), new THREE.MeshBasicMaterial({ color: '#5a4029' })), f = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 0.7), new THREE.MeshBasicMaterial({ color: '#ffc93c', side: THREE.DoubleSide })); pole.position.set(h.x, h.h + 1, h.z); f.position.set(h.x + 0.6, h.h + 1.8, h.z); flags.add(pole, f); }); } drawFlags();
function flyTo(t, dist = 34, high = 0.62) { const dir = V(Math.sin(orbit.getAzimuthalAngle()) * 0.8, high, Math.max(0.55, Math.cos(orbit.getAzimuthalAngle()))).normalize(); fly = { t: 0, a: orbit.target.clone(), b: t.clone(), ca: camera.position.clone(), cb: t.clone().addScaledVector(dir, dist), dur: Math.min(2.6, 0.9 + camera.position.distanceTo(t) / 260) }; }
function goto(bid) { const h = town.houses[bid]; if (inside) leave(false); if (mode === 'walk') { me.p.set(h.doorX, 0, h.front + 2.7); me.yaw = Math.PI; cam.yaw = 0.95; cam.pitch = 0.3; } else flyTo(V(h.x, h.h * 0.45, h.z)); }
function mark(bid) { wipe(links); dots = []; pillar.visible = halo.visible = bid != null; if (bid == null) return; const h = town.houses[bid]; pillar.position.set(h.x, h.h, h.z); halo.position.set(h.x, 0.09, h.z + 0.2); halo.scale.set((h.w + 2) * 0.707, 1, (h.d + 2.2) * 0.707); }
function select(bid, move = true) {
  if (tour) endTour(); quiz = null; who = null; showAway = false; sel = bid; mark(bid);
  if (bid != null) { const b = W.buildings[bid], go = (a, c) => [...new Set(a.map((q) => q[1]))].filter((x) => x != null && x !== bid && town.houses[x]).slice(0, 14).forEach((x) => arc(links, dots, c === '#ff9477' ? topOf(x) : topOf(bid), c === '#ff9477' ? topOf(bid) : topOf(x), c)); go(b.calls, '#8fb2ff'); go(b.calledby, '#ff9477'); if (move) goto(bid); }
  render();
}

// ---------- panel ----------
const chip = (q, c) => `<span class="chip ${c}" tabindex="0" data-b="${q[1]}">${esc(q[0])}</span>`, more = (a, n) => (n > a ? `<span class="chip tb">+${n - a} more</span>` : '');
const bindAll = (root) => { root.querySelectorAll('[data-b]').forEach((e) => { e.onclick = () => select(+e.dataset.b); e.onkeydown = (k) => k.key === 'Enter' && select(+e.dataset.b); }); root.querySelectorAll('[data-a]').forEach((e) => (e.onclick = () => showAgent(+e.dataset.a))); root.querySelectorAll('[data-tour]').forEach((e) => (e.onclick = () => startTour(e.dataset.tour))); };
function render() {
  const B = $('body'); $('scope').textContent = sel != null ? `Asking about ${W.buildings[sel].d}/${W.buildings[sel].name}. Local qwen4 answers.` : 'Asking about the whole code. Local qwen4 answers.';
  if (quiz) B.innerHTML = quizCard(); else if (tour) B.innerHTML = tourCard(); else if (who != null) B.innerHTML = agentCard(who); else if (sel != null) B.innerHTML = houseCard(W.buildings[sel]); else B.innerHTML = showAway ? awayCard() : welcome();
  bindAll(B); const on = (id, f) => { const e = $(id); if (e) e.onclick = f; };
  on('back', () => select(null)); on('enter', () => enter(sel)); on('leave', () => leave()); on('tprev', () => step(tour.i - 1)); on('tnext', () => step(tour.i + 1)); on('tend', () => { const back = tour.t.away; endTour(); select(null); if (back) openAway(); }); on('awayopen', openAway); on('awaywalk', walkAway); on('awayok', () => { missed.clear(); syncFires(); store2('lgworld.ack', away.now); away = null; select(null); }); B.querySelectorAll('[data-since]').forEach((e) => (e.onclick = () => loadAway(+e.dataset.since))); on('tenter', () => enter(tour.t.steps[tour.i].b)); on('quizgo', startQuiz); on('qnext', nextQ); on('qend', () => { quiz = null; mark(null); render(); });
  on('qshow', () => { const id = quiz.q.kind === 'who' ? quiz.q.explainRight : quiz.q.bid; mark(id); goto(id); }); B.querySelectorAll('.qopt').forEach((e) => (e.onclick = () => answer(+e.dataset.i)));
  on('exp', () => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify(notes, null, 2)], { type: 'application/json' })); a.download = 'life-graph-world-notes.json'; a.click(); });
  const n = $('note'); if (n) n.oninput = () => { const m = W.buildings[sel].mod, v = n.value.trim(); if (v) notes[m] = v; else delete notes[m]; localStorage.setItem('lgworld.notes', JSON.stringify(notes)); drawFlags(); };
}
const welcome = () => `<h3>Welcome, owner</h3><p>This town is life-graph. Each district is a folder and each house is a real file. One more floor means about twice as much code. Houses keep their place for good.</p>
<p><button id="awayopen">While you were away</button></p>
<h2>Walk a real path through the code</h2>${W.tours.map((t) => `<button class="tour" data-tour="${t.id}">${esc(t.title)}<small>${esc(t.intro)} ${t.steps.length} stops.</small></button>`).join('')}
<h2>Test yourself</h2><button id="quizgo">Quiz me</button>
<h2>The agents</h2>${W.agents.map((a, i) => `<span class="chip" data-a="${i}">${esc(a.name)}</span>`).join('')}
<h2>How to read the town</h2><p class="dim">Lit windows at night: changed in the last 30 days, and more light means more changes. Orange awning: the file has API routes. Round tower: over 1,400 lines. Grey barn: many small files together. Yellow flag: your note. Fire: a live failure. Smoke: a failure while you were away.</p><p class="dim">Trees, landmarks and people without a name are scenery.</p>
<p><span class="dim">${Object.keys(notes).length} notes written, kept in this browser.</span> <button id="exp">Export notes</button></p>`;
const houseCard = (b) => `<h3>${esc(b.name)}</h3><div class="dim">${esc(b.d)} <code>${esc(b.path)}</code></div><p>${esc(b.doc || 'No description in the code yet.')}</p>
<p>${inside ? '<button id="leave" class="on">Leave the house</button>' : '<button id="enter" class="on">Go inside</button>'} <button id="back">Close</button></p>
<div class="stat"><span><b>${fmt(b.loc)}</b>lines</span><span><b>${b.ncalls}</b>uses</span><span><b>${b.ncalledby}</b>used by</span>${b.nroutes ? `<span><b>${b.nroutes}</b>routes</span>` : ''}</div>
${b.last ? `<p class="dim">${b.rc} change${b.rc === 1 ? '' : 's'} in ${W.recent_days} days. Latest ${esc(b.last)}: ${esc(b.msg)}</p>` : '<p class="dim">No changes in the last 120 days.</p>'}
<h2>My note</h2><textarea id="note" rows="3" placeholder="What is this, in your words?">${esc(notes[b.mod] || '')}</textarea>
${b.calledby.length ? `<h2>Used by</h2>${b.calledby.map((q) => chip(q, 'up')).join('')}${more(b.calledby.length, b.ncalledby)}` : ''}${b.calls.length ? `<h2>Uses</h2>${b.calls.map((q) => chip(q, 'down')).join('')}${more(b.calls.length, b.ncalls)}` : ''}
${b.routes.length ? `<h2>API routes</h2>${b.routes.map((r) => `<div><code>${esc(r)}</code></div>`).join('')}` : ''}${b.defs.length ? `<h2>First parts in the file</h2><ul class="defs">${b.defs.map((d) => `<li><span>${esc(d[0])}</span><span class="dim">${d[2] === 'class' ? 'class' : 'function'}, line ${d[1]}</span></li>`).join('')}</ul>` : ''}
${b.tables.length || b.own_tables.length ? `<h2>Tables (approximate)</h2>${b.own_tables.map((t) => `<span class="chip tb">${esc(t)} (defined here)</span>`).join('')}${b.tables.map((t) => `<span class="chip tb">${esc(t)}</span>`).join('')}` : ''}${b.folded ? `<h2>Files inside (${b.folded.length})</h2><p>${b.folded.map(esc).join(', ')}</p>` : ''}`;
const agentCard = (i) => { const p = people[i], ev = events[p.a.name] || []; return `<h3>${esc(p.a.name)}</h3><p>${esc(p.a.role)}</p><code>${esc(p.a.path)}</code><h2>Right now</h2><p class="${p.bad ? 'sim' : ''}">${esc(p.status)}</p>${p.sim ? '<p class="sim">SIMULATION. This is not a real failure.</p>' : ''}
${ev.length ? `<h2>Last events</h2><ul class="defs">${ev.map((e) => `<li><span class="${e.bad ? 'sim' : ''}">${esc(e.type)}${e.src ? ', ' + esc(e.src) : ''}</span><span class="dim">${new Date(e.ts).toLocaleTimeString()}</span></li>`).join('')}</ul><p class="dim">Which agent owns an event is our own mapping, not something life-graph reports.</p>` : ''}<p class="dim">The role is written by hand and the file is real.</p><p><span class="chip" data-b="${p.a.b}">Open their house</span> <button id="back">Close</button></p>`; };
function showAgent(i) { const p = people[i]; if (!p) return; if (tour) endTour(); if (inside) leave(false); quiz = null; sel = null; showAway = false; mark(null); who = i; if (mode === 'walk') { me.p.copy(p.g.position).add(V(0, 0, 3.4)); cam.yaw = 0; } else flyTo(p.g.position.clone().add(V(0, 1.6, 0)), 11, 0.3); render(); }

// ---------- tours ----------
const LINK = { import: 'It imports it directly.', http: 'It calls it over HTTP.', named: 'It names it in a list of dotted names.', none: 'There is no direct link in the code.' };
function startTour(id) { const t = W.tours.find((x) => x.id === id); if (t) runTour(t); }
function runTour(t) { showAway = false; if (inside) leave(false); endTour(); quiz = null; who = null; wipe(links); dots = []; tour = { t, i: 0, labs: [] }; t.steps.forEach((s, k) => { if (s.frm != null) arc(tourG, tourDots, topOf(t.steps[s.frm].b), topOf(s.b), s.link === 'none' ? '#a8a8a8' : '#ffb52e', 0.15); tour.labs.push({ el: mk('n', String(k + 1)), pos: topOf(s.b).add(V(0, 2.4, 0)) }); }); step(0); }
function endTour() { if (!tour) return; tour.labs.forEach((l) => l.el.remove()); tour = null; wipe(tourG); tourDots = []; }
function step(i) { if (!tour || i < 0 || i >= tour.t.steps.length) return; tour.i = i; sel = tour.t.steps[i].b; tour.labs.forEach((l, k) => l.el.classList.toggle('cur', k === i)); mark(sel); goto(sel); render(); }
const tourCard = () => { const { t, i } = tour, s = t.steps[i], b = W.buildings[s.b], n = t.steps.length, f = s.frm != null ? W.buildings[t.steps[s.frm].b] : null; return `<div class="dim">${esc(t.title)}, stop ${i + 1} of ${n}</div><h3>${esc(b.d)}/${esc(b.name)}</h3><p style="font-size:14px">${esc(s.why)}</p>${f ? `<p class="dim">Reached from ${esc(f.name)}. ${LINK[s.link] || ''}</p>` : ''}<p class="dim">${esc(b.doc || '')}</p><p><button id="tprev" ${i ? '' : 'disabled'}>Back</button> <button id="tnext" class="on" ${i === n - 1 ? 'disabled' : ''}>Next stop</button> ${inside ? '<button id="leave">Leave the house</button>' : '<button id="tenter">Go inside</button>'} <button id="tend">End tour</button></p><code>${esc(b.path)}</code>`; };

// ---------- while you were away: what the relay heard, and what git changed, since your last visit ----------
const FEED = location.protocol === 'https:' ? `${location.origin}/feed` : `http://${location.hostname}:8498`, store2 = (k, v) => { try { localStorage.setItem(k, String(v)); } catch { /* private window */ } }, num = (k) => { try { return +localStorage.getItem(k) || 0; } catch { return 0; } };
let lastVisit = num('lgworld.seen') || Date.now() - 864e5, seenAt = Date.now(); const jobHouse = {}; W.buildings.filter((b) => b.d === 'workers').forEach((b) => b.defs.forEach((d) => (jobHouse[d[0]] = b.id)));
// you count as here only while the page is visible; coming back to an old tab, or waking the computer, is a new visit
function here() { if (document.hidden) return; const now = Date.now(); if (now - seenAt > 18e5 && !P.get('selftest')) { lastVisit = seenAt; if (!tour && !quiz && !inside) select(null); loadAway(lastVisit); } seenAt = now; store2('lgworld.seen', now); }
setInterval(here, 15000); document.addEventListener('visibilitychange', here);
const when = (ms) => new Date(ms).toLocaleString([], { weekday: 'short', hour: '2-digit', minute: '2-digit' }), span = (ms) => { const m = Math.max(1, Math.round(ms / 6e4)); return m < 90 ? plural(m, 'minute') : m < 2880 ? `${Math.round(m / 60)} hours` : `${Math.round(m / 1440)} days`; };
const plural = (n, w) => `${fmt(n)} ${w}${n === 1 ? '' : 's'}`;
const SAY = { 'driver:result': ['A coding run ended', 'A coding run failed'], 'driver:dispatched': ['A coding agent started'], 'driver:verification:passed': ['A coding run passed its checks'], 'driver:verification:failed': ['', 'A coding run failed its checks'], 'driver:approval:filed': ['Work was sent to you for approval'], 'approval:requested': ['Your approval was asked for'], 'approval:resolved': ['An approval was answered'], 'capture:received': ['Something was captured for memory'], 'memory:created': ['A memory was stored'], 'memory:pending': ['A memory waits for review'], 'watcher:completed': ['A watcher finished its check'], 'watcher:failed': ['', 'A watcher failed'], 'kernel:task:completed': ['An agent task finished'], 'kernel:task:failed': ['', 'An agent task failed'], 'kernel:task:timeout': ['', 'An agent task ran out of time'], 'kernel:schedule:fired': ['A scheduled job started'], 'capture:brief:composed': ['The daily brief was written'] };
const say = (g) => { const job = g.src.startsWith('worker.') ? g.src.slice(7).replaceAll('_', ' ') : ''; return job ? `The job "${job}" ${g.bad ? 'failed' : 'finished'}` : SAY[g.type]?.[g.bad ? 1 : 0] || g.type; };
const houseOf = (g) => { const job = jobHouse[g.src.replace('worker.', '')]; if (g.src.startsWith('worker.') && job != null) return job; const name = ownerOf(g); return name ? W.agents.find((a) => a.name === name)?.b ?? null : null; };
/** Pull requests and commits that touched the code since then, newest first; git days, not hours. */
function codeChanges(from) { const day = new Date(from).toISOString().slice(0, 10), by = new Map(); W.buildings.forEach((b) => { if (b.last && b.last >= day) { const k = b.last + b.msg; if (!by.has(k)) by.set(k, { day: b.last, msg: b.msg, ids: [] }); by.get(k).ids.push(b.id); } }); return [...by.values()].sort((a, b) => (a.day < b.day ? 1 : -1)); }
async function loadAway(from) {
  showAway = true; away = { from, wait: true, code: codeChanges(from), groups: [] }; const mine = away; if (sel == null && !tour && !quiz && who == null) render();
  try { const r = await fetch(`${FEED}/history?since=${Math.round(from)}`, { signal: AbortSignal.timeout(8000) }); if (!r.ok) throw new Error(r.status); Object.assign(mine, await r.json()); } catch { mine.err = true; } mine.wait = false; if (away !== mine) return;
  missed.clear(); const ack = num('lgworld.ack'); mine.groups.forEach((g) => { const h = g.bad && g.last > ack ? houseOf(g) : null; if (h != null && town.houses[h]) missed.add(town.houses[h]); }); syncFires(); if (showAway) render();
}
function openAway() { if (tour) endTour(); quiz = null; who = sel = null; mark(null); loadAway(away?.from ?? lastVisit); }
const awaySteps = () => [...away.groups.filter((g) => g.bad).map((g) => ({ b: houseOf(g), why: `${say(g)}${g.n > 1 ? `, ${g.n} times` : ''}. Last time: ${when(g.last)}.` })), ...away.code.flatMap((c) => { const id = [...c.ids].sort((x, y) => W.buildings[y].loc - W.buildings[x].loc)[0]; return [{ b: id, why: `Changed on ${c.day}: ${c.msg}${c.ids.length > 1 ? ` (${c.ids.length} houses, this is the biggest)` : ''}` }]; }).slice(0, 8)].filter((s) => s.b != null).map((s) => ({ ...s, link: 'start', frm: null }));
function walkAway() { const steps = awaySteps(); if (steps.length) runTour({ title: 'While you were away', steps, away: true }); }
function awayCard() {
  const a = away, bad = a.groups.filter((g) => g.bad), ok = a.groups.filter((g) => !g.bad), jobs = ok.filter((g) => g.type === 'worker:job:completed'), rest = ok.filter((g) => g.type !== 'worker:job:completed'), line = (g) => { const h = houseOf(g); return `<li><span>${esc(say(g))}${g.n > 1 ? ` <span class="dim">${fmt(g.n)} times</span>` : ''}${h != null ? ` <span class="chip" tabindex="0" data-b="${h}">${esc(W.buildings[h].name)}</span>` : ''}</span><span class="dim">${when(g.last)}</span></li>`; };
  const cut = (w) => (a.gaps || []).filter((g) => g[2] === w), sum = (gs) => gs.reduce((s, [x, y]) => s + y - x, 0), feedGap = cut('feed'), quiet = cut('worker'), late = !a.recording_since || a.recording_since > a.from, unsure = late || feedGap.length || quiet.length;
  const range = (gs) => `${gs.length > 1 ? `${plural(gs.length, 'time')}, ` : ''}${span(sum(gs))} in total, last ${when(gs.at(-1)[0])} to ${when(gs.at(-1)[1])}`;
  return `<h3>While you were away</h3><p class="dim">Since ${when(a.from)}, ${span(Date.now() - a.from)}.</p><p><button data-since="${lastVisit}">Last visit</button> <button data-since="${Date.now() - 864e5}">24 hours</button> <button data-since="${Date.now() - 6048e5}">7 days</button></p>
${a.wait ? '<p class="dim">Reading the history…</p>' : a.err ? '<p class="sim">The event history could not be read, so failures may be missing here. Check that the relay is running.</p>' : `<h2>Failures</h2>${bad.length ? `<ul class="defs">${bad.map(line).join('')}</ul>` : `<p>${!a.recording_since ? 'Unknown: nothing has been recorded yet.' : unsure ? 'None that were heard, but see below.' : 'None.'}</p>`}
${late && a.recording_since ? `<p class="dim">Recording began ${when(a.recording_since)}. Nothing is known from before that.</p>` : ''}${feedGap.length ? `<p class="${sum(feedGap) > 3e5 ? 'sim' : 'dim'}">Life-graph could not be heard (${range(feedGap)}). Anything that happened then is missing here.</p>` : ''}${quiet.length ? `<p class="sim">The background worker was silent (${range(quiet)}). It reports every few minutes, so it or Redis was probably down.</p>` : ''}
<h2>What happened</h2>${rest.length || jobs.length ? `<ul class="defs">${rest.map(line).join('')}</ul>${jobs.length ? `<p>${plural(jobs.length, 'scheduled job')} finished without reporting a problem.</p>` : ''}` : '<p>Nothing was heard.</p>'}`}
<h2>Code changes</h2>${a.code.length ? `${a.code.slice(0, 8).map((c) => `<p>${esc(c.msg)}<br><span class="dim">${c.day}, ${plural(c.ids.length, 'house')}</span> ${c.ids.slice(0, 3).map((i) => chip([W.buildings[i].name, i], '')).join('')}</p>`).join('')}${a.code.length > 8 ? `<p class="dim">${a.code.length - 8} more changes.</p>` : ''}` : '<p>None.</p>'}<p class="dim">Code was last read on ${W.generated}. Each house shows only its latest change.</p>
<p>${!a.wait && awaySteps().length ? '<button id="awaywalk" class="on">Walk me through it</button> ' : ''}${a.wait || a.err ? '' : '<button id="awayok">Got it</button>'}</p><p class="dim">Covers your own account and the shared worker jobs. A job that hides its own error counts as finished.</p>`;
}

// ---------- quiz ----------
function startQuiz() { endTour(); showAway = false; if (inside) leave(false); sel = who = null; mark(null); quiz = { n: 0, right: 0 }; nextQ(); }
function nextQ() { quiz.q = makeQuestion(W, { notes, stats: qStats }); quiz.pick = null; if (quiz.q) quiz.n++; mark(null); render(); }
function answer(i) { if (!quiz || quiz.pick != null) return; quiz.pick = i; const ok = i === quiz.q.answer, s = (qStats[quiz.q.mod] ||= { right: 0, wrong: 0 }); ok ? s.right++ : s.wrong++; quiz.right += ok; localStorage.setItem('lgworld.quiz', JSON.stringify(qStats)); render(); }
const quizCard = () => { const q = quiz.q; if (!q) return '<h3>Quiz</h3><p>No question could be built from the data.</p><button id="qend">End quiz</button>'; const d = quiz.pick != null, b = W.buildings[q.kind === 'who' ? q.explainRight : q.bid]; return `<div class="dim">Question ${quiz.n}, ${quiz.right} right so far</div><p style="font-size:14px;white-space:pre-wrap">${esc(q.prompt)}</p>${q.options.map((o, i) => `<button class="qopt ${d ? (i === q.answer ? 'r' : i === quiz.pick ? 'w' : '') : ''}" data-i="${i}">${esc(o)}</button>`).join('')}${d ? `<p><b>${quiz.pick === q.answer ? 'Right.' : 'Not this time.'}</b> ${esc(b.doc || '')}</p><code>${esc(b.path)}</code><p><button id="qnext" class="on">Next question</button> <button id="qshow">Take me there</button></p>` : ''}<p><button id="qend">End quiz</button></p>`; };

// ---------- ask ----------
let asking = false; const ansFmt = (t) => esc(t).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/`([^`]+)`/g, '<code>$1</code>').replace(/^#+\s*(.*)$/gm, '<b>$1</b>').replace(/\n/g, '<br>');
$('askf').onsubmit = async (e) => { e.preventDefault(); const q = $('askq').value.trim(); if (!q || asking) return; asking = true; $('askb').disabled = true; $('ans').innerHTML = '<p class="dim">Thinking…</p>'; const about = sel != null ? W.buildings[sel].name : 'the whole code'; try { const r = await fetch('../ask', { method: 'POST', signal: AbortSignal.timeout(130000), headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ question: q, bid: sel }) }), j = await r.json().catch(() => ({ error: 'unexpected reply (' + r.status + ')' })); if (!r.ok) throw new Error(j.error || r.status); const src = [...new Map(j.sources.map((x) => [x[1], x])).values()]; $('ans').innerHTML = `<p class="dim">${esc(q)} (about ${esc(about)})</p><p>${ansFmt(j.answer)}</p><p class="dim">${esc(j.model)}, ${(j.ms / 1000).toFixed(1)} s. It can be wrong, so check the file.</p>${src.map((x) => chip(x, '')).join('')}`; bindAll($('ans')); voice?.onAnswer(j.answer); } catch (err) { $('ans').innerHTML = `<p class="sim">No answer: ${esc(err.message)}. Check that the world server and qwen4 are running, then ask again.</p>`; } asking = false; $('askb').disabled = false; };

// ---------- walking ----------
const me = { p: V(0, 0, plan.hz - 7), yaw: Math.PI, v: 0, vy: 0, g: makePerson({ coat: '#f1e6cf', cape: '#d9a531', hair: '#4a3020', scale: 1 }) }, cam = { yaw: 0, pitch: 0.24, dist: 6.5 }, keys = new Set(), joy = { x: 0, y: 0 }; scene.add(me.g); me.g.visible = false;
const HINT = { fly: 'Drag to move around, right-drag to turn, wheel to zoom. Click any house or agent.', walk: 'WASD or arrows to walk, Shift to run, Space to jump, drag to look, E to go inside. F to fly.', in: 'Benches are functions, shelves are classes. Red doors lead to who uses this file, blue doors to what it uses.' };
orbit.mouseButtons = { LEFT: THREE.MOUSE.PAN, MIDDLE: THREE.MOUSE.DOLLY, RIGHT: THREE.MOUSE.ROTATE }; orbit.screenSpacePanning = false; orbit.touches = { ONE: THREE.TOUCH.PAN, TWO: THREE.TOUCH.DOLLY_ROTATE };
const setHint = () => ($('hint').textContent = HINT[inside ? 'in' : mode]);
function setMode(m) { if (m === 'fly' && inside) leave(false); const was = mode; mode = m; document.body.classList.toggle('walk', m === 'walk'); $('bFly').classList.toggle('on', m === 'fly'); $('bWalk').classList.toggle('on', m === 'walk'); orbit.enabled = m === 'fly'; me.g.visible = m === 'walk'; fly = null; if (m === 'walk') { if (sel != null) goto(sel); else if (!me.started) me.started = true; } else if (was === 'walk') { orbit.target.copy(me.p); camera.position.copy(me.p).add(V(0, 26, 38)); } setHint(); }
let before = 'fly', busyDoor = false;
function fade(f) { if (busyDoor) return; busyDoor = true; $('fade').classList.add('on'); setTimeout(() => { f(); $('fade').classList.remove('on'); busyDoor = false; }, P.get('nofade') ? 0 : 290); }
function enter(bid) { if (bid == null) return; fade(() => { if (inside) { inside.scene.remove(me.g); inside.dispose(); } else before = mode; if (mode !== 'walk') { sel = null; setMode('walk'); } if (tour && tour.t.steps[tour.i].b !== bid) endTour(); quiz = null; who = null; sel = bid; mark(bid); inside = { ...buildInterior(W, bid), bid }; inside.scene.add(me.g); me.p.copy(inside.start); me.yaw = Math.PI; cam.yaw = 0; cam.pitch = 0.42; rp.scene = inside.scene; const a = people.find((p) => p && p.a.b === bid); if (a) { const g = makePerson({ coat: COATS[a.i % 10], skin: a.i, scale: 1.3 }); g.position.set(1.6, 0, -inside.half[1] + 2.2); inside.npc = g; inside.scene.add(g); } $('labels').style.visibility = 'hidden'; $('mapw').style.visibility = 'hidden'; setHint(); render(); }); }
function leave(back = true) { if (!inside) return; const go = () => { const h = town.houses[inside.bid]; inside.scene.remove(me.g); inside.dispose(); inside = null; scene.add(me.g); rp.scene = scene; me.p.set(h.doorX, 0, h.front + 2.6); me.yaw = 0; cam.yaw = 0; $('labels').style.visibility = $('mapw').style.visibility = ''; if (back && before === 'fly') { mode = 'walk'; setMode('fly'); flyTo(V(h.x, h.h * 0.45, h.z)); } setHint(); render(); }; back ? fade(go) : go(); }
let near = null;
function act() { if (!near) return; if (near.kind === 'enter') enter(near.bid); else if (near.kind === 'door') enter(near.bid); else if (near.kind === 'exit') { before = 'walk'; leave(); } else if (near.kind === 'agent') showAgent(near.i); else { $('panel').classList.remove('min'); $('askq').value = near.kind === 'table' ? `What is the table ${near.name} used for here?` : `What does ${near.name} do?`; $('askq').focus(); } }
function findNear() {
  let best = null, bd = 1e9; const test = (o, x, z, r) => { const d = Math.hypot(me.p.x - x, me.p.z - z); if (d < r && d < bd) { bd = d; best = o; } };
  if (inside) inside.stations.forEach((s) => test(s, s.x, s.z, s.kind === 'door' || s.kind === 'exit' ? 1.5 : 1.9)); else { town.houses.forEach((h) => h && test({ kind: 'enter', bid: h.b.id, b: h.b }, h.doorX, h.front + 1.2, 2.3)); people.forEach((p, i) => p && test({ kind: 'agent', i, p }, p.g.position.x, p.g.position.z, 1.9)); }
  const key = best && (best.kind + (best.bid ?? best.name ?? best.i ?? '')); if (key === near?._k && !!best === !!near) return; near = best; if (near) near._k = key;
  const E = $('prompt'); E.style.display = near ? 'block' : 'none'; if (!near) return; const K = '<kbd>E</kbd>'; const n = near;
  E.innerHTML = n.kind === 'enter' ? `${K}Enter ${esc(n.b.name)}<small>${esc((n.b.doc || '').slice(0, 110))}</small>` : n.kind === 'agent' ? `${K}Talk to ${esc(n.p.a.name)}<small>${esc(n.p.a.role)}</small>` : n.kind === 'exit' ? `${K}Back to the street` : n.kind === 'door' ? `${K}Go to ${esc(n.name)}<small>It ${n.dir}.</small>` : n.kind === 'table' ? `${K}Ask about ${esc(n.name)}<small>Database table${n.own ? ', defined in this file' : ', used through an imported model'}</small>` : `${K}Ask about ${esc(n.name)}<small>${n.what}${n.line ? ', line ' + n.line : ''}</small>`;
}
$('prompt').onclick = act;
const okAt = (x, z) => (inside ? inside.ok(x, z) : Math.abs(x) < 440 && Math.abs(z) < 480 && env.height(x, z) > -2.9 && !town.blocked(x, z));
function walk(dt) {
  let fx = joy.x, fz = joy.y; const d = (...k) => k.some((q) => keys.has(q)); if (d('KeyW', 'ArrowUp')) fz -= 1; if (d('KeyS', 'ArrowDown')) fz += 1; if (d('KeyA', 'ArrowLeft')) fx -= 1; if (d('KeyD', 'ArrowRight')) fx += 1;
  const L = Math.hypot(fx, fz), run = d('ShiftLeft', 'ShiftRight') || L > 0.95 && (joy.x || joy.y), max = inside ? (run ? 6 : 3.6) : run ? 13 : 4.6; me.v += ((L > 0.1 ? max * Math.min(1, L) : 0) - me.v) * Math.min(1, dt * 9);
  if (L > 0.1) { const a = Math.atan2(fx, fz) + cam.yaw; let q = a - me.yaw; q = Math.atan2(Math.sin(q), Math.cos(q)); me.yaw += q * Math.min(1, dt * 12); me.dir = a; }
  if (me.v > 0.05) { const a = me.dir ?? me.yaw, n = Math.ceil((me.v * dt) / 0.2), s = (me.v * dt) / n; for (let i = 0; i < n; i++) { const nx = me.p.x + Math.sin(a) * s, nz = me.p.z + Math.cos(a) * s, stuck = !okAt(me.p.x, me.p.z); if (stuck || okAt(nx, me.p.z)) me.p.x = nx; if (stuck || okAt(me.p.x, nz)) me.p.z = nz; } }
  const gy = inside ? 0 : Math.max(env.height(me.p.x, me.p.z), -2.7); if (me.p.y <= gy + 0.02 && keys.has('Space')) me.vy = 6.2; me.vy -= 17 * dt; me.p.y += me.vy * dt; if (me.p.y < gy || (me.vy <= 0 && me.p.y < gy + 0.35 && me.v > 0)) { me.p.y = gy; me.vy = 0; }
  me.g.position.copy(me.p); me.g.rotation.y = me.yaw; me.g.animate(dt, me.v);
  const eye = V(me.p.x, me.p.y + 2.05, me.p.z), dir = V(Math.sin(cam.yaw) * Math.cos(cam.pitch), Math.sin(cam.pitch), Math.cos(cam.yaw) * Math.cos(cam.pitch)); let dist = inside ? Math.min(cam.dist, 5.5) : cam.dist;
  for (let k = 0.6; k <= dist; k += 0.3) { const x = eye.x + dir.x * k, y = eye.y + dir.y * k, z = eye.z + dir.z * k; const h = !inside && town.blocked(x, z, 0.15); if (inside ? Math.abs(x) > inside.half[0] - 0.35 || Math.abs(z) > inside.half[1] - 0.35 || y > inside.half[2] - 0.3 : (h && y < (h.h ?? 6)) || y < env.height(x, z) + 0.35) { dist = Math.max(0.7, k - 0.35); break; } }
  me.d = me.d == null || dist < me.d ? dist : me.d + (dist - me.d) * Math.min(1, dt * 4); camera.position.copy(eye).addScaledVector(dir, me.d); camera.lookAt(eye); me.g.children.forEach((c) => (c.visible = me.d > 1.2)); findNear();
}

// ---------- input ----------
const ray = new THREE.Raycaster(), mv = new THREE.Vector2(); let down = null, look = null;
const pickAt = (e) => { mv.set((e.clientX / innerWidth) * 2 - 1, 1 - (e.clientY / innerHeight) * 2); ray.setFromCamera(mv, camera); let best = null, bd = 1e9; people.forEach((p, i) => { if (!p) return; const d = ray.ray.distanceToPoint(p.g.position.clone().add(V(0, 1.3, 0))), k = p.g.position.distanceTo(camera.position); if (d < Math.max(0.9, k * 0.012) && k < bd) { best = { agent: i }; bd = k; } }); const h = town.pick(ray.ray); if (h && h.dist < bd - 4) best = { bid: h.h.b.id }; return best; };
canvas.addEventListener('pointerdown', (e) => { canvas.focus(); down = [e.clientX, e.clientY]; if (mode === 'walk') { look = [e.pointerId, e.clientX, e.clientY]; canvas.setPointerCapture(e.pointerId); } fly = null; });
canvas.addEventListener('pointermove', (e) => { if (look && look[0] === e.pointerId) { cam.yaw -= (e.clientX - look[1]) * 0.005; cam.pitch = Math.min(1.35, Math.max(-0.35, cam.pitch + (e.clientY - look[2]) * 0.004)); look[1] = e.clientX; look[2] = e.clientY; } });
canvas.addEventListener('pointerup', (e) => { look = null; if (!down || inside || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 5) return; const u = pickAt(e); if (!u) return; if (u.agent != null) showAgent(u.agent); else select(u.bid, mode === 'fly'); });
canvas.addEventListener('pointercancel', () => (look = null)); canvas.addEventListener('contextmenu', (e) => e.preventDefault());
canvas.addEventListener('wheel', (e) => { if (mode === 'walk') { e.preventDefault(); cam.dist = Math.min(22, Math.max(1, cam.dist * (e.deltaY > 0 ? 1.12 : 0.89))); } else fly = null; }, { passive: false });
const typing = (e) => /INPUT|TEXTAREA/.test(e.target.tagName) && e.target.type !== 'range';
addEventListener('keydown', (e) => { if (typing(e)) { if (e.key === 'Escape') e.target.blur(); return; } if (e.ctrlKey || e.metaKey || e.altKey) return; if (/^(Arrow|Space)/.test(e.code) && e.target.tagName !== 'BUTTON') e.preventDefault(); keys.add(e.code); if (e.repeat) return; if (e.code === 'KeyE' && mode === 'walk') { e.preventDefault(); act(); } if (e.code === 'KeyF') setMode(mode === 'fly' ? 'walk' : 'fly'); if (e.key === 'Escape') { if (inside) leave(); else select(null); } if (tour && mode === 'fly') { if (e.key === 'ArrowRight') step(tour.i + 1); if (e.key === 'ArrowLeft') step(tour.i - 1); } });
addEventListener('keyup', (e) => keys.delete(e.code)); addEventListener('blur', () => keys.clear());
{ const s = $('stick'), k = s.firstElementChild; const mvs = (e) => { const r = s.getBoundingClientRect(); let x = (e.clientX - r.left - 58) / 44, y = (e.clientY - r.top - 58) / 44; const l = Math.max(1, Math.hypot(x, y)); joy.x = x / l; joy.y = y / l; k.style.transform = `translate(${joy.x * 34}px,${joy.y * 34}px)`; }; s.onpointerdown = (e) => { s.setPointerCapture(e.pointerId); mvs(e); }; s.onpointermove = (e) => s.hasPointerCapture(e.pointerId) && mvs(e); s.onpointerup = s.onpointercancel = () => { joy.x = joy.y = 0; k.style.transform = ''; }; }
$('bFly').onclick = () => setMode('fly'); $('bWalk').onclick = () => { setMode('walk'); canvas.focus(); }; $('pmin').onclick = () => { const m = $('panel').classList.toggle('min'); $('pmin').textContent = m ? 'Info' : '–'; resize(); }; if (innerWidth <= 820) $('pmin').click();
$('bHome').onclick = () => { if (mode !== 'fly') setMode('fly'); select(null); fly = { t: 0, a: orbit.target.clone(), b: HOME.tgt.clone(), ca: camera.position.clone(), cb: HOME.pos.clone(), dur: 2 }; };
let heat = false; $('bHeat').onclick = () => { heat = !heat; $('bHeat').classList.toggle('on', heat); $('legend').style.display = heat ? 'block' : 'none'; town.paintHeat(heat); };
let sim = false; $('bSim').onclick = () => { sim = !sim; $('bSim').classList.toggle('on', sim); const p = people.find((q) => q && q.a.name === 'Stuck detector'); if (!p) return; p.bad = p.sim = sim; p.badUntil = 0; p.status = sim ? 'SIMULATED failure' : p.lastEvent ? 'quiet for 5+ min' : 'no live data'; paintPerson(p); syncFires(); if (sim) { showAgent(p.i); if (mode === 'fly') flyTo(V(p.h.x, 4, p.h.z), 30, 0.45); } else render(); };
$('q').oninput = () => { const t = $('q').value.trim().toLowerCase(), E = $('res'); if (t.length < 2) { E.style.display = 'none'; return; } const hits = W.buildings.map((b) => [(b.name.toLowerCase().includes(t) ? 4 : 0) + (b.mod.toLowerCase().includes(t) ? 2 : 0) + ((b.doc + ' ' + (b.folded || []).join(' ')).toLowerCase().includes(t) ? 1 : 0), b]).filter((x) => x[0]).sort((a, b) => b[0] - a[0] || b[1].loc - a[1].loc).slice(0, 12); E.innerHTML = hits.map(([, b]) => `<div data-b="${b.id}">${esc(b.name)}<small>${esc(b.d)}</small></div>`).join('') || '<div>No house matches that word.</div>'; E.style.display = 'block'; E.querySelectorAll('[data-b]').forEach((d) => (d.onclick = () => { select(+d.dataset.b); E.style.display = 'none'; $('q').value = ''; })); };
$('q').onkeydown = (e) => { if (e.key === 'Enter') $('res').querySelector('[data-b]')?.click(); };

// ---------- map ----------
const map = $('map'), mg = map.getContext('2d'); map.width = 360; map.height = Math.round((360 * plan.hz) / plan.hx); const base = document.createElement('canvas'); base.width = map.width; base.height = map.height; { const g = base.getContext('2d'), k = map.width / (plan.hx * 2); g.drawImage(town.groundCanvas, 0, 0, base.width, base.height); town.houses.forEach((h) => { if (!h) return; g.fillStyle = '#' + h.roofC.getHexString(); g.fillRect((h.x - h.w / 2 + plan.hx) * k, (h.z - h.d / 2 + plan.hz) * k, h.w * k, h.d * k); }); }
map.style.height = map.height / 2 + 'px'; const mx = (x) => ((x + plan.hx) / (plan.hx * 2)) * map.width, mz = (z) => ((z + plan.hz) / (plan.hz * 2)) * map.height;
function drawMap() { mg.drawImage(base, 0, 0); const dot = (x, z, c, r) => { mg.fillStyle = c; mg.strokeStyle = '#131b28'; mg.lineWidth = 2; mg.beginPath(); mg.arc(mx(x), mz(z), r, 0, 7); mg.fill(); mg.stroke(); }; people.forEach((p) => p && dot(p.g.position.x, p.g.position.z, p.bad ? '#ff3b2f' : '#fffaf0', p.bad ? 9 : 5)); if (sel != null) dot(town.houses[sel].x, town.houses[sel].z, '#f0b648', 8); const f = mode === 'walk' ? me.p : orbit.target, a = mode === 'walk' ? me.yaw : orbit.getAzimuthalAngle() + Math.PI; mg.save(); mg.translate(mx(f.x), mz(f.z)); mg.rotate(-a); mg.fillStyle = '#3fa7ff'; mg.strokeStyle = '#fff'; mg.beginPath(); mg.moveTo(0, 13); mg.lineTo(8, -8); mg.lineTo(-8, -8); mg.closePath(); mg.fill(); mg.stroke(); mg.restore(); }
map.onclick = (e) => { const r = map.getBoundingClientRect(), x = ((e.clientX - r.left) / r.width * 2 - 1) * plan.hx, z = ((e.clientY - r.top) / r.height * 2 - 1) * plan.hz; if (mode === 'walk') { me.p.set(x, 0, z); for (let q = 0; q < 30 && !okAt(me.p.x, me.p.z); q++) me.p.z += 0.7; } else flyTo(V(x, 0, z), 70); };

// ---------- live events: only {type, ts, src} ever arrive; nothing is invented when the feed is off ----------
const SRC = { dispatcher: 'Dev runner', driver: 'Dev runner', runner: 'Dev runner', dev_tasks: 'Dev runner', product_deploy: 'Dev runner', approvals: 'Approver', delegation: 'Approver', autonomy_pipeline: 'Approver', shadow: 'Approver', watcher_framework: 'Watcher', pr_watch: 'Watcher', research_engine: 'Watcher', process_manager: 'Scheduler', scheduler: 'Scheduler', 'worker.tick_dev_automation': 'Dev automation', workflow_engine: 'Orchestrator', agent: 'Orchestrator', messaging: 'Orchestrator', api: 'MCP desk', preference_store: 'MCP desk' };
const TYPE = [[/^(approval:|driver:approval|autonomy:action)/, 'Approver'], [/^(driver:|dev:)/, 'Dev runner'], [/^watcher:/, 'Watcher'], [/^(kernel:(task|schedule)|worker:job)/, 'Scheduler'], [/^agent:/, 'Orchestrator'], [/^(memory|session|intention|contradiction|preference|evidence|capture|transcript):/, 'MCP desk']], BAD = /(failed|fail|timeout|error)/;
const ownerOf = (ev) => SRC[ev.src] || (TYPE.find(([re]) => re.test(ev.type)) || [])[1];
function feed(ev) { if (!ev || typeof ev.type !== 'string') return; const name = ownerOf(ev), p = people.find((q) => q && q.a.name === name); if (!p) return; const bad = BAD.test(ev.type) || ev.bad === true, now = Date.now(); (events[name] ||= []).unshift({ type: ev.type, ts: ev.ts || now, bad, src: ev.src || '' }); events[name].length = Math.min(10, events[name].length); Object.assign(p, { lastEvent: now, stale: false, status: ev.type, bad, badUntil: bad ? now + 60000 : 0, sim: false, busyUntil: now + 12000 }); paintPerson(p); syncFires(); if (who === p.i) render(); }
setInterval(() => { const now = Date.now(); people.forEach((p) => { if (!p) return; if (p.bad && p.badUntil && now > p.badUntil) { p.bad = false; p.badUntil = 0; paintPerson(p); syncFires(); } if (p.lastEvent && !p.bad && !p.stale && now - p.lastEvent > 300000) { p.stale = true; p.status = 'quiet for 5+ min'; paintPerson(p); } }); }, 2000);
const live = (t, c = '') => { $('live').className = c; $('live').lastElementChild.textContent = t; };
if (P.get('selftest')) { live('SELF-TEST: fake events', 'sim'); setTimeout(() => { feed({ type: 'watcher:completed', src: 'pr_watch' }); feed({ type: 'driver:verification:failed', src: 'dispatcher' }); }, 600); }
else if (location.hostname) { live('live feed: connecting'); const es = new EventSource(`${FEED}/events`); es.onopen = () => live('live feed: connected', 'live'); es.onerror = () => { live('live feed: lost, trying again'); people.forEach((p) => { if (p && p.lastEvent && !p.sim) { p.stale = true; p.bad = false; p.status = 'feed lost'; paintPerson(p); } }); syncFires(); }; es.onmessage = (m) => { try { feed(JSON.parse(m.data)); } catch { /* ignore a malformed line */ } }; }

// ---------- loop ----------
camera.position.set(HOME.pos.x + 160, 300, HOME.pos.z + 170); orbit.target.copy(HOME.tgt); if (P.get('still')) camera.position.copy(HOME.pos); else fly = { t: 0, a: HOME.tgt.clone(), b: HOME.tgt.clone(), ca: camera.position.clone(), cb: HOME.pos.clone(), dur: 4 };
const clock = new THREE.Timer(); renderer.info.autoReset = false; let slow = 0, n = 0, t0 = performance.now(), labT = 0, nearH = [], frames = 0, fps = 0;
function layoutLabels(focus) {
  const far = mode === 'walk' ? 105 : 900, used = []; dLabs.forEach((l) => { const inIt = mode === 'walk' && Math.abs(me.p.x - l.p.cx) < l.p.w / 2 + 4 && Math.abs(me.p.z - l.p.cz) < l.p.d / 2 + 4; if (inIt) { l.el.style.display = 'none'; return; } if (placeLab(l.el, l.pos, far)) { const w = 62, h = 34; if (used.some(([x, y]) => Math.abs(x - l.el._x) < w * 1.75 && Math.abs(y - l.el._y) < h)) l.el.style.display = 'none'; else used.push([l.el._x, l.el._y]); } });
  people.forEach((p) => p && placeLab(p.el, p.g.position.clone().add(V(0, 2.95, 0)), p.bad ? 900 : mode === 'walk' ? 45 : 110)); if (tour) tour.labs.forEach((l) => placeLab(l.el, l.pos));
  const close = mode === 'walk' || camera.position.distanceTo(orbit.target) < 75; if (labT <= 0) { labT = 0.35; nearH = close ? town.houses.filter(Boolean).map((h) => [Math.hypot(h.x - focus.x, h.front - focus.z), h]).filter((q) => q[0] < 34 && q[1].b.id !== sel).sort((a, b) => a[0] - b[0]).slice(0, 9) : []; } hLabs.forEach((el, i) => { const q = nearH[i]; if (!q) { el.style.display = 'none'; return; } if (el._b !== q[1].b.id) { el._b = q[1].b.id; el.firstChild.textContent = q[1].b.name; } placeLab(el, V(q[1].x, 3.5, q[1].front + 0.4), 60); });
  if (sel != null && !tour) { selLab.firstChild.textContent = W.buildings[sel].name; placeLab(selLab, topOf(sel).add(V(0, 1.6, 0))); } else selLab.style.display = 'none';
}
function frame() {
  clock.update(); renderer.info.reset(); const dt = Math.min(clock.getDelta(), 0.06), t = clock.getElapsed(), now = Date.now(); frames++;
  if (fly) { fly.t = Math.min(1, fly.t + dt / fly.dur); const k = fly.t < 0.5 ? 4 * fly.t ** 3 : 1 - (-2 * fly.t + 2) ** 3 / 2; orbit.target.lerpVectors(fly.a, fly.b, k); camera.position.lerpVectors(fly.ca, fly.cb, k); if (fly.t >= 1) fly = null; }
  if (mode === 'walk') walk(dt); else { if (!tour && keys.size) { const s = camera.position.distanceTo(orbit.target) * dt * 0.9, a = orbit.getAzimuthalAngle(), m = V(); if (keys.has('KeyW') || keys.has('ArrowUp')) m.z -= s; if (keys.has('KeyS') || keys.has('ArrowDown')) m.z += s; if (keys.has('KeyA') || keys.has('ArrowLeft')) m.x -= s; if (keys.has('KeyD') || keys.has('ArrowRight')) m.x += s; if (m.lengthSq()) fly = null; m.applyAxisAngle(V(0, 1, 0), a); orbit.target.add(m); camera.position.add(m); } orbit.target.x = THREE.MathUtils.clamp(orbit.target.x, -420, 420); orbit.target.z = THREE.MathUtils.clamp(orbit.target.z, -440, 440); orbit.update(); const g = env.height(camera.position.x, camera.position.z) + 2; if (camera.position.y < g) camera.position.y = g; near = null; $('prompt').style.display = 'none'; }
  if (inside) { inside.npc?.animate(dt, 0, 'work'); } else {
    const focus = mode === 'walk' ? me.p : orbit.target, span = mode === 'walk' ? 70 : camera.position.distanceTo(orbit.target) * 1.05; env.update(dt, t, focus, span, camera.position); town.detail(mode === 'walk' || camera.position.distanceTo(focus) < 190); town.update(dt, t, mode === 'walk' ? me.p : orbit.target, env.night, curHour() * 60);
    people.forEach((p) => { if (!p) return; p.g.visible = p.g.position.distanceTo(camera.position) < 420; const busy = now < p.busyUntil; p.g.animate(dt, 0, p.bad ? 'wave' : busy ? 'work' : ''); p.g.position.y = busy && !p.bad ? Math.abs(Math.sin(t * 6)) * 0.12 : 0; if (p.bad) p.ring.scale.setScalar(1 + 0.5 * Math.abs(Math.sin(t * 4))); else p.ring.scale.setScalar(1); });
    folk.forEach((f) => { f.t += (f.dir * f.v * dt) / f.len; if (f.t > 1 || f.t < 0) { f.dir *= -1; f.t = Math.min(1, Math.max(0, f.t)); } f.g.position.lerpVectors(f.a, f.b, f.t); f.g.position.z += f.dir * 0.5; f.g.rotation.y = f.dir > 0 ? Math.PI / 2 : -Math.PI / 2; f.g.visible = f.g.position.distanceTo(camera.position) < 200; if (f.g.visible) f.g.animate(dt, f.v); });
    [...dots, ...tourDots].forEach((d) => { d.t = (d.t + dt * 0.35) % 1; d.c.getPoint(d.t, d.d.position); }); flags.children.forEach((f, i) => { if (i % 2) f.rotation.y = Math.sin(t * 2 + i) * 0.3; });
    fires.forEach((f) => { f.l.intensity = f.smoke ? 0 : 80 + Math.sin(t * 17) * 25; f.bits.forEach((s) => { const u = s.userData; u.t += dt * (u.fire ? 0.9 : 0.32); if (u.t > 1) u.t -= 1; const k = u.t; s.position.set(u.x * (1 - k * 0.5) + (u.fire ? 0 : k * 3), u.fire ? k * 3.4 : 2 + k * 11, u.z * (1 - k * 0.5)); s.scale.setScalar(u.fire ? 2.4 * (1 - k * 0.75) : 1.6 + k * 4.5); s.material.opacity = u.fire ? 0.8 * (1 - k) : 0.55 * (1 - k); }); });
    labT -= dt; layoutLabels(focus); if (frames % 6 === 0) drawMap();
  }
  if (quality === 2) composer.render(); else renderer.render(inside ? inside.scene : scene, camera);
  n++; const el = performance.now() - t0; if (el > 2500) { fps = (n * 1000) / el; if (!P.get('q') && !document.hidden && fps < 28 && quality > 0) { if (++slow > 1) { slow = 0; setQuality(quality - 1); } } else slow = 0; n = 0; t0 = performance.now(); }
  requestAnimationFrame(frame);
}
render(); { const f = fly; setMode('fly'); fly = f; } if (P.get('heat')) $('bHeat').click();
const byName = (s) => W.buildings.find((b) => b.mod.endsWith(s));
if (P.get('walk')) setMode('walk'); if (P.get('open')) { const b = byName(P.get('open')); if (b) select(b.id); } if (P.get('tour')) { startTour(P.get('tour')); if (P.get('step')) step(+P.get('step')); } if (P.get('enter')) { const b = byName(P.get('enter')); if (b) enter(b.id); }
if (!P.get('selftest') && location.hostname && (P.get('away') || (!['open', 'tour', 'enter', 'walk'].some((k) => P.get(k)) && Date.now() - lastVisit > 18e5))) loadAway(P.get('away') ? Date.now() - +P.get('away') * 36e5 : lastVisit);
window.__world = { smoke: () => [...missed].map((h) => h.b.name), W, town, plan, me, cam, camera, orbit, select, enter, leave, act, setMode, startTour, step, feed, okAt, env, setHour: (h) => { hour = h; applyHour(); }, state: () => ({ mode, inside: inside?.bid ?? null, sel, near: near && { kind: near.kind, bid: near.bid, name: near.name }, frames, fps, quality, calls: renderer.info.render.calls, tris: renderer.info.render.triangles }) };
requestAnimationFrame(frame);

// ---------- voice ----------
voice = initVoice({
  setMode: (m) => setMode(m),
  overview: () => $('bHome')?.click(),
  startQuiz: () => startQuiz(),
  toggleHeat: () => $('bHeat')?.click(),
  startTour: (id) => startTour(id),
  findAndGo: (q) => {
    const ql = q.toLowerCase();
    const b = W.buildings.find((x) => x.name.toLowerCase().includes(ql) || x.mod.toLowerCase().includes(ql));
    if (!b) return false;
    select(b.id, true);
    return true;
  },
});
