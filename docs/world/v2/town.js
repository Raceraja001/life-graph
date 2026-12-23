// The town: every house is a real file, every district a real folder. Trees, lamps, landmarks and townsfolk are scenery.
import * as THREE from 'three';
import { mergeGeometries } from './vendor/BufferGeometryUtils.js';
import { Batch, rng } from './env.js';

const ROWS = [ // back of the town (z-) to the front (z+): what talks to the outside sits nearest the beach
  ['workers', 'jobs', 'watchers', 'cold_start'],
  ['storage', 'models', 'core', 'config', 'evals'],
  ['extraction', 'scoring', 'llm', 'drivers', 'tools'],
  ['autonomy', 'services', 'agents', 'kernel', 'self_improving'],
  ['cli', 'connectors', '(root)', 'api', 'integrations'],
];
export const LOTW = 10.5, LOTD = 15, GAPX = 20, GAPZ = 20;
const ROOFS = ['#b5533c', '#4f6d8f', '#5d7a4a', '#b9803a', '#7a5278', '#3f7a78', '#8a4a3a', '#556070'];
const WALLS = ['#f3e6cc', '#efe0c8', '#e9dcc4', '#f5ead8', '#e6d3b3'];
const hash = (s) => [...s].reduce((a, c) => (a * 31 + c.charCodeAt(0)) >>> 0, 7);
/** One extra floor = twice as much code: 1 floor below ~170 lines, then 340, 680, 1,360, 2,720. */
export const floorsOf = (loc) => Math.max(1, Math.min(6, Math.round(Math.log2(Math.max(loc, 1) / 120)) + 1));

export function planTown(W) {
  const byD = {}; W.buildings.forEach((b) => (byD[b.d] ||= []).push(b));
  Object.values(byD).forEach((a) => a.sort((x, y) => (!!x.folded - !!y.folded) || y.loc - x.loc));
  // Every district's size is fixed by the generator, so no house ever moves. Without that data: sized to fit.
  const size = W.plots || Object.fromEntries(Object.entries(byD).map(([d, a]) => { const cols = Math.max(2, Math.ceil(Math.sqrt(a.length * 1.9))); return [d, [cols, Math.ceil(a.length / cols), 0]]; }));
  const first = (d) => size[d] && !size[d][2], known = new Set(ROWS.flat().filter(first)), rest = Object.keys(size).filter((d) => !known.has(d)).sort((a, b) => size[a][2] - size[b][2] || (a < b ? -1 : 1));
  const make = (r) => r.map((id) => ({ id, cols: size[id][0], rows: size[id][1], w: size[id][0] * LOTW, d: size[id][1] * LOTD }));
  const rows = ROWS.map((r) => make(r.filter(first))).filter((r) => r.length), depth = (r) => Math.max(...r.map((p) => p.d)), width = (r) => r.reduce((s, p) => s + p.w + GAPX, -GAPX);
  const totalD = rows.reduce((s, r) => s + depth(r) + GAPZ, -GAPZ), plots = {}, avenues = [], hx = Math.max(...rows.map(width)) / 2 + 14;
  const put = (p, x, z) => { plots[p.id] = { ...p, cx: x + p.w / 2, cz: z + p.d / 2, x0: x, z0: z }; };
  let z = -totalD / 2;
  rows.forEach((r, i) => { let x = -width(r) / 2; r.forEach((p) => { put(p, x, z); x += p.w + GAPX; }); z += depth(r) + GAPZ; if (i < rows.length - 1) avenues.push(z - GAPZ / 2); });
  // Folders added after the town was built stand in rows behind it, filled from the left and lined up on the
  // avenue in front of them, so one more never shifts another.
  let front = -totalD / 2 - GAPZ, back = -totalD / 2, x = null;
  make(rest).forEach((p) => {
    if (x == null || x + p.w > hx - 14) { if (x != null) front = back - GAPZ; avenues.unshift(front + GAPZ / 2); x = 14 - hx; }
    put(p, x, front - p.d); back = Math.min(back, front - p.d); x += p.w + GAPX;
  });
  return { byD, plots, avenues: [...avenues, totalD / 2 + 7], hx, hz: Math.max(totalD / 2, -back) + 14 };
}

// ---------- textures drawn in code ----------
const canvas = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); return c; };
const tex = (c, rx = 1, ry = 1) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.anisotropy = 4; return t; };
const R = rng(5);
export const plasterTex = () => tex(canvas(256, 256, (g, w, h) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); for (let i = 0; i < 5200; i++) { g.fillStyle = `rgba(${R() < 0.5 ? '90,70,45' : '255,255,255'},${R() * 0.07})`; g.fillRect(R() * w, R() * h, 2 + R() * 16, 1 + R() * 5); } const s = g.createLinearGradient(0, h, 0, h * 0.75); s.addColorStop(0, 'rgba(90,70,45,.28)'); s.addColorStop(1, 'rgba(90,70,45,0)'); g.fillStyle = s; g.fillRect(0, 0, w, h); }));
const tileTex = () => tex(canvas(256, 256, (g, w, h) => { g.fillStyle = '#d8d8d8'; g.fillRect(0, 0, w, h); for (let y = 0; y < 8; y++) for (let x = -1; x < 9; x++) { const v = 185 + R() * 70, px = x * 32 + (y % 2) * 16, py = y * 32; g.fillStyle = `rgb(${v},${v},${v})`; g.fillRect(px + 1, py, 30, 30); g.fillStyle = 'rgba(0,0,0,.28)'; g.fillRect(px, py + 28, 32, 4); g.fillStyle = 'rgba(0,0,0,.12)'; g.fillRect(px, py, 2, 32); } }), 0.5, 0.5);
const stoneTex = () => tex(canvas(256, 256, (g, w, h) => { g.fillStyle = '#8d8779'; g.fillRect(0, 0, w, h); for (let y = 0; y < 6; y++) for (let x = -1; x < 6; x++) { const v = 150 + R() * 70; g.fillStyle = `rgb(${v},${v * 0.97},${v * 0.9})`; g.fillRect(x * 48 + (y % 2) * 24 + 2, y * 43 + 2, 44, 39); } }));

function paintGround(plan) { // the street map: also used as the minimap
  const { hx, hz, plots, avenues } = plan, K = 4096 / (Math.max(hx, hz) * 2);
  return canvas(Math.round(hx * 2 * K), Math.round(hz * 2 * K), (g, w, h) => {
    const X = (x) => (x + hx) * K, Z = (z) => (z + hz) * K, r = rng(3);
    g.fillStyle = '#7fa04f'; g.fillRect(0, 0, w, h); g.save();
    for (let i = 0; i < 24000; i++) { g.fillStyle = `rgba(${r() < 0.5 ? '60,95,35' : '170,190,95'},${r() * 0.22})`; g.beginPath(); g.arc(r() * w, r() * h, r() * 1.4 * K, 0, 7); g.fill(); }
    const road = (x, z, ww, dd, edge = 0.35) => { g.fillStyle = '#8f8268'; g.fillRect(X(x - edge), Z(z - edge), (ww + edge * 2) * K, (dd + edge * 2) * K); };
    const cobble = (x, z, ww, dd) => { g.fillStyle = '#c4b492'; g.fillRect(X(x), Z(z), ww * K, dd * K); const n = Math.min(9000, ww * dd * 3); for (let i = 0; i < n; i++) { const v = 165 + r() * 45; g.fillStyle = `rgba(${v},${v * 0.92},${v * 0.76},.8)`; g.fillRect(X(x + r() * (ww - 0.5)), Z(z + r() * (dd - 0.4)), (0.3 + r() * 0.35) * K, (0.22 + r() * 0.22) * K); } };
    const all = []; const P = Object.values(plots);
    avenues.forEach((z) => all.push([-hx + 7, z - 3.5, hx * 2 - 14, 7]));
    P.forEach((p) => { for (let i = 0; i < p.rows; i++) all.push([p.x0 - 4, p.z0 + i * LOTD + LOTD - 4.6, p.w + 8, 4.2]); const a = avenues.find((v) => v > p.z0 + p.d) ?? avenues.at(-1), up = [...avenues].reverse().find((v) => v < p.z0) ?? p.z0; [-7, p.w + 3].forEach((o) => all.push([p.x0 + o, up, 4, a - up])); });
    plan.roads = all; all.forEach((q) => road(...q)); all.forEach((q) => cobble(...q)); g.restore();
    g.globalCompositeOperation = 'destination-out'; const F = 7 * K; // fade into the meadow
    [[0, 0, 0, F, w, F], [0, h, 0, h - F, w, F], [0, 0, F, 0, F, h], [w, 0, w - F, 0, F, h]].forEach(([x1, y1, x2, y2], i) => { const q = g.createLinearGradient(x1, y1, x2, y2); q.addColorStop(0, 'rgba(0,0,0,1)'); q.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = q; g.fillRect(i === 3 ? w - F : 0, i === 1 ? h - F : 0, i < 2 ? w : F, i < 2 ? F : h); }); g.globalCompositeOperation = 'source-over';
  });
}

// ---------- shapes ----------
const box = (w, h, d, x = 0, y = 0, z = 0) => new THREE.BoxGeometry(w, h, d).translate(x, y, z);
const cyl = (r1, r2, h, n, x = 0, y = 0, z = 0) => new THREE.CylinderGeometry(r1, r2, h, n).translate(x, y, z);
const paint = (geo, color) => { const g = geo.index ? geo.toNonIndexed() : geo, c = new THREE.Color(color), n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) a.set([c.r, c.g, c.b], i * 3); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); return g; };
export const solid = (parts, opts = {}) => { const m = new THREE.Mesh(mergeGeometries(parts.map(([g, c]) => paint(g, c))), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.9, ...opts })); m.castShadow = m.receiveShadow = true; return m; };
const gable = () => { const s = new THREE.Shape(); s.moveTo(-0.5, 0); s.lineTo(0, 1); s.lineTo(0.5, 0); s.closePath(); return new THREE.ExtrudeGeometry(s, { depth: 1, bevelEnabled: false }).translate(0, 0, -0.5); };
const roofShell = () => { const s = new THREE.Shape(); [[-0.5, 0], [0, 1], [0.5, 0], [0.5, 0.12], [0, 1.12], [-0.5, 0.12]].forEach((p, i) => (i ? s.lineTo(...p) : s.moveTo(...p))); s.closePath(); const g = new THREE.ExtrudeGeometry(s, { depth: 1, bevelEnabled: false }).translate(0, 0, -0.5), p = g.attributes.position, uv = g.attributes.uv; for (let i = 0; i < p.count; i++) uv.setXY(i, p.getZ(i) * 7, p.getY(i) * 5); return g; };

export function buildTown(scene, W, plan, env) {
  const { byD, plots, avenues, hx, hz } = plan; const r = rng(21);
  const groundCanvas = paintGround(plan), gt = tex(groundCanvas); gt.anisotropy = 8;
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(hx * 2, hz * 2).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ map: gt, roughness: 1, transparent: true, polygonOffset: true, polygonOffsetFactor: -2 })); ground.position.y = 0.02; ground.receiveShadow = true; scene.add(ground);

  const wood = new THREE.MeshStandardMaterial({ color: '#5a4029', roughness: 1 });
  const lit = new THREE.MeshStandardMaterial({ color: '#6b5a36', emissive: '#ffb648', emissiveIntensity: 0, roughness: 0.3 }), dark = new THREE.MeshStandardMaterial({ color: '#2f4456', roughness: 0.15, metalness: 0.35 });
  const lampMat = new THREE.MeshStandardMaterial({ color: '#fff0c8', emissive: '#ffc566', emissiveIntensity: 0 });
  const unit = box(1, 1, 1, 0, 0.5, 0), plaster = new THREE.MeshStandardMaterial({ map: plasterTex(), roughness: 0.95 });
  const B = {
    base: new Batch(unit, new THREE.MeshStandardMaterial({ map: stoneTex(), roughness: 1 })), wall: new Batch(unit, plaster), gab: new Batch(gable(), plaster),
    roof: new Batch(roofShell(), new THREE.MeshStandardMaterial({ map: tileTex(), roughness: 0.85 })), beam: new Batch(unit, wood), door: new Batch(unit, new THREE.MeshStandardMaterial({ roughness: 0.8 })),
    frame: new Batch(unit, new THREE.MeshStandardMaterial({ color: '#f7f0e2', roughness: 0.9 }), false), lit: new Batch(unit, lit, false), dark: new Batch(unit, dark, false),
    cone: new Batch(new THREE.ConeGeometry(0.72, 1, 10).translate(0, 0.5, 0), new THREE.MeshStandardMaterial({ roughness: 0.85, flatShading: true })), drum: new Batch(new THREE.CylinderGeometry(0.5, 0.5, 1, 12).translate(0, 0.5, 0), plaster),
    sill: new Batch(unit, wood, false), mull: new Batch(unit, new THREE.MeshStandardMaterial({ color: '#f7f0e2' }), false),
    post: new Batch(cyl(0.06, 0.09, 1, 6, 0, 0.5, 0), new THREE.MeshStandardMaterial({ color: '#2b2f36', roughness: 0.6 })), lamp: new Batch(new THREE.SphereGeometry(0.22, 10, 8), lampMat, false),
    bush: new Batch(new THREE.IcosahedronGeometry(0.5, 1), new THREE.MeshStandardMaterial({ roughness: 1, flatShading: true })), flower: new Batch(new THREE.IcosahedronGeometry(0.11, 0), new THREE.MeshStandardMaterial({ roughness: 1 }), false),
  };
  const houses = [], lamps = [];
  const addWindow = (x, y, z, face, on, s = 1) => { // face: 0 front, 1 right, 2 back, 3 left
    const w = 0.92 * s, h = 1.18 * s, a = face % 2 ? Math.PI / 2 : 0, dx = [0, 1, 0, -1][face], dz = [1, 0, -1, 0][face];
    B.frame.add(x, y, z, w + 0.24, h + 0.24, 0.14, a); (on ? B.lit : B.dark).add(x + dx * 0.05, y + 0.12, z + dz * 0.05, w, h, 0.12, a);
    B.mull.add(x + dx * 0.1, y + 0.1, z + dz * 0.1, 0.07, h, 0.06, a); B.mull.add(x + dx * 0.1, y + 0.1 + h / 2, z + dz * 0.1, w, 0.07, 0.06, a);
    B.sill.add(x + dx * 0.08, y - 0.12, z + dz * 0.08, w + 0.4, 0.1, 0.3, a);
  };
  W.buildings.forEach((b) => {
    const p = plots[b.d], i = b.slot ?? byD[b.d].indexOf(b), col = i % p.cols, row = Math.floor(i / p.cols), rh = rng(hash(b.mod));
    const roofC = new THREE.Color(ROOFS[hash(b.d) % ROOFS.length]).offsetHSL((rh() - 0.5) * 0.025, 0, (rh() - 0.5) * 0.07), wallC = new THREE.Color(WALLS[(rh() * WALLS.length) | 0]);
    const fold = !!b.folded, fl = fold ? 1 : floorsOf(b.loc), FH = 2.75, w = fold ? 8.2 : 5.4 + Math.min(fl, 5) * 0.32 + rh() * 0.5, d = fold ? 7 : 5.3 + fl * 0.2;
    const x = p.x0 + LOTW * (col + 0.5) + (rh() - 0.5) * 0.9, front = p.z0 + LOTD * row + LOTD - 6.2, z = front - d / 2; if (fold) { roofC.set('#7c776c'); wallC.set('#b9ae9a'); }
    const H = { b, x, z, w, d, fl, front, wall: [], gab: [], roof: [], cones: [], wallC, roofC }; let y = 0;
    B.base.add(x, 0, z, w + 0.35, 0.5, d + 0.35); y = 0.5; const litShare = !b.rc ? 0 : b.rc === 1 ? 0.35 : b.rc <= 3 ? 0.65 : 1;
    for (let f = 0; f < fl; f++) {
      const g = f ? 0.22 * Math.min(f, 2) : 0, ww = w + g, dd = d + g; // upper floors lean out a little, like old towns
      H.wall.push(B.wall.add(x, y, z, ww, FH, dd, 0, wallC)); if (f || fold) B.beam.add(x, y - 0.1, z, ww + 0.16, 0.22, dd + 0.16);
      [[-1, 1], [1, 1], [-1, -1], [1, -1]].forEach(([sx, sz]) => B.beam.add(x + sx * ww / 2, y, z + sz * dd / 2, 0.24, FH, 0.24));
      const n = ww > 6.3 ? 3 : 2, wy = y + 0.85;
      for (let k = 0; k < n; k++) { const wx = x + (k - (n - 1) / 2) * (ww / n) * 0.98; if (f || (n === 3 ? k !== 1 : k === 1)) addWindow(wx + (n === 2 && !f ? 0.15 : 0), wy, z + dd / 2, 0, rh() < litShare); addWindow(wx, wy, z - dd / 2, 2, rh() < litShare); }
      [-0.23, 0.23].forEach((k) => { addWindow(x + ww / 2, wy, z + k * dd, 1, rh() < litShare); addWindow(x - ww / 2, wy, z + k * dd, 3, rh() < litShare); });
      if (f && rh() < 0.55) { const s = ww / 2 - 0.55; [-1, 1].forEach((q) => B.beam.add(x + q * s, y + 0.1, z + dd / 2 + 0.03, 0.14, FH * 0.95, 0.1, 0, null, 0, q * 0.32)); }
      y += FH;
    }
    const top = fl > 1 ? 0.22 * Math.min(fl - 1, 2) : 0, ww = w + top, dd = d + top, across = rh() < 0.5 || fold, pitch = (fold ? 2.1 : 2.5 + rh() * 0.9), a = across ? Math.PI / 2 : 0, sw = across ? dd : ww, sd = across ? ww : dd;
    H.gab.push(B.gab.add(x, y, z, sw, pitch, sd, a, wallC)); H.roof.push(B.roof.add(x, y - 0.18, z, sw + 1.1, pitch + 0.36, sd + 1, a, roofC));
    if (!across) addWindow(x, y + 0.45, z + dd / 2, 0, rh() < litShare, 0.75);
    if (!fold) { const cx = x + (rh() < 0.5 ? -1 : 1) * ww * 0.27, cz = z - dd * 0.2; B.base.add(cx, y + 0.3, cz, 0.75, pitch + 0.5, 0.75); H.chimney = new THREE.Vector3(cx, y + pitch + 0.9, cz); }
    H.h = y + pitch; const n0 = w > 6.3 ? 3 : 2, dx = n0 === 3 || fold ? x : x - w * 0.25; H.doorX = dx;
    const dc = fold ? '#6e5a41' : ['#7d3b2c', '#2f5d62', '#39583a', '#6a4a86', '#9a6a2a'][(rh() * 5) | 0], dw = fold ? 2.6 : 1.25; H.doorIdx = B.door.add(dx, 0.5, front, dw, 2.15, 0.18, 0, dc);
    B.beam.add(dx, 2.62, front, dw + 0.5, 0.2, 0.36); [-1, 1].forEach((q) => B.beam.add(dx + q * (dw / 2 + 0.12), 0.5, front, 0.18, 2.2, 0.28)); B.base.add(dx, 0, front + 0.55, dw + 0.8, 0.25, 0.9);
    B.lamp.add(dx + dw / 2 + 0.5, 2.35, front + 0.28, 0.55, 0.7, 0.55);
    if (b.loc > 1400 && !fold) { const tx = x + (rh() < 0.5 ? -1 : 1) * ww / 2, th = H.h + 0.6; B.drum.add(tx, 0, z + dd / 2 - 0.5, 2.9, th, 2.9, 0, wallC); H.cones.push(B.cone.add(tx, th, z + dd / 2 - 0.5, 2.7, 3.6, 2.7, 0, roofC)); H.h = th + 3.6; }
    if (b.nroutes) { H.awning = B.door.add(x, 2.75, front + 0.8, w * 0.9, 0.09, 1.7, 0, '#e8a33d', 0.28); } // a shop awning = this file has API doors
    for (let k = 0; k < 5; k++) { const s = k % 2 ? -1 : 1, bx = x + s * (w / 2 - 0.3 - rh() * 0.9); if (Math.abs(bx - dx) < 1.3) continue; const q = 0.6 + rh() * 0.5; B.bush.add(bx, 0.25, front + 0.6 + rh() * 0.3, q, q, q, rh() * 6, ['#4c7a35', '#5d8a3c', '#6d9440'][(rh() * 3) | 0]); for (let j = 0; j < 3; j++) B.flower.add(bx + (rh() - 0.5) * 0.7, 0.45 + rh() * 0.25, front + 0.85 + rh() * 0.25, 1, 1, 1, 0, ['#e8554d', '#f5c542', '#f7f3ea', '#b979d6'][(rh() * 4) | 0]); }
    houses[b.id] = H;
  });

  // ---------- street furniture ----------
  const lamp = (x, z) => { B.post.add(x, 0, z, 1, 3.6, 1); B.lamp.add(x, 3.75, z, 1.15, 1.3, 1.15); lamps.push(new THREE.Vector3(x, 3.7, z)); };
  Object.values(plots).forEach((p) => { for (let i = 0; i < p.rows; i++) for (let k = 0; k <= p.cols; k += 3) lamp(p.x0 + k * LOTW, p.z0 + i * LOTD + LOTD - 5); });
  const free = (x, z, m = 1.5) => !houses.some((h) => h && Math.abs(x - h.x) < h.w / 2 + m && Math.abs(z - h.z) < h.d / 2 + m);
  avenues.forEach((z) => { for (let x = -hx + 12; x < hx - 10; x += 12) { [-5.8, 5.8].forEach((o, k) => { const tz = z + o; if (Object.values(plots).some((p) => Math.abs(x - (p.x0 - 5)) < 3.4 || Math.abs(x - (p.x0 + p.w + 5)) < 3.4) || !free(x, tz)) return; if ((x / 12 + k) % 3 < 1) lamp(x, tz - Math.sign(o) * 1.5); else if (Math.abs(tz) < hz - 1) env.tree(x, tz, 1 + r() * 0.35); }); } });
  Object.values(plots).forEach((p) => { for (let i = 0; i < p.rows; i++) for (let k = 0; k <= p.cols; k++) if (r() < 0.5) { const x = p.x0 + k * LOTW, z = p.z0 + i * LOTD + 1.3; if (free(x, z, 0.9)) env.tree(x, z, 0.55 + r() * 0.35, r() < 0.2); } });
  // empty lots become little woods and meadows
  const onRoad = (x, z) => plan.roads.some(([a, b, w, d]) => x > a - 2.2 && x < a + w + 2.2 && z > b - 2.2 && z < b + d + 2.2);
  for (let i = 0; i < 5200; i++) { const x = (r() - 0.5) * (hx * 2 - 16), z = (r() - 0.5) * (hz * 2 - 16); if (Object.values(plots).some((p) => x > p.x0 - 7 && x < p.x0 + p.w + 14 && z > p.z0 - 3 && z < p.z0 + p.d + 2) || onRoad(x, z)) continue; if (Math.sin(x * 0.09) + Math.cos(z * 0.11) > -0.25 && r() < 0.42) env.tree(x, z, 0.8 + r() * 0.7, r() < 0.35); else if (r() < 0.5) { const q = 0.5 + r() * 0.9; B.bush.add(x, 0.2, z, q, q * 0.8, q, r() * 6, ['#5d8a3c', '#6d9440', '#8aa04a'][(r() * 3) | 0]); } }
  Object.values(B).forEach((b) => b.build(scene));

  // ---------- landmarks, one per main district, so you can find your way ----------
  const marks = [], spin = [];
  const place = (id, f) => { const p = plots[id]; if (!p) return; const g = new THREE.Group(); g.position.set(p.x0 + p.w + GAPX / 2 - 0.2, 0, p.z0 + p.d * 0.5 - 2); f(g, p); scene.add(g); marks.push({ x: g.position.x, z: g.position.z, r: g.userData.r || 2.4, id }); };
  const glow = (g, x, y, z, s, c) => { const m = new THREE.Mesh(new THREE.SphereGeometry(s, 14, 10), new THREE.MeshStandardMaterial({ color: c, emissive: c, emissiveIntensity: 0.4 })); m.position.set(x, y, z); m.userData.glow = true; g.add(m); return m; };
  const S = '#cfc4ad', S2 = '#a99d86', WD = '#6b4a2f';
  let hands = null, beam = null, water = null;
  place('(root)', (g) => { g.userData.r = 3.6; g.add(solid([[cyl(3.4, 3.6, 0.8, 24, 0, 0.4), S], [cyl(0.5, 0.7, 2.6, 12, 0, 1.7), S2], [cyl(1.6, 0.5, 0.5, 18, 0, 3), S]])); const m = new THREE.Mesh(cyl(3, 3, 0.06, 24, 0, 0.82), new THREE.MeshStandardMaterial({ color: '#4aa3c7', roughness: 0.1, metalness: 0.2 })); g.add(m); const n = 160, a = new Float32Array(n * 3); water = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(a, 3)), new THREE.PointsMaterial({ color: '#d8f2ff', size: 0.16, transparent: true, opacity: 0.8 })); water.frustumCulled = false; g.add(water); });
  place('kernel', (g) => { g.add(solid([[box(3.4, 11, 3.4, 0, 5.5), S], [box(3.9, 0.5, 3.9, 0, 11), S2], [box(3.7, 0.4, 3.7, 0, 7.4), S2], [new THREE.ConeGeometry(2.9, 4.6, 4).rotateY(Math.PI / 4).translate(0, 13.5, 0), '#4f6d8f']])); hands = []; for (let k = 0; k < 4; k++) { const f = new THREE.Group(); f.rotation.y = k * Math.PI / 2; const face = new THREE.Mesh(new THREE.CircleGeometry(1.25, 32), new THREE.MeshStandardMaterial({ color: '#fff7e0', emissive: '#ffe2a0', emissiveIntensity: 0.15 })); face.position.set(0, 9.3, 1.72); face.userData.glow = true; f.add(face); const hand = (l, t) => { const m = new THREE.Mesh(box(t, l, 0.05, 0, l / 2), new THREE.MeshBasicMaterial({ color: '#1f1a14' })); m.position.set(0, 9.3, 1.78); f.add(m); return m; }; hands.push([hand(0.7, 0.14), hand(1.05, 0.08)]); g.add(f); } });
  place('workers', (g) => { g.add(solid([[cyl(1.7, 2.6, 8, 10, 0, 4), '#efe3cd'], [new THREE.ConeGeometry(2.2, 2.4, 10).translate(0, 9.2, 0), '#8a4a3a'], [box(1.1, 2, 0.3, 0, 1, 2.45), WD]])); const s = new THREE.Group(); s.position.set(0, 7.8, 2.2); for (let k = 0; k < 4; k++) { const a = solid([[box(0.16, 5, 0.12, 0, 2.6), WD], [box(1.1, 3.9, 0.05, 0.5, 3), '#f3ead6']]); a.rotation.z = k * Math.PI / 2; s.add(a); } g.add(s); spin.push([s, 'z', 0.5]); });
  place('watchers', (g) => { g.add(solid([[cyl(1.3, 2.1, 13, 14, 0, 6.5), '#f4efe4'], [cyl(1.55, 1.7, 2.2, 14, 0, 5), '#c0473a'], [cyl(1.35, 1.45, 2.2, 14, 0, 10), '#c0473a'], [cyl(1.9, 1.9, 0.3, 14, 0, 13.1), '#3a3f47'], [new THREE.ConeGeometry(1.5, 1.4, 14).translate(0, 16, 0), '#c0473a']])); glow(g, 0, 14.2, 0, 0.8, '#ffe9a8'); beam = new THREE.Group(); beam.position.y = 14.2; [0, Math.PI].forEach((a) => { const m = new THREE.Mesh(new THREE.ConeGeometry(4, 46, 20, 1, true).translate(0, -23, 0).rotateZ(Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#ffe9a8', transparent: true, opacity: 0.09, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); m.rotation.y = a; beam.add(m); }); g.add(beam); spin.push([beam, 'y', 0.5]); });
  place('storage', (g) => { g.userData.r = 3.8; g.add(solid([[cyl(1.7, 1.7, 7, 16, -1.8, 3.5), '#c9b28a'], [new THREE.ConeGeometry(2, 1.6, 16).translate(-1.8, 7.8, 0), '#8a4a3a'], [cyl(1.5, 1.5, 5.4, 16, 1.7, 2.7), '#bda57c'], [new THREE.ConeGeometry(1.8, 1.4, 16).translate(1.7, 6.1, 0), '#8a4a3a'], ...[1, 3, 5].map((y) => [cyl(1.76, 1.76, 0.16, 16, -1.8, y), WD])])); });
  place('models', (g) => { g.userData.r = 3.8; const p = [[box(6, 0.6, 5, 0, 0.3), S], [box(5.6, 0.5, 4.6, 0, 4.9), S], [gable().scale(6, 1.6, 5).translate(0, 5.1, 0), S2]]; for (let x = -2.3; x <= 2.4; x += 1.53) [-1.8, 1.8].forEach((z) => p.push([cyl(0.25, 0.3, 4.1, 10, x, 2.6, z), '#efe6d2'])); g.add(solid(p)); glow(g, 0, 2.2, 0, 0.6, '#9fd3ff'); });
  place('llm', (g) => { g.userData.r = 3; g.add(solid([[cyl(2.6, 2.8, 3.6, 18, 0, 1.8), S], [new THREE.SphereGeometry(2.6, 20, 10, 0, 6.3, 0, Math.PI / 2).translate(0, 3.6, 0), '#3f7a78'], [cyl(0.35, 0.5, 3.6, 10, 0, 0, 0).rotateX(0.9).translate(0, 5.9, 1.6), '#d9b45a']])); });
  place('api', (g) => { g.userData.r = 0; g.add(solid([[box(1.8, 7, 1.8, -3.6, 3.5), S], [box(1.8, 7, 1.8, 3.6, 3.5), S], [box(9.4, 1.6, 1.6, 0, 7.4), S2], [new THREE.ConeGeometry(1.6, 2.4, 4).rotateY(0.785).translate(-3.6, 8.9, 0), '#b5533c'], [new THREE.ConeGeometry(1.6, 2.4, 4).rotateY(0.785).translate(3.6, 8.9, 0), '#b5533c']])); glow(g, -2.6, 4.6, 1, 0.25, '#ffc566'); glow(g, 2.6, 4.6, 1, 0.25, '#ffc566'); [-3.6, 3.6].forEach((o) => marks.push({ x: g.position.x + o, z: g.position.z, r: 1.4 })); });
  place('services', (g) => { g.userData.r = 3.4; const p = []; [['#c0473a', -2.1, -2], ['#3f7a78', 2.1, -2], ['#e8a33d', -2.1, 2.4], ['#7a5278', 2.1, 2.4]].forEach(([c, x, z]) => { p.push([box(2.8, 0.9, 1.5, x, 0.45, z), WD], [box(3.2, 0.12, 2.3, x, 2.6, z), c]); [-1.4, 1.4].forEach((q) => p.push([box(0.1, 2.6, 0.1, x + q, 1.3, z + 0.9), WD], [box(0.1, 2.6, 0.1, x + q, 1.3, z - 0.9), WD])); for (let i = 0; i < 4; i++) p.push([new THREE.IcosahedronGeometry(0.24, 0).translate(x - 1 + i * 0.66, 1.1, z), ['#e8554d', '#f5c542', '#89a944', '#d98a3a'][i]]); }); g.add(solid(p)); });
  place('agents', (g) => { g.add(solid([[cyl(0.12, 0.16, 9, 8, 0, 4.5), WD], [cyl(1.6, 1.9, 0.6, 12, 0, 0.3), S]])); const f = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 2, 10, 4).translate(1.75, 0, 0), new THREE.MeshStandardMaterial({ color: '#d9a531', side: THREE.DoubleSide })); f.position.y = 7.8; f.castShadow = true; g.add(f); spin.push([f, 'flag', 1]); });

  // ---------- street lights that follow you (only a few real lights: cheap) ----------
  const pool = Array.from({ length: 5 }, () => { const l = new THREE.PointLight('#ffbe6b', 0, 20, 1.6); scene.add(l); return l; }); let poolT = 0;
  const heatC = ['#e4dfd2', '#f5d491', '#eeae49', '#e2764f', '#c62f2a'];
  const town = { houses, plots, groundCanvas, hx, hz, marks, avenues, lamps };
  town.detail = (on) => [B.sill, B.mull, B.flower].forEach((b) => (b.mesh.visible = on));
  town.paintHeat = (on) => { const c = new THREE.Color(); houses.forEach((h) => { const rc = h.b.rc || 0, k = heatC[rc === 0 ? 0 : rc === 1 ? 1 : rc <= 3 ? 2 : rc <= 8 ? 3 : 4]; h.wall.forEach((i) => B.wall.mesh.setColorAt(i, on ? c.set(k) : h.wallC)); h.gab.forEach((i) => B.gab.mesh.setColorAt(i, on ? c.set(k) : h.wallC)); h.roof.forEach((i) => B.roof.mesh.setColorAt(i, on ? c.set(k).multiplyScalar(0.72) : h.roofC)); h.cones.forEach((i) => B.cone.mesh.setColorAt(i, on ? c.set(k).multiplyScalar(0.72) : h.roofC)); }); [B.wall, B.gab, B.roof, B.cone].forEach((b) => (b.mesh.instanceColor.needsUpdate = true)); };
  // which house does this ray hit first?
  const bx = new THREE.Box3(), hit = new THREE.Vector3();
  town.pick = (ray) => { let best = null, bd = 1e9; houses.forEach((h) => { bx.min.set(h.x - h.w / 2 - 0.4, 0, h.z - h.d / 2 - 0.4); bx.max.set(h.x + h.w / 2 + 0.4, h.h, h.z + h.d / 2 + 0.5); if (ray.intersectBox(bx, hit)) { const q = hit.distanceTo(ray.origin); if (q < bd) { bd = q; best = h; } } }); return best && { h: best, dist: bd }; };
  town.blocked = (x, z, m = 0.4) => { for (const h of houses) if (h && Math.abs(x - h.x) < h.w / 2 + 0.2 + m && Math.abs(z - h.z) < h.d / 2 + 0.2 + m) return h; for (const k of marks) if (k.r && Math.hypot(x - k.x, z - k.z) < k.r + m) return k; return null; };
  town.update = (dt, t, focus, night, now) => {
    lit.emissiveIntensity = 0.12 + night * 1.15; lampMat.emissiveIntensity = night * 2; dark.color.set(night > 0.5 ? '#1c2836' : '#3f5b70');
    spin.forEach(([o, ax, s]) => { if (ax === 'flag') { const p = o.geometry.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin(p.getX(i) * 2.2 - t * 5) * 0.09 * p.getX(i)); p.needsUpdate = true; } else o.rotation[ax] += dt * s; });
    if (beam) beam.visible = night > 0.35;
    if (hands) { const m = now % 60, h = (now / 60) % 12; hands.forEach(([a, b]) => { a.rotation.z = -h / 12 * Math.PI * 2; b.rotation.z = -m / 60 * Math.PI * 2; }); }
    if (water) { const a = water.geometry.attributes.position; for (let i = 0; i < a.count; i++) { const k = (t * 0.7 + i * 0.6180339) % 1, an = i * 2.399, rr = 0.2 + k * 2.4; a.setXYZ(i, Math.cos(an) * rr, 3.3 + k * 2.2 - k * k * 4.6, Math.sin(an) * rr); } a.needsUpdate = true; }
    poolT -= dt; if (poolT < 0) { poolT = 0.4; const near = lamps.map((l) => [l.distanceToSquared(focus), l]).sort((a, b) => a[0] - b[0]); pool.forEach((l, i) => near[i] && l.position.copy(near[i][1])); }
    pool.forEach((l) => (l.intensity = night * 13));
  };
  town.setGlow = (night) => { if (Math.abs((town._g ?? -1) - night) < 0.02) return; town._g = night; scene.traverse((o) => { if (o.userData.glow) o.material.emissiveIntensity = 0.15 + night * 2; }); };
  return town;
}
