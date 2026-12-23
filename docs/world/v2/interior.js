// Inside a house (a file): functions and classes are workbenches, imports are doors to other houses, tables are store barrels.
import * as THREE from 'three';
import { solid, plasterTex } from './town.js';

const short = (s, n) => (s.length > n ? s.slice(0, n - 1) + '…' : s);
function sign(lines, { w = 2.4, h = 0.8, bg = '#f6ecd6', fg = '#2b2118', accent = '#b5533c', size = 60 } = {}) {
  const c = document.createElement('canvas'); c.width = 768; c.height = Math.round((768 * h) / w); const g = c.getContext('2d');
  g.fillStyle = bg; g.fillRect(0, 0, c.width, c.height); g.fillStyle = accent; g.fillRect(0, 0, 14, c.height); g.fillStyle = fg; g.textBaseline = 'middle';
  const rows = []; lines.forEach(([t, k = 1, wt = 700]) => { g.font = `${wt} ${size * k}px Geist, "Segoe UI", system-ui, sans-serif`; let cur = ''; for (const word of String(t).split(' ')) { if (cur && g.measureText(cur + ' ' + word).width > c.width - 70) { rows.push([cur, k, wt]); cur = word; } else cur = cur ? cur + ' ' + word : word; } rows.push([cur, k, wt]); });
  const lh = rows.reduce((s, r) => s + size * r[1] * 1.22, 0); let y = (c.height - lh) / 2;
  rows.forEach(([t, k, wt]) => { g.font = `${wt} ${size * k}px Geist, "Segoe UI", system-ui, sans-serif`; const q = Math.min(1, (c.width - 60) / g.measureText(t).width); if (q < 1) g.font = `${wt} ${size * k * q}px Geist, "Segoe UI", system-ui, sans-serif`; g.fillText(t, 38, y + (size * k * 1.22) / 2); y += size * k * 1.22; });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: t, roughness: 0.9, emissive: '#fff', emissiveMap: t, emissiveIntensity: 0.22 }));
}

export function buildInterior(W, bid) {
  const b = W.buildings[bid], scene = new THREE.Scene(); scene.background = new THREE.Color('#1a130d'); const box = (w, h, d, x, y, z) => new THREE.BoxGeometry(w, h, d).translate(x, y, z);
  const uniq = (a) => [...new Map(a.filter((q) => q[1] != null && q[1] !== bid).map((q) => [q[1], q])).values()];
  const uses = uniq(b.calls).slice(0, 8), by = uniq(b.calledby).slice(0, 8), defs = b.folded ? b.folded.slice(0, 16).map((n) => [n, null, 'file']) : b.defs, tabs = [...new Set([...b.own_tables, ...b.tables])].slice(0, 8);
  const rows = Math.max(Math.ceil(defs.length / 2), 1), Wd = 17, D = Math.max(15, 8 + rows * 3.6, 7 + Math.max(uses.length, by.length) * 3.1), H = 5.2, x0 = Wd / 2, z0 = D / 2;
  const stations = [], solids = [];
  // shell
  const floorC = document.createElement('canvas'); floorC.width = floorC.height = 512; const f = floorC.getContext('2d'); for (let i = 0; i < 8; i++) { const v = 105 + ((i * 37) % 30); f.fillStyle = `rgb(${v + 40},${v},${v - 40})`; f.fillRect(i * 64, 0, 64, 512); f.fillStyle = 'rgba(30,15,5,.5)'; f.fillRect(i * 64, 0, 2, 512); f.fillRect(i * 64, (i * 190) % 512, 64, 3); }
  const ft = new THREE.CanvasTexture(floorC); ft.colorSpace = THREE.SRGBColorSpace; ft.wrapS = ft.wrapT = THREE.RepeatWrapping; ft.repeat.set(4, D / 5); ft.anisotropy = 8;
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(Wd, D).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ map: ft, roughness: 0.75 })); floor.receiveShadow = true; scene.add(floor);
  const wm = new THREE.MeshStandardMaterial({ map: plasterTex(), color: '#eddcbd', roughness: 1, side: THREE.BackSide }); const shell = new THREE.Mesh(new THREE.BoxGeometry(Wd, H, D).translate(0, H / 2, 0), wm); shell.receiveShadow = true; scene.add(shell);
  const wood = '#5f4229', beams = []; for (let z = -z0 + 1.5; z < z0; z += 3.4) beams.push([box(Wd, 0.3, 0.3, 0, H - 0.2, z), wood], [box(0.22, H, 0.28, -x0 + 0.1, H / 2, z), wood], [box(0.22, H, 0.28, x0 - 0.1, H / 2, z), wood]);
  beams.push([box(Wd, 0.35, 0.12, 0, 0.17, -z0 + 0.06), wood], [box(0.12, 0.35, D, -x0 + 0.06, 0.17, 0), wood], [box(0.12, 0.35, D, x0 - 0.06, 0.17, 0), wood]); scene.add(solid(beams));
  const rug = new THREE.Mesh(new THREE.PlaneGeometry(3, D - 5).rotateX(-Math.PI / 2).translate(0, 0.015, 0.5), new THREE.MeshStandardMaterial({ color: '#8c3b32', roughness: 1 })); rug.receiveShadow = true; scene.add(rug);
  const put = (m, x, y, z, ry = 0) => { m.position.set(x, y, z); m.rotation.y = ry; scene.add(m); return m; };
  // back wall: what this file is for
  put(sign([[b.d + ' / ' + b.name, 1.05, 800], [b.doc || 'No description in the code yet.', 0.62, 500], [`${b.loc.toLocaleString('en-US')} lines`, 0.55, 600]], { w: 8, h: 2.9, accent: '#e0a83a', size: 54 }), 0, 2.75, -z0 + 0.09);
  // workbenches
  defs.forEach((d, i) => {
    const s = i % 2 ? 1 : -1, x = s * 3.6, z = -z0 + 5.2 + Math.floor(i / 2) * 3.6, cls = d[2] === 'class', file = d[2] === 'file';
    const parts = cls ? [[box(2.4, 1.9, 0.7, 0, 0.95, 0), '#6d4b2e'], ...[0, 1, 2].flatMap((k) => Array.from({ length: 9 }, (_, j) => [box(0.17, 0.42, 0.3, -0.95 + j * 0.235, 0.42 + k * 0.58, 0.24), ['#b5533c', '#4f6d8f', '#5d7a4a', '#d9a531', '#7a5278'][(j * 3 + k + i) % 5]]))]
      : file ? [[box(1.3, 1, 1.1, 0, 0.5, 0), '#8a6a43'], [box(1.36, 0.12, 1.16, 0, 0.5, 0), '#5f4229'], [box(1, 0.7, 0.8, 0.1, 1.35, 0), '#9b7a50']]
        : [[box(2.3, 0.12, 1, 0, 0.95, 0), '#8a6238'], ...[[-1, -0.4], [1, -0.4], [-1, 0.4], [1, 0.4]].map(([a, c]) => [box(0.12, 0.92, 0.12, a, 0.46, c), '#5f4229']), [box(0.55, 0.06, 0.4, -0.3, 1.04, 0.1), '#f4ead2'], [new THREE.CylinderGeometry(0.1, 0.13, 0.28, 10).translate(0.75, 1.15, -0.1), '#b98a3a'], [box(0.3, 0.2, 0.25, 0.25, 1.1, -0.15), ['#b5533c', '#4f6d8f', '#5d7a4a'][i % 3]]];
    put(solid(parts), x, 0, z); put(sign([[short(d[0], 30), 1, 800], [cls ? 'class' : file ? 'small file' : 'function', 0.62, 500]].map((q, k) => (k && d[1] ? [`${q[0]} · line ${d[1]}`, q[1], q[2]] : q)), { w: 2.5, h: 0.72, accent: cls ? '#4f6d8f' : '#d98a3a', size: 74 }), x, cls ? 2.35 : 1.95, z + (cls ? 0.37 : 0));
    solids.push([x - 1.35, x + 1.35, z - 0.7, z + 0.7]); stations.push({ kind: 'def', x, z: z + 1.1, name: d[0], line: d[1], what: cls ? 'class' : file ? 'file' : 'function' });
  });
  // doors: left = who uses this house, right = what this house uses
  const door = (q, i, s) => {
    const o = W.buildings[q[1]], z = -z0 + 3 + i * 3.1, x = s * (x0 - 0.12), ry = -s * Math.PI / 2, c = s < 0 ? '#c0583f' : '#3f68c4', m = solid([[box(1.7, 2.7, 0.16, 0, 1.35, 0), '#4a321f'], [box(1.35, 2.45, 0.2, 0, 1.22, 0.02), c], [new THREE.SphereGeometry(0.08, 8, 8).translate(0.48, 1.2, 0.17), '#e9c46a']]);
    put(m, x, 0, z, ry); put(sign([[short(o.d + '/' + o.name, 30), 1, 700]], { w: 2.3, h: 0.42, accent: c, size: 62 }), x - s * 0.1, 3.05, z, ry); stations.push({ kind: 'door', x: x - s * 0.9, z, bid: q[1], name: o.d + '/' + o.name, dir: s < 0 ? 'uses this house' : 'is used by this house' });
  };
  by.forEach((q, i) => door(q, i, -1)); uses.forEach((q, i) => door(q, i, 1));
  put(sign([['Used by', 1, 800], [b.ncalledby > by.length ? `${by.length} of ${b.ncalledby} shown` : `${b.ncalledby} house${b.ncalledby === 1 ? '' : 's'}`, 0.62, 500]], { w: 2.4, h: 0.75, accent: '#c0583f', size: 78 }), -x0 + 0.1, 4.1, -z0 + 3 + 1.4, Math.PI / 2);
  put(sign([['Uses', 1, 800], [b.ncalls > uses.length ? `${uses.length} of ${b.ncalls} shown` : `${b.ncalls} house${b.ncalls === 1 ? '' : 's'}`, 0.62, 500]], { w: 2.4, h: 0.75, accent: '#3f68c4', size: 78 }), x0 - 0.1, 4.1, -z0 + 3 + 1.4, -Math.PI / 2);
  // tables: barrels along the front wall
  tabs.forEach((t, i) => { const s = i % 2 ? 1 : -1, x = s * (2.6 + Math.floor(i / 2) * 1.75), z = z0 - 0.9; const m = solid([[new THREE.CylinderGeometry(0.5, 0.42, 0.55, 14).translate(0, 0.85, 0), '#8d5f35'], [new THREE.CylinderGeometry(0.42, 0.5, 0.55, 14).translate(0, 0.3, 0), '#8d5f35'], [new THREE.CylinderGeometry(0.515, 0.515, 0.1, 14).translate(0, 0.58, 0), '#3b3b40']]); put(m, x, 0, z); put(sign([[short(t, 26), 1, 700]], { w: 1.65, h: 0.36, accent: b.own_tables.includes(t) ? '#5d7a4a' : '#888', size: 72 }), x, 1.45, z - 0.1, Math.PI); solids.push([x - 0.6, x + 0.6, z - 0.6, z + 0.6]); stations.push({ kind: 'table', x, z: z - 1, name: t, own: b.own_tables.includes(t) }); });
  // way out
  put(solid([[box(2.2, 3, 0.16, 0, 1.5, 0), '#4a321f'], [box(1.8, 2.7, 0.2, 0, 1.35, 0.02), '#5d7a4a']]), 0, 0, z0 - 0.1, Math.PI); put(sign([['Back to the street', 1, 700]], { w: 2.2, h: 0.4, accent: '#5d7a4a', size: 66 }), 0, 3.25, z0 - 0.2, Math.PI); stations.push({ kind: 'exit', x: 0, z: z0 - 1.1 });
  // light
  scene.add(new THREE.HemisphereLight('#ffe9c4', '#6b4c30', 1.15)); const nL = Math.min(3, Math.ceil(D / 11));
  for (let i = 0; i < nL; i++) { const z = -z0 + ((i + 0.5) * D) / nL, l = new THREE.PointLight('#ffc98c', 34, 26, 1.6); l.position.set(0, H - 1.1, z); if (!i) { l.castShadow = true; l.shadow.mapSize.set(512, 512); l.shadow.bias = -0.004; } scene.add(l); const o = new THREE.Mesh(new THREE.SphereGeometry(0.2, 12, 10), new THREE.MeshStandardMaterial({ color: '#fff', emissive: '#ffcf87', emissiveIntensity: 2.4 })); o.position.copy(l.position); scene.add(o, solid([[new THREE.CylinderGeometry(0.02, 0.02, 1, 5).translate(0, H - 0.5, z), '#222']])); }
  const ok = (x, z, m = 0.4) => Math.abs(x) < x0 - m && Math.abs(z) < z0 - m && !solids.some(([a, c, d, e]) => x > a - m && x < c + m && z > d - m && z < e + m);
  const dispose = () => scene.traverse((o) => { o.geometry?.dispose(); if (o.material) { o.material.map?.dispose(); o.material.dispose(); } if (o.isLight) o.dispose?.(); });
  return { scene, stations, ok, dispose, start: new THREE.Vector3(0, 0, z0 - 3), half: [x0, z0, H] };
}
