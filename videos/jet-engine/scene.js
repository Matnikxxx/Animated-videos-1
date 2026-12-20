// Jet engine (high-bypass turbofan) explainer scene. Deterministic: window.renderAt(seconds).
import * as THREE from 'three';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
import { GroundedSkybox } from 'three/addons/objects/GroundedSkybox.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const W = 1080, H = 1920;
const TIMING = await (await fetch('timing.json')).json();
const L = i => TIMING.lines[i].s, E = i => TIMING.lines[i].e;
const norm = w => w.toLowerCase().replace(/[^a-z0-9]/g, '');
function Wt(line, word, n = 0) { // start time of the nth occurrence of word in a narration line
  const ws = TIMING.words.filter(w => w.line === line && norm(w.w) === norm(word));
  if (!ws[n]) throw new Error(`cue word not found: ${line} ${word}`);
  return ws[n].s;
}
const END = TIMING.duration + 2.2;

// ---------- helpers ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const smooth = x => { x = clamp(x); return x * x * x * (x * (x * 6 - 15) + 10); };
const ramp = (t, a, b) => smooth((t - a) / (b - a));
const win = (t, a, b, f = 0.35) => ramp(t, a, a + f) * (1 - ramp(t, b - f, b)); // 0..1..0 window
const lerp = (a, b, x) => a + (b - a) * x;
function table(rows, y, col) { // rows sorted by descending y: [[y, ...cols]]
  if (y >= rows[0][0]) return rows[0][col];
  for (let i = 1; i < rows.length; i++) if (y >= rows[i][0]) {
    const [y0, y1] = [rows[i - 1][0], rows[i][0]];
    return lerp(rows[i - 1][col], rows[i][col], (y0 - y) / (y0 - y1));
  }
  return rows[rows.length - 1][col];
}
let rng = 12345; const rand = () => ((rng = (rng * 16807) % 2147483647) - 1) / 2147483646;

// ---------- renderer / scene ----------
const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.82;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.localClippingEnabled = true;
document.body.prepend(renderer.domElement);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 200);

const hdr = await new HDRLoader().setDataType(THREE.FloatType).loadAsync('/assets/hangar_interior_4k.hdr');
{ const d = hdr.image.data; for (let i = 0; i < d.length; i++) if (d[i] > 3.5) d[i] = 3.5 + (d[i] - 3.5) * 0.05; } // tame the open door
hdr.mapping = THREE.EquirectangularReflectionMapping;
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromEquirectangular(hdr).texture;
scene.environmentIntensity = 1.0;
const sky = new GroundedSkybox(hdr, 2.2, 70, 192);
sky.position.y = 2.2 - 0.005;
scene.add(sky);

const sun = new THREE.DirectionalLight(0xfff1dd, 2.2);
sun.position.set(-6, 10, 7); sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.02;
Object.assign(sun.shadow.camera, { left: -9, right: 9, top: 9, bottom: -9, near: 1, far: 40 });
scene.add(sun);
const rim = new THREE.DirectionalLight(0xbfd6ff, 1.0); rim.position.set(8, 6, -8); scene.add(rim);

const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 }));
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.38, 0.45, 1.6);
composer.addPass(bloom);
composer.addPass(new OutputPass());

// ---------- textures ----------
const texLoader = new THREE.TextureLoader();
const tex = async (url, srgb) => { const t = await texLoader.loadAsync(url); t.wrapS = t.wrapT = THREE.RepeatWrapping; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
function canvasTex(w, h, draw, srgb = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t;
}
const panelTex = canvasTex(2048, 1024, (g, w, h) => { // nacelle paint with panel seams, fasteners, stencil
  g.fillStyle = '#eceef0'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 4000; i++) { g.fillStyle = `rgba(120,125,130,${rand() * 0.04})`; g.fillRect(rand() * w, rand() * h, 30 + rand() * 120, 2 + rand() * 6); }
  g.strokeStyle = 'rgba(70,75,80,0.55)'; g.lineWidth = 3;
  for (const u of [0.08, 0.33, 0.58, 0.83]) { g.beginPath(); g.moveTo(u * w, 0); g.lineTo(u * w, h); g.stroke(); }
  for (const v of [0.18, 0.42]) { g.beginPath(); g.moveTo(0, v * h); g.lineTo(w, v * h); g.stroke(); }
  g.fillStyle = 'rgba(90,95,100,0.7)';
  for (const u of [0.08, 0.33, 0.58, 0.83]) for (let v = 0.02; v < 0.5; v += 0.02) { g.beginPath(); g.arc(u * w + 9, v * h, 2.2, 0, 7); g.fill(); }
  g.fillStyle = 'rgba(40,40,45,0.85)'; g.font = 'bold 30px sans-serif';
  g.fillText('NO STEP', 0.4 * w, 0.3 * h); g.fillText('NO STEP', 0.9 * w, 0.3 * h);
});
const spinnerTex = canvasTex(1024, 512, (g, w, h) => {
  g.fillStyle = '#1d1f22'; g.fillRect(0, 0, w, h);
  g.strokeStyle = '#f2f2f2'; g.lineWidth = 26; g.beginPath(); g.moveTo(0, 0); g.bezierCurveTo(w * 0.3, h * 0.2, w * 0.5, h * 0.6, w * 0.62, h); g.stroke();
});
const exhaustTex = canvasTex(512, 512, (g, w, h) => { // heat discoloured metal along v
  const gr = g.createLinearGradient(0, 0, 0, h);
  gr.addColorStop(0, '#6f5a49'); gr.addColorStop(0.5, '#8a7a6a'); gr.addColorStop(1, '#a9a49d');
  g.fillStyle = gr; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 3000; i++) { g.fillStyle = `rgba(40,30,20,${rand() * 0.08})`; g.fillRect(rand() * w, rand() * h, 2, 8 + rand() * 20); }
});
const [floorDiff, floorNor, floorRough] = await Promise.all([
  tex('/assets/floor_diff.jpg', true), tex('/assets/floor_nor_gl.jpg'), tex('/assets/floor_rough.jpg')]);
for (const t of [floorDiff, floorNor, floorRough]) t.repeat.set(9, 9);
const floorAlpha = canvasTex(512, 512, (g, w, h) => {
  const gr = g.createRadialGradient(w / 2, h / 2, w * 0.28, w / 2, h / 2, w / 2);
  gr.addColorStop(0, '#fff'); gr.addColorStop(1, '#000'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
}, false);
floorAlpha.wrapS = floorAlpha.wrapT = THREE.ClampToEdgeWrapping;

// ---------- materials ----------
const clipPlane = new THREE.Plane(new THREE.Vector3(0, 0, -1), 50); // cut: removes world z > constant
const CAP = 'vec3(0.50, 0.035, 0.025)';
const mats = []; // every engine material (for clipping)
function M(opts, { cap = true, physical = false } = {}) {
  const m = physical ? new THREE.MeshPhysicalMaterial(opts) : new THREE.MeshStandardMaterial(opts);
  m.clippingPlanes = [clipPlane]; m.clipShadows = true;
  if (cap) {
    m.side = THREE.DoubleSide;
    m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <dithering_fragment>',
      `#include <dithering_fragment>\n if (!gl_FrontFacing) gl_FragColor = vec4(${CAP} * (0.75 + 0.25 * gl_FragColor.a), gl_FragColor.a);`); };
    m.customProgramCacheKey = () => 'cap';
  }
  m.userData.baseOpacity = 1; mats.push(m); return m;
}
const P = {
  paint: () => M({ map: panelTex, metalness: 0.05, roughness: 0.32 }, { physical: true }),
  lip: () => M({ color: 0xd9dde2, metalness: 1, roughness: 0.18 }),
  liner: () => M({ color: 0x4a4f55, metalness: 0.4, roughness: 0.65 }),
  ti: () => M({ color: 0xa9adb3, metalness: 1, roughness: 0.26 }),
  steel: () => M({ color: 0x8c9198, metalness: 1, roughness: 0.38 }),
  darkSteel: () => M({ color: 0x5c6168, metalness: 1, roughness: 0.42 }),
  nickel: () => M({ color: 0x9a8064, metalness: 1, roughness: 0.4 }),
  hot: () => M({ color: 0x7d5f45, metalness: 1, roughness: 0.48 }),
  cowl: () => M({ color: 0xc7cbd0, metalness: 0.6, roughness: 0.35 }),
  spinner: () => M({ map: spinnerTex, metalness: 0.3, roughness: 0.22 }),
  exhaust: () => M({ map: exhaustTex, metalness: 1, roughness: 0.45 }),
  shaftLP: () => M({ color: 0xb7bcc2, metalness: 1, roughness: 0.2 }),
  shaftHP: () => M({ color: 0x9da3aa, metalness: 1, roughness: 0.25 }),
};

// ---------- geometry builders (engine axis = local +Y, front = +Y) ----------
function solidRing(outer, inner, segs = 128) { // outer/inner: [[r, y], ...] front to back
  const pts = [...inner, ...outer.slice().reverse()].map(([r, y]) => new THREE.Vector2(r, y));
  pts.push(pts[0].clone());
  const g = new THREE.LatheGeometry(pts, segs); g.computeVertexNormals(); return g;
}
function solidOfRev(profile, segs = 96) { // profile [[r, y]] starting and ending on the axis
  return new THREE.LatheGeometry(profile.slice().reverse().map(([r, y]) => new THREE.Vector2(Math.max(r, 1e-4), y)), segs);
}
function bladeGeo({ r0, r1, c0, c1, st0, st1, t0, t1, camber = 0.06, sweep = 0, su = 8, sv = 12 }) {
  const g = new THREE.BoxGeometry(1, 1, 1, su, sv, 1), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const u = p.getX(i) + 0.5, v = p.getY(i) + 0.5, w = p.getZ(i);
    const r = lerp(r0, r1, v), c = lerp(c0, c1, v), th = THREE.MathUtils.degToRad(lerp(st0, st1, v));
    const s = (u - 0.5) * c, prof = Math.sqrt(Math.max(0, 1 - (2 * u - 1) ** 2));
    const n = camber * c * (1 - (2 * u - 1) ** 2) + 2 * w * lerp(t0, t1, v) * (0.25 + 0.75 * prof);
    const ax = s * Math.cos(th) + n * Math.sin(th) + sweep * v * v, q = -s * Math.sin(th) + n * Math.cos(th);
    p.setXYZ(i, r * Math.cos(q / r), ax, r * Math.sin(q / r));
  }
  const ix = g.index.array; for (let i = 0; i < ix.length; i += 3) { const k = ix[i]; ix[i] = ix[i + 1]; ix[i + 1] = k; } // mapping mirrors: restore outward winding
  g.computeVertexNormals(); return g;
}
function bladeRow(geo, count, mat, y, phase = 0) {
  const m = new THREE.InstancedMesh(geo, mat, count), o = new THREE.Object3D();
  for (let i = 0; i < count; i++) { o.rotation.set(0, (i / count + phase) * Math.PI * 2, 0); o.updateMatrix(); m.setMatrixAt(i, o.matrix); }
  m.position.y = y; m.castShadow = m.receiveShadow = true; return m;
}
function mesh(geo, mat, parent, shadow = true) {
  const m = new THREE.Mesh(geo, mat); m.castShadow = m.receiveShadow = shadow; parent?.add(m); return m;
}
function casing(y0, y1, rIn0, rIn1, th, mat, parent, flange = 0.035) { // tapered casing tube with end flanges
  const outer = [[rIn0 + th + flange, y0], [rIn0 + th + flange, y0 - 0.025], [rIn0 + th, y0 - 0.03], [rIn1 + th, y1 + 0.03], [rIn1 + th + flange, y1 + 0.025], [rIn1 + th + flange, y1]];
  return mesh(solidRing(outer, [[rIn0, y0], [rIn1, y1]]), mat, parent);
}
function drum(curve, rIn, discYs, mat, parent) { // rotor drum: thin shell at the blade roots + discs down to the shaft
  mesh(solidRing(curve, skin(curve, -0.02)), mat, parent);
  const R = y => table(curve.map(([r, yy]) => [yy, r]), y, 1) - 0.02;
  for (const y of discYs) mesh(solidRing([[R(y), y + 0.014], [R(y), y - 0.014]], [[rIn, y + 0.03], [rIn, y - 0.03]]), mat, parent);
}
const anchor = (parent, x, y, z) => { const o = new THREE.Object3D(); o.position.set(x, y, z); parent.add(o); return o; };

// ---------- engine ----------
const engine = new THREE.Group(); engine.position.set(1.8, 2.3, 0); engine.rotation.z = -Math.PI / 2; scene.add(engine);
const mod = {}; for (const k of ['nacelle', 'fan', 'comp', 'comb', 'turb', 'noz', 'shaft']) { mod[k] = new THREE.Group(); engine.add(mod[k]); }
const groupMats = {}; // highlight / fade groups -> materials
const reg = (key, ...ms) => { (groupMats[key] ||= []).push(...ms); return ms[0]; };

// nacelle + OGVs + core cowl (fade out in the exploded view)
const mPaint = reg('nacelle', P.paint()), mLip = reg('nacelle', P.lip()), mLiner = reg('nacelle', P.liner());
mesh(solidRing([[1.645, 0.95], [1.72, 0.86], [1.775, 0.7]], [[1.615, 0.95], [1.56, 0.88], [1.535, 0.72]], 160), mLip, mod.nacelle);
const skin = (c, d) => c.map(([r, y]) => [r + d, y]);
const nOut = [[1.775, 0.7], [1.80, 0.35], [1.80, -0.6], [1.75, -1.6], [1.62, -2.3], [1.47, -2.64]];
const nIn = [[1.535, 0.72], [1.522, 0.3], [1.522, -0.5], [1.50, -1.2], [1.43, -2.0], [1.41, -2.64]];
mesh(solidRing(nOut, skin(nOut, -0.03), 160), mPaint, mod.nacelle);
mesh(solidRing(skin(nIn, 0.035), nIn, 160), reg('nacelle', P.steel()), mod.nacelle);
mesh(solidRing([[1.47, -2.6], [1.47, -2.64]], [[1.41, -2.6], [1.41, -2.64]], 160), mPaint, mod.nacelle);
mesh(solidRing([[1.536, 0.66], [1.523, 0.3]], [[1.52, 0.66], [1.51, 0.3]], 160), mLiner, mod.nacelle, false);
const mCowl = reg('cowl', P.cowl());
const cOut = [[0.705, -0.6], [0.80, -1.2], [0.845, -2.0], [0.845, -3.2], [0.79, -3.9], [0.665, -4.45]];
mesh(solidRing(cOut, [[0.69, -0.6], ...skin(cOut.slice(1), -0.028)], 128), mCowl, mod.nacelle);
const mOgv = reg('nacelle', P.steel());
mod.nacelle.add(bladeRow(bladeGeo({ r0: 0.78, r1: 1.52, c0: 0.22, c1: 0.26, st0: -8, st1: -8, t0: 0.012, t1: 0.012, camber: 0.08, su: 4, sv: 4 }), 44, mOgv, -1.05));

// fan module: spinner, fan blades, fan disc (LP spool)
const fanRot = new THREE.Group(); mod.fan.add(fanRot);
const mFan = reg('fan', P.ti()), mSpin = reg('fan', P.spinner());
mesh(solidOfRev([[0, 0.62], [0.12, 0.52], [0.26, 0.34], [0.38, 0.14], [0.455, -0.05], [0.46, -0.5], [0, -0.5]]), mSpin, fanRot);
fanRot.add(bladeRow(bladeGeo({ r0: 0.43, r1: 1.505, c0: 0.40, c1: 0.62, st0: 28, st1: 64, t0: 0.03, t1: 0.01, camber: 0.07, sweep: -0.1, su: 10, sv: 16 }), 22, mFan, -0.25));
const aFan = anchor(mod.fan, 1.15, -0.25, 0), eFan = anchor(mod.fan, 0, -0.25, 1.55);

// compressor module: booster (LP) + high-pressure compressor (HP)
const mComp = reg('comp', P.ti()), mCompCase = reg('comp', P.steel()), mCompDrum = reg('comp', P.darkSteel());
const boosterRot = new THREE.Group(), hpcRot = new THREE.Group(); mod.comp.add(boosterRot, hpcRot);
casing(-0.62, -1.06, 0.625, 0.625, 0.025, mCompCase, mod.comp);
casing(-1.06, -1.26, 0.625, 0.565, 0.025, mCompCase, mod.comp);
casing(-1.26, -2.38, 0.565, 0.535, 0.03, mCompCase, mod.comp);
drum([[0.43, -0.55], [0.43, -1.05], [0.37, -1.25]], 0.09, [-0.6, -0.68, -0.81, -0.94], mCompDrum, boosterRot);
drum([[0.37, -1.25], [0.47, -2.38]], 0.16, [-1.3, -1.54, -1.78, -2.02, -2.26, -2.36], mCompDrum, hpcRot);
for (let s = 0; s < 3; s++) {
  const y = -0.68 - s * 0.13;
  boosterRot.add(bladeRow(bladeGeo({ r0: 0.42, r1: 0.62, c0: 0.06, c1: 0.06, st0: 35, st1: 52, t0: 0.006, t1: 0.004, su: 3, sv: 3 }), 56, mComp, y));
  mod.comp.add(bladeRow(bladeGeo({ r0: 0.42, r1: 0.625, c0: 0.05, c1: 0.05, st0: -25, st1: -30, t0: 0.005, t1: 0.004, su: 3, sv: 3 }), 64, mCompCase, y - 0.065));
}
for (let s = 0; s < 9; s++) {
  const y = -1.3 - s * 0.12, f = s / 8;
  const hub = lerp(0.375, 0.465, f + 0.03), tip = lerp(0.56, 0.532, f);
  hpcRot.add(bladeRow(bladeGeo({ r0: hub, r1: tip, c0: 0.055, c1: 0.05, st0: 40, st1: 52, t0: 0.005, t1: 0.003, su: 3, sv: 3 }), Math.round(lerp(38, 72, f)), mComp, y));
  mod.comp.add(bladeRow(bladeGeo({ r0: hub, r1: tip + 0.004, c0: 0.045, c1: 0.045, st0: -30, st1: -30, t0: 0.004, t1: 0.003, su: 3, sv: 3 }), Math.round(lerp(46, 84, f)), mCompCase, y - 0.06));
}
const aComp = anchor(mod.comp, 0.6, -1.6, 0), eComp = anchor(mod.comp, 0, -1.4, 0.62);

// combustor module
const mComb = reg('comb', P.hot()), mCombCase = reg('comb', P.steel());
casing(-2.38, -3.0, 0.535, 0.56, 0.06, mCombCase, mod.comb);
mesh(solidRing([[0.60, -2.47], [0.60, -2.95]], [[0.585, -2.47], [0.585, -2.95]]), mComb, mod.comb);
mesh(solidRing([[0.415, -2.47], [0.415, -2.95]], [[0.40, -2.47], [0.40, -2.95]]), mComb, mod.comb);
mesh(solidRing([[0.60, -2.45], [0.60, -2.47]], [[0.40, -2.45], [0.40, -2.47]]), mComb, mod.comb); // dome
mesh(solidRing([[0.47, -2.38], [0.47, -3.0]], [[0.445, -2.38], [0.445, -3.0]]), mCombCase, mod.comb); // inner casing
const mNozzleFuel = reg('comb', P.darkSteel());
const injGeo = new THREE.CylinderGeometry(0.018, 0.022, 0.16, 10).translate(0, -2.39, 0.5);
const inj = new THREE.InstancedMesh(injGeo, mNozzleFuel, 20), oo = new THREE.Object3D();
for (let i = 0; i < 20; i++) { oo.rotation.set(0, i / 20 * Math.PI * 2, 0); oo.updateMatrix(); inj.setMatrixAt(i, oo.matrix); }
mod.comb.add(inj);
const flameMat = new THREE.MeshBasicMaterial({ color: 0xff7a1a, transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, toneMapped: false });
flameMat.clippingPlanes = [clipPlane];
const flame = new THREE.Mesh(solidRing([[0.58, -2.5], [0.585, -2.7], [0.56, -2.93]], [[0.43, -2.5], [0.42, -2.7], [0.44, -2.93]], 96), flameMat);
mod.comb.add(flame);
const flameLight = new THREE.PointLight(0xff7a2a, 0, 3, 1.5); flameLight.position.set(0, -2.7, 0); mod.comb.add(flameLight);
const eComb = anchor(mod.comb, 0, -2.7, 0.64), aComb = anchor(mod.comb, 0.6, -2.7, 0), aFuel = anchor(mod.comb, 0.5, -2.4, 0);

// turbine module: HP turbine (2 stages) + LP turbine (5 stages)
const mTurb = reg('turb', P.nickel()), mTurbCase = reg('turb', P.hot());
const hptRot = new THREE.Group(), lptRot = new THREE.Group(); mod.turb.add(hptRot, lptRot);
casing(-3.0, -3.3, 0.575, 0.585, 0.04, mTurbCase, mod.turb);
casing(-3.3, -4.15, 0.6, 0.69, 0.03, mTurbCase, mod.turb);
drum([[0.445, -3.0], [0.445, -3.3]], 0.16, [-3.11, -3.25], mTurbCase, hptRot);
drum([[0.43, -3.3], [0.41, -4.15]], 0.08, [-3.44, -3.6, -3.76, -3.92, -4.08], mTurbCase, lptRot);
for (let s = 0; s < 2; s++) {
  const y = -3.04 - s * 0.14;
  mod.turb.add(bladeRow(bladeGeo({ r0: 0.445, r1: 0.575, c0: 0.07, c1: 0.07, st0: -55, st1: -55, t0: 0.012, t1: 0.01, camber: 0.12, su: 3, sv: 3 }), 40, mTurbCase, y));
  hptRot.add(bladeRow(bladeGeo({ r0: 0.445, r1: 0.572, c0: 0.06, c1: 0.06, st0: 50, st1: 56, t0: 0.012, t1: 0.008, camber: 0.14, su: 3, sv: 3 }), 64, mTurb, y - 0.07));
}
for (let s = 0; s < 5; s++) {
  const y = -3.36 - s * 0.16, f = s / 4, hub = lerp(0.43, 0.41, f), tip = lerp(0.6, 0.685, f);
  mod.turb.add(bladeRow(bladeGeo({ r0: hub, r1: tip, c0: 0.06, c1: 0.07, st0: -50, st1: -50, t0: 0.008, t1: 0.006, camber: 0.12, su: 3, sv: 4 }), 70, mTurbCase, y));
  lptRot.add(bladeRow(bladeGeo({ r0: hub, r1: tip - 0.004, c0: 0.06, c1: 0.07, st0: 45, st1: 58, t0: 0.008, t1: 0.005, camber: 0.12, su: 3, sv: 4 }), 80, mTurb, y - 0.08));
}
const aTurb = anchor(mod.turb, 0.7, -3.5, 0), eTurb = anchor(mod.turb, 0, -3.6, 0.7);

// nozzle module: core nozzle ring + exhaust plug
const mExh = reg('noz', P.exhaust());
mesh(solidRing([[0.73, -4.15], [0.665, -4.45]], [[0.69, -4.15], [0.625, -4.45]], 128), mExh, mod.noz);
mesh(solidOfRev([[0, -4.15], [0.41, -4.15], [0.40, -4.4], [0.33, -4.75], [0.17, -5.08], [0.04, -5.2], [0, -5.21]]), mExh, mod.noz);
const aNoz = anchor(mod.noz, 0.7, -4.4, 0), eNoz = anchor(mod.noz, 0, -4.7, 0.36);

// shafts (LP runs fan -> LP turbine inside the hollow HP shaft)
const mLP = reg('shaftLP', P.shaftLP()), mHP = reg('shaftHP', P.shaftHP());
const lpShaft = mesh(new THREE.CylinderGeometry(0.075, 0.075, 4.0, 40).translate(0, -2.15, 0), mLP, mod.shaft);
const hpShaft = mesh(solidRing([[0.155, -1.25], [0.155, -3.3]], [[0.115, -1.25], [0.115, -3.3]], 48), mHP, mod.shaft);
const aShaft = anchor(mod.shaft, 0.0, -2.0, 0);

// spool membership for colour coding
reg('lpSpool', mFan, mLP); reg('hpSpool', mHP);

// ---------- airflow particles ----------
const CORE = { // [y, lo, hi]
  path: [[3.2, 0.55, 0.9], [0.95, 0.47, 0.70], [-0.05, 0.46, 0.70], [-0.6, 0.44, 0.62], [-1.05, 0.44, 0.60], [-1.25, 0.38, 0.55], [-2.35, 0.48, 0.52],
    [-2.47, 0.43, 0.57], [-2.95, 0.43, 0.57], [-3.0, 0.455, 0.565], [-3.3, 0.45, 0.58], [-4.1, 0.43, 0.67], [-4.45, 0.38, 0.60], [-5.2, 0.05, 0.56], [-8, 0.05, 0.62]],
  speed: [[3.2, 1.5], [0.95, 1.7], [-0.6, 1.4], [-1.25, 1.15], [-2.35, 0.62], [-2.47, 0.55], [-2.95, 0.9], [-3.3, 2.0], [-4.45, 3.0], [-8, 4.5]] };
const BYP = {
  path: [[3.2, 1.0, 1.95], [0.95, 0.76, 1.47], [-0.6, 0.75, 1.47], [-1.2, 0.84, 1.45], [-2.0, 0.88, 1.39], [-2.62, 0.89, 1.36], [-3.5, 0.88, 1.30], [-4.45, 0.70, 1.24], [-8, 0.72, 1.2]],
  speed: [[3.2, 1.7], [0.95, 2.0], [-0.6, 2.2], [-2.62, 2.6], [-8, 3.6]] };
for (const F of [CORE, BYP]) { // cumulative travel time -> y lookup
  F.ys = []; F.ts = []; let t = 0;
  for (let y = 3.2; y >= -8; y -= 0.01) { F.ys.push(y); F.ts.push(t); t += 0.01 / table(F.speed, y, 1); }
  F.T = t;
}
function yAt(F, tau) { let a = 0, b = F.ts.length - 1; while (b - a > 1) { const m = (a + b) >> 1; if (F.ts[m] <= tau) a = m; else b = m; } return F.ys[a]; }
function coreColor(y, c) {
  if (y > -1.25) c.setRGB(0.35, 0.65, 1.0);
  else if (y > -2.4) { const f = (-1.25 - y) / 1.15; c.setRGB(lerp(0.35, 1.2, f), lerp(0.65, 1.3, f), lerp(1.0, 1.5, f)); }
  else if (y > -2.95) { const f = (-2.4 - y) / 0.55; c.setRGB(lerp(1.2, 3.2, f), lerp(1.3, 1.0, f), lerp(1.5, 0.12, f)); }
  else if (y > -4.45) { const f = (-2.95 - y) / 1.5; c.setRGB(lerp(3.2, 1.8, f), lerp(1.0, 0.45, f), lerp(0.12, 0.06, f)); }
  else { const f = clamp((-4.45 - y) / 3.2); c.setRGB(1.8 * (1 - f), 0.45 * (1 - f), 0.06 * (1 - f)); }
  return c;
}
function makeFlow(F, n, colorFn) {
  const mat = new THREE.MeshBasicMaterial({ transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false });
  mat.clippingPlanes = [clipPlane];
  const m = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 6, 4), mat, n);
  m.frustumCulled = false; m.renderOrder = 5;
  const parts = [];
  for (let i = 0; i < n; i++) parts.push({ p: rand(), phi: rand() * Math.PI * 2, f: 0.1 + 0.8 * rand(), s: 0.7 + 0.6 * rand() });
  m.setColorAt(0, new THREE.Color()); engine.add(m);
  return { F, m, mat, parts, colorFn };
}
const flows = { core: makeFlow(CORE, 1500, coreColor), byp: makeFlow(BYP, 1300, (y, c) => { const f = clamp((-3 - y) / 4.5); return c.setRGB(0.25 * (1 - f), 0.55 * (1 - f), 1.1 * (1 - f)); }) };
const _o = new THREE.Object3D(), _c = new THREE.Color();
function updateFlow(fl, t, vis, gain = 1) {
  fl.mat.opacity = vis; fl.m.visible = vis > 0.01;
  if (!fl.m.visible) return;
  const { F } = fl;
  fl.parts.forEach((q, i) => {
    const y = yAt(F, (t + q.p * F.T) % F.T), lo = table(F.path, y, 1), hi = table(F.path, y, 2), r = lerp(lo, hi, q.f);
    const v = table(F.speed, y, 1);
    _o.position.set(r * Math.cos(q.phi), y, r * Math.sin(q.phi));
    _o.scale.set(0.0065 * q.s, 0.05 + v * 0.06, 0.0065 * q.s); _o.rotation.set(0, 0, 0);
    _o.updateMatrix(); fl.m.setMatrixAt(i, _o.matrix);
    fl.colorFn(y, _c).multiplyScalar(gain * clamp((2.4 - y) / 1.4) * (y > 0.95 ? 0.45 : 1)); fl.m.setColorAt(i, _c);
  });
  fl.m.instanceMatrix.needsUpdate = true; fl.m.instanceColor.needsUpdate = true;
}

// fuel spray
const spray = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 5, 4), new THREE.MeshBasicMaterial({ color: 0x9fe8ff, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }), 400);
spray.material.clippingPlanes = [clipPlane]; spray.frustumCulled = false; mod.comb.add(spray);
const sprayP = Array.from({ length: 400 }, () => ({ k: Math.floor(rand() * 20), p: rand(), a: rand() * 6.28, sp: rand() }));
function updateSpray(t, vis) {
  spray.visible = vis > 0.01; spray.material.opacity = vis; if (!spray.visible) return;
  sprayP.forEach((q, i) => {
    const f = (t * 1.6 + q.p) % 1, ang = q.k / 20 * Math.PI * 2, cone = f * 0.07 * q.sp;
    const r = 0.5 + cone * Math.cos(q.a), y = -2.47 - f * 0.22, tq = cone * Math.sin(q.a);
    _o.position.set(r * Math.sin(ang) + tq * Math.cos(ang), y, r * Math.cos(ang) - tq * Math.sin(ang));
    _o.scale.setScalar(0.006 * (1 - f) + 0.002); _o.updateMatrix(); spray.setMatrixAt(i, _o.matrix);
  });
  spray.instanceMatrix.needsUpdate = true;
}

// ---------- hangar environment (real 3D foreground) ----------
const floor = new THREE.Mesh(new THREE.CircleGeometry(22, 96), new THREE.MeshStandardMaterial({ map: floorDiff, normalMap: floorNor, roughnessMap: floorRough, alphaMap: floorAlpha, transparent: true, color: 0xb8b8b8 }));
floor.material.normalScale.set(0.6, 0.6);
floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
const lineMat = new THREE.MeshStandardMaterial({ color: 0xf2c418, roughness: 0.7 });
for (const [x, z, w, d] of [[0, 3.2, 12, 0.12], [0, -3.2, 12, 0.12], [6, 0, 0.12, 6.52], [-6, 0, 0.12, 6.52]]) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), lineMat); m.rotation.x = -Math.PI / 2; m.position.set(x, 0.003, z); m.receiveShadow = true; scene.add(m);
}
const yellow = new THREE.MeshStandardMaterial({ color: 0xe8b515, metalness: 0.3, roughness: 0.45 });
const black = new THREE.MeshStandardMaterial({ color: 0x1b1b1d, roughness: 0.7 });
const chrome = new THREE.MeshStandardMaterial({ color: 0xcfd3d8, metalness: 1, roughness: 0.2 });
const add = (g, m, x, y, z, rx = 0, ry = 0, rz = 0) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.rotation.set(rx, ry, rz); o.castShadow = o.receiveShadow = true; scene.add(o); return o; };
// engine transport stand: base rails, cross members, saddles, castors
for (const z of [-0.9, 0.9]) add(new THREE.BoxGeometry(6.4, 0.16, 0.16), yellow, -0.2, 0.32, z);
for (const x of [-3.2, -1.4, 1.2, 2.8]) add(new THREE.BoxGeometry(0.16, 0.16, 1.96), yellow, x, 0.32, 0);
function saddle(x, r, w) { // curved cradle under a ring of radius r around the engine axis
  const sh = new THREE.Shape(); const a0 = -Math.PI / 2 - 0.75, a1 = -Math.PI / 2 + 0.75;
  sh.absarc(0, 0, r + 0.12, a0, a1, false); sh.absarc(0, 0, r, a1, a0, true);
  const g = new THREE.ExtrudeGeometry(sh, { depth: w, bevelEnabled: false, curveSegments: 40 }).translate(0, 0, -w / 2);
  add(g, yellow, x, 2.3, 0, 0, Math.PI / 2, 0);
  const yb = 2.3 - (r + 0.06);
  for (const z of [-0.62, 0.62]) add(new THREE.BoxGeometry(0.12, yb - 0.4 + 0.15 * Math.abs(z), 0.12), yellow, x, (yb + 0.4) / 2, z * 1.0);
}
saddle(1.2, 1.8, 0.22); saddle(-1.4, 0.845, 0.2); saddle(-3.0, 0.7, 0.18);
for (const x of [-3.0, 2.6]) for (const z of [-0.9, 0.9]) {
  add(new THREE.CylinderGeometry(0.13, 0.13, 0.08, 24), black, x, 0.13, z, Math.PI / 2);
  add(new THREE.BoxGeometry(0.1, 0.12, 0.14), chrome, x, 0.24, z);
}
// rolling maintenance stairs
const stairs = new THREE.Group(); stairs.position.set(-1.0, 0, -3.0); stairs.rotation.y = 0.15; scene.add(stairs);
const grey = new THREE.MeshStandardMaterial({ color: 0x7d8790, metalness: 0.7, roughness: 0.4 });
for (let i = 0; i < 9; i++) { const s = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.04, 1.0), grey); s.position.set(1.4 - i * 0.24, 0.25 + i * 0.22, 0); s.castShadow = true; stairs.add(s); }
for (const z of [-0.52, 0.52]) {
  const rail = new THREE.Mesh(new THREE.BoxGeometry(2.9, 0.06, 0.05), yellow); rail.position.set(0.4, 1.7, z); rail.rotation.z = -0.72; rail.castShadow = true; stairs.add(rail);
  const side = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.08, 0.04), grey); side.position.set(0.45, 1.05, z); side.rotation.z = -0.72; stairs.add(side);
  for (const x of [-0.7, 1.6]) { const leg = new THREE.Mesh(new THREE.BoxGeometry(0.06, x < 0 ? 2.2 : 0.3, 0.06), grey); leg.position.set(x, x < 0 ? 1.1 : 0.15, z); leg.castShadow = true; stairs.add(leg); }
}
const plat = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.05, 1.04), grey); plat.position.set(-0.75, 2.2, 0); plat.castShadow = true; stairs.add(plat);
// tool cart
const red = new THREE.MeshStandardMaterial({ color: 0xb3201c, metalness: 0.4, roughness: 0.35 });
const cart = new THREE.Group(); cart.position.set(4.2, 0, -2.6); cart.rotation.y = -0.4; scene.add(cart);
const cb = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.85, 0.55), red); cb.position.y = 0.55; cb.castShadow = cb.receiveShadow = true; cart.add(cb);
for (let i = 0; i < 4; i++) { const d = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.012, 0.02), chrome); d.position.set(0, 0.32 + i * 0.19, 0.28); cart.add(d); }
const top = new THREE.Mesh(new THREE.BoxGeometry(1.25, 0.04, 0.6), black); top.position.y = 1.0; cart.add(top);
for (const [x, z] of [[-0.5, -0.2], [0.5, -0.2], [-0.5, 0.2], [0.5, 0.2]]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.04, 16), black); w.rotation.x = Math.PI / 2; w.position.set(x, 0.06, z); cart.add(w); }
const wrench = new THREE.Mesh(new THREE.BoxGeometry(0.35, 0.02, 0.04), chrome); wrench.position.set(-0.2, 1.03, 0.05); wrench.rotation.y = 0.5; cart.add(wrench);
// cones + chain barrier
const orange = new THREE.MeshStandardMaterial({ color: 0xff5a14, roughness: 0.5 });
for (const [x, z] of [[5.6, 2.6], [5.6, -1.2], [-4.8, 2.8]]) {
  add(new THREE.ConeGeometry(0.16, 0.6, 24), orange, x, 0.32, z); add(new THREE.BoxGeometry(0.4, 0.04, 0.4), orange, x, 0.02, z);
  add(new THREE.CylinderGeometry(0.145, 0.12, 0.08, 24), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.4 }), x, 0.38, z);
}
// ---------- arrows for thrust ----------
function arrow(color, len) {
  const g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color, emissive: color, emissiveIntensity: 0.6, roughness: 0.4 });
  const sh = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, len, 32), m); sh.position.y = len / 2;
  const hd = new THREE.Mesh(new THREE.ConeGeometry(0.32, 0.6, 32), m); hd.position.y = len + 0.3;
  g.add(sh, hd); g.userData.m = m; scene.add(g); return g;
}
const airArrow = arrow(0xff3b2f, 2.2); airArrow.rotation.z = Math.PI / 2; airArrow.position.set(-3.6, 1.1, 1.0); // points -X
const thrustArrow = arrow(0x29d36a, 2.2); thrustArrow.rotation.z = -Math.PI / 2; thrustArrow.position.set(-0.6, 4.6, 0); // points +X

// ---------- labels / badges (DOM overlay) ----------
const ui = document.getElementById('ui');
const labels = [];
function label(text, anchorObj, t0, t1, color = '', lift = 170) {
  const el = document.createElement('div'); el.className = 'lab ' + color;
  el.innerHTML = `<div class="box">${text}</div><div class="stem"></div><div class="dot"></div>`;
  ui.appendChild(el); labels.push({ el, anchorObj, t0, t1, lift });
}
const badges = [];
function badge(html, t0, t1, y = 300) { const el = document.createElement('div'); el.className = 'badge'; el.innerHTML = html; ui.appendChild(el); badges.push({ el, t0, t1, y }); }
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
    if (l.lift === 'side') { // box to the right of the point, horizontal stem
      const bx = Math.min(x + 90, W - 30 - bw);
      l.el.style.left = bx + 'px'; l.el.style.top = (y - 42) + 'px'; l.el.style.transform = `scale(${pop})`; l.el.style.transformOrigin = '0 50%';
      l.el.children[1].style.cssText = `top:39px;height:6px;width:${bx - x}px;left:${x - bx}px;margin-left:0`;
      l.el.children[2].style.cssText = `top:31px;left:${x - bx}px`;
      continue;
    }
    const boxY = Math.min(y - l.lift, 960), stem = Math.max(0, y - boxY - 70);
    const bx = clamp(x - bw / 2, 30, W - 30 - bw);
    l.el.style.left = bx + 'px'; l.el.style.top = (boxY - 70) + 'px';
    l.el.style.transform = `scale(${pop})`;
    l.el.children[1].style.cssText = `top:70px;height:${stem}px;left:${x - bx}px`;
    l.el.children[2].style.cssText = `top:${70 + stem - 11}px;left:${x - bx}px`;
    l.el.children[1].style.display = l.el.children[2].style.display = y > boxY ? 'block' : 'none';
  }
  for (const b of badges) {
    const a = win(t, b.t0, b.t1, 0.25);
    b.el.style.display = a > 0 ? 'block' : 'none';
    b.el.style.opacity = a; b.el.style.top = b.y + 'px';
    b.el.style.transform = `translateX(-50%) scale(${0.5 + 0.5 * smooth((t - b.t0) / 0.2) + 0.1 * Math.sin(clamp((t - b.t0) / 0.35) * Math.PI)})`;
  }
}

// ---------- timeline ----------
const T = {
  up: [L(1) + 0.4, L(2) + 0.9], explode: [L(2) + 0.4, L(2) + 1.5], reasm: [E(2) - 0.15, E(2) + 0.35], down: [E(2) + 0.1, L(3) + 0.55],
  cut: [L(3) + 0.35, L(3) + 1.6], close: [Wt(9, 'Air') - 0.2, Wt(9, 'Air') + 0.8], reopen: [L(10) - 0.1, L(10) + 0.7],
};
label('FAN', eFan, Wt(2, 'fan,'), E(2) + 0.1, '', 'side');
label('COMPRESSOR', eComp, Wt(2, 'compressor,'), E(2) + 0.1, '', 'side');
label('COMBUSTOR', eComb, Wt(2, 'combustor,'), E(2) + 0.1, 'red', 'side');
label('TURBINE', eTurb, Wt(2, 'turbine,'), E(2) + 0.1, '', 'side');
label('NOZZLE', eNoz, Wt(2, 'nozzle.'), E(2) + 0.1, 'white', 'side');
label('FAN', aFan, Wt(3, 'fan.'), Wt(3, 'and'));
const aByp = anchor(engine, 1.12, -1.4, -0.3), aCore = anchor(engine, 0.55, -0.7, -0.2);
label('BYPASS AIR', aByp, Wt(3, 'around') - 0.1, E(4), 'blue', 230);
label('CORE', aCore, Wt(3, 'core.'), E(3) + 0.2, 'white');
label('COMPRESSOR', aComp, Wt(5, 'rows'), E(5));
badge('×40<small>SQUEEZED UP TO</small>', Wt(5, 'forty'), E(5) + 0.1, 380);
label('FUEL', aFuel, Wt(6, 'fuel'), Wt(6, 'heating'), 'blue', 560);
label('COMBUSTOR', aComb, Wt(6, 'combustor,'), E(6), 'red', 260);
badge('1,500°C+<small>HOTTER THAN LAVA</small>', Wt(6, 'fifteen'), E(6) + 0.1, 380);
label('TURBINE', aTurb, Wt(7, 'turbine,'), E(7));
label('SHAFT', aShaft, Wt(8, 'Shafts'), E(8), 'blue', 330);
label('NOZZLE', aNoz, Wt(9, 'nozzle.'), Wt(9, 'Air'));
// the four steps, so viewers can follow where they are
const step = (n, w, a, b) => badge(`<span class="st">STEP ${n} OF 4</span>${w}`, a, b, 120);
step(1, 'SUCK', L(3), E(4) + 0.1); step(2, 'SQUEEZE', L(5), E(5) + 0.1); step(3, 'BANG', L(6), E(6) + 0.1); step(4, 'BLOW', L(7), E(9) + 0.1);
const aAir = anchor(scene, -5.4, 1.35, 1.0), aThrust = anchor(scene, 0.6, 4.9, 0);
label('AIR BACK', aAir, Wt(9, 'Air'), E(9) + 0.2, 'red', 150);
label('PLANE FORWARD', aThrust, Wt(9, 'plane'), E(9) + 0.2, '', 120);

// camera keys: [time, pos, target, fov]; segments ease in/out; 'cut' jumps
const K = [
  [0, [9.4, 1.25, 9.6], [1.0, 2.5, 0], 42],
  [L(1) - 0.1, [6.6, 1.5, 6.2], [1.6, 2.4, 0], 42],
  [L(2) + 1.1, [3.4, 5.4, 13.2], [-0.6, 6.3, 0], 50],
  [E(2) - 0.1, [-2.6, 6.6, 13.0], [-0.6, 6.4, 0], 50],
  [L(3) + 0.5, [4.0, 3.4, 9.6], [-0.2, 2.4, 0], 44],
  [Wt(3, 'fan.') + 0.45, [4.9, 2.9, 3.8], [2.0, 2.3, 0], 40],
  [Wt(3, 'and') + 0.2, [4.5, 3.0, 4.5], [1.5, 2.25, 0], 40],
  [E(3), [2.6, 3.4, 6.6], [0.2, 2.2, 0], 40],
  [L(4) + 0.1, [1.4, 3.5, 7.2], [-0.4, 2.2, 0], 40],
  [E(4), [-0.6, 3.6, 7.0], [-1.2, 2.2, 0], 40],
  [L(5) + 0.1, [2.0, 3.5, 4.2], [0.4, 2.3, -0.2], 40, 'cut'],
  [E(5), [1.0, 3.3, 3.8], [0.2, 2.3, -0.2], 40],
  [L(6) + 0.1, [0.3, 3.3, 3.8], [-0.8, 2.3, -0.2], 40, 'cut'],
  [E(6), [-1.6, 3.2, 3.6], [-1.0, 2.3, -0.2], 40],
  [L(7) + 0.1, [-0.6, 3.4, 4.0], [-1.7, 2.3, -0.2], 40, 'cut'],
  [E(7), [-2.9, 3.2, 3.8], [-1.9, 2.3, -0.2], 40],
  [L(8) + 0.1, [1.2, 4.6, 10.4], [-0.4, 2.2, 0], 44, 'cut'],
  [E(8), [-0.6, 4.2, 10.8], [-0.6, 2.2, 0], 44],
  [L(9) + 0.1, [-7.2, 2.5, 5.6], [-2.4, 2.3, 0], 42, 'cut'],
  [E(9), [-8.0, 3.4, 9.0], [-1.6, 2.6, 0], 44],
  [L(10) + 0.1, [5.8, 3.8, 7.6], [-0.4, 2.3, 0], 44, 'cut'],
  [E(10) + 0.4, [5.0, 3.6, 8.6], [-0.4, 2.2, 0], 44],
  [END, [9.0, 4.8, 13.0], [-0.4, 2.0, 0], 44],
];
const _p = new THREE.Vector3(), _t = new THREE.Vector3();
function setCamera(t) {
  let i = 0; while (i < K.length - 2 && t >= K[i + 1][0]) i++;
  const a = K[i], b = K[i + 1];
  const x = b[4] === 'cut' ? (t >= b[0] ? 1 : 0) : smooth((t - a[0]) / (b[0] - a[0]));
  const from = b[4] === 'cut' ? a : a; // a cut key starts its own segment
  _p.fromArray(from[1]).lerp(_t.fromArray(b[1]), x);
  const tg = new THREE.Vector3().fromArray(from[2]).lerp(_t.fromArray(b[2]), x);
  camera.position.copy(_p); camera.fov = lerp(from[3], b[3], x); camera.updateProjectionMatrix(); camera.lookAt(tg);
  // gentle handheld drift
  camera.position.x += Math.sin(t * 0.7) * 0.03; camera.position.y += Math.sin(t * 0.53 + 1) * 0.02;
}

const EXPL = { fan: 1.5, comp: 0.45, comb: -0.4, turb: -1.2, noz: -2.0 };
const PIV = -2.4; // local y of the engine's middle, pivot for standing it upright
function placeEngine(up) {
  const th = lerp(-Math.PI / 2, 0, up), cx = -0.6, cy = lerp(2.3, 6.4, up) + Math.sin(up * Math.PI) * 0.6;
  engine.rotation.z = th; engine.position.set(cx + PIV * Math.sin(th), cy - PIV * Math.cos(th), 0);
}
function setOpacity(key, a) {
  for (const m of groupMats[key] || []) {
    m.opacity = a; m.transparent = a < 0.999; m.depthWrite = a > 0.5; m.visible = a > 0.01;
  }
}
function setGlow(key, color, k) { for (const m of groupMats[key] || []) { m.emissive.set(color); m.emissiveIntensity = k; } }

window.renderAt = function (t) {
  // exploded view
  const up = ramp(t, ...T.up) * (1 - ramp(t, ...T.down));
  placeEngine(up);
  const ex = ramp(t, ...T.explode) * (1 - ramp(t, ...T.reasm));
  for (const k in EXPL) mod[k].position.y = EXPL[k] * ex;
  setOpacity('nacelle', 1 - ex); setOpacity('cowl', 1 - ex); setOpacity('shaftLP', 1 - ex); setOpacity('shaftHP', 1 - ex);
  // cutaway plane (world z > c removed)
  const cut = ramp(t, ...T.cut) * (1 - ramp(t, ...T.close)) + ramp(t, ...T.reopen);
  clipPlane.constant = lerp(2.4, 0.0, clamp(cut));
  // X-ray for the shaft scene
  const xr = win(t, L(8) - 0.1, E(8) + 0.1, 0.4);
  for (const k of ['comp', 'comb', 'turb', 'noz', 'nacelle', 'cowl']) setOpacity(k, k === 'nacelle' || k === 'cowl' ? (1 - ex) * (1 - xr) : 1 - 0.72 * xr);
  setOpacity('fan', 1 - 0.5 * xr);
  // spools
  const LP = t * 0.42 * Math.PI * 2, HP = t * 0.27 * Math.PI * 2;
  fanRot.rotation.y = boosterRot.rotation.y = lptRot.rotation.y = lpShaft.rotation.y = -LP;
  hpcRot.rotation.y = hptRot.rotation.y = hpShaft.rotation.y = -HP;
  // highlights
  const hl = (a, b) => win(t, a, b, 0.3) * (0.75 + 0.25 * Math.sin(t * 9));
  const sq = [Wt(10, 'suck,'), Wt(10, 'squeeze,'), Wt(10, 'bang,'), Wt(10, 'blow.')];
  setGlow('fan', 0x2a7bff, 0.9 * Math.max(hl(Wt(3, 'fan.') - 0.2, Wt(3, 'and')), hl(sq[0], sq[1])));
  setGlow('comp', 0x3fb6ff, 0.8 * Math.max(hl(Wt(2, 'compressor,'), Wt(2, 'compressor,') + 0.9), hl(Wt(5, 'rows'), E(5)), hl(sq[1], sq[2])));
  setGlow('comb', 0xff5a10, 0.8 * Math.max(hl(Wt(2, 'combustor,'), Wt(2, 'combustor,') + 0.9), hl(sq[2], sq[3])));
  setGlow('turb', 0xff8a20, 0.8 * Math.max(hl(Wt(2, 'turbine,'), Wt(2, 'turbine,') + 0.9), hl(Wt(7, 'turbine,') - 0.3, E(7))));
  setGlow('noz', 0xffd21f, 0.7 * Math.max(hl(Wt(2, 'nozzle.'), E(2)), hl(Wt(9, 'nozzle.') - 0.2, Wt(9, 'Air')), hl(sq[3], sq[3] + 1.2)));
  setGlow('fan', 0x2a7bff, Math.max(groupMats.fan[0].emissiveIntensity, 0.9 * hl(Wt(2, 'fan,'), Wt(2, 'fan,') + 0.9)));
  setGlow('shaftLP', 0x2a9bff, 1.6 * win(t, Wt(8, 'Shafts'), E(8) + 0.1, 0.3));
  setGlow('shaftHP', 0xff7a1a, 1.6 * win(t, Wt(8, 'Shafts') + 0.5, E(8) + 0.1, 0.3));
  // combustion
  const burn = 0.35 + 0.65 * ramp(t, Wt(6, 'burned,') - 0.3, Wt(6, 'burned,') + 0.4) + 1.2 * win(t, sq[2], sq[2] + 0.7, 0.15);
  const flick = 0.85 + 0.15 * Math.sin(t * 37) * Math.sin(t * 23 + 1);
  flameMat.opacity = clamp(burn * flick * (1 - ex), 0, 1); flameMat.color.setRGB(1.0 * burn * 1.6, 0.42 * burn * 1.5, 0.08 * burn);
  flame.visible = !(ex > 0.5);
  flameLight.intensity = 6 * burn * flick * cut;
  updateSpray(t, ramp(t, Wt(6, 'fuel') - 0.2, Wt(6, 'fuel') + 0.3) * (1 - ramp(t, E(7), E(7) + 0.5)) * cut);
  // airflow
  const flowsOff = 1 - ramp(t, L(2) - 0.4, L(2) + 0.3) * (1 - ramp(t, L(3) + 0.3, L(3) + 1.2));
  const xd = 1 - 0.7 * xr;
  let coreV = 0.9, bypV = 0.9;
  if (t > L(4) && t < E(4)) { coreV = 0.25; bypV = 1.4; }
  if (t > L(5) - 0.2 && t < E(7) + 0.2) { coreV = 1.1; bypV = 0.2; }
  updateFlow(flows.core, t, flowsOff * xd * coreV, 1);
  updateFlow(flows.byp, t, flowsOff * xd * bypV, 1);
  // thrust arrows
  const aa = ramp(t, Wt(9, 'Air') - 0.1, Wt(9, 'Air') + 0.4) * (1 - ramp(t, E(9) + 0.1, E(9) + 0.5));
  const ta = ramp(t, Wt(9, 'plane') - 0.1, Wt(9, 'plane') + 0.4) * (1 - ramp(t, E(9) + 0.1, E(9) + 0.5));
  airArrow.visible = aa > 0.01; airArrow.scale.set(aa, Math.max(aa, 0.01), aa); airArrow.position.x = -3.8 - 0.4 * aa - 0.15 * Math.sin(t * 6) * aa;
  thrustArrow.visible = ta > 0.01; thrustArrow.scale.set(ta, Math.max(ta, 0.01), ta); thrustArrow.position.x = -0.8 + 0.15 * Math.sin(t * 6) * ta;

  setCamera(t);
  if (window.CAM) { const c = window.CAM; camera.position.set(c[0], c[1], c[2]); camera.fov = c[6] || 40; camera.updateProjectionMatrix(); camera.lookAt(c[3], c[4], c[5]); }
  composer.render();
  updateUI(t);
};
window.END = END;
renderer.compile(scene, camera);
window.renderAt(0.0);
window.ready = true;
