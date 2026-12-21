// What happens when an airplane lands: a generic twin-engine narrow-body airliner (no real airline or model) on a 3° approach,
// flare, touchdown, spoilers, thrust reversers and brakes. Units: metres. Runway along +x, threshold at x = 0.
// Deterministic: window.renderAt(seconds). Cues come from timing.json (narration word times).
import * as THREE from 'three';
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
  if (!ws[n]) throw new Error(`cue word not found: ${line} ${word}`); return ws[n].s;
}
const END = TIMING.duration + 2.2;

// ---------- helpers ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const smooth = x => { x = clamp(x); return x * x * x * (x * (x * 6 - 15) + 10); };
const ramp = (t, a, b) => smooth((t - a) / (b - a));
const win = (t, a, b, f = 0.3) => ramp(t, a, a + f) * (1 - ramp(t, b - f, b));
const lerp = (a, b, x) => a + (b - a) * x;
const DEG = Math.PI / 180;
let rng = 4321; const rand = () => ((rng = (rng * 16807) % 2147483647) - 1) / 2147483646;
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);

// ---------- cues ----------
const T = {
  flaps: Wt(2, 'flaps'), slats: Wt(2, 'slats'), gear: Wt(3, 'drops'), flare: Wt(4, 'lifts'), td: Wt(5, 'hit'),
  spoil: Wt(6, 'spoilers'), rev: Wt(7, 'reversers,'), brake: Wt(8, 'brakes'), stow: L(9),
};
const CUTS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map(i => (E(i - 1) + L(i)) / 2);
const shotOf = t => { let k = 0; for (const c of CUTS) if (t >= c) k++; return k; };

// ---------- flight model (precomputed table over narration time) ----------
// story time runs at 0.28x around touchdown (slow motion); everything physical follows story time.
const S_TD = 400, V_APP = 68.5, SINK = V_APP * Math.tan(3 * DEG);
const rate = t => 1 - 0.72 * win(t, T.td - 1.1, T.td + 1.7, 0.45);
const DT = 1 / 240, NT = Math.ceil(END / DT) + 2;
const tab = { tau: new Float64Array(NT), s: new Float64Array(NT), v: new Float64Array(NT), spin: new Float64Array(NT), nspin: new Float64Array(NT) };
for (let i = 1; i < NT; i++) tab.tau[i] = tab.tau[i - 1] + rate((i - 0.5) * DT) * DT;
const tauAt = t => { const f = clamp(t / DT, 0, NT - 1.001), i = Math.floor(f); return lerp(tab.tau[i], tab.tau[i + 1], f - i); };
const tauTD = tauAt(T.td), tauF = tauAt(T.flare);
function decel(t, k) { // m/s^2 after touchdown, scaled by k
  if (t < T.td) return t > T.flare ? 0.25 : 0;
  return k * (t < T.spoil ? 0.7 : t < T.rev ? 1.6 : t < T.brake ? 2.3 : 2.6);
}
const VMIN = 2.2; // walking-ish pace at the end
function integrate(k) {
  let s = 0, v = V_APP, sp = 0, nsp = 0, sTD = 0;
  for (let i = 0; i < NT; i++) {
    const t = i * DT, d = tab.tau[Math.min(NT - 1, i + 1)] - tab.tau[i];
    tab.s[i] = s; tab.v[i] = v; tab.spin[i] = sp; tab.nspin[i] = nsp;
    if (Math.abs(t - T.td) < DT) sTD = s;
    v = Math.max(t > T.td + 5 ? VMIN : 0, v - decel(t, k) * d);
    s += v * d;
    if (t >= T.td) sp += v / 0.6 * d;
    if (t >= T.td + 3.6) nsp += v / 0.38 * d;
  }
  for (let i = 0; i < NT; i++) tab.s[i] += S_TD - sTD;
}
{ // solve the braking scale so the plane reaches walking pace just before the end of line 9
  let lo = 0.3, hi = 6;
  for (let it = 0; it < 30; it++) { const k = (lo + hi) / 2; integrate(k); if (tabAt('v', E(9) - 1.5) > VMIN + 0.3) lo = k; else hi = k; }
  integrate(hi);
}
function tabAt(key, t) { const f = clamp(t / DT, 0, NT - 1.001), i = Math.floor(f); return lerp(tab[key][i], tab[key][i + 1], f - i); }
function heightAt(t) { // main wheel bottom above the runway
  const tau = tauAt(t);
  if (t >= T.td) return 0;
  if (t < T.flare) return SINK * (tauTD - 1.8 - tau);
  const D = tauTD - tauF, x = (tau - tauF) / D, h0 = SINK * (D - 1.8), m0 = -SINK * D, m1 = -0.45 * D; // Hermite flare
  return (2 * x ** 3 - 3 * x ** 2 + 1) * h0 + (x ** 3 - 2 * x ** 2 + x) * m0 + (x ** 3 - x ** 2) * m1;
}
const pitchAt = t => (t < T.flare ? 2.5 : t < T.td ? lerp(2.5, 5.5, ramp(t, T.flare, T.td - 0.3)) : lerp(5.5, 0, ramp(t, T.td + 1.9, T.td + 4.6))) * DEG;

// ---------- renderer ----------
const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, logarithmicDepthBuffer: true }) // log depth: runway/grass layers are cm apart, seen from km away;
renderer.setPixelRatio(1); renderer.setSize(W, H);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.95;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.prepend(renderer.domElement);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(42, W / H, 0.1, 30000);
const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 }));
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.3, 0.5, 0.95); composer.addPass(bloom);
composer.addPass(new OutputPass());

// ---------- sky + light ----------
const sunDir = V3(-0.45, 0.5, 0.74).normalize();
const skyM = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { sun: { value: sunDir } },
  vertexShader: 'varying vec3 d; void main(){ d = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.); }',
  fragmentShader: `varying vec3 d; uniform vec3 sun;
    float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
    float n(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x), mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x), f.y); }
    void main(){ float y = max(d.y, 0.); vec3 c = mix(vec3(0.74,0.83,0.9), vec3(0.2,0.45,0.82), pow(y, 0.5));
      vec2 uv = d.xz / max(d.y, 0.06) * 0.9; float cl = n(uv)*0.5 + n(uv*2.1)*0.3 + n(uv*4.3)*0.2; cl = smoothstep(0.52, 0.85, cl) * smoothstep(0.01, 0.2, y);
      c = mix(c, vec3(0.97,0.97,0.98), cl*0.85); c += vec3(1.,0.92,0.75) * (pow(max(dot(d, sun), 0.), 300.) * 2.0 + pow(max(dot(d, sun), 0.), 8.) * 0.12);
      if (d.y < 0.) c = vec3(0.55,0.6,0.55);
      gl_FragColor = vec4(c, 1.); }` });
scene.add(new THREE.Mesh(new THREE.SphereGeometry(15000, 48, 24), skyM));
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = (() => { const s2 = new THREE.Scene(); s2.add(new THREE.Mesh(new THREE.SphereGeometry(100, 48, 24), skyM)); return pmrem.fromScene(s2).texture; })();
scene.environmentIntensity = 0.8;
scene.fog = new THREE.FogExp2(0xbfd0dd, 0.00018);
const sunL = new THREE.DirectionalLight(0xfff1dc, 2.6); sunL.castShadow = true; sunL.shadow.mapSize.set(4096, 4096);
Object.assign(sunL.shadow.camera, { left: -45, right: 45, top: 45, bottom: -45, near: 1, far: 400 }); sunL.shadow.bias = -0.0003; sunL.shadow.normalBias = 0.02;
scene.add(sunL, sunL.target);
scene.add(new THREE.HemisphereLight(0xcfe3ff, 0x5a6a4a, 0.7));

// ---------- textures ----------
function canvasTex(w, h, draw, rep = 1, srgb = true) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; return t; }
const grassTex = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#6f8a4a'; g.fillRect(0, 0, w, h); g.filter = 'blur(1.5px)';
  for (let i = 0; i < 9000; i++) { const v = rand(); g.fillStyle = `rgba(${60 + v * 70 | 0},${90 + v * 70 | 0},${40 + v * 30 | 0},0.35)`; g.fillRect(rand() * w, rand() * h, 1 + rand() * 6, 1 + rand() * 6); } });
grassTex.repeat.set(1600, 1600);
const asphaltTex = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#4a4c4f'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 20000; i++) { const v = rand() * 60 + 40 | 0; g.fillStyle = `rgba(${v},${v},${v + 3},0.5)`; g.fillRect(rand() * w, rand() * h, 1 + rand() * 2, 1 + rand() * 2); } });
asphaltTex.repeat.set(3120 / 24, 45 / 24);

// ---------- airfield ----------
const ground = new THREE.Mesh(new THREE.PlaneGeometry(40000, 40000, 200, 200).rotateX(-Math.PI / 2).translate(0, -0.3, 0), new THREE.MeshStandardMaterial({ map: grassTex, roughness: 1 }));
ground.receiveShadow = true; scene.add(ground);
function box(w, h, d, m, x, y, z, parent = scene, shadow = false) { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); o.receiveShadow = true; o.castShadow = shadow; parent.add(o); return o; }
// ground layers sit millimetres apart: polygonOffset (depth-scaled) stops them z-fighting in far shots
const layer = (m, k) => Object.assign(m, { polygonOffset: true, polygonOffsetFactor: -k, polygonOffsetUnits: -4 * k });
const rwM = layer(new THREE.MeshStandardMaterial({ map: asphaltTex, roughness: 0.85, color: 0xb0b0b0 }), 2);
const rw = box(3120, 0.6, 45, rwM, 1500, -0.25, 0); // top at 0.05; sits deep so the far grass plane never pokes through
box(3400, 0.4, 120, layer(new THREE.MeshStandardMaterial({ map: grassTex.clone(), color: 0xe4eed8, roughness: 1 }), 1), 1500, -0.18, 0).material.map.repeat.set(3400 / 25, 120 / 25); // mown strip
const paint = layer(new THREE.MeshStandardMaterial({ color: 0xf2f2ee, roughness: 0.7 }), 3);
for (let i = 0; i < 8; i++) for (const s of [-1, 1]) box(30, 0.02, 1.8, paint, 21, 0.06, s * (3 + i * 2.4));
for (let x = 110; x < 2950; x += 50) box(30, 0.02, 0.9, paint, x + 15, 0.06, 0);
for (const s of [-1, 1]) box(3080, 0.02, 0.9, paint, 1520, 0.06, s * 21.6);
for (const s of [-1, 1]) box(55, 0.02, 9, paint, 400, 0.06, s * 7.5);
for (const x of [150, 300, 550, 700, 850]) for (const s of [-1, 1]) for (let k = 0; k < (x < 500 ? 3 : 2); k++) box(22, 0.02, 1.8, paint, x + 11, 0.06, s * (5 + k * 2.6));
{ const num = canvasTex(256, 256, (g) => { g.fillStyle = '#000'; g.fillRect(0, 0, 256, 256); g.fillStyle = '#fff'; g.font = 'bold 200px sans-serif'; g.textAlign = 'center'; g.fillText('09', 128, 200); }, 1);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(18, 18), layer(new THREE.MeshStandardMaterial({ alphaMap: num, transparent: true, color: 0xf2f2ee, roughness: 0.7, depthWrite: false }), 4));
  m.rotation.set(-Math.PI / 2, 0, -Math.PI / 2); m.position.set(58, 0.075, 0); scene.add(m); }
// tyre marks in the touchdown zone
{ const tm = canvasTex(512, 64, (g, w, h) => { g.clearRect(0, 0, w, h); for (let i = 0; i < 60; i++) { g.fillStyle = `rgba(20,20,20,${0.05 + rand() * 0.12})`; const x = rand() * w; g.fillRect(x, 8 + rand() * 6, 40 + rand() * 200, 4 + rand() * 6); g.fillRect(x, 44 + rand() * 6, 40 + rand() * 200, 4 + rand() * 6); } }, 1);
  for (const s of [-1, 1]) { const m = new THREE.Mesh(new THREE.PlaneGeometry(420, 8).rotateX(-Math.PI / 2), layer(new THREE.MeshStandardMaterial({ map: tm, transparent: true, depthWrite: false, roughness: 0.9 }), 4)); m.position.set(560, 0.065, s * 3.6); scene.add(m); } }
// lights: runway edges, approach lights, PAPI
const lightM = new THREE.MeshBasicMaterial({ color: new THREE.Color(2, 1.9, 1.6) });
const edge = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.15, 0.2, 0.4, 8), lightM, 220); let ne = 0; const _o = new THREE.Object3D();
for (let x = 0; x <= 3000; x += 60) for (const s of [-1, 1]) { _o.position.set(x, 0.2, s * 23.5); _o.updateMatrix(); edge.setMatrixAt(ne++, _o.matrix); }
edge.count = ne; scene.add(edge);
const appr = new THREE.InstancedMesh(new THREE.BoxGeometry(0.4, 0.4, 0.4), lightM, 400); let na = 0;
const poleM = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.08, 0.08, 1, 6), new THREE.MeshStandardMaterial({ color: 0x9a7a2a }), 60); let np = 0;
for (let x = -30; x > -900; x -= 30) { const hgt = 0.5 + (-x) * 0.012; for (let k = -2; k <= 2; k++) { _o.position.set(x, hgt, k * 1.2); _o.scale.setScalar(1); _o.updateMatrix(); appr.setMatrixAt(na++, _o.matrix); }
  _o.position.set(x, hgt / 2, 0); _o.scale.set(1, hgt, 1); _o.updateMatrix(); poleM.setMatrixAt(np++, _o.matrix); _o.scale.setScalar(1); }
appr.count = na; poleM.count = np; scene.add(appr, poleM);
for (let k = 0; k < 4; k++) { const m = new THREE.MeshBasicMaterial({ color: k < 2 ? new THREE.Color(3, 2.9, 2.6) : new THREE.Color(3, 0.15, 0.1) });
  box(1.2, 0.8, 0.8, new THREE.MeshStandardMaterial({ color: 0x333333 }), 340, 0.4, -32 - k * 9); box(0.3, 0.3, 0.3, m, 340.6, 0.55, -32 - k * 9); }
// taxiway, terminal, tower, hangars, trees, hills
box(12, 0.5, 360, rwM, 1700, -0.21, 200); box(2200, 0.5, 20, rwM, 1500, -0.21, 380);
box(900, 4, 160, new THREE.MeshStandardMaterial({ color: 0x9da4a8, roughness: 0.8 }), 1500, 2, 520, scene, true);
{ const glass = canvasTex(256, 64, (g, w, h) => { g.fillStyle = '#29404f'; g.fillRect(0, 0, w, h); g.fillStyle = '#5d7f94'; for (let x = 0; x < w; x += 16) g.fillRect(x, 0, 10, h); }, 1); glass.repeat.set(40, 1);
  box(800, 18, 60, new THREE.MeshStandardMaterial({ map: glass, roughness: 0.2, metalness: 0.6 }), 1500, 11, 500, scene, true); }
const tower = new THREE.Group(); tower.position.set(2100, 0, 330); scene.add(tower);
{ const tm = new THREE.MeshStandardMaterial({ color: 0xd8d8d2, roughness: 0.7 });
  const a = new THREE.Mesh(new THREE.CylinderGeometry(3, 4, 45, 24), tm); a.position.y = 22.5; tower.add(a);
  const c = new THREE.Mesh(new THREE.CylinderGeometry(7, 5.5, 7, 12), new THREE.MeshStandardMaterial({ color: 0x2a3e4a, roughness: 0.1, metalness: 0.7 })); c.position.y = 48; tower.add(c);
  const r = new THREE.Mesh(new THREE.CylinderGeometry(7.6, 7.6, 1.2, 12), tm); r.position.y = 52; tower.add(r); }
for (let i = 0; i < 4; i++) box(70, 22, 60, new THREE.MeshStandardMaterial({ color: 0xb4b9bd, roughness: 0.6, metalness: 0.4 }), 400 + i * 120, 11, 470, scene, true);
{ const n = 1400, tr = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), new THREE.MeshStandardMaterial({ color: 0x3f5a2e, roughness: 1, flatShading: true }), n);
  for (let i = 0; i < n; i++) { let x, z; do { x = -2500 + rand() * 8000; z = (rand() < 0.5 ? -1 : 1) * (260 + rand() * 1500); } while (z > 300 && z < 700 && x > 0 && x < 2500);
    const s = 5 + rand() * 7; _o.position.set(x, s * 0.8, z); _o.scale.set(s, s * 1.3, s); _o.rotation.y = rand() * 6; _o.updateMatrix(); tr.setMatrixAt(i, _o.matrix); }
  tr.castShadow = false; scene.add(tr); }
for (let i = 0; i < 24; i++) { const a = i / 24 * Math.PI * 2, r = 9000 + rand() * 2000; const m = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0x7d8f86, roughness: 1 }));
  m.scale.set(1500 + rand() * 1500, 250 + rand() * 450, 1500 + rand() * 1000); m.position.set(1500 + Math.cos(a) * r, -20, Math.sin(a) * r); scene.add(m); }

// ---------- the airliner (local: +x forward, +y up, +z right) ----------
const groupMats = {};
const reg = (m, g) => { if (g) (groupMats[g] ||= []).push(m); return m; };
const paintM = reg(new THREE.MeshStandardMaterial({ color: 0xf3f5f7, roughness: 0.32, metalness: 0.15 }), 'paint');
const navyM = reg(new THREE.MeshStandardMaterial({ color: 0x1b3566, roughness: 0.35, metalness: 0.2, side: THREE.DoubleSide }), 'navy');
const wingM = reg(new THREE.MeshStandardMaterial({ color: 0xd9dde1, roughness: 0.4, metalness: 0.3, side: THREE.DoubleSide }), 'wing');
const flapM = reg(new THREE.MeshStandardMaterial({ color: 0xd9dde1, roughness: 0.4, metalness: 0.3, side: THREE.DoubleSide }), 'flap');
const slatM = reg(new THREE.MeshStandardMaterial({ color: 0xc9ced3, roughness: 0.35, metalness: 0.4, side: THREE.DoubleSide }), 'slat');
const spoilM = reg(new THREE.MeshStandardMaterial({ color: 0xd3d7db, roughness: 0.4, metalness: 0.3, side: THREE.DoubleSide }), 'spoil');
const metalM = new THREE.MeshStandardMaterial({ color: 0xa9b0b6, roughness: 0.3, metalness: 0.9 });
const darkM = new THREE.MeshStandardMaterial({ color: 0x1a1c1f, roughness: 0.6, metalness: 0.3, side: THREE.DoubleSide });
const tyreM = new THREE.MeshStandardMaterial({ color: 0x151515, roughness: 0.9 });
const brakeM = reg(new THREE.MeshStandardMaterial({ color: 0x3a3330, roughness: 0.6, metalness: 0.6, emissive: 0x000000 }), 'brake');
const gearM = reg(new THREE.MeshStandardMaterial({ color: 0xc8ccd0, roughness: 0.35, metalness: 0.8 }), 'gear');
function mesh(geo, m, parent, cast = true) { const o = new THREE.Mesh(geo, m); o.castShadow = cast; o.receiveShadow = true; parent.add(o); return o; }

const pivot = new THREE.Group(); scene.add(pivot);       // at the main-wheel contact point; pitch about it
const XMG = -1.5, G = 4.0;
const plane = new THREE.Group(); plane.position.set(-XMG, G, 0); pivot.add(plane);

// fuselage: lathe along x, tail upswept, livery + windows painted in the shader from local position
const R = 1.98;
const fr = x => x > 12.5 ? R * Math.pow(Math.max(0, 1 - ((x - 12.5) / 6) ** 2.2), 0.5) : x < -8 ? R * Math.max(0.12, 1 - Math.pow((-8 - x) / 11.2, 1.5)) : R;
const fuseGeo = (() => {
  const pts = []; for (let i = 0; i <= 160; i++) { const x = -19.2 + 37.9 * i / 160; pts.push(new THREE.Vector2(Math.max(1e-4, fr(x)), x)); }
  const g = new THREE.LatheGeometry(pts, 72).rotateZ(-Math.PI / 2); const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i); if (x < -8) p.setY(i, p.getY(i) + 0.16 * (-8 - x)); if (x > 12.5) p.setY(i, p.getY(i) - 0.04 * (x - 12.5) ** 1.5); }
  g.computeVertexNormals(); return g; })();
const fuseM = reg(new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.3, metalness: 0.15 }), 'paint');
fuseM.onBeforeCompile = s => {
  s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vL;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvL = position;');
  s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vL;').replace('#include <color_fragment>', `#include <color_fragment>
    { float x = vL.x, y = vL.y - (x < -8. ? 0.16*(-8.-x) : 0.), z = abs(vL.z);
      vec3 c = vec3(0.96,0.97,0.98);
      c = mix(c, vec3(0.70,0.74,0.78), smoothstep(-0.95,-1.05, y));                                   // grey belly
      float band = smoothstep(-0.42,-0.38, y) * (1.-smoothstep(-0.16,-0.12, y)) * step(x, 15.5);           // navy cheatline
      c = mix(c, vec3(0.10,0.2,0.4), band);
      float wx = fract((x + 13.0) / 0.53); float win = smoothstep(0.28,0.33,wx)*(1.-smoothstep(0.62,0.67,wx)) * smoothstep(0.28,0.33,y)*(1.-smoothstep(0.66,0.71,y)) * step(-12.5,x)*step(x,11.5) * step(0.6,z);
      for (int k=0;k<3;k++){ float dx = float(k==0? 10.2 : k==1? -0.2 : -11.6); win *= 1. - smoothstep(0.55,0.45,abs(x-dx))*0.; }
      float door = (1.-smoothstep(0.02,0.04,abs(abs(x-11.0)-0.45)))*step(-1.0,y)*step(y,1.0) + (1.-smoothstep(0.02,0.04,abs(abs(x+12.2)-0.45)))*step(-1.0,y)*step(y,1.0);
      c = mix(c, vec3(0.05,0.07,0.1), win); c = mix(c, vec3(0.55,0.58,0.62), clamp(door,0.,1.)*step(0.6,z));
      float ck = step(15.0,x)*step(x,16.9)*step(0.30,y)*step(y, 0.98 - (x-15.)*0.33)*step(0.35,z);       // cockpit windows
      c = mix(c, vec3(0.03,0.05,0.08), ck);
      diffuseColor.rgb = c; }`); };
mesh(fuseGeo, fuseM, plane);

// loft: stations {le, cd (chord dir), up (thickness dir), c (chord), th} -> surface between chord fractions u0..u1
const foilY = (u, th) => { const tk = 5 * th * (0.2969 * Math.sqrt(u) - 0.126 * u - 0.3516 * u * u + 0.2843 * u ** 3 - 0.1036 * u ** 4); const cb = 0.025 * 4 * u * (1 - u); return [cb + tk, cb - tk]; };
function loft(stations, u0, u1, nu = 18, offUp = 0) {
  const us = Array.from({ length: nu + 1 }, (_, i) => { const a = i / nu; return u0 + (u1 - u0) * (0.5 - 0.5 * Math.cos(Math.PI * a)); });
  const ring = st => { const pts = []; for (const u of us) { const [yu] = foilY(u, st.th); pts.push(st.le.clone().addScaledVector(st.cd, u * st.c).addScaledVector(st.up, (yu + offUp) * st.c)); }
    for (let i = us.length - 1; i >= 0; i--) { const [, yl] = foilY(us[i], st.th); pts.push(st.le.clone().addScaledVector(st.cd, us[i] * st.c).addScaledVector(st.up, yl * st.c)); } return pts; };
  const rings = stations.map(ring), n = rings[0].length, pos = [], idx = [];
  rings.forEach(r => r.forEach(p => pos.push(p.x, p.y, p.z)));
  for (let j = 0; j < rings.length - 1; j++) for (let i = 0; i < n; i++) { const a = j * n + i, b = j * n + (i + 1) % n, c = (j + 1) * n + i, d = (j + 1) * n + (i + 1) % n; idx.push(a, b, d, a, d, c); }
  for (const j of [0, rings.length - 1]) { const ci = pos.length / 3; const cen = rings[j].reduce((s, p) => s.add(p), V3(0, 0, 0)).multiplyScalar(1 / n); pos.push(cen.x, cen.y, cen.z);
    for (let i = 0; i < n; i++) idx.push(ci, j * n + i, j * n + (i + 1) % n); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
// wing planform
const Z0 = 1.6, SPAN = 16.2, SWEEP = 25 * DEG, DIH = 5 * DEG;
const wingSt = (s, side) => { const z = Z0 + SPAN * s; return { le: V3(3.6 - (z - Z0) * Math.tan(SWEEP), -1.25 + (z - Z0) * Math.tan(DIH), side * z), cd: V3(-1, 0, 0), up: V3(0, 1, 0), c: lerp(6.6, 1.6, s), th: lerp(0.13, 0.1, s) }; };
const stns = (s0, s1, side, n = 6) => Array.from({ length: n + 1 }, (_, i) => wingSt(lerp(s0, s1, i / n), side));
const wings = [];
for (const side of [1, -1]) {
  const w = { side, flaps: [], slats: [], spoilers: [] }; wings.push(w);
  mesh(loft(stns(0, 1, side, 10), 0.12, 0.72), wingM, plane);
  mesh(loft(stns(0.62, 1, side, 5), 0.72, 1.0), wingM, plane);
  mesh(loft(stns(0, 0.16, side, 2), 0, 0.12), wingM, plane);
  // winglet
  { const tip = wingSt(1, side); const st = k => ({ le: tip.le.clone().add(V3(-k * 1.4, k * 2.2, side * k * 0.4)), cd: V3(-1, 0, 0), up: V3(0, 0, side), c: lerp(1.6, 0.7, k), th: 0.08 });
    mesh(loft([st(0), st(0.5), st(1)], 0, 1, 10), navyM, plane); }
  const mk = (s0, s1, u0, u1, m, hingeU, hingeUp) => { const geo = loft(stns(s0, s1, side, 4), u0, u1, 12); const o = mesh(geo, m, plane); o.matrixAutoUpdate = false;
    const a = wingSt(s0, side), b = wingSt(s1, side), pt = st => { const [yu, yl] = foilY(hingeU, st.th); return st.le.clone().addScaledVector(st.cd, hingeU * st.c).addScaledVector(st.up, (hingeUp ? yu : yl) * st.c); };
    const pa = pt(a), pb = pt(b); o.userData = { p: pa, axis: pb.clone().sub(pa).normalize(), chord: (a.c + b.c) / 2 }; return o; };
  w.flaps.push(mk(0.0, 0.3, 0.72, 1.0, flapM, 0.72, false), mk(0.3, 0.62, 0.72, 1.0, flapM, 0.72, false));
  w.slats.push(mk(0.16, 0.58, 0, 0.12, slatM, 0.12, true), mk(0.58, 1.0, 0, 0.12, slatM, 0.12, true));
  for (let k = 0; k < 4; k++) { const s0 = 0.17 + k * 0.105; const geo = (() => { const pos = [], idx = []; const n = 6;
      for (let j = 0; j <= 1; j++) { const st = wingSt(s0 + j * 0.1, side); for (let i = 0; i <= n; i++) { const u = 0.5 + 0.21 * i / n; const [yu] = foilY(u, st.th); const p = st.le.clone().addScaledVector(st.cd, u * st.c).addScaledVector(st.up, yu * st.c + 0.03); pos.push(p.x, p.y, p.z); } }
      for (let i = 0; i < n; i++) idx.push(i, i + 1, n + 2 + i, i, n + 2 + i, n + 1 + i);
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g; })();
    const o = mesh(geo, spoilM, plane); o.matrixAutoUpdate = false; const a = wingSt(s0, side), b = wingSt(s0 + 0.1, side);
    const hp = st => { const [yu] = foilY(0.5, st.th); return st.le.clone().addScaledVector(st.cd, 0.5 * st.c).addScaledVector(st.up, yu * st.c + 0.03); };
    const pa = hp(a), pb = hp(b); o.userData = { p: pa, axis: pb.clone().sub(pa).normalize() }; w.spoilers.push(o); }
}
// wing-to-body fairing
{ const f = mesh(new THREE.SphereGeometry(1, 32, 16), paintM, plane); f.scale.set(7.5, 1.1, 2.1); f.position.set(0.3, -1.45, 0); }
// tail: fin + stabilisers
{ const finSt = k => ({ le: V3(-11.6 - k * 6.4 * Math.tan(36 * DEG), 1.5 + k * 6.6, 0), cd: V3(-1, 0, 0), up: V3(0, 0, 1), c: lerp(6.0, 2.0, k), th: 0.11 });
  mesh(loft([0, 0.25, 0.5, 0.75, 1].map(finSt), 0, 1, 16), navyM, plane);
  for (const side of [1, -1]) { const st = k => ({ le: V3(-14.0 - k * 6 * Math.tan(30 * DEG), 0.75 + k * 6 * Math.tan(6 * DEG), side * (0.6 + k * 5.8)), cd: V3(-1, 0, 0), up: V3(0, 1, 0), c: lerp(3.8, 1.4, k), th: 0.1 });
    mesh(loft([0, 0.33, 0.66, 1].map(st), 0, 1, 14), wingM, plane); } }
// engines (generic high-bypass turbofans) with translating-cowl thrust reversers
const engines = [];
for (const side of [1, -1]) {
  const e = new THREE.Group(); e.position.set(3.4, -2.35, side * 5.9); plane.add(e);
  const prof = (x0, x1, rf, n = 30) => Array.from({ length: n + 1 }, (_, i) => { const x = lerp(x0, x1, i / n); return new THREE.Vector2(rf(x), x); });
  const outer = x => 1.1 - 0.06 * Math.pow((x - 1.4) / 1.6, 2) - (x < -0.9 ? 0.07 * (-0.9 - x) : 0);
  const lip = new THREE.LatheGeometry([...prof(-0.9, 2.3, outer), new THREE.Vector2(0.98, 2.35), new THREE.Vector2(0.9, 2.2), new THREE.Vector2(0.9, 1.2)], 48).rotateZ(-Math.PI / 2);
  mesh(lip, navyM, e);
  mesh(new THREE.TorusGeometry(1.02, 0.07, 12, 48).rotateY(Math.PI / 2).translate(2.3, 0, 0), metalM, e);
  const cowl = new THREE.Group(); e.add(cowl);
  mesh(new THREE.LatheGeometry(prof(-2.2, -0.9, outer), 48).rotateZ(-Math.PI / 2), navyM, cowl);
  const casc = canvasTex(128, 32, (g, w, h) => { g.fillStyle = '#2a2c30'; g.fillRect(0, 0, w, h); g.fillStyle = '#0a0a0c'; for (let x = 2; x < w; x += 8) g.fillRect(x, 3, 5, h - 6); }, 1); casc.repeat.set(10, 1);
  const cascade = mesh(new THREE.CylinderGeometry(1.0, 1.0, 1.0, 48, 1, true).rotateZ(Math.PI / 2).translate(-1.4, 0, 0), new THREE.MeshStandardMaterial({ map: casc, roughness: 0.7, metalness: 0.5, side: THREE.DoubleSide }), e);
  mesh(new THREE.LatheGeometry(prof(-3.4, -1.9, x => 0.62 - 0.12 * (-1.9 - x)), 32).rotateZ(-Math.PI / 2), metalM, e);       // core nozzle
  mesh(new THREE.ConeGeometry(0.35, 0.9, 24).rotateZ(Math.PI / 2).translate(-3.8, 0, 0), metalM, e);
  mesh(new THREE.CircleGeometry(0.92, 32).rotateY(Math.PI / 2).translate(1.5, 0, 0), darkM, e, false);
  const fan = new THREE.Group(); fan.position.x = 1.55; e.add(fan);
  mesh(new THREE.ConeGeometry(0.3, 0.6, 24).rotateZ(-Math.PI / 2).translate(0.3, 0, 0), new THREE.MeshStandardMaterial({ color: 0xe8e8e8, roughness: 0.3, metalness: 0.6 }), fan);
  for (let i = 0; i < 22; i++) { const b = new THREE.Group(); b.rotation.x = i / 22 * Math.PI * 2; fan.add(b); const bl = mesh(new THREE.BoxGeometry(0.03, 0.62, 0.2).translate(0, 0.58, 0), metalM, b, false); bl.rotation.y = 0.6; }
  // pylon
  mesh(new THREE.BoxGeometry(3.6, 1.2, 0.35).translate(-0.6, 0.95, 0), paintM, e);
  engines.push({ e, cowl, fan, cascade, side });
}
// landing gear
const mains = [];
function wheelSet(parent, r, w, n, gap) { const ws = new THREE.Group(); parent.add(ws); const out = [];
  for (const s of (n === 2 ? [-1, 1] : [0])) { const wg = new THREE.Group(); wg.position.z = s * gap; ws.add(wg);
    mesh(new THREE.TorusGeometry(r - w * 0.42, w * 0.46, 16, 40), tyreM, wg).scale.z = 1.0;
    mesh(new THREE.CylinderGeometry(r - w * 0.55, r - w * 0.55, w * 0.9, 32).rotateX(Math.PI / 2), gearM, wg);
    const br = mesh(new THREE.CylinderGeometry(r * 0.48, r * 0.48, w * 0.95, 24).rotateX(Math.PI / 2), brakeM, wg); br.position.z = -s * 0.02; out.push(wg); }
  return out; }
for (const side of [1, -1]) {
  const g = new THREE.Group(); g.position.set(XMG, -1.3, side * 3.6); plane.add(g);
  mesh(new THREE.CylinderGeometry(0.14, 0.17, 2.2, 16).translate(0, -1.1, 0), gearM, g);
  mesh(new THREE.CylinderGeometry(0.08, 0.08, 1.0, 12).rotateX(Math.PI / 2).translate(0, -2.1, 0), gearM, g);
  const axle = new THREE.Group(); axle.position.set(0, -2.1, 0); g.add(axle);
  const wheels = wheelSet(axle, 0.6, 0.38, 2, 0.45);
  mesh(new THREE.BoxGeometry(0.1, 1.6, 0.8).translate(0, -0.9, side * 0.3), paintM, g);  // gear door
  mains.push({ g, wheels, side, axle });
}
const nose = new THREE.Group(); nose.position.set(13.2, -1.5, 0); plane.add(nose);
mesh(new THREE.CylinderGeometry(0.11, 0.13, 1.8, 16).translate(0, -0.9, 0), gearM, nose);
const noseAxle = new THREE.Group(); noseAxle.position.y = -2.12; nose.add(noseAxle);
const noseWheels = wheelSet(noseAxle, 0.38, 0.26, 2, 0.24);
const noseLight = mesh(new THREE.SphereGeometry(0.08, 12, 8), new THREE.MeshBasicMaterial({ color: new THREE.Color(4, 4, 3.6) }), nose, false); noseLight.position.set(0.25, -0.6, 0);
// nav + landing lights
const navR = mesh(new THREE.SphereGeometry(0.12, 12, 8), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.2, 3, 0.4) }), plane, false); navR.position.copy(wingSt(1, 1).le).add(V3(-0.4, 0.1, 0.1));
const navL = mesh(new THREE.SphereGeometry(0.12, 12, 8), new THREE.MeshBasicMaterial({ color: new THREE.Color(3, 0.2, 0.2) }), plane, false); navL.position.copy(wingSt(1, -1).le).add(V3(-0.4, 0.1, -0.1));
const beacon = mesh(new THREE.SphereGeometry(0.14, 12, 8), new THREE.MeshBasicMaterial({ color: new THREE.Color(4, 0.3, 0.2) }), plane, false); beacon.position.set(1, 2.05, 0);

// ---------- effects ----------
// ILS glide slope beam: from the glide-slope antenna up the 3° path
const beamM = new THREE.MeshBasicMaterial({ color: new THREE.Color(0.3, 1.0, 1.6), transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false });
const beam = new THREE.Mesh(new THREE.ConeGeometry(6, 3000, 32, 1, true).translate(0, -1500, 0), beamM);
beam.position.set(S_TD - 60, 0.5, 0); beam.rotation.z = -(90 + 3) * DEG; scene.add(beam);
const dashM = new THREE.MeshBasicMaterial({ color: new THREE.Color(0.35, 1.2, 1.6), transparent: true, opacity: 0, fog: false });
const dashes = new THREE.InstancedMesh(new THREE.BoxGeometry(12, 0.3, 0.3), dashM, 100);
for (let i = 0; i < 100; i++) { const d = 20 + i * 30; _o.position.set(S_TD - 60 - d * Math.cos(3 * DEG), 0.5 + d * Math.sin(3 * DEG), 0); _o.rotation.set(0, 0, -3 * DEG); _o.updateMatrix(); dashes.setMatrixAt(i, _o.matrix); }
scene.add(dashes);
// tyre smoke at touchdown (world space)
const NS = 260, smokeM = new THREE.MeshStandardMaterial({ color: 0xd8d8d8, roughness: 1, transparent: true, opacity: 0.5, depthWrite: false });
const smoke = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 2), smokeM, NS); smoke.frustumCulled = false; scene.add(smoke);
const smokeS = Array.from({ length: NS }, () => ({ side: rand() < 0.5 ? 1 : -1, w: rand() < 0.5 ? -0.45 : 0.45, dl: rand() * 0.7, vx: -2 - rand() * 6, vy: 0.4 + rand() * 1.5, vz: (rand() - 0.5) * 2, s: 0.3 + rand() * 0.6 }));
// reverser air (plane-local)
const NA = 360, airM = new THREE.MeshBasicMaterial({ color: 0xe9f4ff, transparent: true, opacity: 0.35, depthWrite: false, blending: THREE.AdditiveBlending });
const air = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 8, 6), airM, NA); air.frustumCulled = false; plane.add(air);
const airS = Array.from({ length: NA }, () => ({ e: Math.floor(rand() * 2), a: rand() * Math.PI * 2, ph: rand(), sp: 0.7 + rand() * 0.6 }));
// arrows
const arrowGeo = (len, r) => { const a = new THREE.CylinderGeometry(r, r, len * 0.7, 16).translate(0, len * 0.35, 0).toNonIndexed(), b = new THREE.ConeGeometry(r * 2.4, len * 0.3, 20).translate(0, len * 0.85, 0).toNonIndexed();
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([...a.attributes.position.array, ...b.attributes.position.array], 3)); g.computeVertexNormals(); return g; };
const arrM = c => new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: 0, depthWrite: false, toneMapped: false });
const liftM = arrM(new THREE.Color(0.3, 0.95, 1.6)), wtM = arrM(new THREE.Color(1.7, 0.35, 0.2)), fwdM = arrM(new THREE.Color(1.6, 1.6, 1.7));
const liftA = [1, -1].map(s => { const a = new THREE.Mesh(arrowGeo(1, 0.22), liftM); a.position.set(-1.2, 0.2, s * 9); a.renderOrder = 9; plane.add(a); return a; });
const wtA = new THREE.Mesh(arrowGeo(1, 0.28), wtM); wtA.rotation.z = Math.PI; wtA.position.set(XMG, 7.5, 0); wtA.renderOrder = 9; plane.add(wtA);
const fwdA = []; for (const e of engines) for (const s of [1, -1]) { const a = new THREE.Mesh(arrowGeo(3.2, 0.12), fwdM); a.rotation.z = -Math.PI / 2 + 0.0; a.rotation.y = s * 0.5 * e.side;
  a.position.set(e.e.position.x - 1.2, e.e.position.y + (s > 0 ? 1.4 : -1.4) * 0, e.e.position.z + e.side * 1.6); a.renderOrder = 9; plane.add(a); fwdA.push(a); }

// ---------- labels / badges / gauge ----------
const ui = document.getElementById('ui'), fadeEl = document.getElementById('fade');
const gauge = document.getElementById('gauge'), gaugeV = gauge.querySelector('.v'), gaugeS = gauge.querySelector('small');
const labels = [], badges = [];
function label(text, anchorObj, t0, t1, color = '', lift = 170, dx = 0) {
  const el = document.createElement('div'); el.className = 'lab ' + color;
  el.innerHTML = `<div class="box">${text}</div><div class="stem"></div><div class="dot"></div>`;
  ui.appendChild(el); labels.push({ el, anchorObj, t0, t1, lift, dx });
}
function badge(html, t0, t1, y = 150) { const el = document.createElement('div'); el.className = 'badge'; el.innerHTML = html; ui.appendChild(el); badges.push({ el, t0, t1, y }); }
const _v = new THREE.Vector3();
function updateUI(t) {
  for (const l of labels) {
    const a = win(t, l.t0, l.t1, 0.25);
    if (a <= 0) { l.el.style.display = 'none'; continue; }
    l.anchorObj.getWorldPosition(_v); _v.project(camera);
    const x = (_v.x * 0.5 + 0.5) * W, y = (-_v.y * 0.5 + 0.5) * H;
    const pop = 0.6 + 0.4 * smooth((t - l.t0) / 0.18) + 0.08 * Math.sin(clamp((t - l.t0) / 0.3) * Math.PI);
    l.el.style.display = 'block'; l.el.style.opacity = a;
    const bw = l.el.firstChild.offsetWidth, below = l.lift < 0;
    const boxY = clamp(y - l.lift, 340, 1100), bx = clamp(x + l.dx - bw / 2, 30, W - 30 - bw);
    l.el.style.left = bx + 'px'; l.el.style.top = (boxY - 70) + 'px'; l.el.style.transform = `scale(${pop})`;
    if (!below) { const stem = Math.max(0, y - boxY - 70);
      l.el.children[1].style.cssText = `top:70px;height:${stem}px;left:${x - bx}px`; l.el.children[2].style.cssText = `top:${70 + stem - 11}px;left:${x - bx}px`;
      l.el.children[1].style.display = l.el.children[2].style.display = y > boxY ? 'block' : 'none'; }
    else { const stem = Math.max(0, boxY - 70 - y);
      l.el.children[1].style.cssText = `top:${-stem}px;height:${stem}px;left:${x - bx}px`; l.el.children[2].style.cssText = `top:${-stem - 11}px;left:${x - bx}px`;
      l.el.children[1].style.display = l.el.children[2].style.display = y < boxY - 70 ? 'block' : 'none'; }
  }
  for (const b of badges) {
    const a = win(t, b.t0, b.t1, 0.25);
    b.el.style.display = a > 0 ? 'block' : 'none'; b.el.style.opacity = a; b.el.style.top = b.y + 'px';
    b.el.style.transform = `translateX(-50%) scale(${0.5 + 0.5 * smooth((t - b.t0) / 0.2) + 0.1 * Math.sin(clamp((t - b.t0) / 0.35) * Math.PI)})`;
  }
  fadeEl.style.opacity = ramp(t, END - 0.6, END);
}
const A = (x, y, z) => { const o = new THREE.Object3D(); o.position.set(x, y, z); plane.add(o); return o; };
const flapA = A(-3.2, -1.0, 6.5), slatA = A(2.0, -0.6, 11.0), gearA = A(XMG, -3.0, 3.6), noseA = A(17.5, 0.4, 0), wheelA = A(XMG, -3.4, 4.0), spoilA = A(-1.2, -0.3, 8.0);
const revA = A(2.0, -2.35, 7.6), brakeA = A(XMG, -3.4, 4.1);
const tdzA = new THREE.Object3D(); tdzA.position.set(S_TD - 60, 0.5, 0); scene.add(tdzA);
const beamA = new THREE.Object3D(); scene.add(beamA);
badge('<span class="st">THIS AIRLINER WEIGHS</span>60 TONS', Wt(0, 'sixty'), E(0) + 0.1);
badge('<span class="st">GLIDE SLOPE</span>3°', Wt(1, 'three'), E(1) + 0.1);
label('RADIO BEAM', beamA, Wt(1, 'radio'), E(1), 'blue', 200);
label('FLAPS', flapA, T.flaps, E(2), '', -220);
label('SLATS', slatA, T.slats, E(2), 'blue', 220);
label('LANDING GEAR', gearA, Wt(3, 'landing'), E(3), '', -220);
badge('FLARE<small>NOSE UP</small>', Wt(4, 'flare,'), E(4), 150);
label('MAIN WHEELS', wheelA, Wt(5, 'main'), Wt(5, 'standing') + 0.2, '', 260);
badge('<span class="st">TYRES SPIN UP</span>0 → 250<small>KM/H IN AN INSTANT</small>', Wt(5, 'standing'), E(5), 150);
label('SPOILERS', spoilA, T.spoil, E(6), '', 260);
label('THRUST REVERSER', revA, T.rev, E(7), '', 260);
badge('<span class="st">CARBON BRAKES</span>HUNDREDS<small>OF DEGREES</small>', Wt(8, 'hundreds'), E(8) + 0.1, 150);
badge('<span class="st">RUNWAY USED</span>≈1.5 KM', Wt(9, 'one'), E(9) + 0.1, 150);
const recap = [['GLIDE', Wt(10, 'glide,')], ['FLARE', Wt(10, 'flare,')], ['TOUCH DOWN', Wt(10, 'touch')], ['STOP', Wt(10, 'stop.')]];
recap.forEach(([w, t0], i) => badge(w, t0, i < 3 ? recap[i + 1][1] - 0.05 : E(10) + 1.5, 150));

// ---------- camera ----------
const _P = new THREE.Vector3(), _a = new THREE.Vector3();
const worldOf = (obj, x, y, z, out) => out.set(x, y, z).applyMatrix4(obj.matrixWorld);
function setCam(t) {
  const k = shotOf(t), P = _P.setFromMatrixPosition(plane.matrixWorld);
  let pos, tgt, fov = 42; const rel = (x, y, z) => V3(P.x + x, P.y + y, P.z + z);
  if (k === 0) { const u = t / CUTS[0]; pos = rel(lerp(-52, -44, u), lerp(10, 8, u), lerp(-26, -20, u)); tgt = rel(14, -5, 2); fov = 44; }
  else if (k === 1) { const u = ramp(t, CUTS[0], CUTS[1]); pos = rel(lerp(-62, -54, u), lerp(24, 20, u), lerp(-16, -12, u)); tgt = V3(S_TD - 60, 0, 0).lerp(P, 0.8); fov = 46; beamA.position.copy(P).lerp(V3(S_TD - 60, 0, 0), 0.35); }
  else if (k === 2) { const u = ramp(t, CUTS[1], CUTS[2]); pos = rel(lerp(-15, -18, u), lerp(11, 9.5, u), lerp(27, 28, u)); tgt = rel(-1.0, -1.2, 8.5); fov = 40; }
  else if (k === 3) { const u = ramp(t, CUTS[2], CUTS[3]); pos = rel(lerp(-17, -14, u), -12, lerp(17, 15, u)); tgt = rel(0.5, -2.4, 1.5); fov = 42; }
  else if (k === 4) { pos = V3(S_TD + 70, 2.2, 58); tgt = rel(0, -0.5, 0); fov = 15; }
  else if (k === 5) { if (t < T.td + 2.4) { pos = V3(S_TD + 18, 1.0, 19); tgt = worldOf(plane, XMG, -3.2, 3.6, V3()); fov = 30; }
    else { const u = ramp(t, T.td + 2.4, CUTS[5]); pos = rel(lerp(-16, -13, u), lerp(-0.8, -1.2, u), lerp(26, 24, u)); tgt = rel(3, -3, 2); fov = 40; } }
  else if (k === 6) { const u = ramp(t, CUTS[5], CUTS[6]); pos = rel(lerp(-15, -12, u), lerp(8.5, 7, u), lerp(17, 15, u)); tgt = rel(-1.5, -0.6, 8.5); fov = 42; }
  else if (k === 7) { const u = ramp(t, CUTS[6], CUTS[7]); pos = rel(lerp(-8, -6, u), -0.6, lerp(15.5, 14, u)); tgt = rel(0.8, -2.4, 6.4); fov = 40; }
  else if (k === 8) { const u = ramp(t, CUTS[7], CUTS[8]); pos = rel(XMG - lerp(8, 6.5, u), -3.2, 1.0); tgt = rel(XMG, -3.4, 3.7); fov = 40; }
  else if (k === 9) { pos = V3(S_TD + 1150, 38, -210); tgt = rel(0, 0, 0); fov = 26; }
  else { const u = ramp(t, CUTS[9], END); pos = rel(lerp(-40, -48, u), lerp(6, 9, u), lerp(-24, -30, u)); tgt = rel(18, 0, 0); fov = 42; }
  camera.position.copy(pos); camera.position.y += Math.sin(t * 0.9) * 0.05; camera.lookAt(tgt); camera.fov = fov; camera.updateProjectionMatrix();
  if (window.CAM) { const c = window.CAM; camera.position.set(c[0] + (c[7] ? P.x : 0), c[1] + (c[7] ? P.y : 0), c[2]); camera.fov = c[6] || 42; camera.updateProjectionMatrix(); camera.lookAt(c[3] + (c[7] ? P.x : 0), c[4] + (c[7] ? P.y : 0), c[5]); }
}

// ---------- frame ----------
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _t1 = new THREE.Matrix4(), _t2 = new THREE.Matrix4();
function hinge(o, ang, shift) { const { p, axis } = o.userData; _q.setFromAxisAngle(axis, ang);
  o.matrix.makeTranslation(p.x + shift.x, p.y + shift.y, p.z + shift.z).multiply(_m.makeRotationFromQuaternion(_q)).multiply(_t1.makeTranslation(-p.x, -p.y, -p.z)); o.matrixWorldNeedsUpdate = true; }
window.renderAt = function (t) {
  const s = tabAt('s', t), v = tabAt('v', t), h = heightAt(t), pitch = pitchAt(t), tau = tauAt(t);
  pivot.position.set(s, h + 0.05, 0); pivot.rotation.z = pitch;
  // config
  const fl = ramp(t, T.flaps, T.flaps + 2.4), sl = ramp(t, T.slats, T.slats + 1.6), gr = ramp(t, T.gear, T.gear + 2.6), sp = ramp(t, T.spoil, T.spoil + 0.5) * (1 - ramp(t, L(9) + 2, L(9) + 4)), rv = ramp(t, T.rev, T.rev + 1.2) * (1 - ramp(t, T.stow, T.stow + 1.5));
  for (const w of wings) {
    for (const f of w.flaps) hinge(f, -w.side * 30 * DEG * fl, V3(-1.1 * fl, -0.25 * fl, 0));
    for (const f of w.slats) hinge(f, w.side * 22 * DEG * sl, V3(0.45 * sl, -0.3 * sl, 0));
    for (const f of w.spoilers) hinge(f, w.side * 48 * DEG * sp, V3(0, 0, 0));
  }
  for (const m of mains) m.g.rotation.x = m.side * (1 - gr) * Math.PI / 2 * 0.98;
  nose.rotation.z = (1 - gr) * Math.PI / 2 * 0.97;
  // after touchdown the struts compress a little
  const comp = t > T.td ? 0.12 * Math.exp(-Math.max(0, tau - tauTD) * 2) * Math.sin(Math.max(0, tau - tauTD) * 9) + 0.06 : 0;
  for (const m of mains) { m.axle.position.y = -2.1 + comp; for (const w of m.wheels) w.rotation.z = -tabAt('spin', t); }
  for (const w of noseWheels) w.rotation.z = -tabAt('nspin', t);
  for (const e of engines) { e.cowl.position.x = -0.85 * rv; e.fan.rotation.x = tau * (30 + 20 * rv); e.cascade.visible = rv > 0.02; }
  // brakes glow
  const bk = ramp(t, T.brake, T.brake + 3.0) * (1 - 0.4 * ramp(t, E(9), END));
  for (const m of groupMats.brake) { m.emissive.setRGB(1.0, 0.28, 0.05); m.emissiveIntensity = 3.2 * bk; }
  // highlights
  const hl = (a, b) => win(t, a, b, 0.3) * (0.7 + 0.3 * Math.sin(t * 8));
  for (const m of groupMats.flap) { m.emissive.set(0xffb21a); m.emissiveIntensity = 0.45 * hl(T.flaps, E(2)); }
  for (const m of groupMats.slat) { m.emissive.set(0x2f8cff); m.emissiveIntensity = 0.55 * hl(T.slats, E(2)); }
  for (const m of groupMats.spoil) { m.emissive.set(0xffb21a); m.emissiveIntensity = 0.5 * hl(T.spoil, E(6)); }
  for (const m of groupMats.gear) { m.emissive.set(0xffb21a); m.emissiveIntensity = 0.35 * hl(Wt(3, 'landing'), E(3)); }
  // ILS beam
  const bo = win(t, Wt(1, 'slope,') - 0.6, E(1) + 0.2, 0.5); beamM.opacity = 0.07 * bo; dashM.opacity = 0.9 * bo;
  // smoke
  const st = tau - tauTD;
  for (let i = 0; i < NS; i++) { const p = smokeS[i], b = p.dl * 0.6, a = st - b;
    if (a <= 0 || a > 6) { _o.scale.setScalar(0); }
    else { _o.position.set(S_TD + XMG + V_APP * 0.97 * b + p.vx * a * 0.4 + 0.5, 0.4 + p.vy * a * 0.5, p.side * 3.6 + p.w + p.vz * a * 0.6); _o.scale.setScalar(p.s * (0.6 + a * 1.6)); }
    _o.updateMatrix(); smoke.setMatrixAt(i, _o.matrix); }
  smoke.instanceMatrix.needsUpdate = true; smokeM.opacity = 0.7 * (1 - clamp(st / 6));
  // reverser air
  for (let i = 0; i < NA; i++) { const p = airS[i], e = engines[p.e]; const age = ((tau * p.sp + p.ph) % 1);
    if (rv < 0.3) { _o.scale.setScalar(0); }
    else { const r = 1.15 + age * 3.5, fwd = age * 7; _o.position.set(e.e.position.x - 1.4 + fwd, e.e.position.y + Math.sin(p.a) * r * 0.8, e.e.position.z + Math.cos(p.a) * r * 0.8 + e.side * age * 2);
      _o.scale.set(0.9 + age * 1.5, 0.12 + age * 0.3, 0.12 + age * 0.3); }
    _o.rotation.set(0, 0, 0); _o.updateMatrix(); air.setMatrixAt(i, _o.matrix); }
  air.instanceMatrix.needsUpdate = true; airM.opacity = 0.28 * rv * (shotOf(t) === 8 ? 0.25 : 1);
  // arrows
  const la = win(t, T.spoil - 0.6, E(6) + 0.2, 0.3), lift = lerp(5, 1.4, ramp(t, T.spoil, T.spoil + 0.6));
  liftM.opacity = 0.95 * la; for (const a of liftA) a.scale.set(1, lift, 1);
  wtM.opacity = 0.95 * win(t, Wt(6, 'weight'), E(6) + 0.2, 0.3); wtA.scale.set(1, lerp(1.5, 3.4, ramp(t, Wt(6, 'weight'), Wt(6, 'weight') + 0.8)), 1);
  fwdM.opacity = 0.9 * win(t, Wt(7, 'forward'), E(7) + 0.2, 0.3);
  // gauge
  gaugeV.textContent = Math.round(v * 3.6) + ' km/h';
  gaugeS.textContent = t < T.td - 0.05 ? `ALTITUDE ${Math.round(h)} m` : '';
  gauge.style.opacity = 1 - ramp(t, E(10), E(10) + 0.6);
  // lights
  beacon.visible = Math.sin(t * 7) > 0.6;
  pivot.updateMatrixWorld(true);
  setCam(t);
  const P = _P.setFromMatrixPosition(plane.matrixWorld);
  sunL.target.position.copy(P); sunL.position.copy(P).addScaledVector(sunDir, 150);
  composer.render();
  updateUI(t);
};
window.END = END;
window.__s = { scene, ground, rw, pivot, plane, camera, T, tab, tabAt, heightAt, S_TD };
window.renderAt(0);
window.ready = true;
