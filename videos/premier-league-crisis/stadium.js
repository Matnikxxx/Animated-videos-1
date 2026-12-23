// Night stadium, jointed footballers and keyframed replays. All geometry and textures are made here.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const smooth = x => { x = clamp(x); return x * x * (3 - 2 * x); };
export const lerp = (a, b, k) => a + (b - a) * k;
export const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
// keyframes [[t, ...values]]: smooth Catmull-Rom so nobody moves in straight robotic segments
export function key(k, t) {
  if (t <= k[0][0]) return k[0].slice(1);
  if (t >= k.at(-1)[0]) return k.at(-1).slice(1);
  let i = 1; while (k[i][0] < t) i++;
  const p1 = k[i - 1], p2 = k[i], p0 = k[i - 2] || p1, p3 = k[i + 1] || p2, h = p2[0] - p1[0], u = (t - p1[0]) / h;
  return p1.slice(1).map((_, j) => {
    j++; const m1 = p0 === p1 ? (p2[j] - p1[j]) / h : (p2[j] - p0[j]) / (p2[0] - p0[0]), m2 = p3 === p2 ? (p2[j] - p1[j]) / h : (p3[j] - p1[j]) / (p3[0] - p1[0]);
    const u2 = u * u, u3 = u2 * u;
    return (2 * u3 - 3 * u2 + 1) * p1[j] + (u3 - 2 * u2 + u) * h * m1 + (3 * u2 - 2 * u3) * p2[j] + (u3 - u2) * h * m2;
  });
}
const cv = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };

export const KITS = { // plain colours only: no badges, sponsors or maker logos
  arsenal: { shirt: '#d8121f', sleeve: '#f4f4f4', shorts: '#f4f4f4', socks: '#d8121f', num: '#fff' }, madrid: { shirt: '#f6f6f2', sleeve: '#f6f6f2', shorts: '#f6f6f2', socks: '#f6f6f2', num: '#26305e' },
  united: { shirt: '#c8102e', sleeve: '#c8102e', shorts: '#f4f4f4', socks: '#15151a', num: '#fff' }, city: { shirt: '#7cc1ec', sleeve: '#7cc1ec', shorts: '#f4f4f4', socks: '#7cc1ec', num: '#fff' },
  barca: { shirt: '#9c1840', sleeve: '#1d3f94', shorts: '#1b2f78', socks: '#1b2f78', num: '#f5c518', stripes: '#1d3f94' }, liverpool: { shirt: '#c00d23', sleeve: '#c00d23', shorts: '#c00d23', socks: '#c00d23', num: '#fff' },
  porto: { shirt: '#f3f5fa', sleeve: '#f3f5fa', shorts: '#1b4fb0', socks: '#f3f5fa', num: '#0d2b66', stripes: '#1b4fb0' }, chelsea: { shirt: '#1646b8', sleeve: '#1646b8', shorts: '#1646b8', socks: '#f4f4f4', num: '#fff' },
  villa: { shirt: '#74203f', sleeve: '#9cc9ee', shorts: '#f4f4f4', socks: '#9cc9ee', num: '#fff' },
  gold: { shirt: '#f2b21b', sleeve: '#17171c', shorts: '#17171c', socks: '#f2b21b', num: '#17171c' }, keeper: { shirt: '#35c46a', sleeve: '#35c46a', shorts: '#1c7a41', socks: '#35c46a', num: '#fff' }, keeper2: { shirt: '#ff8a1e', sleeve: '#ff8a1e', shorts: '#b85a08', socks: '#ff8a1e', num: '#fff' },
};
const SKIN = ['#f0c3a0', '#8d5a3a', '#c98f66', '#5b3a27', '#e2ad86', '#a9714a'], HAIR = ['#1a1411', '#2a1c12', '#6b4526', '#c59a55', '#0e0c0c'];
const G = {
  torso: (() => { const p = [[.115, 0], [.155, .06], [.165, .2], [.2, .4], [.205, .5], [.16, .57], [.07, .61]].map(a => new THREE.Vector2(...a)); const g = new THREE.LatheGeometry(p, 20); g.scale(1.05, 1, .66); return g; })(),
  hips: (() => { const g = new THREE.SphereGeometry(.17, 18, 12); g.scale(1.03, .72, .78); return g; })(),
  short: new THREE.CylinderGeometry(.098, .118, .3, 16).translate(0, -.13, 0), thigh: new THREE.CylinderGeometry(.085, .06, .42, 14).translate(0, -.21, 0),
  shin: new THREE.CylinderGeometry(.066, .045, .4, 14).translate(0, -.2, 0), knee: new THREE.SphereGeometry(.063, 12, 10),
  boot: (() => { const g = new THREE.SphereGeometry(.07, 14, 10); g.scale(.72, .6, 1.75); g.translate(0, -.42, .055); return g; })(),
  sleeve: new THREE.CylinderGeometry(.068, .078, .2, 14).translate(0, -.08, 0), arm: new THREE.CylinderGeometry(.045, .038, .29, 12).translate(0, -.145, 0), fore: new THREE.CylinderGeometry(.038, .029, .26, 12).translate(0, -.13, 0),
  sh: new THREE.SphereGeometry(.07, 14, 10), hand: (() => { const g = new THREE.SphereGeometry(.042, 10, 8); g.scale(.8, 1.3, .6); g.translate(0, -.3, 0); return g; })(),
  neck: new THREE.CylinderGeometry(.052, .062, .12, 12), head: (() => { const g = new THREE.SphereGeometry(.118, 22, 18); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i); if (y < 0) { const k = 1 + y * 2.0; p.setX(i, p.getX(i) * k); p.setZ(i, p.getZ(i) * (1 + y * 1.1)); } } g.scale(.92, 1.16, 1.02); g.computeVertexNormals(); return g; })(),
  hair: (() => { const g = new THREE.SphereGeometry(.126, 22, 14, 0, Math.PI * 2, 0, Math.PI * .5); g.rotateX(-.42); g.scale(.95, 1.1, 1.05); g.translate(0, .012, -.008); return g; })(),
  nose: new THREE.SphereGeometry(.018, 8, 6).translate(0, -.012, .122), ear: mergeGeometries([new THREE.SphereGeometry(.024, 8, 6).translate(.11, -.005, 0), new THREE.SphereGeometry(.024, 8, 6).translate(-.11, -.005, 0)]),
  eye: mergeGeometries([new THREE.SphereGeometry(.013, 8, 6).translate(.04, .02, .107), new THREE.SphereGeometry(.013, 8, 6).translate(-.04, .02, .107)]), brow: mergeGeometries([new THREE.BoxGeometry(.045, .008, .012).translate(.041, .048, .108), new THREE.BoxGeometry(.045, .008, .012).translate(-.041, .048, .108)]),
};
const shadowTex = cv(64, 64, (g, w) => { const r = g.createRadialGradient(32, 32, 2, 32, 32, 31); r.addColorStop(0, 'rgba(0,0,0,.75)'); r.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = r; g.fillRect(0, 0, w, w); });
const shadowMat = new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, depthWrite: false, opacity: .42, color: 0 }), shadowGeo = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2);
const matCache = {}; const mat = (c, r = .72) => matCache[c + r] ??= new THREE.MeshStandardMaterial({ color: c, roughness: r });
export function player(kit, num, seed = num, opt = {}) {
  const R = rng(seed * 77 + 5), k = typeof kit === 'string' ? KITS[kit] : kit, skin = mat(opt.skin || SKIN[seed % SKIN.length], .6), sk = SKIN[seed % SKIN.length], hair = mat(opt.hair || (['#8d5a3a', '#5b3a27', '#a9714a'].includes(opt.skin || sk) ? HAIR[seed % 2] : HAIR[(seed * 3 + 1) % HAIR.length]), .9);
  const shirt = new THREE.MeshStandardMaterial({ roughness: .78, map: cv(256, 128, (g, w, h) => { g.fillStyle = k.shirt; g.fillRect(0, 0, w, h); if (k.stripes) { g.fillStyle = k.stripes; for (let i = 0; i < 12; i += 2) g.fillRect(i * w / 12, 0, w / 12, h); } for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(0,0,0,${R() * .05})`; g.fillRect(R() * w, 0, 3 + R() * 8, h); } }) });
  const root = new THREE.Group(), body = new THREE.Group(); root.add(body);
  const M = (geo, m, par) => { const x = new THREE.Mesh(geo, m); par.add(x); return x; };
  const hips = new THREE.Group(); hips.position.y = .93; body.add(hips); M(G.hips, mat(k.shorts), hips);
  const chest = new THREE.Group(); chest.position.y = .02; hips.add(chest); M(G.torso, shirt, chest);
  const no = new THREE.Mesh(new THREE.PlaneGeometry(.24, .24), new THREE.MeshStandardMaterial({ transparent: true, roughness: .8, polygonOffset: true, polygonOffsetFactor: -2, map: cv(128, 128, g => { g.fillStyle = k.num; g.font = '800 112px BC, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; if (k.stripes) { g.strokeStyle = k.shirt === '#f3f5fa' ? '#fff' : '#14183a'; g.lineWidth = 12; g.strokeText(num, 64, 70); } g.fillText(num, 64, 70); }) }));
  no.position.set(0, .34, -.137); no.rotation.set(.13, Math.PI, 0); chest.add(no);
  const neck = new THREE.Group(); neck.position.y = .62; chest.add(neck); M(G.neck, skin, neck);
  const head = new THREE.Group(); head.position.y = .165; neck.add(head); M(G.head, skin, head); if (!opt.bald) M(G.hair, hair, head); M(G.nose, skin, head); M(G.ear, skin, head); M(G.eye, mat('#1c1512', .3), head); M(G.brow, hair, head);
  const limb = s => {
    const a = new THREE.Group(); a.position.set(.2 * s, .5, 0); chest.add(a); M(G.sh, mat(k.sleeve), a); M(G.sleeve, mat(k.sleeve), a); M(G.arm, skin, a);
    const f = new THREE.Group(); f.position.y = -.28; a.add(f); M(G.fore, skin, f); M(G.hand, opt.gloves ? mat('#f4f4f4') : skin, f);
    const l = new THREE.Group(); l.position.set(.085 * s, -.04, 0); hips.add(l); M(G.short, mat(k.shorts), l); M(G.thigh, skin, l);
    const s2 = new THREE.Group(); s2.position.y = -.42; l.add(s2); M(G.knee, skin, s2); M(G.shin, mat(k.socks), s2); M(G.boot, mat(['#f7f7f7', '#ffdf2b', '#ff4b6b', '#33d6ff', '#15151a'][seed % 5], .4), s2);
    return { a, f, l, s: s2 };
  };
  const Rr = limb(-1), L = limb(1), sh = [];
  for (let i = 0; i < 4; i++) { const m = new THREE.Mesh(shadowGeo, shadowMat); const an = i * Math.PI / 2 + .6; m.position.set(Math.cos(an) * .55, .012 + i * .001, Math.sin(an) * .55); m.rotation.y = -an; m.scale.set(1.5, 1, .55); root.add(m); sh.push(m); }
  const o = { root, body, hips, chest, neck, head, R: Rr, L, sh, seed };
  o.reset = () => { body.position.set(0, 0, 0); body.rotation.set(0, 0, 0); hips.position.y = .93; hips.rotation.set(0, 0, 0); chest.rotation.set(0, 0, 0); neck.rotation.set(0, 0, 0); for (const x of [Rr, L]) for (const j of ['a', 'f', 'l', 's']) x[j].rotation.set(0, 0, 0); };
  o.stand = t => { o.reset(); const b = Math.sin(t * 1.7 + seed); chest.rotation.set(.04 + b * .015, b * .05, 0); neck.rotation.y = Math.sin(t * .6 + seed * 2) * .35; Rr.a.rotation.z = -.14; L.a.rotation.z = .14; Rr.f.rotation.x = L.f.rotation.x = -.25; Rr.l.rotation.z = -.06; L.l.rotation.z = .06; };
  o.run = (ph, sp) => { // sp 0..1.2 = walk..sprint
    o.reset(); const s = Math.sin(ph), c = Math.cos(ph), A = .28 + .62 * sp;
    Rr.l.rotation.x = -s * A - .12 * sp; L.l.rotation.x = s * A - .12 * sp;
    Rr.s.rotation.x = Math.max(.08, (.35 + c * .75) * (.35 + sp)); L.s.rotation.x = Math.max(.08, (.35 - c * .75) * (.35 + sp));
    Rr.a.rotation.x = s * A * .95; L.a.rotation.x = -s * A * .95; Rr.a.rotation.z = -.13; L.a.rotation.z = .13; Rr.f.rotation.x = L.f.rotation.x = -.35 - 1.05 * sp;
    chest.rotation.set(.05 + .2 * sp, s * .16 * sp, 0); hips.rotation.y = -s * .12 * sp; neck.rotation.x = -.12 * sp; hips.position.y = .93 - .035 * sp + Math.abs(c) * .05 * sp;
  };
  o.kick = u => { const w = u < .5 ? smooth(u * 2) : 1, f = u < .5 ? 0 : smooth((u - .5) * 3); o.reset(); Rr.l.rotation.x = lerp(lerp(0, .85, w), -1.35, f); Rr.s.rotation.x = lerp(1.5 * w, .1, f); L.l.rotation.x = -.18; L.s.rotation.x = .3; L.a.rotation.set(-.5 * f, 0, 1.15); Rr.a.rotation.set(.7 * f, 0, -.75); chest.rotation.set(lerp(-.12, .3, f), lerp(-.35, .4, f), .12); hips.position.y = .9; };
  o.cheer = t => { o.reset(); const b = Math.abs(Math.sin(t * 5 + seed)); Rr.a.rotation.set(-2.75 + Math.sin(t * 7) * .12, 0, -.32); L.a.rotation.set(-2.75 + Math.cos(t * 7) * .12, 0, .32); Rr.f.rotation.x = L.f.rotation.x = -.25; body.position.y = b * .24; Rr.s.rotation.x = L.s.rotation.x = b * .8; Rr.l.rotation.x = L.l.rotation.x = -b * .35; neck.rotation.x = -.3; };
  o.slide = t => { o.reset(); body.position.y = -.5; Rr.l.rotation.x = L.l.rotation.x = .08; Rr.s.rotation.x = L.s.rotation.x = 1.62; chest.rotation.x = -.32; Rr.a.rotation.set(-.4, 0, -1.6); L.a.rotation.set(-.4, 0, 1.6); neck.rotation.x = -.32; };
  o.sad = t => { o.reset(); chest.rotation.x = .3; neck.rotation.x = .42; Rr.a.rotation.set(-.15, 0, -.62); L.a.rotation.set(-.15, 0, .62); Rr.f.rotation.set(-.4, 0, 1.45); L.f.rotation.set(-.4, 0, -1.45); Rr.l.rotation.z = -.1; L.l.rotation.z = .1; body.position.y = Math.sin(t * 1.3 + seed) * .004; };
  o.kneel = t => { o.reset(); body.position.y = -.5; Rr.s.rotation.x = L.s.rotation.x = 1.6; chest.rotation.x = .75 + Math.sin(t + seed) * .02; neck.rotation.x = .5; Rr.a.rotation.x = L.a.rotation.x = -.95; Rr.f.rotation.x = L.f.rotation.x = -.7; };
  o.dive = (u, dir) => { const e = smooth(u); o.reset(); body.rotation.z = -dir * e * 1.35; body.position.set(dir * e * 1.5, Math.sin(clamp(u) * Math.PI) * .55 - e * .12, 0); Rr.a.rotation.set(-2.9 * e, 0, -.2); L.a.rotation.set(-2.9 * e, 0, .2); Rr.l.rotation.z = -.3 * e; L.l.rotation.x = -.5 * e; L.s.rotation.x = .8 * e; };
  o.jump = u => { o.reset(); const h = Math.sin(clamp(u) * Math.PI); body.position.y = h * .75; chest.rotation.x = lerp(-.25, .3, u); neck.rotation.x = lerp(-.3, .35, u); Rr.a.rotation.set(-.9, 0, -.8); L.a.rotation.set(-.9, 0, .8); Rr.f.rotation.x = L.f.rotation.x = -.9; Rr.s.rotation.x = L.s.rotation.x = h * 1.2; };
  // walk/run along a path; action list overrides the run cycle
  o.path = null; o.acts = [];
  o.update = t => {
    if (o.path) {
      const [x, z] = key(o.path, t), [x2, z2] = key(o.path, t + .06), [x1, z1] = key(o.path, t - .06), vx = (x2 - x1) / .12, vz = (z2 - z1) / .12, v = Math.hypot(vx, vz);
      root.position.set(x, 0, z); if (v > .5) o.yaw = Math.atan2(vx, vz); root.rotation.y = o.face !== undefined && v < 1 ? o.face : (o.yaw ?? 0);
      let dist = 0; for (let q = o.path[0][0]; q < t; q += .08) { const a = key(o.path, q), b = key(o.path, Math.min(t, q + .08)); dist += Math.hypot(b[0] - a[0], b[1] - a[1]); } // time-pure so workers agree
      v > .5 ? o.run(dist * 2.35 / (.75 + .1 * v) + seed, clamp(v / 7.5, .12, 1.1)) : o.stand(t);
    }
    const a = o.acts.find(a => t >= a[0] && t < a[1]); if (a) { if (a[4] !== undefined) root.rotation.y = a[4]; const u = (t - a[0]) / (a[1] - a[0]); a[2] === 'dive' ? o.dive(u * 1.6 > 1 ? 1 : u * 1.6, a[3]) : a[2] === 'kick' ? o.kick(u) : a[2] === 'jump' ? o.jump(u) : o[a[2]](t); }
    for (const m of sh) m.visible = o.shadow !== false; root.updateMatrixWorld();
  };
  return o;
}
export function ball(r = .13) {
  const t = cv(256, 128, (g, w, h) => { g.fillStyle = '#fbfbfb'; g.fillRect(0, 0, w, h); for (let i = 0; i < 6; i++) for (let j = 0; j < 3; j++) { const x = (i + (j % 2) * .5) * w / 6 + 16, y = (j + .5) * h / 3; g.fillStyle = (i + j) % 2 ? '#ff3b5c' : '#1a1d2b'; g.beginPath(); for (let a = 0; a < 5; a++) g.lineTo(x + Math.cos(a * 1.257) * 13, y + Math.sin(a * 1.257) * 11); g.fill(); } });
  const g = new THREE.Group(), m = new THREE.Mesh(new THREE.SphereGeometry(r, 24, 16), new THREE.MeshStandardMaterial({ map: t, roughness: .35 })); g.add(m); const s = new THREE.Mesh(shadowGeo, shadowMat); s.scale.set(r * 4, 1, r * 4); g.add(s); g.ball = m; g.sh = s;
  g.set = (x, y, z, roll = 0) => { g.position.set(x, 0, z); m.position.y = Math.max(r, y); m.rotation.set(roll * 3, roll * .7, roll * 1.3); s.position.y = .02; s.scale.setScalar(r * 4 * (1 + y * .25)); }; return g;
}
export function goal(x, side) { // goal mouth faces -side
  const g = new THREE.Group(), w = new THREE.MeshStandardMaterial({ color: '#fff', roughness: .3 }), bar = (len, r = .06) => new THREE.CylinderGeometry(r, r, len, 12);
  for (const s of [-1, 1]) { const p = new THREE.Mesh(bar(2.44), w); p.position.set(0, 1.22, 3.66 * s); g.add(p); } const c = new THREE.Mesh(bar(7.44), w); c.rotation.x = Math.PI / 2; c.position.y = 2.44; g.add(c);
  const net = cv(512, 512, q => { q.clearRect(0, 0, 512, 512); q.strokeStyle = 'rgba(255,255,255,.95)'; q.lineWidth = 5; for (let i = 0; i <= 16; i++) { q.beginPath(); q.moveTo(i * 32, 0); q.lineTo(i * 32, 512); q.moveTo(0, i * 32); q.lineTo(512, i * 32); q.stroke(); } }); net.wrapS = net.wrapT = THREE.RepeatWrapping;
  const nm = (rx, ry) => { const t = net.clone(); t.repeat.set(rx, ry); return new THREE.MeshBasicMaterial({ map: t, transparent: true, opacity: .5, side: 2, depthWrite: false }); };
  const back = new THREE.Mesh(new THREE.PlaneGeometry(7.32, 2.44, 24, 10), nm(3.6, 1.2)); back.position.set(2 * side, 1.22, 0); back.rotation.y = Math.PI / 2; g.add(back); g.back = back; g.base = back.geometry.attributes.position.array.slice();
  const top = new THREE.Mesh(new THREE.PlaneGeometry(2, 7.32).rotateX(-Math.PI / 2), nm(1, 3.6)); top.position.set(side, 2.44, 0); g.add(top); for (const s of [-1, 1]) { const q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2.44), nm(1, 1.2)); q.position.set(side, 1.22, 3.66 * s); g.add(q); }
  g.bulge = (z, y, a) => { const p = back.geometry.attributes.position; for (let i = 0; i < p.count; i++) { const px = g.base[i * 3], py = g.base[i * 3 + 1], d = Math.hypot(px + z, py + 1.22 - y); p.setZ(i, side * a * Math.exp(-d * d / 1.2)); } p.needsUpdate = true; };
  g.position.x = x; return g;
}
export class Stadium {
  constructor({ crowd = ['#c8102e', '#f4f4f4', '#20212b'], seat = '#7d0d1f', sky = ['#070b1d', '#1c2c5e'], boards = ['NINE CLUBS', 'NO WINS'], boardCol = '#ff2f4e' } = {}) {
    const s = this.scene = new THREE.Scene(); s.fog = new THREE.Fog('#101a3c', 70, 230); s.background = cv(16, 512, (g, w, h) => { const l = g.createLinearGradient(0, 0, 0, h); l.addColorStop(0, sky[0]); l.addColorStop(1, sky[1]); g.fillStyle = l; g.fillRect(0, 0, w, h); });
    this.cam = new THREE.PerspectiveCamera(40, 16 / 9, .1, 500);
    s.add(new THREE.HemisphereLight('#dfe9ff', '#1d5b2a', 1.25)); for (const [x, z, i] of [[50, 40, 1.35], [-50, 40, .95], [50, -40, .8], [-50, -40, 1.1]]) { const d = new THREE.DirectionalLight('#f3f6ff', i); d.position.set(x, 42, z); s.add(d); }
    const R = rng(9);
    const pitch = cv(2048, 1400, (g, w, h) => { const X = v => (v + 57) / 114 * w, Y = v => (v + 39) / 78 * h, k = w / 114; for (let i = 0; i < 20; i++) { g.fillStyle = i % 2 ? '#2a7a38' : '#21682e'; g.fillRect(i * w / 20, 0, w / 20 + 1, h); } for (let i = 0; i < 26000; i++) { g.fillStyle = R() > .5 ? 'rgba(255,255,180,.05)' : 'rgba(0,30,0,.09)'; g.fillRect(R() * w, R() * h, 2, 5); }
      g.strokeStyle = '#f4fff4'; g.lineWidth = 3.2; g.strokeRect(X(-52.5), Y(-34), 105 * k, 68 * h / 78); g.beginPath(); g.moveTo(X(0), Y(-34)); g.lineTo(X(0), Y(34)); g.stroke(); g.beginPath(); g.arc(X(0), Y(0), 9.15 * k, 0, 7); g.stroke(); for (const s of [-1, 1]) { const b = (d, hw) => g.strokeRect(s < 0 ? X(-52.5) : X(52.5 - d), Y(-hw), d * k, 2 * hw * h / 78); b(16.5, 20.16); b(5.5, 9.16); g.beginPath(); g.arc(X(s * 41.5), Y(0), 9.15 * k, s < 0 ? -.925 : Math.PI - .925, s < 0 ? .925 : Math.PI + .925); g.stroke(); } });
    const p = new THREE.Mesh(new THREE.PlaneGeometry(114, 78).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ map: pitch, roughness: .95 })); s.add(p); const ap = new THREE.Mesh(new THREE.PlaneGeometry(190, 150).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#22303f', roughness: 1 })); ap.position.y = -.05; s.add(ap);
    const ct = (dens, rep) => { const t = cv(1024, 512, (g, w, h) => { g.fillStyle = seat; g.fillRect(0, 0, w, h); for (let r = 0; r < 20; r++) { const y = r * h / 20; g.fillStyle = 'rgba(0,0,0,.38)'; g.fillRect(0, y + h / 20 - 5, w, 5); for (let i = 0; i < 64; i++) { if (R() > dens) continue; const x = i * 16 + R() * 5, c = crowd[R() * crowd.length | 0]; g.fillStyle = c; g.beginPath(); g.roundRect(x, y + 9, 12, 15, 4); g.fill(); if (R() > .8) { g.fillRect(x - 1, y + 1, 3, 11); g.fillRect(x + 10, y + 1, 3, 11); } g.fillStyle = SKIN[R() * 6 | 0]; g.beginPath(); g.arc(x + 6, y + 6, 4.4, 0, 7); g.fill(); g.fillStyle = HAIR[R() * 5 | 0]; g.beginPath(); g.arc(x + 6, y + 4.8, 4.4, Math.PI, 0); g.fill(); } } }); t.wrapS = THREE.RepeatWrapping; t.repeat.x = rep; return new THREE.MeshStandardMaterial({ map: t, roughness: 1, side: 2, color: '#8f94a8' }); };
    this.crowdMats = [];
    const tier = (len, y0, z0, rise, depth, dens) => { const g = new THREE.PlaneGeometry(len, Math.hypot(rise, depth)); g.rotateX(-Math.atan2(depth, rise)); g.translate(0, y0 + rise / 2, -(z0 + depth / 2)); const m = ct(dens, len / 34); this.crowdMats.push(m); return new THREE.Mesh(g, m); };
    const bandM = new THREE.MeshStandardMaterial({ color: '#0f1424', roughness: .6 }), led = new THREE.MeshBasicMaterial({ color: boardCol });
    for (const [len, off, ry] of [[132, 41, 0], [132, 41, Math.PI], [92, 59, Math.PI / 2], [92, 59, -Math.PI / 2]]) {
      const g = new THREE.Group(); g.add(tier(len, 1.2, off, 8, 15, .97), tier(len + 14, 12.5, off + 13, 13, 17, .95));
      const band = new THREE.Mesh(new THREE.BoxGeometry(len + 10, 2.6, .5), bandM); band.position.set(0, 10.8, -(off + 13)); g.add(band); const l = new THREE.Mesh(new THREE.BoxGeometry(len + 10, .5, .55), led); l.position.set(0, 10.8, -(off + 12.95)); g.add(l);
      const roof = new THREE.Mesh(new THREE.BoxGeometry(len + 34, .8, 27), bandM); roof.position.set(0, 31, -(off + 24)); roof.rotation.x = .1; g.add(roof); const wall = new THREE.Mesh(new THREE.PlaneGeometry(len + 40, 34), bandM); wall.position.set(0, 15, -(off + 32)); g.add(wall);
      for (let x = -len / 2; x <= len / 2; x += len / 14) { const lamp = new THREE.Mesh(new THREE.BoxGeometry(5, .7, .5), new THREE.MeshBasicMaterial({ color: '#ffffff' })); lamp.position.set(x, 30, -(off + 10.8)); g.add(lamp); }
      g.rotation.y = ry; s.add(g);
    }
    const glow = cv(128, 128, g => { const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(235,243,255,1)'); r.addColorStop(.18, 'rgba(200,220,255,.45)'); r.addColorStop(1, 'rgba(150,180,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); });
    for (const [x, z] of [[-62, -52], [-30, -52], [0, -52], [30, -52], [62, -52], [-62, 52], [-30, 52], [0, 52], [30, 52], [62, 52], [-70, 0], [70, 0], [-70, 28], [70, 28], [-70, -28], [70, -28]]) { const q = new THREE.Sprite(new THREE.SpriteMaterial({ map: glow, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, opacity: .8 })); q.position.set(x, 30, z); q.scale.setScalar(26); s.add(q); }
    const bt = cv(2048, 64, (g, w, h) => { g.fillStyle = '#0a0f22'; g.fillRect(0, 0, w, h); g.font = '800 50px BC, sans-serif'; g.textBaseline = 'middle'; let x = 20, i = 0; while (x < w - 60) { const b = boards[i++ % boards.length]; g.fillStyle = i % 2 ? '#fff' : boardCol; const m = g.measureText(b).width; if (x + m > w - 20) break; g.fillText(b, x, h / 2 + 3); x += m + 50; g.fillStyle = boardCol; g.beginPath(); g.arc(x - 25, h / 2, 6, 0, 7); g.fill(); } }); bt.wrapS = THREE.RepeatWrapping; this.boardTex = bt;
    for (const [len, x, z, ry] of [[104, 0, -37.6, 0], [104, 0, 37.6, Math.PI], [62, -56.6, 0, Math.PI / 2], [62, 56.6, 0, -Math.PI / 2]]) { const t = bt.clone(); t.repeat.x = len / 40; const m = new THREE.Mesh(new THREE.PlaneGeometry(len, 1.25), new THREE.MeshBasicMaterial({ map: t })); m.position.set(x, .65, z); m.rotation.y = ry; s.add(m); (this.bts ??= []).push(t); }
    this.gR = goal(52.5, 1); this.gL = goal(-52.5, -1); s.add(this.gR, this.gL); this.ball = ball(); s.add(this.ball);
    const n = 260, fp = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const e = i % 2 ? 1 : -1, d = R(); fp.set(i % 3 ? [(R() - .5) * 125, 3 + d * 20, e * (44 + d * 26)] : [e * (62 + d * 26), 3 + d * 20, (R() - .5) * 85], i * 3); } this.fl = Array.from({ length: 6 }, (_, k) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(fp.filter((_, i) => (i / 3 | 0) % 6 === k), 3)); const q = new THREE.Points(g, new THREE.PointsMaterial({ map: glow, size: 2.6, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); s.add(q); return q; });
    this.players = [];
  }
  add(...a) { for (const p of a) { this.players.push(p); this.scene.add(p.root); } return a[0]; }
  clear() { for (const p of this.players) this.scene.remove(p.root); this.players = []; }
  tick(t, noise = .4) { this.bts.forEach(x => x.offset.x = t * .04); this.crowdMats.forEach((m, i) => m.map.offset.y = Math.sin(t * (6 + noise * 6) + i) * .0025 * noise * 2); this.fl.forEach((q, i) => q.material.opacity = Math.max(0, Math.sin(t * 9 + i * 1.05) ** 9) * (.5 + noise)); this.players.forEach(p => p.update(t)); }
  look(cx, cy, cz, x, y, z, fov = 40) { this.cam.position.set(cx, cy, cz); this.cam.lookAt(x, y, z); if (this.cam.fov !== fov) { this.cam.fov = fov; } this.cam.updateProjectionMatrix(); }
}
