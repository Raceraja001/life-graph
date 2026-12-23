// The land: terrain, sea, sky, sun and moon, trees, clouds, birds. All of it is scenery; nothing here claims to be data.
import * as THREE from 'three';
import { mergeGeometries } from './vendor/BufferGeometryUtils.js';

export const rng = (seed) => () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const h2 = (x, z) => { const s = Math.sin(x * 127.1 + z * 311.7) * 43758.5453; return s - Math.floor(s); };
const vnoise = (x, z) => {
  const xi = Math.floor(x), zi = Math.floor(z), xf = x - xi, zf = z - zi, u = xf * xf * (3 - 2 * xf), v = zf * zf * (3 - 2 * zf);
  return (h2(xi, zi) * (1 - u) + h2(xi + 1, zi) * u) * (1 - v) + (h2(xi, zi + 1) * (1 - u) + h2(xi + 1, zi + 1) * u) * v;
};
export const fbm = (x, z) => vnoise(x, z) * 0.55 + vnoise(x * 2.1 + 5, z * 2.1) * 0.28 + vnoise(x * 4.3, z * 4.3 + 9) * 0.17;
const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
export const SEA = -2.2;

/** Many copies of one shape in one draw call. */
export class Batch {
  constructor(geo, mat, shadow = true) { Object.assign(this, { geo, mat, shadow, m: [], c: [] }); }
  add(x, y, z, sx = 1, sy = 1, sz = 1, ry = 0, color = null, rx = 0, rz = 0) {
    const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz, 'YXZ'));
    this.m.push(new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), q, new THREE.Vector3(sx, sy, sz))); this.c.push(color); return this.m.length - 1;
  }
  build(scene) {
    const im = new THREE.InstancedMesh(this.geo, this.mat, Math.max(1, this.m.length)); im.count = this.m.length;
    const white = new THREE.Color('#fff'), tmp = new THREE.Color();
    this.m.forEach((m, i) => { im.setMatrixAt(i, m); im.setColorAt(i, this.c[i] ? tmp.set(this.c[i]) : white); });
    im.castShadow = this.shadow; im.receiveShadow = true; im.frustumCulled = false; scene.add(im); this.mesh = im; return im;
  }
}

export function makeEnv(scene, bounds) {
  const { hx, hz } = bounds; // half size of the flat town
  const off = (x, z) => Math.hypot(Math.max(0, Math.abs(x) - hx), Math.max(0, Math.abs(z) - hz));
  const height = (x, z) => {
    const d = off(x, z); if (d < 4) return 0;
    const north = smooth(40, -hz - 60, z), land = 95 + fbm(x * 0.012 + 3, z * 0.012) * 90 + north * 60;
    const hills = smooth(6, 75, d) * (fbm(x * 0.016, z * 0.016) * 20 - 3 + north * (22 + fbm(x * 0.025 + 40, z * 0.025) * 62));
    return hills * smooth(land, land * 0.45, d) - smooth(land * 0.62, land, d) * 9;
  };

  // ---- ground
  const S = 1100, N = 230, g = new THREE.PlaneGeometry(S, S, N, N); g.rotateX(-Math.PI / 2);
  const pos = g.attributes.position, col = new Float32Array(pos.count * 3), c = new THREE.Color();
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), z = pos.getZ(i), y = height(x, z); pos.setY(i, y - (off(x, z) < 8 ? 0.12 : 0));
    const n = fbm(x * 0.06, z * 0.06), slope = Math.hypot(height(x + 2, z) - y, height(x, z + 2) - y) / 2;
    if (y < -0.7) c.set('#dcc797'); else c.set('#6f9444').lerp(new THREE.Color('#93ab55'), n);
    if (y > -0.7 && slope > 0.55) c.lerp(new THREE.Color('#857d70'), smooth(0.55, 0.95, slope));
    if (y > 44) c.lerp(new THREE.Color('#f4f7fa'), smooth(44, 56, y + n * 8));
    col.set([c.r, c.g, c.b], i * 3);
  }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.computeVertexNormals();
  const land = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1 })); land.receiveShadow = true; scene.add(land);

  // ---- sky
  const U = { top: { value: new THREE.Color() }, hor: { value: new THREE.Color() }, sun: { value: new THREE.Vector3(0, 1, 0) }, glow: { value: new THREE.Color() }, night: { value: 0 }, time: { value: 0 } };
  const sky = new THREE.Mesh(new THREE.SphereGeometry(1500, 40, 24), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: U,
    vertexShader: 'varying vec3 d; void main(){ d=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `varying vec3 d; uniform vec3 top,hor,sun,glow; uniform float night,time;
      float h(vec3 p){ return fract(sin(dot(p,vec3(12.98,78.23,37.71)))*43758.54); }
      void main(){ vec3 n=normalize(d); float y=max(n.y,0.); vec3 c=mix(hor,top,pow(y,.55));
        float s=max(dot(n,sun),0.); c+=glow*(pow(s,6.)*.35+pow(s,60.)*.5)*(1.-night*.8); c+=vec3(1.,.93,.75)*smoothstep(.9993,.9997,s)*6.*(1.-night);
        vec3 mn=normalize(vec3(-sun.x*.8,abs(sun.y)+.35,-sun.z-.3)); float m=dot(n,mn); c+=vec3(.85,.9,1.)*(smoothstep(.9990,.9994,m)*1.6+pow(max(m,0.),300.)*.25)*night;
        vec3 q=floor(n*190.); float st=h(q); vec3 f=fract(n*190.)-.5; c+=vec3(.9,.95,1.)*step(.992,st)*smoothstep(.45,.05,length(f))*night*smoothstep(.02,.3,n.y)*(.7+.5*sin(time*2.+st*900.));
        gl_FragColor=vec4(c,1.); }` }));
  sky.renderOrder = -10; sky.frustumCulled = false; scene.add(sky);

  // ---- sea
  const seaU = { time: U.time, sun: U.sun, hor: U.hor, top: U.top, glow: U.glow, night: U.night };
  const sea = new THREE.Mesh(new THREE.CircleGeometry(1450, 64).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ transparent: true, uniforms: seaU,
    vertexShader: 'varying vec3 w; void main(){ vec4 p=modelMatrix*vec4(position,1.); w=p.xyz; gl_Position=projectionMatrix*viewMatrix*p; }',
    fragmentShader: `varying vec3 w; uniform float time,night; uniform vec3 sun,hor,top,glow;
      vec2 wv(vec2 p,vec2 d,float f,float s,float a){ return d*cos(dot(p,d)*f+time*s)*a; }
      void main(){ vec3 V=cameraPosition-w; float dist=length(V); V/=dist; vec2 p=w.xz; vec2 g=wv(p,vec2(.8,.6),.35,1.1,.10)+wv(p,vec2(-.5,.86),.62,1.5,.08)+wv(p,vec2(.2,-.98),1.3,2.1,.06)+wv(p,vec2(-.95,-.3),2.4,2.9,.04);
        g*=clamp(140./dist,.12,1.); vec3 n=normalize(vec3(-g.x,1.,-g.y)); float fr=.04+.96*pow(1.-max(dot(n,V),0.),4.); vec3 deep=mix(vec3(.03,.30,.38),vec3(.01,.035,.09),night);
        vec3 R=reflect(-V,n); vec3 c=mix(deep*(.35+hor*.8),mix(hor,top,clamp(R.y,0.,1.)),clamp(fr,0.,1.)*.85); c+=glow*pow(max(dot(R,sun),0.),180.)*2.5*(1.-night);
        c=mix(c,hor,smoothstep(500.,1400.,dist)); gl_FragColor=vec4(c,mix(.86,1.,clamp(fr*1.4,0.,1.))); }` }));
  sea.position.y = SEA; scene.add(sea);

  // ---- light
  const hemi = new THREE.HemisphereLight('#cfe4ff', '#7a8a52', 1), sun = new THREE.DirectionalLight('#fff', 2);
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.35; scene.add(hemi, sun, sun.target);
  scene.fog = new THREE.Fog('#fff', 260, 2300);

  // ---- trees
  const sway = { value: 0 };
  const leafMat = new THREE.MeshStandardMaterial({ roughness: 1, flatShading: true });
  leafMat.onBeforeCompile = (s) => { s.uniforms.sway = sway; s.vertexShader = 'uniform float sway;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n float k=sway*1.4+instanceMatrix[3].x*.3+instanceMatrix[3].z*.2; transformed.x+=sin(k)*.035*(position.y+.5); transformed.z+=cos(k*.8)*.03*(position.y+.5);'); };
  const trunkMat = new THREE.MeshStandardMaterial({ color: '#6b4a2f', roughness: 1 });
  const blob = (x, y, z, s) => { const b = new THREE.IcosahedronGeometry(s, 1), p = b.attributes.position; for (let i = 0; i < p.count; i++) { const k = 0.86 + h2(Math.round(p.getX(i) * 50), Math.round(p.getY(i) * 50 + p.getZ(i) * 90)) * 0.28; p.setXYZ(i, p.getX(i) * k, p.getY(i) * k, p.getZ(i) * k); } return b.translate(x, y, z); };
  const trunks = new Batch(new THREE.CylinderGeometry(0.1, 0.17, 1, 6).translate(0, 0.5, 0), trunkMat);
  const oaks = new Batch(mergeGeometries([blob(0, 0.35, 0, 0.62), blob(0.42, 0.1, 0.12, 0.42), blob(-0.36, 0.08, -0.2, 0.45), blob(0.02, 0.02, 0.42, 0.4)]), leafMat);
  const cone = (r, y, h) => new THREE.ConeGeometry(r, h, 8).toNonIndexed().translate(0, y, 0);
  const pines = new Batch(mergeGeometries([cone(0.52, 0.1, 0.7), cone(0.42, 0.45, 0.62), cone(0.29, 0.8, 0.55)]), leafMat);
  const R = rng(11), LEAF = ['#5f8f3a', '#74a344', '#4f8038', '#89a944', '#c98d3a'], PINE = ['#2f5f41', '#3a6d48', '#28523c'];
  const tree = (x, z, s = 1, pine = false) => { const y = height(x, z); trunks.add(x, y - 0.1, z, s, (pine ? 1 : 2.1) * s, s); if (pine) pines.add(x, y + 2.1 * s, z, 3.2 * s, 4.6 * s, 3.2 * s, R() * 6, PINE[(R() * 3) | 0]); else oaks.add(x, y + 2.7 * s, z, 2.3 * s, 2.3 * s, 2.3 * s, R() * 6, LEAF[(R() * (R() < 0.15 ? 5 : 4)) | 0]); };
  for (let i = 0, n = 0; i < 9000 && n < 1300; i++) {
    const x = (R() - 0.5) * 900, z = (R() - 0.5) * 1000, d = off(x, z), y = height(x, z);
    if (d < 9 || y < 0.1 || y > 46 || fbm(x * 0.02 + 70, z * 0.02) < 0.44 + (d < 25 ? 0.08 : 0)) continue;
    tree(x, z, 0.9 + R() * 0.9, y > 13 || R() < 0.3); n++;
  }
  const rocks = new Batch(blob(0, 0, 0, 1), new THREE.MeshStandardMaterial({ roughness: 1, flatShading: true }));
  for (let i = 0; i < 260; i++) { const x = (R() - 0.5) * 800, z = (R() - 0.5) * 900, y = height(x, z); if (off(x, z) < 12 || y < -4) continue; const s = 0.4 + R() * R() * 3; rocks.add(x, y, z, s * 1.3, s * 0.8, s, R() * 6, ['#8d877b', '#9c9484', '#7b776f'][(R() * 3) | 0]); }

  // ---- clouds and birds
  const cloudMat = new THREE.MeshStandardMaterial({ color: '#fff', roughness: 1, transparent: true, opacity: 0.9, emissive: '#8fa6c8', emissiveIntensity: 0.5, fog: false });
  const cloudGeo = mergeGeometries([[0, 0, 0, 1], [1.1, -0.15, 0.2, 0.75], [-1.1, -0.2, 0, 0.7], [0.5, 0.3, -0.3, 0.8], [-0.5, 0.1, 0.4, 0.75], [1.9, -0.35, 0, 0.45]].map(([x, y, z, s]) => new THREE.SphereGeometry(s, 12, 9).translate(x, y, z)));
  const clouds = Array.from({ length: 15 }, () => { const m = new THREE.Mesh(cloudGeo, cloudMat), s = 14 + R() * 18; m.scale.set(s * 1.35, s * 0.72, s); m.position.set((R() - 0.5) * 1500, 150 + R() * 70, (R() - 0.5) * 1500); scene.add(m); return m; });
  const wing = (s) => new THREE.BufferGeometry().setFromPoints([[0, 0, -0.25], [0, 0, 0.25], [s * 1.1, 0, 0.1]].map((p) => new THREE.Vector3(...p)));
  const birdMat = new THREE.MeshBasicMaterial({ color: '#2b3038', side: THREE.DoubleSide });
  const birds = Array.from({ length: 16 }, (_, i) => { const b = new THREE.Group(); b.add(new THREE.Mesh(wing(1), birdMat), new THREE.Mesh(wing(-1), birdMat)); b.userData = { r: 50 + R() * 90, a: R() * 6.3, y: 34 + R() * 24, s: 0.09 + R() * 0.07, cx: (i % 3 - 1) * 90, cz: ((i % 4) - 1.5) * 90 }; scene.add(b); return b; });

  const K = [ // sun height -> colours: top, horizon, glow, sunlight, sun power, sky power
    [-0.35, '#0a1430', '#22335a', '#000000', '#a9bfff', 1.1, 1.5], [-0.08, '#1d2c5c', '#6a5b86', '#ff8a5c', '#b9b6ea', 1.0, 1.7], [0.06, '#4a6fae', '#f2a877', '#ff9d5a', '#ffb27a', 2.2, 1.9],
    [0.25, '#2f7fd0', '#d9cfc0', '#ffd9a0', '#ffe0b5', 3.2, 2.0], [1, '#1f6fcb', '#a9cdea', '#fff0d0', '#fff4e2', 3.5, 2.1]];
  const A = new THREE.Color(), B = new THREE.Color(); const mix = (out, a, b, t) => out.copy(A.set(a)).lerp(B.set(b), t);
  const dir = new THREE.Vector3(); const env = { height, off, trunks, tree, night: 0, sun };
  env.setHour = (h) => {
    const a = ((h - 6) / 12) * Math.PI; dir.set(Math.cos(a) * 0.85, Math.sin(a), 0.42).normalize(); U.sun.value.copy(dir);
    const e = dir.y; let i = 0; while (i < K.length - 2 && e > K[i + 1][0]) i++; const p = K[i], q = K[i + 1], t = Math.min(1, Math.max(0, (e - p[0]) / (q[0] - p[0])));
    mix(U.top.value, p[1], q[1], t); mix(U.hor.value, p[2], q[2], t); mix(U.glow.value, p[3], q[3], t); mix(sun.color, p[4], q[4], t);
    sun.intensity = p[5] + (q[5] - p[5]) * t; hemi.intensity = p[6] + (q[6] - p[6]) * t; hemi.color.copy(U.top.value).lerp(A.set('#ffffff'), 0.45);
    env.night = U.night.value = 1 - smooth(-0.12, 0.12, e); scene.fog.color.copy(U.hor.value); cloudMat.color.copy(U.hor.value).lerp(A.set('#fff'), 0.85 * (1 - env.night)); cloudMat.emissiveIntensity = 0.55 * (1 - env.night);
    if (e < 0.05) dir.set(-dir.x * 0.6, Math.max(0.45, -dir.y), -0.5).normalize(); env.lightDir = dir.clone(); // by night the moon lights the town
  };
  env.build = () => { [trunks, oaks, pines, rocks].forEach((b) => b.build(scene)); };
  env.update = (dt, t, focus, span, cam) => {
    U.time.value = t; sway.value = t; sky.position.copy(cam); sea.position.x = 0;
    const s = Math.min(300, Math.max(55, span)), tx = (s * 2) / 2048, sc = sun.shadow.camera;
    if (Math.abs(sc.right - s) > s * 0.12) { Object.assign(sc, { left: -s, right: s, top: s, bottom: -s, near: 1, far: 900 }); sc.updateProjectionMatrix(); }
    sun.target.position.set(Math.round(focus.x / tx / 8) * tx * 8, 0, Math.round(focus.z / tx / 8) * tx * 8); sun.position.copy(sun.target.position).addScaledVector(env.lightDir, 420);
    clouds.forEach((c, i) => { c.position.x += dt * (1.2 + (i % 4) * 0.4); if (c.position.x > 800) c.position.x = -800; });
    birds.forEach((b) => { const u = b.userData, a = u.a + t * u.s; b.visible = env.night < 0.6; b.position.set(u.cx + Math.cos(a) * u.r, u.y + Math.sin(t * 0.4 + u.a) * 3, u.cz + Math.sin(a) * u.r); b.rotation.y = -a; const f = Math.sin(t * 7 + u.a * 9) * 0.55; b.children[0].rotation.z = f; b.children[1].rotation.z = -f; });
  };
  return env;
}
