// How a pistol fires: educational cutaway of a generic striker-fired pistol. Deterministic: window.renderAt(seconds).
// Conceptual only: shapes are simplified and not to any real design's dimensions.
import * as THREE from 'three';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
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
const lin = (t, a, b) => clamp((t - a) / (b - a));
const win = (t, a, b, f = 0.3) => ramp(t, a, a + f) * (1 - ramp(t, b - f, b));
const lerp = (a, b, x) => a + (b - a) * x;
let rng = 777; const rand = () => ((rng = (rng * 16807) % 2147483647) - 1) / 2147483646;
function keys(t, ks) { // piecewise-linear [[t, v], ...]
  if (t <= ks[0][0]) return ks[0][1];
  for (let i = 1; i < ks.length; i++) if (t <= ks[i][0]) return lerp(ks[i - 1][1], ks[i][1], (t - ks[i - 1][0]) / (ks[i][0] - ks[i - 1][0] || 1));
  return ks[ks.length - 1][1];
}

// ---------- renderer ----------
const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.95;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.localClippingEnabled = true;
document.body.prepend(renderer.domElement);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(40, W / H, 0.005, 50);
const hdr = await new HDRLoader().setDataType(THREE.FloatType).loadAsync('/assets/workshop_2k.hdr');
{ const d = hdr.image.data; for (let i = 0; i < d.length; i++) if (d[i] > 4) d[i] = 4 + (d[i] - 4) * 0.05; }
hdr.mapping = THREE.EquirectangularReflectionMapping;
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromEquirectangular(hdr).texture;
scene.background = hdr; scene.backgroundBlurriness = 0.35; scene.backgroundIntensity = 0.7;

const key = new THREE.DirectionalLight(0xfff0dd, 2.4); key.position.set(-0.8, 2.2, 1.0); key.target.position.set(0, 1.0, 0);
key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0002; key.shadow.normalBias = 0.002;
Object.assign(key.shadow.camera, { left: -0.6, right: 0.6, top: 0.6, bottom: -0.6, near: 0.5, far: 4 });
scene.add(key, key.target);
const lamp = new THREE.PointLight(0xffc98a, 1.2, 3, 1.5); lamp.position.set(0.55, 1.35, 0.15); scene.add(lamp);
const rimL = new THREE.DirectionalLight(0xbcd4ff, 0.8); rimL.position.set(1, 1.6, -1.2); scene.add(rimL);

const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 }));
composer.addPass(new RenderPass(scene, camera));
composer.addPass(new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.5, 0.45, 1.4));
composer.addPass(new OutputPass());

// ---------- textures ----------
const texLoader = new THREE.TextureLoader();
const tex = async (url, srgb, rep = 1) => { const t = await texLoader.loadAsync(url); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
function canvasTex(w, h, draw, srgb = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
const [woodD, woodN, woodR] = await Promise.all([tex('/assets/wood_diff.jpg', true, 2), tex('/assets/wood_nor.jpg', false, 2), tex('/assets/wood_rough.jpg', false, 2)]);
const matTex = canvasTex(2048, 1365, (g, w, h) => { // green self-healing cutting mat, 1 cm grid
  g.fillStyle = '#2f6152'; g.fillRect(0, 0, w, h);
  const px = w / 90; // 90 cm wide
  for (let i = 0; i <= 90; i++) { g.strokeStyle = i % 5 ? 'rgba(220,240,230,0.25)' : 'rgba(230,250,240,0.55)'; g.lineWidth = i % 5 ? 1.5 : 3; g.beginPath(); g.moveTo(i * px, 0); g.lineTo(i * px, h); g.stroke(); }
  for (let j = 0; j <= 60; j++) { g.strokeStyle = j % 5 ? 'rgba(220,240,230,0.25)' : 'rgba(230,250,240,0.55)'; g.lineWidth = j % 5 ? 1.5 : 3; g.beginPath(); g.moveTo(0, j * px); g.lineTo(w, j * px); g.stroke(); }
  g.fillStyle = 'rgba(230,250,240,0.6)'; g.font = 'bold 18px sans-serif';
  for (let i = 0; i <= 90; i += 5) g.fillText(String(i), i * px + 3, 18);
  for (let k = 0; k < 900; k++) { g.fillStyle = `rgba(0,0,0,${rand() * 0.05})`; g.fillRect(rand() * w, rand() * h, rand() * 60, 1); }
});
const pegTex = canvasTex(2048, 1024, (g, w, h) => { // pegboard, 1 inch hole pitch
  g.fillStyle = '#b89a72'; g.fillRect(0, 0, w, h);
  for (let k = 0; k < 6000; k++) { g.fillStyle = `rgba(90,60,30,${rand() * 0.05})`; g.fillRect(rand() * w, rand() * h, 3 + rand() * 40, 1 + rand() * 2); }
  const p = w / 96; // 2.4 m wide -> 96 holes
  for (let x = p / 2; x < w; x += p) for (let y = p / 2; y < h; y += p) { g.fillStyle = '#2a1e12'; g.beginPath(); g.arc(x, y, p * 0.17, 0, 7); g.fill(); }
});
const rulerTex = canvasTex(256, 2048, (g, w, h) => {
  g.fillStyle = '#e8dcbc'; g.fillRect(0, 0, w, h); g.fillStyle = '#222'; g.font = 'bold 40px sans-serif';
  const mm = h / 150; // 15 cm
  for (let i = 0; i <= 150; i++) { const y = h - i * mm, l = i % 10 === 0 ? 110 : i % 5 === 0 ? 75 : 45; g.fillRect(0, y - 2, l, 4); if (i % 10 === 0 && i) g.fillText(String(i / 10), 125, y + 14); }
});
const gripTex = canvasTex(512, 512, (g, w, h) => { // stipple bump for the polymer grip
  g.fillStyle = '#808080'; g.fillRect(0, 0, w, h);
  for (let k = 0; k < 9000; k++) { g.fillStyle = rand() > 0.5 ? '#a0a0a0' : '#5a5a5a'; g.beginPath(); g.arc(rand() * w, rand() * h, 1.5 + rand() * 2, 0, 7); g.fill(); }
}, false);
gripTex.wrapS = gripTex.wrapT = THREE.RepeatWrapping; gripTex.repeat.set(40, 40);

// ---------- materials with coloured cut faces ----------
const clipPlane = new THREE.Plane(new THREE.Vector3(0, 0, -1), 5); // removes world z > constant
const groupMats = {};
function M(opts, cap, group, { clip = true } = {}) {
  const m = new THREE.MeshStandardMaterial(opts);
  if (clip) m.clippingPlanes = [clipPlane];
  if (cap) {
    const c = new THREE.Color(cap); // linear
    m.side = THREE.DoubleSide;
    m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <dithering_fragment>',
      `#include <dithering_fragment>\n if (!gl_FrontFacing) gl_FragColor = vec4(vec3(${c.r.toFixed(4)}, ${c.g.toFixed(4)}, ${c.b.toFixed(4)}) * 0.85, gl_FragColor.a);`); };
    m.customProgramCacheKey = () => 'cap' + cap;
  }
  if (group) (groupMats[group] ||= []).push(m);
  m.userData.group = group; m.userData.cap = cap;
  return m;
}
const CAP = { slide: 0xd8261c, frame: 0x2f6fb8, barrel: 0xb9c2cc, mag: 0x8a8f96, brass: 0xf0c050, copper: 0xe07a40 };
const mat = {
  slide: M({ color: 0x2a2d31, metalness: 0.85, roughness: 0.33 }, CAP.slide, 'slide'),
  slideIn: M({ color: 0x5d636b, metalness: 1, roughness: 0.35 }, CAP.slide, 'slide'),
  frame: M({ color: 0x24272b, metalness: 0, roughness: 0.62, bumpMap: gripTex, bumpScale: 0.6 }, CAP.frame, 'frame'),
  barrel: M({ color: 0x8d9299, metalness: 1, roughness: 0.25 }, CAP.barrel, 'barrel'),
  rifling: M({ color: 0xa7adb5, metalness: 1, roughness: 0.3, emissive: 0xffc21a, emissiveIntensity: 0 }, null, 'rifling'),
  steel: M({ color: 0xc4c9cf, metalness: 1, roughness: 0.2 }, CAP.barrel, 'springs'),
  striker: M({ color: 0xb0b6bd, metalness: 1, roughness: 0.22 }, CAP.barrel, 'striker'),
  trigger: M({ color: 0x2b2e33, metalness: 0.2, roughness: 0.5 }, CAP.frame, 'trigger'),
  mag: M({ color: 0x3b3f45, metalness: 0.7, roughness: 0.4 }, CAP.mag, 'mag'),
  follower: M({ color: 0xd77a1d, metalness: 0, roughness: 0.5 }, CAP.mag, 'mag'),
  brass: M({ color: 0xc9a04a, metalness: 1, roughness: 0.22 }, CAP.brass, 'case'),
  primer: M({ color: 0xd2d4d6, metalness: 1, roughness: 0.25, emissive: 0xffa040, emissiveIntensity: 0 }, CAP.barrel, 'primer'),
  powder: M({ color: 0x2b2b2b, metalness: 0.2, roughness: 0.8, emissive: 0xff6a10, emissiveIntensity: 0 }, null, 'powder'),
  bullet: M({ color: 0xb86a3e, metalness: 1, roughness: 0.25 }, CAP.copper, 'bullet', { clip: false }),
  bulletCut: M({ color: 0xb86a3e, metalness: 1, roughness: 0.25 }, CAP.copper, 'bulletCut'),
  brassFree: M({ color: 0xc9a04a, metalness: 1, roughness: 0.22 }, null, 'caseFree', { clip: false }),
};

// ---------- geometry helpers ----------
function mesh(geo, m, parent, shadow = true) { const o = new THREE.Mesh(geo, m); o.castShadow = o.receiveShadow = shadow; parent.add(o); return o; }
const box = (x0, x1, y0, y1, z0, z1) => new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0).translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
function lathe(profile, segs = 48) { // [[r, y]] -> solid of revolution around Y (closed loop, CCW)
  const g = new THREE.LatheGeometry(profile.map(([r, y]) => new THREE.Vector2(Math.max(r, 1e-5), y)), segs); g.computeVertexNormals(); return g;
}
const alongX = g => g.rotateZ(-Math.PI / 2); // geometry built along +Y -> +X
function ring(r0, r1, y0, y1, segs = 48) { return lathe([[r0, y0], [r0, y1], [r1, y1], [r1, y0], [r0, y0]].reverse(), segs); }
function extrudeZ(shape, z0, z1, bevel = 0) {
  const g = new THREE.ExtrudeGeometry(shape, { depth: z1 - z0 - 2 * bevel, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 2, curveSegments: 24 });
  return g.translate(0, 0, z0 + bevel);
}
const shapeOf = pts => { const s = new THREE.Shape(); pts.forEach(([x, y], i) => i ? s.lineTo(x, y) : s.moveTo(x, y)); return s; };
const pathOf = pts => { const p = new THREE.Path(); pts.forEach(([x, y], i) => i ? p.lineTo(x, y) : p.moveTo(x, y)); return p; };
function helix(r, len, turns, wire, ell = 1) { // coil spring along +X from 0 to len
  const pts = []; for (let i = 0; i <= turns * 24; i++) { const a = i / 24 * Math.PI * 2; pts.push(new THREE.Vector3(len * i / (turns * 24), r * Math.cos(a) * ell, r * Math.sin(a))); }
  return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), turns * 24, wire, 6, false);
}
const anchor = (parent, x, y, z) => { const o = new THREE.Object3D(); o.position.set(x, y, z); parent.add(o); return o; };

// ---------- cartridge (axis +Y, base at y=0; generic 9 mm-like proportions) ----------
const CASE_L = 0.0192, OAL = 0.0295;
function cartridge(opts = {}) {
  const g = new THREE.Group(), parts = {};
  const caseM = opts.free ? mat.brassFree : mat.brass;
  parts.case = mesh(lathe([[0.0019, 0.0012], [0.0049, 0.0], [0.0049, 0.0011], [0.0040, 0.0016], [0.0040, 0.0024], [0.0049, 0.0029], [0.0048, CASE_L], [0.0044, CASE_L],
    [0.0044, 0.0035], [0.0, 0.0030], [0.0, 0.0026], [0.0024, 0.0026], [0.0024, 0.0012], [0.0019, 0.0012]].reverse()), caseM, g);
  if (!opts.free) {
    parts.primer = mesh(lathe([[0, 0.0003], [0.0022, 0.0003], [0.0022, 0.0015], [0, 0.0015]].reverse(), 32), mat.primer, g);
    const bul = opts.bulletMat || mat.bullet;
    parts.bullet = mesh(lathe([[0, CASE_L - 0.0045], [0.00452, CASE_L - 0.0045], [0.00452, CASE_L + 0.0035], [0.0042, CASE_L + 0.0060], [0.0031, CASE_L + 0.0085], [0.0014, OAL - 0.0002], [0, OAL]].reverse()), bul, g);
    // powder grains filling the lower case
    const gr = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.00045, 0.00045, 0.0005, 6), mat.powder, 120), o = new THREE.Object3D();
    for (let i = 0; i < 120; i++) { const a = rand() * 6.28, r = Math.sqrt(rand()) * 0.0039; o.position.set(r * Math.cos(a), 0.0037 + rand() * 0.0105, r * Math.sin(a)); o.rotation.set(rand() * 3, rand() * 3, 0); o.updateMatrix(); gr.setMatrixAt(i, o.matrix); }
    gr.castShadow = false; g.add(gr); parts.powder = gr;
  }
  g.userData = parts; return g;
}

// ---------- environment: workbench, mat, pegboard, props ----------
const BENCH = 0.9;
const woodM = new THREE.MeshStandardMaterial({ map: woodD, normalMap: woodN, roughnessMap: woodR });
mesh(box(-1.0, 1.0, BENCH - 0.05, BENCH, -0.42, 0.38), woodM, scene);
const cutMat = mesh(new THREE.PlaneGeometry(0.9, 0.6), new THREE.MeshStandardMaterial({ map: matTex, roughness: 0.75 }), scene);
cutMat.rotation.x = -Math.PI / 2; cutMat.position.set(0.05, BENCH + 0.0008, -0.02);
const peg = mesh(new THREE.PlaneGeometry(2.4, 1.2), new THREE.MeshStandardMaterial({ map: pegTex, roughness: 0.85 }), scene);
peg.position.set(0, BENCH + 0.6, -0.42);
const toolMetal = new THREE.MeshStandardMaterial({ color: 0xb9bec4, metalness: 1, roughness: 0.3 });
const redPlastic = new THREE.MeshStandardMaterial({ color: 0xb8231d, roughness: 0.4 });
const blackPlastic = new THREE.MeshStandardMaterial({ color: 0x1c1c1e, roughness: 0.5 });
const yellowPlastic = new THREE.MeshStandardMaterial({ color: 0xe0b21a, roughness: 0.45 });
function wrench(x, y, s) {
  const sh = new THREE.Shape(); sh.moveTo(-0.01 * s, 0); sh.lineTo(0.01 * s, 0); sh.lineTo(0.008 * s, -0.2 * s); sh.lineTo(-0.008 * s, -0.2 * s);
  const gg = new THREE.Group(); mesh(extrudeZ(sh, 0, 0.005), toolMetal, gg);
  const jaw = new THREE.Shape(); jaw.absarc(0, 0.012 * s, 0.022 * s, 0, Math.PI * 2, false); jaw.holes.push(pathOf([[-0.008 * s, 0.03 * s], [0.008 * s, 0.03 * s], [0.008 * s, 0.006 * s], [-0.008 * s, 0.006 * s]]));
  mesh(extrudeZ(jaw, 0, 0.005), toolMetal, gg); gg.position.set(x, y, -0.415); scene.add(gg);
}
for (let i = 0; i < 6; i++) wrench(-0.55 + i * 0.05, BENCH + 0.72 - i * 0.012, 0.8 + i * 0.12);
for (let i = 0; i < 5; i++) { // screwdrivers hanging
  const x = 0.25 + i * 0.045, y = BENCH + 0.75;
  mesh(new THREE.CylinderGeometry(0.011, 0.012, 0.09, 16).translate(x, y, -0.39), i % 2 ? redPlastic : yellowPlastic, scene);
  mesh(new THREE.CylinderGeometry(0.003, 0.003, 0.12, 8).translate(x, y - 0.105, -0.39), toolMetal, scene);
}
{ // hammer
  mesh(new THREE.CylinderGeometry(0.012, 0.014, 0.3, 16).translate(-0.12, BENCH + 0.62, -0.39), new THREE.MeshStandardMaterial({ color: 0x8a5a2b, roughness: 0.6 }), scene);
  mesh(new THREE.BoxGeometry(0.12, 0.03, 0.03).translate(-0.12, BENCH + 0.78, -0.39), toolMetal, scene);
}
// shelf with cans
mesh(box(-0.9, 0.9, BENCH + 0.42, BENCH + 0.44, -0.42, -0.25), woodM, scene);
for (let i = 0; i < 4; i++) {
  const c = [redPlastic, yellowPlastic, new THREE.MeshStandardMaterial({ color: 0x2d6fb5, roughness: 0.4 }), redPlastic][i];
  mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.12, 32).translate(0.45 + i * 0.1, BENCH + 0.5, -0.33), c, scene);
}
// oil can on the bench
const can = new THREE.Group(); can.position.set(0.52, BENCH, -0.26); scene.add(can);
mesh(new THREE.CylinderGeometry(0.035, 0.04, 0.09, 32).translate(0, 0.045, 0), redPlastic, can);
mesh(new THREE.ConeGeometry(0.03, 0.04, 32).translate(0, 0.11, 0), redPlastic, can);
const spout = mesh(new THREE.CylinderGeometry(0.003, 0.005, 0.12, 12), toolMetal, can); spout.position.set(-0.03, 0.15, 0); spout.rotation.z = 0.8;
// screwdriver lying on the mat, rag
const sd = new THREE.Group(); sd.position.set(-0.27, BENCH + 0.012, 0.12); sd.rotation.set(0, 0.5, Math.PI / 2); scene.add(sd);
mesh(new THREE.CylinderGeometry(0.011, 0.012, 0.1, 16), redPlastic, sd); mesh(new THREE.CylinderGeometry(0.003, 0.003, 0.12, 8).translate(0, 0.11, 0), toolMetal, sd);
const ragG = new THREE.PlaneGeometry(0.22, 0.18, 24, 20); { const p = ragG.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, 0.006 * Math.sin(p.getX(i) * 60) * Math.cos(p.getY(i) * 45) + 0.004); ragG.computeVertexNormals(); }
const rag = mesh(ragG, new THREE.MeshStandardMaterial({ color: 0x8b8f6a, roughness: 0.95, side: THREE.DoubleSide }), scene); rag.rotation.x = -Math.PI / 2; rag.position.set(-0.3, BENCH + 0.001, -0.15);
// desk lamp
const lampG = new THREE.Group(); lampG.position.set(0.62, BENCH, -0.05); scene.add(lampG);
mesh(new THREE.CylinderGeometry(0.06, 0.07, 0.02, 32).translate(0, 0.01, 0), blackPlastic, lampG);
const arm = mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.45, 12), toolMetal, lampG); arm.position.set(0, 0.23, 0); arm.rotation.z = 0.25;
const shade = mesh(new THREE.ConeGeometry(0.07, 0.1, 32, 1, true), new THREE.MeshStandardMaterial({ color: 0x1d1f22, metalness: 0.5, roughness: 0.4, side: THREE.DoubleSide }), lampG); shade.position.set(-0.07, 0.45, 0); shade.rotation.z = 0.9;

// ---------- the pistol (local: bore along +X at y=0) ----------
const pistol = new THREE.Group(); pistol.position.set(0, BENCH + 0.2, 0); scene.add(pistol);
// display stand under the grip
const standM = new THREE.MeshStandardMaterial({ color: 0x3a3d42, metalness: 0.9, roughness: 0.35 });
mesh(new THREE.CylinderGeometry(0.05, 0.055, 0.008, 40).translate(-0.09, BENCH + 0.004, 0), standM, scene);
mesh(new THREE.CylinderGeometry(0.005, 0.005, 0.075, 16).translate(-0.09, BENCH + 0.04, 0), standM, scene);

// frame (polymer), side profile extruded across Z, with trigger-guard opening and magazine well
const frameShape = shapeOf([[0.083, -0.011], [-0.093, -0.011], [-0.098, -0.017], [-0.090, -0.030], [-0.112, -0.125], [-0.068, -0.128], [-0.041, -0.040],
  [-0.037, -0.053], [0.010, -0.055], [0.023, -0.047], [0.027, -0.031], [0.032, -0.024], [0.083, -0.024]]);
frameShape.holes.push(pathOf([[-0.031, -0.028], [0.017, -0.028], [0.016, -0.041], [0.008, -0.048], [-0.029, -0.047]]));
frameShape.holes.push(pathOf([[-0.084, -0.019], [-0.051, -0.019], [-0.073, -0.122], [-0.106, -0.122]]));
frameShape.holes.push(pathOf([[-0.026, -0.0125], [0.080, -0.0125], [0.080, -0.0170], [-0.026, -0.0170]])); // recoil spring tunnel
mesh(extrudeZ(frameShape, -0.0128, 0.0128, 0.0015), mat.frame, pistol);

// slide group (moves back on recoil)
const slide = new THREE.Group(); pistol.add(slide);
const SL = { x0: -0.098, x1: 0.088, y0: -0.011, y1: 0.0195, zo: 0.0125, zi: 0.0094 };
mesh(new RoundedBoxGeometry(SL.x1 - SL.x0 - 0.026 - 0.012 + 0.002, 0.006, 2 * SL.zo, 2, 0.002).translate((SL.x0 - 0.012) / 2 - 0.0, 0.0165, 0), mat.slide, slide); // rear top
mesh(new RoundedBoxGeometry(SL.x1 - 0.026, 0.006, 2 * SL.zo, 2, 0.002).translate((SL.x1 + 0.026) / 2, 0.0165, 0), mat.slide, slide); // front top
mesh(box(SL.x0, SL.x1, SL.y0, 0.0135, -SL.zo, -SL.zi), mat.slide, slide); // left wall
mesh(box(SL.x0, SL.x1, SL.y0, 0.004, SL.zi, SL.zo), mat.slide, slide); // right wall lower
mesh(box(SL.x0, -0.012, 0.004, 0.0135, SL.zi, SL.zo), mat.slide, slide); mesh(box(0.026, SL.x1, 0.004, 0.0135, SL.zi, SL.zo), mat.slide, slide);
{ const s = shapeOf([[-SL.zo, SL.y0], [SL.zo, SL.y0], [SL.zo, 0.0195], [-SL.zo, 0.0195]]); const h = new THREE.Path(); h.absarc(0, 0, 0.0068, 0, Math.PI * 2, true); s.holes.push(h);
  const g = extrudeZ(s, 0, 0.008); g.rotateY(Math.PI / 2); g.translate(0.080, 0, 0); mesh(g, mat.slide, slide); } // muzzle end with bore hole
mesh(box(0.078, 0.086, -0.0175, SL.y0, -0.004, 0.004), mat.slide, slide); // spring tab
{ const s = shapeOf([[-SL.zi, -0.006], [SL.zi, -0.006], [SL.zi, 0.0135], [-SL.zi, 0.0135]]); const h = new THREE.Path(); h.absarc(0, 0, 0.0016, 0, Math.PI * 2, true); s.holes.push(h);
  const g = extrudeZ(s, 0, 0.017); g.rotateY(Math.PI / 2); g.translate(-0.0575, 0, 0); mesh(g, mat.slideIn, slide); } // breech block with firing pin hole, face at x=-0.0405
mesh(box(SL.x0, -0.090, -0.006, 0.0135, -SL.zi, SL.zi), mat.slideIn, slide); // rear plate
mesh(box(SL.x0, -0.0575, -0.011, -0.006, -SL.zi, SL.zi), mat.slideIn, slide); // striker channel floor
for (let i = 0; i < 7; i++) for (const z of [-SL.zo - 0.0003, SL.zo + 0.0003]) mesh(box(-0.093 + i * 0.0042, -0.0915 + i * 0.0042, -0.008, 0.012, z - 0.0004, z + 0.0004), mat.slideIn, slide, false); // serrations
mesh(box(0.078, 0.084, 0.0195, 0.0235, -0.0015, 0.0015), mat.slide, slide); // front sight
mesh(box(-0.092, -0.084, 0.0195, 0.024, -0.007, 0.007), mat.slide, slide); // rear sight
const extractor = mesh(box(-0.046, -0.036, 0.0105, 0.0135, -0.003, 0.003), mat.slideIn, slide); // extractor claw over the case rim

// barrel (tilts to unlock)
const barrelPivot = new THREE.Group(); barrelPivot.position.set(0.07, 0, 0); pistol.add(barrelPivot);
const barrel = new THREE.Group(); barrel.position.set(-0.07, 0, 0); barrelPivot.add(barrel);
mesh(alongX(lathe([[0.0045, 0.087], [0.0045, -0.021], [0.0050, -0.0225], [0.0050, -0.0405], [0.0072, -0.0405], [0.0072, -0.021], [0.0062, -0.017], [0.0062, 0.087], [0.0045, 0.087]].reverse(), 48)), mat.barrel, barrel);
mesh(box(-0.0405, -0.019, 0.003, 0.0132, -0.0058, 0.0058), mat.barrel, barrel); // hood
mesh(box(-0.036, -0.020, -0.0125, -0.006, -0.004, 0.004), mat.barrel, barrel); // lug
const TWIST = 0.254; // one turn per 254 mm (common 1:10")
for (let k = 0; k < 6; k++) { // rifling lands, spiral ribs inside the bore
  const pts = []; for (let i = 0; i <= 40; i++) { const x = -0.020 + 0.107 * i / 40, a = k / 6 * Math.PI * 2 + (x / TWIST) * Math.PI * 2; pts.push(new THREE.Vector3(x, 0.0044 * Math.cos(a), 0.0044 * Math.sin(a))); }
  mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 80, 0.00045, 5, false), mat.rifling, barrel, false);
}
// recoil spring + guide rod (in the frame tunnel)
mesh(alongX(new THREE.CylinderGeometry(0.0017, 0.0017, 0.104, 16)).translate(0.026, -0.0148, 0), mat.striker, pistol);
const rSpring = mesh(helix(0.0027, 1, 11, 0.0005), mat.steel, pistol); rSpring.position.set(-0.026, -0.0148, 0);
// striker + spring (in the slide)
const striker = new THREE.Group(); slide.add(striker);
mesh(alongX(new THREE.CylinderGeometry(0.0021, 0.0021, 0.030, 16)).translate(-0.072, 0, 0), mat.striker, striker);
mesh(alongX(new THREE.CylinderGeometry(0.0034, 0.0034, 0.006, 20)).translate(-0.060, 0, 0), mat.striker, striker);
mesh(alongX(new THREE.CylinderGeometry(0.0013, 0.0013, 0.018, 12)).translate(-0.048, 0, 0), mat.striker, striker); // firing pin tip at -0.039
const sSpring = mesh(helix(0.0032, 1, 7, 0.00045), mat.steel, slide); sSpring.position.set(-0.090, 0, 0);
// trigger + trigger bar
const trigger = new THREE.Group(); trigger.position.set(-0.004, -0.029, 0); pistol.add(trigger);
mesh(extrudeZ(shapeOf([[-0.002, 0.002], [0.003, 0.002], [0.002, -0.008], [-0.001, -0.016], [-0.005, -0.019], [-0.004, -0.014], [-0.002, -0.008]]), -0.003, 0.003, 0.0006), mat.trigger, trigger);
const tBar = mesh(box(-0.058, -0.002, -0.0035, -0.0015, -0.0045, -0.0025), mat.striker, trigger);
// magazine along the grip
const MAG_ANG = Math.atan2(0.0225, 0.101); // grip rake
const magG = new THREE.Group(); magG.position.set(-0.0665, -0.0195, 0); magG.rotation.z = MAG_ANG; pistol.add(magG);
{ const s = shapeOf([[-0.0170, 0.0], [0.0170, 0.0], [0.0170, -0.108], [-0.0170, -0.108]]); s.holes.push(pathOf([[-0.0158, 0.002], [0.0158, 0.002], [0.0158, -0.1068], [-0.0158, -0.1068]].map(([x, y]) => [x, Math.min(y, -0.0004)])));
  mesh(extrudeZ(s, -0.0108, 0.0108), mat.mag, magG); }
mesh(box(-0.017, 0.017, -0.108, 0, -0.0108, -0.0098), mat.mag, magG); mesh(box(-0.017, 0.017, -0.108, 0, 0.0098, 0.0108), mat.mag, magG);
mesh(new RoundedBoxGeometry(0.040, 0.007, 0.026, 2, 0.002).translate(0.001, -0.111, 0), mat.frame, magG); // base plate
const follower = mesh(box(-0.015, 0.015, -0.004, 0, -0.0095, 0.0095), mat.follower, magG);
const mSpring = mesh(helix(0.007, 1, 8, 0.0006, 2.0), mat.steel, magG); mSpring.rotation.z = -Math.PI / 2;
const STACK = 8, PITCH = 0.0068;
const magRounds = [];
for (let i = 0; i < STACK; i++) { // double-stack, staggered left/right; cartridges stay level with the bore
  const c = cartridge({ bulletMat: mat.bulletCut }); c.rotation.z = -Math.PI / 2 - MAG_ANG; magG.add(c); magRounds.push(c);
}
function placeMag(lift) { // lift 0..1 = stack rises by one position
  magRounds.forEach((c, i) => {
    const k = i - lift, along = -0.006 - k * PITCH * 0.62;
    c.position.set(-0.0145 + (k % 2 ? 0.0015 : -0.0005), along, (Math.round(k) % 2 ? 0.0042 : -0.0042) * (k < 0.5 ? clamp(k * 2) : 1));
    c.visible = k > -0.6;
  });
  const bottom = -0.006 - (STACK - lift) * PITCH * 0.62;
  follower.position.y = bottom + 0.003; mSpring.position.y = bottom; mSpring.scale.x = clamp((bottom + 0.104) / 0.06, 0.05, 2);
}
// chambered round (cut with the pistol), fired case copy for ejection (whole), muzzle effects
const chambered = cartridge(); chambered.rotation.z = -Math.PI / 2; pistol.add(chambered);
const flyCase = cartridge({ free: true }); flyCase.rotation.z = -Math.PI / 2; pistol.add(flyCase);
const feedRound = cartridge({ bulletMat: mat.bulletCut }); feedRound.rotation.z = -Math.PI / 2; pistol.add(feedRound);
const glowM = c => new THREE.MeshBasicMaterial({ color: c, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false });
const flash = new THREE.Group(); flash.position.set(0.089, 0, 0); pistol.add(flash);
const flashCone = mesh(alongX(new THREE.ConeGeometry(0.018, 0.07, 24, 1, true)).rotateZ(Math.PI).translate(0.035, 0, 0), glowM(0xffb040), flash, false); // points +X
flashCone.geometry.rotateZ(Math.PI); flashCone.geometry.translate(0.07, 0, 0);
const flashBall = mesh(new THREE.SphereGeometry(0.016, 24, 16), glowM(0xffd27a), flash, false);
const flashLight = new THREE.PointLight(0xffa640, 0, 1.2, 2); flash.add(flashLight);
const spark = new THREE.Group(); pistol.add(spark);
const sparkBall = mesh(new THREE.SphereGeometry(0.0035, 16, 12), glowM(0xffe2a0), spark, false);
const sparkLight = new THREE.PointLight(0xffb060, 0, 0.3, 2); spark.add(sparkLight);
const GAS = 260, gas = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 8, 6), glowM(0xffffff), GAS); gas.frustumCulled = false; pistol.add(gas);
const gasP = Array.from({ length: GAS }, () => ({ u: rand(), a: rand() * 6.28, r: Math.sqrt(rand()), s: 0.6 + rand() * 0.8 }));
const burnLight = new THREE.PointLight(0xff7a20, 0, 0.25, 2); pistol.add(burnLight);
// spin arrow around the barrel, football
const spinArrow = new THREE.Group(); spinArrow.position.set(0.06, 0, 0); pistol.add(spinArrow);
const arrowM = new THREE.MeshStandardMaterial({ color: 0xffd21f, emissive: 0xffb000, emissiveIntensity: 0.6, roughness: 0.4 });
mesh(new THREE.TorusGeometry(0.019, 0.0018, 10, 48, Math.PI * 1.5).rotateY(Math.PI / 2), arrowM, spinArrow, false);
mesh(new THREE.ConeGeometry(0.004, 0.009, 16).rotateX(Math.PI / 2).translate(0, -0.019, -0.002), arrowM, spinArrow, false);
// big display cartridge for the parts breakdown + ruler
const BIG = 4.2;
const bigC = cartridge({ bulletMat: mat.bulletCut }); bigC.scale.setScalar(BIG); bigC.position.set(0.30, BENCH + 0.0008, 0); scene.add(bigC);
const ruler = mesh(new THREE.BoxGeometry(0.03, 0.15, 0.003), new THREE.MeshStandardMaterial({ map: rulerTex, roughness: 0.6 }), scene); ruler.position.set(0.345, BENCH + 0.075, -0.03);

// ---------- labels / badges ----------
const ui = document.getElementById('ui');
const labels = [], badges = [];
function label(text, anchorObj, t0, t1, color = '', lift = 170, dx = 0) {
  const el = document.createElement('div'); el.className = 'lab ' + color;
  el.innerHTML = `<div class="box">${text}</div><div class="stem"></div><div class="dot"></div>`;
  ui.appendChild(el); labels.push({ el, anchorObj, t0, t1, lift, dx });
}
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
    const boxY = Math.min(y - l.lift, 1000), stem = Math.max(0, y - boxY - 70);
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

// ---------- powder heap on the mat (burns in the open) ----------
const HEAP = new THREE.Vector3(0.215, BENCH, 0.0);
const heap = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.0018, 0.0018, 0.002, 6), new THREE.MeshStandardMaterial({ color: 0x2b2b2b, roughness: 0.8, emissive: 0xff6a10, emissiveIntensity: 0 }), 500);
{ const o = new THREE.Object3D(); for (let i = 0; i < 500; i++) { const a = rand() * 6.28, r = Math.sqrt(rand()) * 0.035; o.position.set(HEAP.x + r * Math.cos(a), BENCH + 0.0012 + (0.035 - r) * 0.45 * rand(), HEAP.z + r * Math.sin(a)); o.rotation.set(rand() * 3, rand() * 3, 0); o.updateMatrix(); heap.setMatrixAt(i, o.matrix); } }
heap.castShadow = true; scene.add(heap);
const flames = new THREE.Group(); flames.position.copy(HEAP); scene.add(flames);
const flameMs = [];
for (let i = 0; i < 9; i++) { const m = glowM(i % 2 ? 0xff7a20 : 0xffc040); flameMs.push(m); const f = mesh(new THREE.ConeGeometry(0.012, 0.06, 12, 1, true).translate(0, 0.03, 0), m, flames, false); const a = i / 9 * 6.28; f.position.set(0.018 * Math.cos(a), 0, 0.018 * Math.sin(a)); }
const heapLight = new THREE.PointLight(0xff8a30, 0, 0.8, 2); heapLight.position.set(0, 0.05, 0); flames.add(heapLight);

// ---------- blueprint ghost -> real part installation ----------
const ghostEdgeM = [], installs = [];
function installable(objs, tInstall, dy = 0.012) {
  const meshes = []; for (const o of objs) o.traverse(c => { if (c.isMesh) meshes.push(c); });
  const edgeM = new THREE.LineBasicMaterial({ color: 0x5fd4ff, transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false });
  const fillM = new THREE.MeshBasicMaterial({ color: 0x2a9cff, transparent: true, opacity: 0.07, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide });
  edgeM.clippingPlanes = fillM.clippingPlanes = [clipPlane];
  const reals = [];
  for (const m of meshes) {
    const src = m.material, c = src.clone(); // per-part material so it can fade in on its own
    c.onBeforeCompile = src.onBeforeCompile; c.customProgramCacheKey = src.customProgramCacheKey;
    if (src.userData.group) groupMats[src.userData.group].push(c);
    c.clippingPlanes = src.clippingPlanes; // clone() copies planes; keep the shared live one
    m.material = c; reals.push(c);
    if (!(m.geometry.type === 'TubeGeometry')) { const e = new THREE.LineSegments(new THREE.EdgesGeometry(m.geometry, 28), edgeM); e.raycast = () => {}; m.add(e); }
    const f = new THREE.Mesh(m.geometry, fillM); m.add(f);
  }
  installs.push({ objs, t: tInstall, dy, reals, edgeM, fillM, base: objs.map(o => o.position.y) });
}
function updateInstalls(t) {
  for (const it of installs) {
    const k = ramp(t, it.t, it.t + 0.55); // 0 ghost, 1 real
    for (const m of it.reals) { m.opacity = k; m.transparent = k < 0.999; m.depthWrite = k > 0.5; m.visible = k > 0.01; }
    it.edgeM.opacity = 0.9 * (1 - k) * (0.85 + 0.15 * Math.sin(t * 5)) + 1.6 * win(t, it.t, it.t + 0.5, 0.15);
    it.fillM.opacity = 0.07 * (1 - k);
    it.objs.forEach((o, i) => { o.userData.drop = it.dy * (1 - k) * (k > 0 ? 1 : 0); });
  }
}

// ---------- timeline ----------
const T = {
  striker: Wt(4, 'striker,'), trigger: Wt(4, 'trigger.') - 0.1, barrel: Wt(5, 'barrel'), slide: Wt(7, 'slide'), spring: Wt(8, 'spring'), mag: Wt(8, 'magazine.') - 0.3,
};
const frameMesh = pistol.children.find(c => c.isMesh && c.material === mat.frame);
installable([frameMesh, trigger], T.trigger, -0.01);
installable([striker, sSpring], T.striker, 0.0);
installable([barrelPivot], T.barrel, 0.012);
installable(slide.children.filter(c => c !== striker && c !== sSpring), T.slide, 0.015);
installable([rSpring, pistol.children.find(c => c.isMesh && c.material === mat.striker)], T.spring, 0.0);
installable([magG], T.mag, -0.03);

// firing phase p (see mechanism): .12 trigger back, .15 striker hits, .19 spark, .30 burnt, .53 bullet at muzzle, .62 gone,
// .55-.68 slide back, .66 eject, .72-1 slide forward + feed
const P = [
  [0, 0], [Wt(4, 'released'), 0], [Wt(4, 'trigger.'), 0.12], [Wt(4, 'trigger.') + 0.25, 0.15],
  [Wt(5, 'blast'), 0.15], [Wt(5, 'blast') + 0.25, 0.19], [Wt(5, 'barrel'), 0.27], [Wt(5, 'gas'), 0.30], [Wt(5, 'way.'), 0.53], [E(5), 0.62],
  [L(6), 0.30], [Wt(6, 'straight.') - 0.1, 0.53], [E(6), 0.62],
  [L(7), 0.0], [Wt(7, 'kick'), 0.0], [Wt(7, 'kick') + 0.6, 0.62], [Wt(7, 'back,'), 0.68], [Wt(7, 'throws'), 0.69], [E(7), 0.71],
  [L(8), 0.72], [Wt(8, 'grabbing'), 0.80], [E(8), 1.0],
  [Wt(9, 'pull'), 0.0], [Wt(9, 'trigger') + 0.15, 0.12], [Wt(9, 'trigger') + 0.4, 0.30], [Wt(9, 'all', 1), 0.62], [Wt(9, 'split'), 0.72], [E(9) + 0.4, 1.0],
];
function phase(t) { // keys may restart lower: hold until the next key, then jump
  let i = 0; while (i < P.length - 1 && P[i + 1][0] <= t) i++;
  const a = P[i], b = P[i + 1];
  if (!b || b[1] < a[1]) return a[1];
  return lerp(a[1], b[1], clamp((t - a[0]) / (b[0] - a[0])));
}
const ejectTimes = []; { let prev = 0; for (let t = 0; t < END; t += 1 / 120) { const q = phase(t); if (prev < 0.66 && q >= 0.66) ejectTimes.push(t); prev = q; } }

// anchors
const aTrig = anchor(trigger, -0.003, -0.015, 0), aStriker = anchor(striker, -0.07, 0.002, 0);
const aBarrel = anchor(barrel, 0.05, 0.0062, 0), aRifling = anchor(barrel, 0.03, 0.0044, 0), aSlide = anchor(slide, -0.02, 0.0195, 0), aSpring = anchor(pistol, 0.04, -0.0148, 0);
const aMag = anchor(magG, 0.017, -0.07, 0), aCase = anchor(flyCase, 0, 0.01, 0), aGas = anchor(barrel, 0.0, 0.0, 0);
const bCase = anchor(bigC, 0.0049, 0.010, 0), bPrimer = anchor(bigC, 0.0, 0.0, 0), bBullet = anchor(bigC, 0.002, 0.027, 0);
const aHeap = anchor(scene, HEAP.x, BENCH + 0.012, HEAP.z), aBlueprint = anchor(pistol, 0.0, 0.03, 0);

label('BLUEPRINT', aBlueprint, 0.6, E(0) + 0.2, 'blue', 220);
label('GUNPOWDER', aHeap, Wt(1, 'gunpowder.'), Wt(2, 'pack'), '', 260);
label('BRASS CASE', bCase, Wt(2, 'brass'), E(2) + 0.2, 'white', 140);
label('BULLET', bBullet, Wt(2, 'bullet.'), E(2) + 0.2, 'red', 120);
label('PRIMER', bPrimer, Wt(3, 'primer,'), E(3), '', 230, 150);
label('STRIKER', aStriker, T.striker, Wt(4, 'released'), 'blue', 220);
label('TRIGGER', aTrig, T.trigger, E(4) + 0.1, '', 300, -120);
label('BARREL', aBarrel, T.barrel, E(5), 'white', 260);
label('RIFLING', aRifling, Wt(6, 'rifling,'), E(6), '', 260);
label('SLIDE', aSlide, T.slide, Wt(7, 'throws'), 'red', 200);
label('EMPTY CASE', aCase, Wt(7, 'empty') - 0.1, E(7) + 0.2, 'white', 160);
label('SPRING', aSpring, T.spring, Wt(8, 'grabbing'), 'blue', 330);
label('MAGAZINE', aMag, T.mag, E(8) + 0.2, '', 200, 140);
const problem = (n, w, a, b) => badge(`<span class="st">PROBLEM ${n}</span>${w}`, a, b, 120);
problem(1, 'SPEED', L(1), L(3) - 0.1); problem(2, 'IGNITION', L(3), E(4) + 0.1); problem(3, 'DIRECTION', L(5), E(6) + 0.1); problem(4, 'RELOADING', L(7), E(8) + 0.1);
badge('<span class="st">FROM SCRATCH</span>LET\'S BUILD', 0.15, E(0) + 0.1, 120);
badge('<span class="st">ALL 4 SOLVED</span>COMPLETE', L(9), END, 120);

// camera keys: [time, pos, target, fov, 'cut'?] (world; bore at Y)
const Y = BENCH + 0.2;
const K = [
  [0, [0.13, Y - 0.03, 0.50], [-0.01, Y - 0.035, 0], 40],
  [E(0), [0.03, Y - 0.02, 0.52], [-0.01, Y - 0.035, 0], 40],
  [L(1) + 0.05, [0.245, BENCH + 0.085, 0.38], [0.235, BENCH + 0.04, 0], 38, 'cut'],
  [E(2), [0.27, BENCH + 0.085, 0.33], [0.28, BENCH + 0.05, 0], 38],
  [E(3), [0.31, BENCH + 0.07, 0.27], [0.30, BENCH + 0.05, 0], 38],
  [L(4) + 0.05, [-0.03, Y - 0.02, 0.33], [-0.035, Y - 0.025, 0], 40, 'cut'],
  [E(4), [-0.05, Y - 0.015, 0.30], [-0.04, Y - 0.022, 0], 40],
  [L(5) + 0.05, [0.03, Y + 0.01, 0.30], [0.02, Y - 0.005, 0], 40, 'cut'],
  [E(5), [0.04, Y + 0.012, 0.28], [0.03, Y - 0.002, 0], 40],
  [L(6) + 0.05, [0.02, Y + 0.008, 0.11], [0.03, Y, 0], 40, 'cut'],
  [E(6), [0.065, Y + 0.008, 0.10], [0.07, Y, 0], 40],
  [L(7) + 0.05, [0.0, Y + 0.02, 0.40], [-0.01, Y - 0.005, 0], 40, 'cut'],
  [E(7), [-0.02, Y + 0.03, 0.42], [-0.01, Y, 0], 40],
  [L(8) + 0.05, [-0.05, Y - 0.02, 0.42], [-0.04, Y - 0.03, 0], 40, 'cut'],
  [E(8), [-0.03, Y - 0.015, 0.44], [-0.035, Y - 0.03, 0], 40],
  [L(9) + 0.05, [0.16, Y - 0.01, 0.52], [-0.01, Y - 0.035, 0], 40, 'cut'],
  [E(9) + 0.3, [0.08, Y, 0.56], [-0.01, Y - 0.035, 0], 40],
  [END, [0.28, Y + 0.09, 0.92], [0.0, Y - 0.06, 0], 40],
];
const _p = new THREE.Vector3(), _t = new THREE.Vector3(), _tg = new THREE.Vector3();
function setCamera(t) {
  let i = 0; while (i < K.length - 2 && t >= K[i + 1][0]) i++;
  const a = K[i], b = K[i + 1];
  const x = b[4] === 'cut' ? (t >= b[0] ? 1 : 0) : smooth((t - a[0]) / (b[0] - a[0]));
  _p.fromArray(a[1]).lerp(_t.fromArray(b[1]), x); _tg.fromArray(a[2]).lerp(_t.fromArray(b[2]), x);
  camera.position.copy(_p); camera.fov = lerp(a[3], b[3], x); camera.updateProjectionMatrix();
  camera.position.x += Math.sin(t * 0.7) * 0.0015; camera.position.y += Math.sin(t * 0.53 + 1) * 0.001;
  camera.lookAt(_tg);
}
function setGlow(key, color, k) { for (const m of groupMats[key] || []) { m.emissive.set(color); m.emissiveIntensity = k; } }

const _o = new THREE.Object3D();
window.renderAt = function (t) {
  updateInstalls(t);
  const slideOn = t >= T.slide, magOn = t >= T.mag;
  const p = phase(t);
  // ---- mechanism from phase ----
  const pull = ramp(p, 0.0, 0.12) * (1 - ramp(p, 0.74, 0.95));
  trigger.rotation.z = -0.32 * pull;
  const cocked = p < 0.12 ? 1 : p < 0.15 ? 1 - smooth((p - 0.12) / 0.03) : p > 0.7 ? ramp(p, 0.7, 0.78) : 0;
  striker.position.x = -0.006 * cocked;
  sSpring.scale.x = striker.position.x + 0.027;
  const slideBack = slideOn ? ramp(p, 0.55, 0.68) * (1 - ramp(p, 0.72, 0.9)) : 0;
  slide.position.x = -0.042 * slideBack;
  barrelPivot.rotation.z = slideOn ? 0.05 * ramp(p, 0.58, 0.64) * (1 - ramp(p, 0.84, 0.9)) : 0;
  barrel.position.x = -0.07 - (slideOn ? 0.004 * ramp(p, 0.55, 0.58) * (1 - ramp(p, 0.86, 0.9)) : 0);
  rSpring.scale.x = 0.104 + slide.position.x;
  // drop-in offsets while parts materialise
  for (const it of installs) it.objs.forEach((o, i) => { o.position.y = it.base[i] + (o.userData.drop || 0); });
  // chambered round
  const fired = p >= 0.19 && p < 0.97;
  chambered.position.set(-0.0405 + (p >= 0.55 ? slide.position.x : 0), 0, 0);
  chambered.visible = t >= T.striker - 0.6 && !(slideOn && p >= 0.66 && p < 0.97);
  chambered.userData.bullet.visible = !(p > 0.27 && p < 0.97);
  chambered.userData.powder.visible = !(p > 0.30 && p < 0.97);
  const sparkA = win(p, 0.15, 0.21, 0.015);
  sparkBall.visible = sparkA > 0.01; sparkBall.scale.setScalar(0.5 + 1.2 * sparkA); spark.position.set(chambered.position.x + 0.0005, 0, 0);
  sparkLight.intensity = 0.6 * sparkA;
  const burn = win(p, 0.19, 0.42, 0.04);
  setGlow('powder', 0xff6a10, 6 * burn); burnLight.intensity = 0.5 * burn; burnLight.position.set(-0.03, 0.006, 0.004);
  // free bullet
  const bx = lerp(-0.0258, 0.40, ramp(p, 0.27, 0.62) ** 1.6);
  bullet.visible = p > 0.27 && p < 0.62; bullet.position.x = bx; bullet.rotation.x = (bx / TWIST) * Math.PI * 2;
  // gas
  const gasA = win(p, 0.20, 0.62, 0.03) * (t > L(6) && t < E(6) ? 0 : 1); // rifling close-up: bullet only
  gas.visible = gasA > 0.01;
  if (gas.visible) {
    const back = -0.026, front = Math.min(bx - 0.0005, 0.088);
    gasP.forEach((q, i) => {
      const x = lerp(back, front, q.u), r = q.r * 0.0042;
      _o.position.set(x, r * Math.cos(q.a + t * 3), r * Math.sin(q.a + t * 3)); _o.scale.setScalar(0.0009 * q.s * (0.6 + gasA)); _o.updateMatrix(); gas.setMatrixAt(i, _o.matrix);
      const heat = 1 - q.u * 0.4; gas.setColorAt(i, new THREE.Color(1.2 * heat, 0.5 * heat, 0.15 * heat).multiplyScalar(gasA));
    });
    gas.instanceMatrix.needsUpdate = true; gas.instanceColor.needsUpdate = true;
  }
  const fl = win(p, 0.50, 0.66, 0.02);
  flash.visible = fl > 0.01; flash.scale.setScalar(0.3 + 0.6 * fl); flashLight.intensity = 1.2 * fl;
  // ejected case
  let et = -1; for (const e of ejectTimes) if (t >= e && t < e + 2.5) et = t - e;
  const slow = t > L(7) && t < E(8) ? 0.45 : 1.0;
  flyCase.visible = slideOn && et >= 0 && p >= 0.66;
  if (flyCase.visible) { const s = et * slow; flyCase.position.set(-0.0825 + 0.06 * s, 0.012 + 0.55 * s - 0.9 * s * s, 0.30 * s); flyCase.rotation.set(0, 0, -Math.PI / 2 + 14 * s); }
  // feeding
  const feed = ramp(p, 0.74, 0.9);
  const magTop = new THREE.Vector3(-0.0145, -0.006, 0); magG.localToWorld(magTop); pistol.worldToLocal(magTop);
  feedRound.visible = magOn && p > 0.72 && p < 0.97;
  feedRound.position.set(lerp(magTop.x, -0.0405, feed), lerp(magTop.y, 0, smooth(clamp(feed * 1.4))), 0);
  feedRound.rotation.z = -Math.PI / 2 + 0.25 * (1 - feed);
  placeMag(0); magRounds[0].visible = !(p > 0.72 && p < 0.97);
  // ---- cartridge built on the mat ----
  const pd = bigC.userData;
  const caseUp = ramp(t, Wt(2, 'brass') - 0.2, Wt(2, 'brass') + 0.5);
  pd.case.scale.y = Math.max(0.001, caseUp); pd.case.visible = caseUp > 0.01;
  pd.powder.visible = caseUp > 0.6;
  const seat = ramp(t, Wt(2, 'sealed') - 0.1, Wt(2, 'bullet.') + 0.1);
  pd.bullet.position.set(lerp(-0.013, 0, seat), lerp(-(CASE_L - 0.0045), 0, seat) + 0.006 * Math.sin(seat * Math.PI), 0);
  const prim = ramp(t, Wt(3, 'primer,') - 0.1, Wt(3, 'primer,') + 0.4);
  pd.primer.visible = prim > 0.01; pd.primer.position.y = -0.006 * (1 - prim);
  const sparkBig = win(t, Wt(3, 'sparks'), Wt(3, 'sparks') + 0.7, 0.12);
  setGlow('primer', 0xffa040, Math.max(3 * sparkA, 4 * sparkBig));
  bigC.visible = t < L(4) + 0.5;
  // heap burning in the open, then packed away
  const heapOn = 1 - ramp(t, Wt(2, 'pack') - 0.1, Wt(2, 'pack') + 0.5);
  heap.visible = heapOn > 0.01; heap.scale.setScalar(1); heap.position.y = -0.03 * (1 - heapOn);
  const fire = win(t, Wt(1, 'gunpowder.') + 0.3, Wt(2, 'pack'), 0.3) * heapOn;
  flames.visible = fire > 0.01;
  flames.children.forEach((f, i) => { if (f.isMesh) f.scale.set(1, (0.5 + 0.6 * Math.abs(Math.sin(t * (7 + i) + i))) * fire, 1); });
  flameMs.forEach((m, i) => m.color.setRGB(0.9 * fire, (i % 2 ? 0.3 : 0.55) * fire, 0.06 * fire));
  heapLight.intensity = 0.25 * fire * (0.8 + 0.2 * Math.sin(t * 23));
  heap.material.emissiveIntensity = 0.8 * fire;
  // cut stays open while building, closes at the end to show the finished gun
  clipPlane.constant = lerp(0.0, 0.05, ramp(t, END - 1.6, END - 0.5));
  // highlights
  const hl = (a, b) => win(t, a, b, 0.25) * (0.7 + 0.3 * Math.sin(t * 9));
  setGlow('rifling', 0xffc21a, 1.4 * hl(Wt(6, 'Spiral'), E(6)));
  setGlow('striker', 0x2f8cff, 0.8 * hl(T.striker, Wt(4, 'released')));
  setGlow('trigger', 0xffd21f, 0.6 * hl(T.trigger, E(4)));
  setGlow('springs', 0x2f8cff, 0.9 * hl(T.spring, Wt(8, 'grabbing')));
  spinArrow.visible = win(t, Wt(6, 'spin') - 0.2, E(6)) > 0.01;
  spinArrow.rotation.x = -t * 4; spinArrow.scale.setScalar(win(t, Wt(6, 'spin') - 0.2, E(6)));
  spinArrow.position.x = clamp(bx, 0.0, 0.07);

  setCamera(t);
  composer.render();
  updateUI(t);
};
// free-flying bullet (separate from the chambered round so it can leave the barrel whole)
const bullet = new THREE.Group(); pistol.add(bullet);
{ const b = cartridge(); const m = b.userData.bullet; b.remove(m); m.geometry = m.geometry.clone().translate(0, -(CASE_L - 0.0045), 0).rotateZ(-Math.PI / 2); bullet.add(m);
  for (let k = 0; k < 6; k++) { const g = mesh(box(0.0, 0.007, 0.0044, 0.0047, -0.0004, 0.0004), new THREE.MeshStandardMaterial({ color: 0x6a3418, metalness: 1, roughness: 0.4 }), bullet, false); g.rotation.x = k / 6 * Math.PI * 2; } }
window.END = END;
renderer.compile(scene, camera);
window.renderAt(0.0);
window.ready = true;
