// People, built from simple shapes, with walking legs and swinging arms.
import * as THREE from 'three';
import { solid } from './town.js';

const SKIN = ['#f1cfa8', '#c98f62', '#8d5b3b', '#e0b083', '#a87146'];
export function makePerson({ coat = '#4f6d8f', skin = 0, hair = '#3a2a1c', hat = null, cape = null, scale = 1 } = {}) {
  const g = new THREE.Group(), sk = SKIN[skin % SKIN.length], c = new THREE.Color(coat), dk = '#' + c.clone().multiplyScalar(0.6).getHexString();
  const parts = [[new THREE.CapsuleGeometry(0.24, 0.42, 4, 10).translate(0, 1.13, 0), coat], [new THREE.CylinderGeometry(0.27, 0.36, 0.36, 10).translate(0, 0.83, 0), dk], [new THREE.CylinderGeometry(0.275, 0.29, 0.07, 10).translate(0, 0.99, 0), '#3b2a1b'],
    [new THREE.CylinderGeometry(0.09, 0.1, 0.12, 8).translate(0, 1.52, 0), sk], [new THREE.SphereGeometry(0.2, 14, 12).scale(1, 1.12, 1).translate(0, 1.72, 0), sk], [new THREE.SphereGeometry(0.215, 14, 10, 0, 6.3, 0, 1.75).rotateX(-0.45).translate(0, 1.75, -0.015), hair],
    [new THREE.SphereGeometry(0.027, 6, 6).translate(-0.075, 1.72, 0.185), '#1b1613'], [new THREE.SphereGeometry(0.027, 6, 6).translate(0.075, 1.72, 0.185), '#1b1613'], [new THREE.SphereGeometry(0.035, 6, 6).translate(0, 1.67, 0.205), sk]];
  if (hat) parts.push([new THREE.CylinderGeometry(0.34, 0.36, 0.04, 14).translate(0, 1.86, 0), hat], [new THREE.CylinderGeometry(0.17, 0.21, 0.22, 12).translate(0, 1.98, 0), hat]);
  if (cape) parts.push([new THREE.CylinderGeometry(0.22, 0.46, 1.05, 12, 1, true, Math.PI * 0.55, Math.PI * 0.9).translate(0, 0.98, -0.05), cape]);
  g.add(solid(parts, { side: cape ? THREE.DoubleSide : THREE.FrontSide }));
  const limb = (x, y, geo) => { const m = solid(geo); m.position.set(x, y, 0); g.add(m); return m; };
  const arm = () => [[new THREE.CapsuleGeometry(0.075, 0.42, 3, 8).translate(0, -0.25, 0), coat], [new THREE.SphereGeometry(0.075, 8, 8).translate(0, -0.55, 0), sk]];
  const leg = () => [[new THREE.CapsuleGeometry(0.095, 0.48, 3, 8).translate(0, -0.32, 0), '#4a4038'], [new THREE.BoxGeometry(0.17, 0.12, 0.3).translate(0, -0.7, 0.05), '#2c211a']];
  const aL = limb(-0.32, 1.4, arm()), aR = limb(0.32, 1.4, arm()), lL = limb(-0.12, 0.78, leg()), lR = limb(0.12, 0.78, leg()); g.scale.setScalar(scale);
  let ph = Math.random() * 6;
  /** speed in metres/second; mode 'wave' or 'work' for a standing person */
  g.animate = (dt, speed, mode = '') => {
    ph += dt * (speed > 0.05 ? 3.2 + speed * 1.55 : 1.6); const s = speed > 0.05 ? Math.min(0.95, 0.3 + speed * 0.085) : 0, q = Math.sin(ph);
    lL.rotation.x = q * s; lR.rotation.x = -q * s; aL.rotation.x = -q * s * 0.9; aR.rotation.x = q * s * 0.9; aL.rotation.z = -0.1; aR.rotation.z = 0.1; g.children[0].position.y = s ? Math.abs(Math.cos(ph)) * 0.05 : Math.sin(ph) * 0.012;
    if (mode === 'wave') { aR.rotation.x = 0; aR.rotation.z = 2.6 + Math.sin(ph * 6) * 0.35; } if (mode === 'work') { aL.rotation.x = -1.1 + Math.sin(ph * 4) * 0.35; aR.rotation.x = -1.1 - Math.sin(ph * 4) * 0.35; }
  };
  return g;
}
