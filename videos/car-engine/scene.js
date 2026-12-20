// How a car engine works: cutaway of a generic inline-4, four-stroke petrol engine. Deterministic: window.renderAt(seconds).
// Simplified for teaching (no valve overlap, spark at top dead centre).
import * as THREE from 'three';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const W = 1080, H = 1920;
const TIMING = await (await fetch('timing.json')).json();
const L = i => TIMING.lines[i].s, E = i => TIMING.lines[i].e;
const norm = w => w.toLowerCase().replace(/[^a-z0-9]/g, '');
function Wt(line, word, n = 0) {
  const ws = TIMING.words.filter(w => w.line === line && norm(w.w) === norm(word));
  if (!ws[n]) throw new Error(`cue word not found: ${line} ${word}`);
  return ws[n].s;
}
const END = TIMING.duration + 2.2;

// ---------- helpers ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const smooth = x => { x = clamp(x); return x * x * x * (x * (x * 6 - 15) + 10); };
const ramp = (t, a, b) => smooth((t - a) / (b - a));
const win = (t, a, b, f = 0.3) => ramp(t, a, a + f) * (1 - ramp(t, b - f, b));
const lerp = (a, b, x) => a + (b - a) * x;
const DEG = Math.PI / 180;
let rng = 4242; const rand = () => ((rng = (rng * 16807) % 2147483647) - 1) / 2147483646;
function keys(t, ks) { // piecewise-linear [[t, v], ...]
  if (t <= ks[0][0]) return ks[0][1];
  for (let i = 1; i < ks.length; i++) if (t <= ks[i][0]) return lerp(ks[i - 1][1], ks[i][1], (t - ks[i - 1][0]) / (ks[i][0] - ks[i - 1][0] || 1));
  return ks[ks.length - 1][1];
}

// ---------- renderer ----------
const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.9;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.localClippingEnabled = true;
document.body.prepend(renderer.domElement);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(40, W / H, 0.01, 60);
const hdr = await new HDRLoader().setDataType(THREE.FloatType).loadAsync('/assets/workshop_2k.hdr');
{ const d = hdr.image.data; for (let i = 0; i < d.length; i++) if (d[i] > 4) d[i] = 4 + (d[i] - 4) * 0.05; }
hdr.mapping = THREE.EquirectangularReflectionMapping;
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromEquirectangular(hdr).texture;
scene.background = hdr; scene.backgroundBlurriness = 0.4; scene.backgroundIntensity = 0.6; scene.backgroundRotation.y = 1.2; scene.environmentRotation.y = 1.2;

const key = new THREE.DirectionalLight(0xfff0dd, 2.2); key.position.set(1.2, 3.0, 2.0); key.target.position.set(-0.4, 0.5, 0);
key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0003; key.shadow.normalBias = 0.003;
Object.assign(key.shadow.camera, { left: -1.6, right: 1.6, top: 1.4, bottom: -1.4, near: 0.5, far: 7 });
scene.add(key, key.target);
const rimL = new THREE.DirectionalLight(0xbcd4ff, 0.9); rimL.position.set(-2, 1.6, -1.5); scene.add(rimL);
const fill = new THREE.PointLight(0xffe2c0, 0.6, 4, 1.5); fill.position.set(0.6, 1.3, 0.9); scene.add(fill);

const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 }));
composer.addPass(new RenderPass(scene, camera));
composer.addPass(new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.35, 0.4, 1.6));
composer.addPass(new OutputPass());

// ---------- textures + floor ----------
const texLoader = new THREE.TextureLoader();
const tex = async (url, srgb, rep = 1) => { const t = await texLoader.loadAsync(url); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
const [flD, flN, flR] = await Promise.all([tex('/assets/floor_diff.jpg', true, 5), tex('/assets/floor_nor_gl.jpg', false, 5), tex('/assets/floor_rough.jpg', false, 5)]);
const floor = new THREE.Mesh(new THREE.CircleGeometry(9, 64).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ map: flD, normalMap: flN, roughnessMap: flR, color: 0xbbbbbb }));
floor.receiveShadow = true; scene.add(floor);

// ---------- materials with coloured cut faces ----------
const clipPlane = new THREE.Plane(new THREE.Vector3(0, 0, -1), 0); // default: removes z > 0
const groupMats = {};
function M(opts, cap, group, { clip = true } = {}) {
  const m = new THREE.MeshStandardMaterial(opts);
  if (clip) m.clippingPlanes = [clipPlane];
  if (cap) {
    const c = new THREE.Color(cap);
    m.side = THREE.DoubleSide;
    m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <dithering_fragment>',
      `#include <dithering_fragment>\n if (!gl_FrontFacing) gl_FragColor = vec4(vec3(${c.r.toFixed(4)}, ${c.g.toFixed(4)}, ${c.b.toFixed(4)}) * 0.85, gl_FragColor.a);`); };
    m.customProgramCacheKey = () => 'cap' + cap;
  } else if (clip) m.side = THREE.DoubleSide;
  if (group) (groupMats[group] ||= []).push(m);
  return m;
}
const CAP = { block: 0xc0261c, head: 0x2f6fb8, steel: 0xb9c2cc, piston: 0x9aa3ad, gear: 0xd9a21f };
const mat = {
  block: M({ color: 0x6d7378, metalness: 0.75, roughness: 0.45 }, CAP.block, 'block'),
  bore: M({ color: 0xb8bec4, metalness: 1, roughness: 0.18 }, CAP.block, 'block'),
  head: M({ color: 0x8e959b, metalness: 0.8, roughness: 0.38 }, CAP.head, 'head'),
  cover: M({ color: 0x1d1f23, metalness: 0.5, roughness: 0.35 }, CAP.head, 'head'),
  piston: M({ color: 0xc9ced3, metalness: 1, roughness: 0.25 }, CAP.piston, 'piston'),
  rod: M({ color: 0x9aa1a8, metalness: 1, roughness: 0.3 }, CAP.steel, 'rod'),
  crank: M({ color: 0x8c939a, metalness: 1, roughness: 0.28 }, CAP.steel, 'crank'),
  valve: M({ color: 0xd2d6da, metalness: 1, roughness: 0.2 }, CAP.steel, 'valve'),
  cam: M({ color: 0x7e868e, metalness: 1, roughness: 0.25 }, CAP.steel, 'cam'),
  plug: M({ color: 0xeeeeee, metalness: 0.1, roughness: 0.3 }, 0xffffff, 'plug'),
  plugTip: M({ color: 0xa0a6ac, metalness: 1, roughness: 0.3, emissive: 0x66aaff, emissiveIntensity: 0 }, CAP.steel, 'spark'),
  pipe: M({ color: 0x5a5e63, metalness: 0.9, roughness: 0.35 }, null, 'pipe'),
  intake: M({ color: 0x24272b, metalness: 0.4, roughness: 0.45 }, null, 'intake'),
  fly: M({ color: 0x777e85, metalness: 1, roughness: 0.3 }, CAP.steel, 'fly'),
  box: M({ color: 0x9aa0a5, metalness: 0.8, roughness: 0.4 }, CAP.head, 'gearbox'),
  gear: M({ color: 0xb0b6bb, metalness: 1, roughness: 0.25 }, CAP.gear, 'gear'),
  shaft: M({ color: 0x6b7177, metalness: 1, roughness: 0.3 }, CAP.steel, 'shaft'),
  tyre: M({ color: 0x1a1a1c, metalness: 0, roughness: 0.85 }, 0x333333, 'tyre', { clip: false }),
  rim: M({ color: 0xc8ccd0, metalness: 1, roughness: 0.2 }, null, 'wheel', { clip: false }),
  stand: M({ color: 0xb3241b, metalness: 0.5, roughness: 0.45 }, null, null, { clip: false }),
};
mat.tyre.side = THREE.FrontSide; mat.rim.side = THREE.FrontSide; mat.stand.side = THREE.FrontSide;
const glowM = c => new THREE.MeshBasicMaterial({ color: c, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false });

// ---------- geometry helpers ----------
function mesh(geo, m, parent, shadow = true) { const o = new THREE.Mesh(geo, m); o.castShadow = o.receiveShadow = shadow; parent.add(o); return o; }
const box = (x0, x1, y0, y1, z0, z1) => new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0).translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
function lathe(profile, segs = 48) { // [[r, y]] closed loop around Y
  const g = new THREE.LatheGeometry(profile.map(([r, y]) => new THREE.Vector2(Math.max(r, 1e-5), y)), segs); g.computeVertexNormals(); return g;
}
const alongX = g => g.rotateZ(-Math.PI / 2);   // +Y -> +X
const alongZ = g => g.rotateX(Math.PI / 2);    // +Y -> +Z
const cylX = (r, x0, x1, segs = 40) => alongX(lathe([[0, 0], [r, 0], [r, x1 - x0], [0, x1 - x0]].reverse(), segs)).translate(x0, 0, 0);
const shapeOf = pts => { const s = new THREE.Shape(); pts.forEach(([x, y], i) => i ? s.lineTo(x, y) : s.moveTo(x, y)); return s; };
// shape drawn in (z, y) -> extruded along +X from x0 to x1
function extrudeX(shape, x0, x1) {
  const g = new THREE.ExtrudeGeometry(shape, { depth: x1 - x0, bevelEnabled: false, curveSegments: 24 });
  return g.rotateY(-Math.PI / 2).translate(x1, 0, 0); // shape x -> +z, extrusion -> x0..x1
}
const anchor = (parent, x, y, z) => { const o = new THREE.Object3D(); o.position.set(x, y, z); parent.add(o); return o; };
function gearShape(r, teeth, depth, hole = 0) {
  const s = new THREE.Shape(), n = teeth * 4;
  for (let i = 0; i <= n; i++) { const a = i / n * Math.PI * 2, rr = (i % 4 < 2) ? r : r - depth; const x = rr * Math.cos(a), y = rr * Math.sin(a); i ? s.lineTo(x, y) : s.moveTo(x, y); }
  if (hole) { const h = new THREE.Path(); h.absarc(0, 0, hole, 0, Math.PI * 2, true); s.holes.push(h); }
  return s;
}

// ---------- engine dimensions (metres; generic 2.0 L-ish inline-4) ----------
const CY = 0.62;               // crank axis height
const R = 0.043, LROD = 0.14;  // crank radius (stroke 86 mm), rod length
const BORE = 0.043;            // bore radius (86 mm bore)
const PITCH = 0.095, CX = [0, 1, 2, 3].map(i => (i - 1.5) * PITCH);
const D = CY + R + LROD + 0.028 + 0.004; // deck height (crown at TDC sits 4 mm below)
const XS = CX[3];              // the cylinder shown in cross-section
const THROW = [0, 180, 180, 0];               // crank pin angle per cylinder
const PH = [0, -540, -180, -360];             // firing order 1-3-4-2: cycle phase offset per cylinder
const engine = new THREE.Group(); scene.add(engine);

// block: bores extruded along Y
{
  const s = shapeOf([[-0.195, -0.075], [0.195, -0.075], [0.195, 0.075], [-0.195, 0.075]]);
  for (const cx of CX) { const h = new THREE.Path(); h.absarc(cx, 0, BORE, 0, Math.PI * 2, true); s.holes.push(h); }
  const g = new THREE.ExtrudeGeometry(s, { depth: D - (CY + 0.02), bevelEnabled: false, curveSegments: 48 });
  g.rotateX(-Math.PI / 2).translate(0, CY + 0.02, 0);
  mesh(g, mat.bore, engine);
  // outer skin with darker cast finish (slightly larger shell, same solid look)
  mesh(box(-0.197, 0.197, CY + 0.02, D - 0.002, -0.0772, -0.0752), mat.block, engine);
  mesh(box(-0.197, 0.197, CY + 0.02, D - 0.002, 0.0752, 0.0772), mat.block, engine);
}
// crankcase walls + main bearing bulkheads + oil pan
// crankcase is wider than the block so the rods can swing
mesh(box(-0.195, 0.195, CY - 0.075, CY + 0.02, -0.095, -0.085), mat.block, engine);
mesh(box(-0.195, 0.195, CY - 0.075, CY + 0.02, 0.085, 0.095), mat.block, engine);
mesh(box(-0.195, 0.195, CY + 0.015, CY + 0.025, -0.095, -0.075), mat.block, engine);
mesh(box(-0.195, 0.195, CY + 0.015, CY + 0.025, 0.075, 0.095), mat.block, engine);
for (const x of [-0.187, -0.0975, 0, 0.0975, 0.187]) mesh(box(x - 0.008, x + 0.008, CY - 0.075, CY + 0.02, -0.085, 0.085), mat.block, engine);
mesh(box(-0.19, 0.19, CY - 0.16, CY - 0.15, -0.09, 0.09), mat.block, engine);
mesh(box(-0.19, 0.19, CY - 0.15, CY - 0.075, -0.095, -0.088), mat.block, engine);
mesh(box(-0.19, 0.19, CY - 0.15, CY - 0.075, 0.088, 0.095), mat.block, engine);
mesh(box(-0.197, -0.19, CY - 0.16, CY - 0.075, -0.095, 0.095), mat.block, engine);
mesh(box(0.19, 0.197, CY - 0.16, CY - 0.075, -0.095, 0.095), mat.block, engine);

// cylinder head: per-cylinder slices of a (z, y) profile with chamber + ports, solid walls between
const VA = 0.32, SEAT = [0.019, 0.011], CAMD = 0.100; // valve tilt, seat (|z|, y above deck), seat->cam distance
const camC = s => [s * (SEAT[0] + Math.sin(VA) * CAMD), SEAT[1] + Math.cos(VA) * CAMD]; // s=-1 intake side, +1 exhaust side
{
  const top = [[0.08, 0.115], [0.065, 0.15], [0.045, 0.165], [-0.045, 0.165], [-0.065, 0.15], [-0.08, 0.115]];
  const camHoles = s => { for (const sd of [-1, 1]) { const [z, y] = camC(sd); const h = new THREE.Path(); h.absarc(z, y, 0.024, 0, Math.PI * 2, true); s.holes.push(h); } return s; };
  const pieceL = shapeOf([[-0.08, 0], [-0.043, 0], [-0.034, 0.006], [-0.030, 0.0073], [-0.08, 0.033]]);
  const pieceR = shapeOf([[0.08, 0.033], [0.030, 0.0073], [0.034, 0.006], [0.043, 0], [0.08, 0]]);
  const pieceC = () => camHoles(shapeOf([[-0.08, 0.060], [-0.008, 0.0147], [-0.004, 0.016], [0.004, 0.016], [0.008, 0.0147], [0.08, 0.060], ...top]));
  const full = () => camHoles(shapeOf([[-0.08, 0], [0.08, 0], ...top]));
  const seg = (s, x0, x1) => mesh(extrudeX(s, x0, x1).translate(0, D, 0), mat.head, engine);
  for (const cx of CX) { seg(pieceL, cx - 0.0435, cx + 0.0435); seg(pieceR, cx - 0.0435, cx + 0.0435); seg(pieceC(), cx - 0.0435, cx + 0.0435); }
  for (const x of [-0.195, -0.0475, 0.0475, 0.0915].map((x, i) => i === 0 ? [-0.197, CX[0] - 0.0435] : [CX[i - 1] + 0.0435, CX[i] - 0.0435])) seg(full(), x[0], x[1]);
  seg(full(), CX[3] + 0.0435, 0.197);
  // valve cover
  mesh(extrudeX(shapeOf([[-0.08, 0.165], [0.08, 0.165], [0.075, 0.19], [0.05, 0.205], [-0.05, 0.205], [-0.075, 0.19]]), -0.197, 0.197).translate(0, D, 0), mat.cover, engine);
}

// moving parts per cylinder
const cyl = CX.map((cx, i) => {
  const c = { cx, i };
  // piston (crown at local y=0, pin 28 mm below)
  c.piston = new THREE.Group(); engine.add(c.piston); c.piston.position.x = cx;
  mesh(lathe([[0, 0], [BORE - 0.0006, 0], [BORE - 0.0006, -0.004], [BORE - 0.0016, -0.0045], [BORE - 0.0016, -0.0065], [BORE - 0.0006, -0.007], [BORE - 0.0006, -0.010], [BORE - 0.0016, -0.0105], [BORE - 0.0016, -0.0125], [BORE - 0.0006, -0.013],
    [BORE - 0.0006, -0.052], [BORE - 0.006, -0.052], [BORE - 0.006, -0.008], [0, -0.008]].reverse(), 56), mat.piston, c.piston);
  mesh(cylX(0.009, -0.03, 0.03, 20).translate(0, -0.028, 0), mat.rod, c.piston);
  // connecting rod: big end at local origin, small end at +y LROD
  c.rod = new THREE.Group(); engine.add(c.rod);
  const rs = new THREE.Shape(); rs.moveTo(0.008, 0.03); rs.lineTo(0.008, LROD - 0.012);
  rs.absarc(0, LROD, 0.015, -Math.PI * 0.3, Math.PI * 1.3, false); rs.lineTo(-0.008, 0.03);
  rs.absarc(0, 0, 0.032, Math.PI * 0.6, Math.PI * 2.4, false); rs.closePath();
  for (const [r0, y0] of [[0.023, 0], [0.0095, LROD]]) { const h = new THREE.Path(); h.absarc(0, y0, r0, 0, Math.PI * 2, true); rs.holes.push(h); }
  mesh(extrudeX(rs, cx - 0.011, cx + 0.011), mat.rod, c.rod);
  c.rod.position.y = CY;
  // valves (s=-1 intake, +1 exhaust): group at seat, axis tilted outward
  c.valves = [-1, 1].map(s => {
    const g = new THREE.Group(); g.position.set(cx, D + SEAT[1], s * SEAT[0]); g.rotation.x = s * VA; engine.add(g);
    const v = new THREE.Group(); g.add(v);
    mesh(lathe([[0, -0.001], [0.0145, -0.001], [0.0145, 0.0012], [0.004, 0.006], [0.0035, 0.007], [0.0035, 0.076], [0, 0.076]].reverse(), 40), mat.valve, v);
    mesh(lathe([[0, 0.076], [0.011, 0.076], [0.011, 0.088], [0, 0.088]].reverse(), 32), mat.cam, v);
    // spring
    const pts = []; for (let k = 0; k <= 6 * 20; k++) { const a = k / 20 * Math.PI * 2; pts.push(new THREE.Vector3(0.009 * Math.cos(a), 0.04 + 0.034 * k / 120, 0.009 * Math.sin(a))); }
    c['spring' + s] = mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 120, 0.0014, 6), mat.valve, g);
    return { g, v, s };
  });
  // cam lobes (nose along local -y), rotated in the cam carrier
  c.cams = [-1, 1].map(s => {
    const [z, y] = camC(s);
    const g = new THREE.Group(); g.position.set(cx, D + y, z); engine.add(g);
    const sh = new THREE.Shape(); const n = 72;
    for (let k = 0; k <= n; k++) { const a = k / n * Math.PI * 2, gm = Math.atan2(Math.sin(a), Math.cos(a)); const r = 0.012 + (Math.abs(gm) < Math.PI / 4 ? 0.008 * Math.cos(2 * gm) : 0); const px = r * Math.sin(a), py = -r * Math.cos(a); k ? sh.lineTo(px, py) : sh.moveTo(px, py); }
    mesh(extrudeX(sh, -0.008, 0.008), mat.cam, g);
    return g;
  });
  // spark plug, centred above the chamber
  const pg = new THREE.Group(); pg.position.set(cx, D + 0.016, 0); engine.add(pg);
  mesh(lathe([[0, 0.012], [0.007, 0.012], [0.007, 0.05], [0.010, 0.05], [0.010, 0.06], [0.0085, 0.06], [0.0085, 0.16], [0, 0.16]].reverse(), 24), mat.plug, pg);
  mesh(lathe([[0, -0.001], [0.0055, -0.001], [0.0055, 0.012], [0, 0.012]].reverse(), 20), mat.plugTip, pg);
  c.plug = pg;
  return c;
});
// crankshaft: journals between cylinders, pins at the throws, webs
const crank = new THREE.Group(); crank.position.set(0, CY, 0); engine.add(crank);
for (let k = 0; k <= 4; k++) mesh(cylX(0.026, k ? CX[k - 1] + 0.024 : -0.215, k < 4 ? CX[k] - 0.024 : 0.215), mat.crank, crank); // main journals
cyl.forEach(c => {
  const a = THROW[c.i] * DEG, py = R * Math.cos(a), pz = R * Math.sin(a);
  mesh(cylX(0.023, c.cx - 0.012, c.cx + 0.012).translate(0, py, pz), mat.crank, crank);
  for (const sx of [-1, 1]) {
    const ws = new THREE.Shape(); ws.absarc(0, R, 0.028, 0, Math.PI, false); ws.lineTo(-0.03, 0); ws.absarc(0, 0, 0.055, Math.PI, Math.PI * 2, false); ws.closePath();
    const w = mesh(extrudeX(ws, c.cx + sx * 0.012 + (sx > 0 ? 0 : -0.012), c.cx + sx * 0.012 + (sx > 0 ? 0.012 : 0)), mat.crank, crank);
    w.rotation.x = 0; w.geometry.rotateX(a);
  }
});
// flywheel (rear, -X)
const fly = new THREE.Group(); fly.position.set(0, CY, 0); engine.add(fly);
mesh(alongX(new THREE.ExtrudeGeometry(gearShape(0.15, 60, 0.006, 0.02), { depth: 0.022, bevelEnabled: false }).rotateX(Math.PI / 2)).translate(-0.222, 0, 0), mat.fly, fly);
// intake plenum + runners, exhaust manifold + pipe; flow paths for the gas particles
const inPath = [], exPath = [];
const plenum = mesh(cylX(0.038, -0.21, 0.2), mat.intake, engine); plenum.position.set(0, D + 0.15, -0.165);
mesh(cylX(0.03, 0.2, 0.27), mat.intake, engine).position.set(0, D + 0.15, -0.165);
cyl.forEach(c => {
  const P = (y, z) => new THREE.Vector3(c.cx, D + y, z);
  inPath.push(new THREE.CatmullRomCurve3([P(0.15, -0.165), P(0.12, -0.12), P(0.07, -0.09), P(0.045, -0.08), P(0.03, -0.05), P(0.014, -0.022)]));
  exPath.push(new THREE.CatmullRomCurve3([P(0.014, 0.022), P(0.03, 0.05), P(0.045, 0.08), P(0.035, 0.11), P(-0.05, 0.135), P(-0.16, 0.145), new THREE.Vector3(-0.1, D - 0.24, 0.15), new THREE.Vector3(-0.6, CY - 0.27, 0.15), new THREE.Vector3(-1.4, 0.3, 0.15)]));
  mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([P(0.15, -0.165), P(0.12, -0.12), P(0.07, -0.09), P(0.045, -0.079)]), 24, 0.0135, 16), mat.intake, engine);
  mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([P(0.045, 0.079), P(0.035, 0.11), P(-0.05, 0.135), P(-0.16, 0.145)]), 30, 0.013, 16), mat.pipe, engine);
});
mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([new THREE.Vector3(0.16, D - 0.16, 0.145), new THREE.Vector3(-0.1, D - 0.24, 0.15), new THREE.Vector3(-0.6, CY - 0.27, 0.15), new THREE.Vector3(-1.4, 0.3, 0.15), new THREE.Vector3(-1.9, 0.28, 0.15)]), 80, 0.024, 16), mat.pipe, engine);
mesh(cylX(0.03, -0.16, 0.16), mat.pipe, engine).position.set(0, D - 0.16, 0.145);

// gearbox (bell housing + case) with gears inside, drive shaft, differential, wheels
const gbx = new THREE.Group(); scene.add(gbx);
mesh(alongX(lathe([[0.17, 0], [0.17, 0.01], [0.135, 0.13], [0.125, 0.13], [0.125, 0.40], [0.06, 0.44], [0.05, 0.44], [0.05, 0.43], [0.115, 0.395], [0.115, 0.14], [0.125, 0.135], [0.16, 0.012], [0.16, 0]].reverse(), 56)).rotateY(Math.PI).translate(-0.205, CY, 0), mat.box, gbx);
const gears = [];
for (const [x, r, r2] of [[-0.39, 0.05, 0.035], [-0.45, 0.038, 0.047], [-0.51, 0.028, 0.057]]) {
  const g1 = new THREE.Group(); g1.position.set(x, CY, 0); gbx.add(g1);
  mesh(alongX(new THREE.ExtrudeGeometry(gearShape(r, Math.round(r * 500), 0.004), { depth: 0.02, bevelEnabled: false }).rotateX(Math.PI / 2)).translate(-0.01, 0, 0), mat.gear, g1);
  const g2 = new THREE.Group(); g2.position.set(x, CY - (r + r2 - 0.003), 0); gbx.add(g2);
  mesh(alongX(new THREE.ExtrudeGeometry(gearShape(r2, Math.round(r2 * 500), 0.004), { depth: 0.02, bevelEnabled: false }).rotateX(Math.PI / 2)).translate(-0.01, 0, 0), mat.gear, g2);
  gears.push([g1, 1], [g2, -r / r2]);
}
mesh(cylX(0.014, -0.62, -0.24), mat.shaft, gbx).position.y = CY;
mesh(cylX(0.011, -0.56, -0.33), mat.shaft, gbx).position.y = CY - 0.082;
const DIFF = new THREE.Vector3(-1.32, 0.33, 0);
const prop = new THREE.Group(); scene.add(prop);
{ const a = new THREE.Vector3(-0.62, CY, 0), b = DIFF.clone().add(new THREE.Vector3(0.09, 0, 0)), len = a.distanceTo(b);
  prop.position.copy(a); prop.lookAt(b); prop.rotateX(Math.PI / 2); // +Y now points a->b
  const sh = new THREE.Group(); prop.add(sh); prop.userData.spin = sh; mesh(new THREE.CylinderGeometry(0.024, 0.024, len, 24).translate(0, len / 2, 0), mat.shaft, sh); }
mesh(alongX(lathe([[0, -0.1], [0.06, -0.09], [0.1, -0.02], [0.1, 0.03], [0.07, 0.08], [0.03, 0.11], [0, 0.11]].reverse(), 40)).translate(DIFF.x, DIFF.y, DIFF.z), mat.box, scene);
const wheels = [];
for (const s of [-1, 1]) {
  mesh(alongZ(new THREE.CylinderGeometry(0.02, 0.02, 0.5, 20)).translate(DIFF.x, DIFF.y, s * 0.27), mat.shaft, scene);
  const w = new THREE.Group(); w.position.set(DIFF.x, DIFF.y, s * 0.6); scene.add(w); wheels.push(w);
  const tyre = []; for (let k = 0; k <= 24; k++) { const a = k / 24 * Math.PI * 2; tyre.push([0.27 + 0.055 * (1 + Math.cos(a)) * 0.95, 0.1 * Math.sin(a)]); }
  mesh(alongZ(lathe(tyre.map(([r, y]) => [Math.min(r, 0.325), y]), 72)), mat.tyre, w);
  mesh(alongZ(lathe([[0, -0.02], [0.24, -0.02], [0.265, -0.09], [0.272, -0.09], [0.272, 0.09], [0.265, 0.09], [0.25, 0.03], [0, 0.03]].reverse(), 72)), mat.rim, w);
  for (let k = 0; k < 5; k++) { const sp = mesh(new THREE.BoxGeometry(0.05, 0.22, 0.03).translate(0, 0.13, 0.035 * s), mat.rim, w); sp.rotation.z = k / 5 * Math.PI * 2; }
  w.rotation.y = s > 0 ? 0 : Math.PI;
}
// engine cradle
for (const x of [-0.17, 0.17]) for (const z of [-0.06, 0.06]) mesh(box(x - 0.018, x + 0.018, 0, CY - 0.16, z - 0.018, z + 0.018), mat.stand, scene);
for (const z of [-0.06, 0.06]) mesh(box(-0.21, 0.21, CY - 0.19, CY - 0.16, z - 0.022, z + 0.022), mat.stand, scene);
for (const x of [-0.17, 0.17]) mesh(box(x - 0.02, x + 0.02, 0.05, 0.08, -0.08, 0.08), mat.stand, scene);

// ---------- gas: volumes + particles ----------
const gasVol = cyl.map(c => {
  const m = new THREE.MeshBasicMaterial({ color: 0x3aa0ff, transparent: true, opacity: 0.3, depthWrite: false, clippingPlanes: [clipPlane], side: THREE.DoubleSide, toneMapped: false });
  const o = new THREE.Mesh(new THREE.CylinderGeometry(BORE - 0.001, BORE - 0.001, 1, 48, 1).translate(0, 0.5, 0), m); o.position.x = c.cx; engine.add(o); return o;
});
const NP = 90, parts = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 8, 6), new THREE.MeshBasicMaterial({ clippingPlanes: [clipPlane], toneMapped: false }), NP * 4);
parts.frustumCulled = false; engine.add(parts);
const pState = Array.from({ length: NP * 4 }, () => ({ u: rand(), rr: Math.sqrt(rand()), a: rand() * 6.28, h: rand(), s: 0.6 + 0.8 * rand(), j: rand() }));
const flashLights = cyl.map(c => { const l = new THREE.PointLight(0xff9a40, 0, 0.6, 2); l.position.set(c.cx, D - 0.01, 0.0); engine.add(l); return l; });
const sparkBalls = cyl.map(c => { const b = new THREE.Mesh(new THREE.SphereGeometry(0.006, 16, 12), glowM(0x9fd0ff)); b.position.set(c.cx, D + 0.013, 0); engine.add(b); return b; });

// ---------- labels / badges / dial ----------
const ui = document.getElementById('ui');
const labels = [], badges = [];
function label(text, anchorObj, t0, t1, color = '', lift = 170, dx = 0) {
  const el = document.createElement('div'); el.className = 'lab ' + color;
  el.innerHTML = `<div class="box">${text}</div><div class="stem"></div><div class="dot"></div>`;
  ui.appendChild(el); labels.push({ el, anchorObj, t0, t1, lift, dx });
}
function badge(html, t0, t1, y = 120) { const el = document.createElement('div'); el.className = 'badge'; el.innerHTML = html; ui.appendChild(el); badges.push({ el, t0, t1, y }); }
const _v = new THREE.Vector3();
function updateUI(t) {
  for (const l of labels) {
    const a = win(t, l.t0, l.t1, 0.25);
    if (a <= 0) { l.el.style.display = 'none'; continue; }
    l.anchorObj.getWorldPosition(_v); _v.project(camera);
    const x = (_v.x * 0.5 + 0.5) * W, y = (-_v.y * 0.5 + 0.5) * H;
    const pop = 0.6 + 0.4 * smooth((t - l.t0) / 0.18) + 0.08 * Math.sin(clamp((t - l.t0) / 0.3) * Math.PI);
    l.el.style.display = 'block'; l.el.style.opacity = a;
    const bw = l.el.firstChild.offsetWidth;
    const boxY = clamp(y - l.lift, 340, 1100), stem = Math.max(0, y - boxY - 70);
    const bx = clamp(x + l.dx - bw / 2, 30, W - 30 - bw);
    l.el.style.left = bx + 'px'; l.el.style.top = (boxY - 70) + 'px'; l.el.style.transform = `scale(${pop})`;
    l.el.children[1].style.cssText = `top:70px;height:${stem}px;left:${x - bx}px`;
    l.el.children[2].style.cssText = `top:${70 + stem - 11}px;left:${x - bx}px`;
    l.el.children[1].style.display = l.el.children[2].style.display = y > boxY ? 'block' : 'none';
  }
  for (const b of badges) {
    const a = win(t, b.t0, b.t1, 0.25);
    b.el.style.display = a > 0 ? 'block' : 'none'; b.el.style.opacity = a; b.el.style.top = b.y + 'px';
    b.el.style.transform = `translateX(-50%) scale(${0.5 + 0.5 * smooth((t - b.t0) / 0.2) + 0.1 * Math.sin(clamp((t - b.t0) / 0.35) * Math.PI)})`;
  }
}
// four-stroke dial: quadrant per stroke, needle = cycle phase of the cut-open cylinder
const STROKES = [['INTAKE', '#2f8cff'], ['SQUEEZE', '#21c28a'], ['POWER', '#ff7a1a'], ['EXHAUST', '#9aa0a6']];
const dial = document.getElementById('dial'), needle = document.getElementById('needle');
const arcEls = STROKES.map(([name, col], k) => {
  const a0 = (k * 90 - 90 + 3) * DEG, a1 = ((k + 1) * 90 - 90 - 3) * DEG, r = 150;
  const p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
  p.setAttribute('d', `M ${r * Math.cos(a0)} ${r * Math.sin(a0)} A ${r} ${r} 0 0 1 ${r * Math.cos(a1)} ${r * Math.sin(a1)}`);
  p.setAttribute('stroke', col); p.setAttribute('stroke-width', 26); p.setAttribute('fill', 'none'); p.setAttribute('stroke-linecap', 'round');
  document.getElementById('arcs').appendChild(p);
  const am = (k * 90 - 45) * DEG, tx = document.createElementNS('http://www.w3.org/2000/svg', 'text');
  tx.setAttribute('x', 178 * Math.cos(am)); tx.setAttribute('y', 178 * Math.sin(am) + (Math.sin(am) > 0 ? 16 : -16)); tx.textContent = name; tx.setAttribute('font-size', '26');
  document.getElementById('dtext').appendChild(tx);
  return [p, tx];
});
function updateDial(t, phi) {
  const a = win(t, L(2) + 0.2, E(5) + 0.25, 0.3);
  dial.style.display = a > 0 ? 'block' : 'none'; dial.style.opacity = a;
  needle.setAttribute('transform', `rotate(${phi / 2})`);
  const k = Math.floor(phi / 180) % 4;
  arcEls.forEach(([p, tx], j) => { p.setAttribute('stroke-width', j === k ? 40 : 22); p.setAttribute('opacity', j === k ? 1 : 0.45); tx.setAttribute('opacity', j === k ? 1 : 0.55); });
}

// ---------- timeline ----------
// psi = cycle phase (degrees) of the cut-open cylinder (#4); crank angle theta = psi + 360
const PSI = [
  [0, 0], [L(1), 4320], [L(2), 5040],
  [Wt(2, 'drops'), 5040], [E(2) - 0.1, 5220],
  [Wt(3, 'close,') + 0.2, 5220], [Wt(3, 'space.') + 0.2, 5400],
  [Wt(4, 'fires,'), 5400], [Wt(4, 'fires,') + 0.35, 5404], [Wt(4, 'down.') + 0.3, 5580],
  [Wt(5, 'rises'), 5580], [E(5), 5760],
  [L(6), 5760], [E(6) + 0.2, 6480], [E(7) + 0.2, 8640], [E(8) + 0.2, 11520], [END, 11520 + 900 * (END - E(8) - 0.2)],
];
const psiAt = t => keys(t, PSI);
const T_X0 = L(2), T_X1 = L(6); // cross-section of cylinder 4 during the four steps
const aRod = anchor(cyl[1].rod, 0, LROD * 0.5, 0), aPiston = anchor(cyl[2].piston, 0, 0.0, 0), aBore = anchor(engine, CX[1] - BORE, D - 0.05, 0);
const aIn = anchor(cyl[3].valves[0].v, 0, 0.03, 0), aEx = anchor(cyl[3].valves[1].v, 0, 0.03, 0), aPlug = anchor(cyl[3].plug, 0, 0.14, 0);
const aRunner = anchor(engine, XS, D + 0.12, -0.12), aExPipe = anchor(engine, XS, D + 0.0, 0.135), aGas = anchor(engine, XS, D - 0.03, -0.02);
const aCrank = anchor(crank, 0.0975, 0, 0), aBox = anchor(gbx, -0.42, CY + 0.125, 0), aWheel = anchor(wheels[1], 0, 0.3, 0), aFly = anchor(fly, -0.23, 0.15, 0);
const aCyl = cyl.map(c => anchor(engine, c.cx, D + 0.06, 0));

badge('100<small>EXPLOSIONS EVERY SECOND</small>', Wt(0, 'hundred'), E(0) + 0.2, 110);
badge('<span class="st">INLINE</span>4 CYLINDERS', Wt(1, 'four'), E(1), 110);
badge('<span class="st">STEP 1</span>INTAKE', Wt(2, 'step'), E(2) + 0.1, 110);
badge('<span class="st">STEP 2</span>COMPRESSION', L(3), E(3) + 0.1, 110);
badge('<span class="st">STEP 3</span>POWER', L(4), E(4) + 0.1, 110);
badge('<span class="st">STEP 4</span>EXHAUST', L(5), E(5) + 0.1, 110);
badge('<span class="st">UP + DOWN</span>= SPIN', Wt(6, 'turns'), E(6) + 0.1, 110);
badge('<span class="st">FIRING ORDER</span>1 · 3 · 4 · 2', L(7), E(7) + 0.1, 110);
badge('<span class="st">POWER</span>TO THE WHEELS', Wt(8, 'gearbox'), E(8) + 0.1, 110);
badge('<span class="st">4 STROKES</span>× 1000s<small>EVERY MINUTE</small>', Wt(9, 'thousands'), END, 110);

label('CYLINDER', aBore, Wt(1, 'cylinders.'), Wt(1, 'piston') + 0.2, 'white', 200);
label('PISTON', aPiston, Wt(1, 'piston'), E(1) + 0.1, '', 220);
label('INTAKE VALVE', aIn, Wt(2, 'drops') - 0.2, E(2), 'blue', 330, -120);
label('AIR + FUEL', aRunner, Wt(2, 'air'), E(2), 'blue', 140, -60);
label('SQUEEZED', aGas, Wt(3, 'squeezes'), E(3), '', 300);
label('SPARK PLUG', aPlug, Wt(4, 'spark'), Wt(4, 'burns,') + 0.3, '', 150);
label('EXHAUST VALVE', aEx, Wt(5, 'rises') - 0.2, E(5), 'white', 330, 120);
label('EXHAUST', aExPipe, Wt(5, 'exhaust', 1), E(5) + 0.1, 'white', 150, 80);
label('CRANKSHAFT', aCrank, Wt(6, 'crankshaft,'), E(6), '', 360);
label('CONNECTING ROD', aRod, Wt(6, 'shoves'), Wt(6, 'spinning.') - 0.2, 'blue', 300, -100);
['1', '2', '3', '4'].forEach((n, i) => label(n, aCyl[i], L(7) + 0.1, E(7), 'white', 40));
label('GEARBOX', aBox, Wt(8, 'gearbox'), E(8) + 0.1, 'blue', 160);
label('WHEELS', aWheel, Wt(8, 'wheels,'), E(8) + 0.1, '', 160);

// camera keys: [time, pos, target, fov, 'cut'?]
const Kc = [
  [0, [0.55, 1.05, 1.25], [-0.05, 0.72, 0], 40],
  [E(0), [0.25, 1.0, 1.15], [-0.02, 0.74, 0], 40],
  [L(1) + 0.02, [0.05, 0.82, 1.05], [0.0, 0.76, 0], 40, 'cut'],
  [E(1), [0.0, 0.84, 0.95], [0.0, 0.77, 0], 40],
  [L(2) + 0.02, [XS + 0.88, D + 0.05, 0.22], [XS, D - 0.06, 0.0], 40, 'cut'],
  [E(3), [XS + 0.84, D + 0.05, 0.12], [XS, D - 0.06, 0.0], 40],
  [E(4), [XS + 0.80, D + 0.06, 0.04], [XS, D - 0.06, 0.0], 40],
  [E(5), [XS + 0.86, D + 0.05, -0.1], [XS, D - 0.06, 0.0], 40],
  [L(6) + 0.02, [0.12, CY + 0.02, 0.62], [0.03, CY + 0.07, 0], 40, 'cut'],
  [E(6), [0.0, CY + 0.05, 0.66], [0.0, CY + 0.09, 0], 40],
  [L(7) + 0.02, [0.02, D - 0.02, 1.05], [0.0, CY + 0.12, 0], 40, 'cut'],
  [E(7), [0.0, D, 1.1], [0.0, CY + 0.12, 0], 40],
  [L(8) + 0.02, [0.75, 1.35, 2.0], [-0.6, 0.48, 0.05], 40, 'cut'],
  [E(8), [0.5, 1.5, 2.4], [-0.65, 0.45, 0.05], 40],
  [L(9) + 0.02, [0.6, 1.05, 1.3], [-0.05, 0.72, 0], 40, 'cut'],
  [END, [0.95, 1.2, 1.75], [-0.15, 0.68, 0], 40],
];
const _p = new THREE.Vector3(), _t = new THREE.Vector3(), _tg = new THREE.Vector3();
function setCamera(t) {
  let i = 0; while (i < Kc.length - 2 && t >= Kc[i + 1][0]) i++;
  const a = Kc[i], b = Kc[i + 1];
  const x = b[4] === 'cut' ? (t >= b[0] ? 1 : 0) : smooth((t - a[0]) / (b[0] - a[0]));
  _p.fromArray(a[1]).lerp(_t.fromArray(b[1]), x); _tg.fromArray(a[2]).lerp(_t.fromArray(b[2]), x);
  camera.position.copy(_p); camera.fov = lerp(a[3], b[3], x); camera.updateProjectionMatrix();
  camera.position.x += Math.sin(t * 0.7) * 0.003; camera.position.y += Math.sin(t * 0.53 + 1) * 0.002;
  camera.lookAt(_tg);
  if (window.CAM) { const c = window.CAM; camera.position.set(c[0], c[1], c[2]); camera.fov = c[6] || 40; camera.updateProjectionMatrix(); camera.lookAt(c[3], c[4], c[5]); }
}
function setGlow(k, color, v) { for (const m of groupMats[k] || []) { m.emissive.set(color); m.emissiveIntensity = v; } }

// gas colour + opacity for a cycle phase
const cBlue = new THREE.Color(0.25, 0.6, 1.4), cCyan = new THREE.Color(0.35, 1.1, 1.6), cFire = new THREE.Color(2.0, 1.05, 0.3), cHot = new THREE.Color(1.6, 0.5, 0.12), cSmoke = new THREE.Color(0.42, 0.40, 0.38);
const _c = new THREE.Color();
function gasColor(phi, out) {
  if (phi < 180) return [out.copy(cBlue), 0.22 + 0.1 * phi / 180];
  if (phi < 360) return [out.copy(cBlue).lerp(cCyan, (phi - 180) / 180), 0.32 + 0.25 * (phi - 180) / 180];
  if (phi < 540) { const k = (phi - 360) / 180; return [k < 0.15 ? out.copy(cFire) : out.copy(cFire).lerp(cHot, (k - 0.15) / 0.5).lerp(cSmoke, clamp((k - 0.6) / 0.4)), 0.6 - 0.25 * k]; }
  return [out.copy(cSmoke), 0.35 - 0.25 * (phi - 540) / 180];
}
const _o = new THREE.Object3D(), _q = new THREE.Vector3();

window.renderAt = function (t) {
  const psi = psiAt(t), theta = psi + 360;
  // clip plane: longitudinal cut (z>0 removed), cross-section through cylinder 4 (x>XS removed) during the four steps, closed at the very end
  if (t >= T_X0 && t < T_X1) { clipPlane.normal.set(-1, 0, 0); clipPlane.constant = XS; }
  else { clipPlane.normal.set(0, 0, -1); clipPlane.constant = lerp(0, 0.4, ramp(t, END - 1.8, END - 0.4)); }
  crank.rotation.x = theta * DEG;
  fly.rotation.x = theta * DEG;
  for (const [g, r] of gears) g.rotation.x = theta * DEG * r;
  prop.userData.spin.rotation.y = theta * DEG * 0.35;
  wheels.forEach((w, k) => w.rotation.z = -(theta * DEG) / 3.6 * (k ? 1 : 1));
  cyl.forEach((c, i) => {
    const a = (theta + THROW[i]) * DEG, zp = R * Math.sin(a), yp = R * Math.cos(a);
    const pinY = yp + Math.sqrt(LROD * LROD - zp * zp);
    c.piston.position.y = CY + pinY + 0.028;
    c.rod.position.set(0, CY + yp, zp); c.rod.rotation.x = Math.asin(-zp / LROD);
    const phi = (((theta + PH[i]) % 720) + 720) % 720;
    // valves: intake open 0-180, exhaust 540-720 (simplified, no overlap)
    const liftI = phi < 180 ? 0.008 * Math.sin(phi * DEG) : 0, liftE = phi >= 540 ? 0.008 * Math.sin((phi - 540) * DEG) : 0;
    c.valves[0].v.position.y = -liftI; c.valves[1].v.position.y = -liftE;
    c.cams[0].rotation.x = -VA + (phi - 90) / 2 * DEG;
    c.cams[1].rotation.x = VA + (phi - 630) / 2 * DEG;
    // gas
    const crown = c.piston.position.y, top = D + 0.012;
    const [col, op] = gasColor(phi, _c);
    gasVol[i].position.y = crown; gasVol[i].scale.y = top - crown;
    gasVol[i].material.color.copy(col); gasVol[i].material.opacity = op * (phi >= 360 && phi < 400 ? 1.4 : 1);
    const fire = phi >= 360 && phi < 540 ? Math.exp(-(phi - 360) / 35) : 0;
    flashLights[i].intensity = 0.45 * fire;
    const spark = phi > 352 && phi < 372 ? 1 - Math.abs(phi - 362) / 10 : 0;
    sparkBalls[i].scale.setScalar(0.2 + 1.3 * spark); sparkBalls[i].visible = spark > 0.01;
    for (let k = 0; k < NP; k++) {
      const st = pState[i * NP + k]; let s = -1;
      if (phi < 180) s = clamp((phi / 180 - st.u * 0.55) / 0.45);
      else if (phi >= 540) s = 2 + clamp(((phi - 540) / 180 - st.u * 0.6) / 0.4);
      const inCyl = !(phi < 180 && s < 1) && !(phi >= 540 && s > 2);
      let sc = 0.0016 * st.s;
      if (inCyl) {
        const wob = 0.004 * Math.sin(t * 7 + st.j * 20);
        _q.set(c.cx + (st.rr * 0.038) * Math.cos(st.a + t * (phi < 180 ? 2 : 0.6)), crown + 0.002 + st.h * (top - crown - 0.003) + wob * 0.2, (st.rr * 0.038) * Math.sin(st.a + t * (phi < 180 ? 2 : 0.6)));
        if (phi >= 180 && phi < 360) sc *= 1 - 0.3 * (phi - 180) / 180;
      } else if (phi < 180) { if (s <= 0) sc = 0; else inPath[i].getPointAt(s, _q); _q.x += (st.rr - 0.5) * 0.016; _q.z += (st.h - 0.5) * 0.01; }
      else { const u = s - 2; if (u >= 1) sc = 0; else exPath[i].getPointAt(u, _q); _q.x += (st.rr - 0.5) * 0.016; _q.y += (st.h - 0.5) * 0.01; }
      _o.position.copy(_q); _o.scale.setScalar(sc); _o.updateMatrix(); parts.setMatrixAt(i * NP + k, _o.matrix);
      const [pc] = gasColor(phi, _c); parts.setColorAt(i * NP + k, _c.copy(pc).multiplyScalar(0.85));
    }
  });
  parts.instanceMatrix.needsUpdate = true; parts.instanceColor.needsUpdate = true;
  const phi4 = (((theta + PH[3]) % 720) + 720) % 720;
  setGlow('spark', 0x66aaff, 0);
  // highlights
  const hl = (a, b) => win(t, a, b, 0.25) * (0.75 + 0.25 * Math.sin(t * 8));
  setGlow('crank', 0xffb21a, 0.5 * hl(Wt(6, 'crankshaft,'), E(6)) + 0.6 * win(t, Wt(8, 'spin'), Wt(8, 'spin') + 0.8, 0.2));
  setGlow('rod', 0x2f8cff, 0.6 * hl(Wt(6, 'shoves'), Wt(6, 'spinning.')));
  setGlow('piston', 0xffd21f, 0.35 * hl(Wt(1, 'piston'), E(1)));
  setGlow('fly', 0xffb21a, 0.6 * win(t, Wt(8, 'spin') + 0.3, Wt(8, 'spin') + 1.1, 0.2));
  setGlow('gear', 0xffb21a, 0.6 * win(t, Wt(8, 'gearbox') - 0.1, Wt(8, 'gearbox') + 0.8, 0.2));
  setGlow('shaft', 0xffb21a, 0.6 * win(t, Wt(8, 'gearbox') + 0.4, Wt(8, 'wheels,') + 0.5, 0.2));
  setGlow('wheel', 0xffb21a, 0.35 * win(t, Wt(8, 'wheels,'), E(8) + 0.3, 0.2));

  setCamera(t);
  composer.render();
  updateUI(t);
  updateDial(t, phi4);
};
window.END = END;
renderer.compile(scene, camera);
window.renderAt(0.0);
window.ready = true;
