// How a submarine stays underwater: a generic (no specific class) nuclear attack-type submarine in a cut-open ocean.
// Two looks: "diorama" (a cross-section of the sea seen from the side, sub cut open) and "immersive" (camera underwater).
// Deterministic: window.renderAt(seconds). Cues come from timing.json (narration word times).
import * as THREE from 'three';
import { Water } from 'three/addons/objects/Water.js';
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
let rng = 777; const rand = () => ((rng = (rng * 16807) % 2147483647) - 1) / 2147483646;
function keys(t, ks) { // [[t, v], ...] eased between keys
  if (t <= ks[0][0]) return ks[0][1];
  for (let i = 1; i < ks.length; i++) if (t <= ks[i][0]) return lerp(ks[i - 1][1], ks[i][1], smooth((t - ks[i - 1][0]) / (ks[i][0] - ks[i - 1][0])));
  return ks[ks.length - 1][1];
}

// ---------- timeline ----------
const T = {};
T.imm0 = (E(0) + L(1)) / 2;                  // immersive intro -> diorama
T.floods = Wt(3, 'floods'); T.vents = Wt(3, 'vents');
T.sink0 = L(4); T.sink1 = E(4) + 0.4;
T.trim = Wt(5, 'trim'); T.hovers = Wt(5, 'hovers.');
T.imm1 = (E(5) + L(6)) / 2;                  // -> immersive: dive planes + pressure
T.up = Wt(6, 'up'); T.down = Wt(6, 'down');
T.deep = (E(6) + L(7)) / 2;
T.dio2 = (E(7) + L(8)) / 2;                  // -> diorama: blow
T.blast = Wt(8, 'blasts'); T.upgoes = Wt(8, 'up');
T.dio3 = (E(8) + L(9)) / 2;                  // -> diorama underwater: reactor + oxygen
T.heavier = Wt(10, 'heavier'); T.lighter = Wt(10, 'lighter');
const CUTS = [T.imm0, T.imm1, T.deep, T.dio2, T.dio3];
const immersive = t => t < T.imm0 || (t >= T.imm1 && t < T.dio2);

// ---------- renderer ----------
const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.85;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.localClippingEnabled = true;
document.body.prepend(renderer.domElement);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(44, W / H, 0.05, 30000);
const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 }));
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.35, 0.5, 0.95); composer.addPass(bloom);
composer.addPass(new OutputPass());

// ---------- sky + sea surface (diorama) ----------
const sunDir = new THREE.Vector3(0.35, 0.55, -0.75).normalize();
const skyM = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { sun: { value: sunDir } },
  vertexShader: 'varying vec3 d; void main(){ d = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.); }',
  fragmentShader: `varying vec3 d; uniform vec3 sun;
    float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
    float n(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x), mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x), f.y); }
    void main(){ float y = max(d.y, 0.); vec3 c = mix(vec3(0.72,0.86,0.95), vec3(0.16,0.42,0.80), pow(y, 0.55));
      vec2 uv = d.xz / max(d.y, 0.08) * 1.2; float cl = n(uv)*0.5 + n(uv*2.1)*0.3 + n(uv*4.3)*0.2; cl = smoothstep(0.55, 0.85, cl) * smoothstep(0.02, 0.25, y);
      c = mix(c, vec3(0.95,0.97,1.0), cl*0.8); c += vec3(1.,0.9,0.7) * pow(max(dot(d, sun), 0.), 200.) * 1.5;
      if (d.y < 0.) c = vec3(0.04,0.22,0.3);
      gl_FragColor = vec4(c, 1.); }` });
const sky = new THREE.Mesh(new THREE.SphereGeometry(15000, 48, 24), skyM); scene.add(sky);
const pmrem = new THREE.PMREMGenerator(renderer);
const envSky = (() => { const s2 = new THREE.Scene(); s2.add(new THREE.Mesh(new THREE.SphereGeometry(100, 48, 24), skyM)); return pmrem.fromScene(s2).texture; })();
const envSea = (() => { const s2 = new THREE.Scene(); s2.background = new THREE.Color(0x1d6a86); const hemi = new THREE.Mesh(new THREE.SphereGeometry(10, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide,
  vertexShader: 'varying vec3 p; void main(){ p = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.); }',
  fragmentShader: 'varying vec3 p; void main(){ float k = clamp(p.y/10.*0.5+0.5,0.,1.); gl_FragColor = vec4(mix(vec3(0.0,0.03,0.06), vec3(0.35,0.75,0.9), pow(k,1.5)), 1.); }' })); s2.add(hemi); return pmrem.fromScene(s2).texture; })();
const waterNormals = (() => {
  const N = 512, c = document.createElement('canvas'); c.width = c.height = N; const g = c.getContext('2d'); const img = g.createImageData(N, N);
  const waves = Array.from({ length: 24 }, () => ({ kx: Math.round((rand() - 0.5) * 24), ky: Math.round((rand() - 0.5) * 24), p: rand() * 6.28, a: 0.3 + rand() }));
  const h = (x, y) => waves.reduce((s, w) => s + w.a / Math.hypot(w.kx, w.ky, 1) * Math.sin(2 * Math.PI * (w.kx * x + w.ky * y) / N + w.p), 0);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const dx = h(x + 1, y) - h(x - 1, y), dy = h(x, y + 1) - h(x, y - 1); const n = new THREE.Vector3(-dx * 6, -dy * 6, 1).normalize(); const i = (y * N + x) * 4;
    img.data[i] = (n.x * 0.5 + 0.5) * 255; img.data[i + 1] = (n.y * 0.5 + 0.5) * 255; img.data[i + 2] = (n.z * 0.5 + 0.5) * 255; img.data[i + 3] = 255;
  }
  g.putImageData(img, 0, 0); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
})();
const water = new Water(new THREE.PlaneGeometry(8000, 4000).translate(0, 2000, 0), { textureWidth: 512, textureHeight: 512, waterNormals, sunDirection: sunDir.clone(), sunColor: 0xffffff, waterColor: 0x0b4b63, distortionScale: 2.2, fog: false });
water.rotation.x = -Math.PI / 2; water.material.uniforms.size.value = 6; scene.add(water); // covers z <= 0 only: the sea is cut open at z = 0

// cut face of the sea (z = 0): water gets darker and more opaque with depth
const faceM = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { time: { value: 0 } },
  vertexShader: 'varying vec3 wp; void main(){ wp = (modelMatrix*vec4(position,1.)).xyz; gl_Position = projectionMatrix*viewMatrix*vec4(wp,1.); }',
  fragmentShader: `varying vec3 wp; uniform float time;
    void main(){ float d = clamp(-wp.y/18., 0., 1.);
      vec3 c = mix(vec3(0.16,0.62,0.74), vec3(0.0,0.05,0.12), pow(d,0.7));
      float a = mix(0.12, 0.72, d);
      float ray = pow(0.5+0.5*sin(wp.x*1.3 + sin(wp.x*0.37+time*0.4)*2.0 + time*0.25), 6.) * (1.-d) * 0.18;
      float edge = smoothstep(0.08, 0.0, -wp.y) * 0.5;
      gl_FragColor = vec4(c + ray + edge, a + edge*0.3); }` });
const face = new THREE.Mesh(new THREE.PlaneGeometry(600, 120).translate(0, -60, 0), faceM); face.renderOrder = 5; scene.add(face);
// far wall of deep water behind everything
const backM = new THREE.ShaderMaterial({ depthWrite: true,
  vertexShader: faceM.vertexShader,
  fragmentShader: 'varying vec3 wp; void main(){ float d = clamp(-wp.y/20.,0.,1.); gl_FragColor = vec4(mix(vec3(0.05,0.32,0.42), vec3(0.0,0.01,0.03), pow(d,0.6)), 1.); }' });
const back = new THREE.Mesh(new THREE.PlaneGeometry(800, 140).translate(0, -70, -60), backM); scene.add(back);
const seabed = new THREE.Mesh(new THREE.PlaneGeometry(800, 60).rotateX(-Math.PI / 2).translate(0, -26, -30), new THREE.MeshStandardMaterial({ color: 0x3a3a30, roughness: 1 })); scene.add(seabed);
const dioramaObjs = [sky, water, face, back, seabed];

// lights
const sunL = new THREE.DirectionalLight(0xfff2e0, 2.4); sunL.position.copy(sunDir).multiplyScalar(40); sunL.castShadow = true; sunL.shadow.mapSize.set(2048, 2048);
Object.assign(sunL.shadow.camera, { left: -8, right: 8, top: 8, bottom: -8, near: 1, far: 100 }); sunL.shadow.bias = -0.0004; scene.add(sunL, sunL.target);
const hemi = new THREE.HemisphereLight(0xbfe6ff, 0x0a2a38, 0.8); scene.add(hemi);
const rim = new THREE.DirectionalLight(0x9fd8ff, 0.8); rim.position.set(-20, 10, -30); scene.add(rim);

// ---------- immersive underwater world ----------
const deepBg = new THREE.Color(0x0a3c52);
const raysTex = (() => { const c = document.createElement('canvas'); c.width = 64; c.height = 256; const g = c.getContext('2d'); const gr = g.createLinearGradient(0, 0, 0, 256);
  gr.addColorStop(0, 'rgba(200,240,255,0.9)'); gr.addColorStop(1, 'rgba(200,240,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 256);
  const g2 = g.createLinearGradient(0, 0, 64, 0); const im = g.getImageData(0, 0, 64, 256); for (let y = 0; y < 256; y++) for (let x = 0; x < 64; x++) im.data[(y * 64 + x) * 4 + 3] *= Math.sin(Math.PI * x / 63) ** 2; g.putImageData(im, 0, 0);
  const t = new THREE.CanvasTexture(c); return t; })();
const immersiveG = new THREE.Group(); scene.add(immersiveG);
const rays = [];
for (let i = 0; i < 9; i++) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(3 + rand() * 4, 60), new THREE.MeshBasicMaterial({ map: raysTex, transparent: true, opacity: 0.12, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, side: THREE.DoubleSide }));
  m.position.set(-25 + i * 6 + rand() * 3, 18, -10 - rand() * 20); m.rotation.z = 0.35; m.userData.ph = rand() * 6; immersiveG.add(m); rays.push(m);
}
const NSN = 1500, snowM = new THREE.InstancedMesh(new THREE.SphereGeometry(0.02, 5, 4), new THREE.MeshBasicMaterial({ color: 0xbfe8f0, transparent: true, opacity: 0.6 }), NSN);
const snowS = Array.from({ length: NSN }, () => [rand() * 40 - 20, rand() * 24 - 12, rand() * 24 - 14, rand()]);
snowM.frustumCulled = false; immersiveG.add(snowM);

// ---------- submarine ----------
const clipPlane = new THREE.Plane(new THREE.Vector3(0, 0, -1), 100); // keeps z <= constant (cut-away when constant = sub centre z)
const ZC = -1.4;                                                    // sub centre line, behind the sea's cut face
const groupMats = {};
function M(opts, group, { clip = true, side = THREE.FrontSide } = {}) {
  const m = new THREE.MeshStandardMaterial(opts); m.side = side;
  if (clip) m.clippingPlanes = [clipPlane];
  if (group) (groupMats[group] ||= []).push(m);
  return m;
}
const hullTex = (() => { const c = document.createElement('canvas'); c.width = 1024; c.height = 256; const g = c.getContext('2d');
  g.fillStyle = '#7a7d80'; g.fillRect(0, 0, 1024, 256);
  for (let i = 0; i < 4000; i++) { g.fillStyle = `rgba(${rand() < 0.5 ? '0,0,0' : '255,255,255'},${0.02 + rand() * 0.03})`; g.fillRect(rand() * 1024, rand() * 256, 2 + rand() * 30, 2 + rand() * 6); }
  g.strokeStyle = 'rgba(0,0,0,0.25)'; g.lineWidth = 2; for (let x = 0; x < 1024; x += 64) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 256); g.stroke(); }
  for (let y = 0; y < 256; y += 42) { g.beginPath(); g.moveTo(0, y); g.lineTo(1024, y); g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; })();
const mat = {
  hull: M({ color: 0x3a3f45, roughness: 0.62, metalness: 0.25, roughnessMap: hullTex, bumpMap: hullTex, bumpScale: 0.6 }, 'hull'),
  inner: M({ color: 0x8e979e, roughness: 0.6, metalness: 0.4 }, 'inner', { side: THREE.BackSide }),
  phull: M({ color: 0xb8c0c8, roughness: 0.4, metalness: 0.7 }, 'phull', { side: THREE.DoubleSide }),
  bulk: M({ color: 0xc94a2e, roughness: 0.5, metalness: 0.4 }, 'bulk', { side: THREE.DoubleSide }),
  deck: M({ color: 0x5d6670, roughness: 0.7, metalness: 0.3 }, 'deck', { side: THREE.DoubleSide }),
  kit: M({ color: 0x9aa4ad, roughness: 0.5, metalness: 0.5 }, 'kit', { side: THREE.DoubleSide }),
  reactor: M({ color: 0x3c4a55, roughness: 0.35, metalness: 0.8, emissive: 0x000000 }, 'reactor', { side: THREE.DoubleSide }),
  core: M({ color: 0x0a1a20, emissive: 0x39d7ff, emissiveIntensity: 0.0 }, 'core', { side: THREE.DoubleSide }),
  o2: M({ color: 0x2c7fd0, roughness: 0.4, metalness: 0.3 }, 'o2', { side: THREE.DoubleSide }),
  trimTank: M({ color: 0xd8dee4, roughness: 0.3, metalness: 0.3, transparent: true, opacity: 0.25, depthWrite: false }, 'trimT', { side: THREE.DoubleSide }),
  prop: M({ color: 0x6a5a3a, roughness: 0.35, metalness: 0.9 }, 'prop'),
  planes: M({ color: 0x2a2d31, roughness: 0.6, metalness: 0.25 }, 'planes', { side: THREE.DoubleSide }),
  fin: M({ color: 0x25282c, roughness: 0.6, metalness: 0.25, roughnessMap: hullTex }, 'fin', { side: THREE.DoubleSide }),
};
function mesh(geo, m, parent, shadow = true) { const o = new THREE.Mesh(geo, m); o.castShadow = o.receiveShadow = shadow; parent.add(o); return o; }
function lathe(profile, segs = 64) { const g = new THREE.LatheGeometry(profile.map(([r, y]) => new THREE.Vector2(Math.max(r, 1e-5), y)), segs); g.computeVertexNormals(); return g; }
const alongX = g => g.rotateZ(-Math.PI / 2); // +Y -> +X
const anchor = (parent, x, y, z) => { const o = new THREE.Object3D(); o.position.set(x, y, z); parent.add(o); return o; };

// hull radius along the axis (x: -5 stern .. +5 bow), unit = ~11 m
const R0 = 0.6, XB = 3.7, XS = -2.4;
const rAt = x => x > XB ? R0 * Math.sqrt(Math.max(0, 1 - ((x - XB) / (5 - XB)) ** 2))
  : x < XS ? R0 * Math.max(0.06, 1 - Math.pow((XS - x) / (5 - Math.abs(XS) + 0.25), 1.7)) : R0;
const prof = (x0, x1, f = 1, n = 80) => Array.from({ length: n + 1 }, (_, i) => { const x = x0 + (x1 - x0) * i / n; return [rAt(x) * f, x]; });
const sub = new THREE.Group(); sub.position.set(0, 0, ZC); scene.add(sub);
const body = new THREE.Group(); sub.add(body);                       // pitch rotates this
const hull = mesh(alongX(lathe([[0, -5], ...prof(-5, 5), [0, 5]])), mat.hull, body);
mesh(alongX(lathe(prof(-4.9, 4.97, 0.96))), mat.inner, body, false);
// pressure hull (the strong inner tube) with domed bulkheads; ballast tanks sit fore and aft of it
const PH0 = -2.3, PH1 = 2.7, PR = 0.5;
mesh(alongX(lathe(Array.from({ length: 41 }, (_, i) => [PR, PH0 + (PH1 - PH0) * i / 40]))), mat.phull, body);
for (const [x, s] of [[PH0, -1], [PH1, 1]]) mesh(alongX(lathe(Array.from({ length: 17 }, (_, i) => { const a = i / 16 * Math.PI / 2; return [PR * Math.cos(a), x + s * 0.22 * Math.sin(a)]; }))), mat.bulk, body);
// decks, control room, kit
mesh(new THREE.BoxGeometry(PH1 - PH0 - 0.1, 0.03, 0.9).translate((PH0 + PH1) / 2, -0.18, 0), mat.deck, body);
mesh(new THREE.BoxGeometry(2.4, 0.03, 0.8).translate(0.9, 0.18, 0), mat.deck, body);
for (let i = 0; i < 6; i++) mesh(new THREE.BoxGeometry(0.22, 0.3, 0.18).translate(-0.4 + i * 0.4, 0.34, -0.25), mat.kit, body);
for (let i = 0; i < 5; i++) mesh(new THREE.BoxGeometry(0.25, 0.28, 0.2).translate(0.2 + i * 0.45, -0.02, -0.28), mat.kit, body);
// reactor compartment (aft of centre) + turbine
const reactorG = new THREE.Group(); reactorG.position.set(-1.35, -0.05, 0); body.add(reactorG);
mesh(new THREE.CylinderGeometry(0.26, 0.26, 0.62, 32), mat.reactor, reactorG);
const core = mesh(new THREE.CylinderGeometry(0.15, 0.15, 0.5, 24), mat.core, reactorG);
const coreLight = new THREE.PointLight(0x39d7ff, 0, 2.5, 2); reactorG.add(coreLight);
mesh(new THREE.CylinderGeometry(0.16, 0.2, 0.55, 24).rotateZ(Math.PI / 2).translate(-0.75, 0, 0), mat.kit, reactorG);
// oxygen generator (electrolysis) forward of the reactor
const o2G = new THREE.Group(); o2G.position.set(-0.45, 0.0, -0.15); body.add(o2G);
mesh(new THREE.BoxGeometry(0.4, 0.3, 0.3), mat.o2, o2G);
for (let i = 0; i < 3; i++) mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.32, 12).translate(-0.12 + i * 0.12, 0.05, 0.16), mat.kit, o2G);
// trim tanks (small, low in the pressure hull)
const trimX = [-0.1, 1.9];
for (const x of trimX) mesh(new THREE.BoxGeometry(0.55, 0.22, 0.6).translate(x, -0.33, 0), mat.trimTank, body, false);
// sail with its dive planes, stern planes and rudders, propeller
const sailShape = (() => { const s = new THREE.Shape(); s.moveTo(0.55, 0); s.absarc(0.38, 0, 0.17, 0, Math.PI, false); s.quadraticCurveTo(-0.25, -0.12, -0.6, 0); s.quadraticCurveTo(-0.25, 0.12, 0.21, 0.17); return s; })();
const sail = mesh(new THREE.ExtrudeGeometry(sailShape, { depth: 1.05, bevelEnabled: true, bevelThickness: 0.03, bevelSize: 0.03, bevelSegments: 3, curveSegments: 24 }).rotateX(-Math.PI / 2).translate(1.95, 0.45, 0), mat.fin, body);
sail.geometry.computeVertexNormals();
const foil = (span, chord, th) => { const s = new THREE.Shape(); s.moveTo(-chord / 2, 0); s.quadraticCurveTo(-chord / 2, th, -chord / 4, th); s.lineTo(chord / 2, 0); s.lineTo(-chord / 4, -th); s.quadraticCurveTo(-chord / 2, -th, -chord / 2, 0);
  return new THREE.ExtrudeGeometry(s, { depth: span, bevelEnabled: false, curveSegments: 10 }); };
const sailPlanes = [], sternPlanes = [];
for (const sz of [-1, 1]) {
  const p = anchor(body, 2.25, 1.15, 0); const m = mesh(foil(0.55, 0.36, 0.04).translate(0, 0, sz > 0 ? 0.07 : -0.62), mat.planes, p); sailPlanes.push(p);
  const q = anchor(body, -4.25, 0, 0); mesh(foil(0.85, 0.5, 0.05).translate(0, 0, sz > 0 ? 0.08 : -0.93), mat.planes, q); sternPlanes.push(q);
  const r = anchor(body, -4.25, 0, 0); mesh(foil(0.8, 0.5, 0.05).rotateX(Math.PI / 2 * sz).translate(0, sz > 0 ? 0.08 : -0.08, 0), mat.fin, r);
}
const prop = anchor(body, -5.0, 0, 0);
mesh(new THREE.ConeGeometry(0.09, 0.3, 24).rotateZ(Math.PI / 2).translate(-0.12, 0, 0), mat.prop, prop);
for (let i = 0; i < 7; i++) { const b = new THREE.Group(); b.rotation.x = i / 7 * Math.PI * 2; prop.add(b);
  const bl = mesh(new THREE.BoxGeometry(0.05, 0.42, 0.12).translate(0, 0.24, 0), mat.prop, b); bl.rotation.y = 0.5; }
// vents (top) and flood holes (bottom) of each ballast tank: anchor points for bubbles
const BT = [[2.85, 4.85], [-4.4, -2.45]];  // bow and stern ballast tank extents (x)
const vents = [], floods = [];
for (const [a, b] of BT) for (let i = 0; i < 3; i++) { const x = a + (b - a) * (0.25 + 0.25 * i);
  vents.push(anchor(body, x, rAt(x) * 0.98, 0)); floods.push(anchor(body, x, -rAt(x) * 0.98, 0));
  mesh(new THREE.BoxGeometry(0.12, 0.03, 0.2).translate(x, -rAt(x) + 0.005, 0), new THREE.MeshStandardMaterial({ color: 0x050505, clippingPlanes: [clipPlane] }), body, false); }
// ballast water: a copy of the hull's inside, cut by a horizontal "water level" plane per tank
const levelPlanes = BT.map(() => new THREE.Plane(new THREE.Vector3(0, -1, 0), 0));
const waterMat = i => new THREE.MeshStandardMaterial({ color: 0x1a8fd0, emissive: 0x0a4a80, emissiveIntensity: 0.6, roughness: 0.15, metalness: 0.0, transparent: true, opacity: 0.82, side: THREE.DoubleSide, clippingPlanes: [clipPlane, levelPlanes[i]] });
const ballastWater = BT.map(([a, b], i) => { const x0 = i ? a : Math.max(a, PH1 + 0.15), x1 = i ? Math.min(b, PH0 - 0.15) : b;
  return mesh(alongX(lathe([[0, x0], ...prof(x0, x1, 0.95, 40), [0, x1]])), waterMat(i), body, false); });
ballastWater.forEach(m => m.renderOrder = 2);
const trimPlane = new THREE.Plane(new THREE.Vector3(0, -1, 0), 0);
const trimWater = trimX.map(x => mesh(new THREE.BoxGeometry(0.53, 0.2, 0.58).translate(x, -0.33, 0), new THREE.MeshStandardMaterial({ color: 0x1a8fd0, emissive: 0x0a4a80, emissiveIntensity: 0.6, transparent: true, opacity: 0.85, clippingPlanes: [clipPlane, trimPlane], side: THREE.DoubleSide }), body, false));
// displaced-water ghost: the hull's underwater volume, outlined in cyan
const ghostM = new THREE.MeshBasicMaterial({ color: 0x5fe0ff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide,
  clippingPlanes: [new THREE.Plane(new THREE.Vector3(0, -1, 0), 0)] });
const ghost = mesh(alongX(lathe([[0, -5], ...prof(-5, 5, 1.04), [0, 5]])), ghostM, body, false); ghost.renderOrder = 6;
// pressure arrows (deep scene): pointing at the hull from all round
const arrowGeo = (len, r) => { const g = new THREE.CylinderGeometry(r, r, len * 0.65, 16).translate(0, len * 0.325, 0); const h = new THREE.ConeGeometry(r * 2.4, len * 0.35, 20).translate(0, len * 0.825, 0);
  const geo = new THREE.BufferGeometry(); const a = g.toNonIndexed(), b = h.toNonIndexed(); const pos = new Float32Array([...a.attributes.position.array, ...b.attributes.position.array]);
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.computeVertexNormals(); return geo; };
const pArrowM = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 0.25, 0.15), transparent: true, opacity: 0, depthWrite: false, toneMapped: false });
const pArrows = [];
for (let i = 0; i < 9; i++) for (const s of [1, -1]) { const a = new THREE.Mesh(arrowGeo(0.7, 0.035), pArrowM); a.userData = { x: -3.2 + i * 0.85, s }; sub.add(a); pArrows.push(a); }

// force arrows (diorama): buoyancy up, weight down, drawn just in front of the sea face
const upM = new THREE.MeshBasicMaterial({ color: new THREE.Color(0.3, 0.95, 1.6), transparent: true, opacity: 0, depthWrite: false, toneMapped: false });
const dnM = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 0.3, 0.2), transparent: true, opacity: 0, depthWrite: false, toneMapped: false });
const upA = new THREE.Mesh(arrowGeo(1, 0.09), upM), dnA = new THREE.Mesh(arrowGeo(1, 0.09), dnM); dnA.rotation.z = Math.PI;
upA.renderOrder = dnA.renderOrder = 8; scene.add(upA, dnA);
const upTip = anchor(upA, 0, 1, 0), dnTip = anchor(dnA, 0, 1, 0);

// bubbles (instanced), all from emitters attached to the sub
const NB = 900, bubM = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 10, 8), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.05, metalness: 0.2, transparent: true, opacity: 0.7, envMapIntensity: 2 }), NB);
bubM.frustumCulled = false; bubM.renderOrder = 3; scene.add(bubM);
const bub = Array.from({ length: NB }, () => ({ e: Math.floor(rand() * 6), ph: rand(), j: rand(), k: rand(), s: 0.02 + rand() * rand() * 0.07 }));
// spray above the surface from the vents when the dive starts
const NSP = 500, sprayM = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 6, 5), new THREE.MeshBasicMaterial({ color: 0xeef8ff, transparent: true, opacity: 0.75 }), NSP);
sprayM.frustumCulled = false; scene.add(sprayM);
const spray = Array.from({ length: NSP }, () => ({ e: Math.floor(rand() * 6), ph: rand(), a: rand() * 6.28, r: rand(), v: 2 + rand() * 2.5 }));
// foam ring when the sub breaches
const foam = new THREE.Mesh(new THREE.RingGeometry(0.2, 1, 64).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, depthWrite: false })); foam.scale.set(6, 1, 1.4); scene.add(foam);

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
    const bw = l.el.firstChild.offsetWidth;
    const below = l.lift < 0;
    const boxY = below ? clamp(y - l.lift, 340, 1100) : clamp(y - l.lift, 340, 1100);
    const bx = clamp(x + l.dx - bw / 2, 30, W - 30 - bw);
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
  let f = 0; for (const c of CUTS) f = Math.max(f, 1 - clamp(Math.abs(t - c) / 0.28));
  fadeEl.style.opacity = Math.max(f, ramp(t, END - 0.6, END));
}
const tankAnchor = [anchor(body, 3.9, 0.15, 0), anchor(body, -3.3, 0.15, 0)];
const ventA = anchor(body, 3.9, 0.62, 0), floodA = anchor(body, 3.5, -0.6, 0);
const trimA = anchor(body, 1.9, -0.3, 0), sailPlaneA = anchor(body, 2.4, 1.15, 0.4), sternPlaneA = anchor(body, -4.3, 0, 0.6);
const coreA = anchor(body, -1.35, 0.2, 0), o2A = anchor(body, -0.45, 0.15, 0), ghostA = anchor(body, 0.5, -0.45, 0.6), hullA = anchor(body, 0.4, 0.5, 0.5);
// line 0
badge('<span class="st">A SUBMARINE WEIGHS</span>THOUSANDS<small>OF TONS</small>', Wt(0, 'thousands'), E(0) - 0.05);
// line 1-2: forces
label('WATER PUSHED ASIDE', ghostA, Wt(1, 'moves'), E(1), 'blue', -260);
label('BUOYANCY', upTip, Wt(1, 'pushes'), E(2), 'blue', 120);
label('WEIGHT', dnTip, Wt(1, 'weight'), E(2), 'red', -170);
badge('<span class="st">LIGHTER THAN THE WATER</span>FLOATS', Wt(2, 'lighter'), E(2), 150);
// line 3: ballast tanks
label('BALLAST TANK', tankAnchor[0], Wt(3, 'ballast'), E(3), '', 300);
label('VENTS OPEN', ventA, T.vents, T.floods + 0.6, 'white', 420);
label('SEAWATER IN', floodA, T.floods, E(3), 'blue', -240);
// line 4
badge('<span class="st">HEAVIER THAN THE WATER</span>SINKS', Wt(4, 'heavier'), E(4), 150);
// line 5
label('TRIM TANKS', trimA, T.trim, Wt(5, 'hovers.') - 0.1, '', -250);
badge('<span class="st">EXACTLY BALANCED</span>HOVERS', T.hovers, E(5), 150);
// line 6
label('DIVE PLANES', sailPlaneA, Wt(6, 'dive'), E(6), '', 260);
label('DIVE PLANES', sternPlaneA, Wt(6, 'dive') + 0.2, E(6), '', 260);
// line 7
badge('<span class="st">THICK STEEL</span>PRESSURE HULL', Wt(7, 'pressure'), E(7), 150);
// line 8
label('COMPRESSED AIR', tankAnchor[0], Wt(8, 'compressed'), E(8) - 0.4, 'white', 300);
badge('<span class="st">LIGHTER THAN THE WATER</span>RISES', T.upgoes, E(8), 150);
// line 9
label('NUCLEAR REACTOR', coreA, Wt(9, 'nuclear'), E(9), '', 330, -60);
label('OXYGEN MAKER', o2A, Wt(9, 'oxygen'), E(9), 'blue', -330, 120);
badge('<span class="st">STAYS UNDERWATER FOR</span>MONTHS', Wt(9, 'months.'), E(9) + 0.25, 150);
// line 10
badge('HEAVIER ↓<small>SINK</small>', T.heavier, T.lighter - 0.15, 150);
badge('LIGHTER ↑<small>RISE</small>', T.lighter, E(10) + 1.6, 150);

// ---------- state over time ----------
const tankLevel = t => keys(t, [[T.floods - 0.1, 0], [T.sink0 + 0.5, 0.75], [T.sink1, 1], [T.blast - 0.1, 1], [T.upgoes + 0.2, 0.15], [T.dio3 - 0.01, 0.15], [T.dio3, 1], [T.lighter, 1], [T.lighter + 1.2, 0.5]]);
const trimLevel = t => keys(t, [[T.trim, 0.5], [T.trim + 1.2, 0.8], [T.trim + 2.4, 0.4], [T.hovers, 0.55]]);
function subY(t) {
  if (t < T.imm1) return keys(t, [[T.floods, 0.12], [T.sink0, -0.3], [T.sink1, -5.2], [T.trim + 1.2, -6.4], [T.hovers, -6.0], [T.imm1, -6.0]]);
  if (t < T.dio3) return keys(t, [[T.dio2, -8.5], [T.blast, -8.5], [T.upgoes + 0.5, 0.9], [E(8) + 0.1, 0.12]]);
  return keys(t, [[T.dio3, -5.0], [T.heavier, -5.0], [T.lighter - 0.1, -6.2], [E(10) + 1.5, -3.6]]);
}
const subPitch = t => { // radians, + = nose up
  if (t >= T.dio2 && t < T.dio3) return keys(t, [[T.blast, 0], [T.blast + 0.6, 10 * DEG], [T.upgoes + 0.4, 14 * DEG], [E(8) - 0.1, -2 * DEG], [E(8) + 0.2, 0]]);
  if (t < T.imm1) return keys(t, [[T.sink0, 0], [T.sink0 + 1, -3 * DEG], [T.sink1, 0]]);
  return 0;
};

// ---------- camera ----------
const _p = new THREE.Vector3(), _t = new THREE.Vector3();
// diorama camera keys, positions relative to the sub (x, y - subY, z - ZC); immersive shots handled separately
const KD = [
  [T.imm0, [0, -0.15, 23], [0, -1.0, 0], 44],
  [L(3) - 0.3, [0, -0.15, 23], [0, -1.0, 0], 44],
  [L(3) + 1.0, [1.8, -0.1, 12], [1.8, -0.3, 0], 44],
  [T.floods, [2.6, -0.1, 10], [2.6, -0.3, 0], 44],
  [T.sink0 + 0.2, [2.4, 0.1, 11], [2.2, -0.3, 0], 44],
  [T.sink1, [0, 1.5, 23], [0, -0.9, 0], 44],
  [T.trim - 0.2, [0, 1.5, 23], [0, -0.9, 0], 44],
  [T.trim + 0.8, [1.0, 0.3, 8.5], [1.0, -0.3, 0], 44],
  [T.hovers - 0.3, [1.0, 0.3, 8.5], [1.0, -0.3, 0], 44],
  [T.hovers + 0.9, [0, 1.5, 23], [0, -0.9, 0], 44],
  [T.imm1, [0, 1.5, 23], [0, -0.9, 0], 44],
];
const KB = [ // blow + surfacing (follows the sub up)
  [T.dio2, [1.8, 0.6, 12], [1.8, -0.1, 0], 44],
  [T.blast, [1.8, 0.6, 12], [1.8, -0.1, 0], 44],
  [T.upgoes + 0.3, [0.3, 1.0, 21], [0.3, -0.5, 0], 44],
  [E(8) + 0.2, [0, -0.15, 23], [0, -1.0, 0], 44],
];
const KR = [ // reactor + oxygen, then the closing wide shot
  [T.dio3, [-0.7, 0.5, 7.5], [-0.7, -0.1, 0], 44],
  [Wt(9, 'oxygen') + 0.3, [-0.9, 0.4, 6.5], [-0.9, -0.1, 0], 44],
  [E(9) - 0.1, [-0.9, 0.4, 6.5], [-0.9, -0.1, 0], 44],
  [E(9) + 1.3, [0, 1.5, 23], [0, -0.9, 0], 44],
  [END, [0.3, 1.7, 24], [0.3, -0.9, 0], 44],
];
function keyCam(t, K, sy) {
  let i = 0; while (i < K.length - 2 && t >= K[i + 1][0]) i++;
  const a = K[i], b = K[i + 1], k = smooth((t - a[0]) / (b[0] - a[0]));
  const p = a[1].map((v, j) => lerp(v, b[1][j], k)), g = a[2].map((v, j) => lerp(v, b[2][j], k));
  return [[p[0], p[1] + sy, p[2] + ZC], [g[0], g[1] + sy, g[2] + ZC], lerp(a[3], b[3], k)];
}
function camAt(t, sy) {
  if (t < T.imm0) { const k = smooth(t / T.imm0); return [[lerp(17, 12.5, k), lerp(2.2, 1.0, k), ZC + lerp(15, 13, k)], [lerp(0.8, 0.2, k), 0.2, ZC], 40]; }
  if (t < T.imm1) return keyCam(t, KD, sy);
  if (t < T.deep) { const k = ramp(t, T.imm1, T.deep); return [[lerp(9, 6, k), sy + lerp(3.2, 2.2, k), ZC + lerp(18, 16, k)], [lerp(0.4, -0.2, k), sy + 0.2, ZC], 44]; }
  if (t < T.dio2) { const k = ramp(t, T.deep, T.dio2); return [[lerp(-0.8, 0.8, k), sy + lerp(0.4, 0.8, k), ZC + lerp(14, 12.5, k)], [0, sy, ZC], 44]; }
  if (t < T.dio3) return keyCam(t, KB, sy);
  return keyCam(t, KR, sy);
}

// ---------- frame ----------
const _o = new THREE.Object3D(), _a = new THREE.Vector3(), _b = new THREE.Vector3();
window.renderAt = function (t) {
  const imm = immersive(t);
  const deepK = t >= T.deep && t < T.dio2 ? 1 : 0;
  for (const o of dioramaObjs) o.visible = !imm;
  immersiveG.visible = imm;
  if (imm) {
    scene.background = deepBg.clone().multiplyScalar(deepK ? 0.25 : 1); scene.fog = new THREE.FogExp2(deepK ? 0x04141c : 0x0f4a62, deepK ? 0.035 : 0.022);
    scene.environment = envSea; scene.environmentIntensity = deepK ? 0.5 : 1.0;
    sunL.intensity = deepK ? 0.7 : 2.4; sunL.color.set(0xa8e4ff); hemi.intensity = deepK ? 0.15 : 1.0; hemi.color.set(0x7fd0f0); rim.intensity = deepK ? 0.6 : 0.6;
    renderer.toneMappingExposure = deepK ? 1.0 : 0.95;
  } else {
    scene.background = null; scene.fog = null; scene.environment = envSky; scene.environmentIntensity = 0.7;
    sunL.intensity = 2.4; sunL.color.set(0xfff2e0); hemi.intensity = 0.8; hemi.color.set(0xbfe6ff); rim.intensity = 0.5;
    renderer.toneMappingExposure = 0.85;
  }
  // sub pose
  const sy = imm ? 0 : subY(t);
  let x = 0, pitch = subPitch(t);
  if (imm && t >= T.imm1 && t < T.deep) { // dive planes: tilt up, then down; the sub follows
    const pl = keys(t, [[T.up - 0.3, 0], [T.up + 0.2, -14], [T.down - 0.3, -14], [T.down + 0.3, 16], [E(6) + 0.3, 16]]) * DEG;
    for (const p of [...sailPlanes, ...sternPlanes]) p.rotation.z = pl;
    pitch = keys(t, [[T.up, 0], [T.up + 1.0, 7 * DEG], [T.down, 7 * DEG], [T.down + 1.0, -8 * DEG]]);
  } else for (const p of [...sailPlanes, ...sternPlanes]) p.rotation.z = 0;
  sub.position.set(x, sy, ZC); body.rotation.z = pitch;
  prop.rotation.x = t * (t < T.sink0 ? 2 : 6);
  // cut-away: open from the end of line 2, closed in the immersive scenes and at the very end
  const cutK = imm ? 0 : (t < T.dio2 ? ramp(t, L(3) - 0.4, L(3) + 0.8) : t < T.dio3 ? 1 : 1 - ramp(t, E(9) + 0.2, E(9) + 1.4));
  clipPlane.constant = lerp(3, ZC, cutK);
  for (const m of ballastWater) m.visible = cutK > 0.01;
  for (const m of trimWater) m.visible = cutK > 0.01;
  sub.updateMatrixWorld(true);
  // ballast water levels: level fraction 0..1 over each tank's height (world y; the tanks are ~2*R0 tall)
  const lv = tankLevel(t);
  levelPlanes.forEach(p => { p.constant = sy - R0 + 2 * R0 * lv + (lv > 0.995 ? 0.5 : 0) - (lv < 0.005 ? 0.5 : 0) + Math.sin(t * 3) * 0.01; });
  trimPlane.constant = sy - 0.44 + 0.22 * trimLevel(t);
  // ghost of the displaced water + force arrows
  ghostM.clippingPlanes[0].constant = 0; ghostM.opacity = 0.35 * win(t, Wt(1, 'moves') - 0.2, E(2) - 0.2, 0.3) * (0.8 + 0.2 * Math.sin(t * 6));
  const fa = imm ? 0 : Math.max(win(t, Wt(1, 'pushes') - 0.1, E(2), 0.3), win(t, Wt(4, 'heavier'), E(4) + 0.2, 0.3), win(t, T.hovers - 0.3, E(5), 0.3), win(t, Wt(8, 'blasts'), E(8) - 0.3, 0.3));
  let up = 1, dn = 1;
  if (t < L(3)) { up = keys(t, [[Wt(1, 'pushes'), 0.4], [Wt(1, 'pushes') + 0.8, 1.6], [L(2), 1.6], [Wt(2, 'lighter') + 0.3, 1.9]]); dn = keys(t, [[Wt(1, 'weight') - 0.2, 0.2], [Wt(1, 'weight') + 0.6, 1.6], [Wt(2, 'lighter'), 1.6], [Wt(2, 'lighter') + 0.3, 1.15]]); }
  else if (t < T.trim) { up = 1.4; dn = 2.1; } else if (t < T.imm1) { up = 1.6; dn = keys(t, [[T.hovers - 0.3, 1.9], [T.hovers + 0.3, 1.6]]); } else { up = 2.1; dn = 1.2; }
  upM.opacity = dnM.opacity = fa * 0.95;
  upA.position.set(-2.0, sy - 0.75 - up, 1.2); upA.scale.set(1, up, 1);
  dnA.position.set(-0.4, sy + 0.75 + dn, 1.2); dnA.scale.set(1, dn, 1);
  if (!imm && t >= T.dio2 && t < T.dio3) { upA.position.x = 1.0; dnA.position.x = -1.2; }
  // pressure arrows
  pArrowM.opacity = imm && deepK ? win(t, Wt(7, 'holds') - 0.2, E(7) + 0.3, 0.3) * (0.75 + 0.25 * Math.sin(t * 7)) : 0;
  for (const a of pArrows) { const { x: ax, s } = a.userData; const pul = 0.12 * Math.sin(t * 7 - ax);
    if (s) { a.position.set(ax, s * (rAt(ax) + 0.85 + pul), 0); a.rotation.set(0, 0, s > 0 ? Math.PI : 0); }
    else { a.position.set(ax, 0, rAt(ax) + 0.85 + pul); a.rotation.set(-Math.PI / 2, 0, 0); } }
  // reactor + oxygen glow
  const rk = win(t, Wt(9, 'nuclear') - 0.2, E(9) + 0.5, 0.3);
  mat.core.emissiveIntensity = 0.3 + 3.5 * rk * (0.85 + 0.15 * Math.sin(t * 9)); coreLight.intensity = 2.5 * rk;
  for (const m of groupMats.o2) { m.emissive.set(0x3aa0ff); m.emissiveIntensity = 0.9 * win(t, Wt(9, 'oxygen') - 0.2, E(9) + 0.5, 0.3); }
  for (const m of groupMats.phull) { m.emissive.set(0xff5a3a); m.emissiveIntensity = (imm && deepK ? 0 : 0) + 0.45 * win(t, Wt(8, 'compressed'), Wt(8, 'air') + 0.6, 0.2) * 0; }
  for (const m of groupMats.trimT) { m.emissive.set(0xffd21f); m.emissiveIntensity = 0.6 * win(t, T.trim, T.trim + 1.6, 0.25); }
  for (const m of groupMats.planes) { m.emissive.set(0xffd21f); m.emissiveIntensity = 0.9 * win(t, Wt(6, 'dive') - 0.1, E(6) + 0.2, 0.25) * (0.8 + 0.2 * Math.sin(t * 8)); }
  // bubbles: venting air while flooding (out of the top vents), blowing (out of the bottom flood holes)
  const ventOn = win(t, T.floods + 0.2, T.sink1 + 1.2, 0.4) * (imm ? 0 : 1), blowOn = win(t, T.blast - 0.1, E(8) + 0.4, 0.3) * (imm ? 0 : 1);
  const trail = imm && t >= T.imm1 ? 0.25 : 0;
  for (let i = 0; i < NB; i++) {
    const b = bub[i]; let s = 0; const life = 2.2, age = ((t * 0.9 + b.ph * life) % life);
    const src = i % 2 ? vents : floods, on = i % 2 ? ventOn : blowOn;
    if (on > 0.01 && b.k < on) {
      src[b.e].getWorldPosition(_a);
      const y = _a.y + age * (1.2 + b.j * 1.5) * (i % 2 ? 1 : 0.8) + (i % 2 ? 0 : -0.25 * Math.exp(-age * 4));
      if (y < -0.02) { _o.position.set(_a.x + Math.sin(age * 5 + b.j * 9) * 0.08 + (b.j - 0.5) * 0.4, y, _a.z + (b.k - 0.5) * 0.5); s = b.s * (0.7 + 0.6 * age); }
    } else if (trail > 0 && b.k < trail) { // a few bubbles streaming off the hull in the immersive shots
      _o.position.set(-5.3 - age * 2.5 + b.j * 0.3, Math.sin(b.ph * 6.28) * 0.3 + age * 0.4, ZC + Math.cos(b.ph * 6.28) * 0.3); s = b.s * 0.6;
    }
    _o.scale.setScalar(s); _o.updateMatrix(); bubM.setMatrixAt(i, _o.matrix);
  }
  bubM.instanceMatrix.needsUpdate = true;
  // spray from the vents while still at the surface
  const sprayOn = imm ? 0 : win(t, T.floods - 0.1, T.sink0 + 1.0, 0.3);
  for (let i = 0; i < NSP; i++) { const p = spray[i]; const life = 0.9, age = (t + p.ph * life) % life; vents[p.e].getWorldPosition(_a);
    let s = 0; if (sprayOn > 0.01 && _a.y > -0.15) { _o.position.set(_a.x + Math.cos(p.a) * p.r * 0.15 * (1 + age * 2), _a.y + age * p.v - 4.9 * age * age * 0.6, _a.z + Math.sin(p.a) * p.r * 0.15 * (1 + age * 2)); s = 0.03 * (1 - age / life) * sprayOn; }
    _o.scale.setScalar(s); _o.updateMatrix(); sprayM.setMatrixAt(i, _o.matrix); }
  sprayM.instanceMatrix.needsUpdate = true;
  foam.position.set(0.5, 0.02, ZC); foam.material.opacity = imm ? 0 : 0.7 * win(t, T.upgoes + 0.3, E(8) + 0.8, 0.2); foam.scale.set(4 + 3 * ramp(t, T.upgoes + 0.3, E(8) + 0.8), 1, 1.2 + ramp(t, T.upgoes, E(8)));
  // immersive extras
  if (imm) {
    snowS.forEach(([sx, sy2, sz, ph], i) => { _o.position.set(((sx - t * (t >= T.imm1 ? 1.8 : 0.4)) % 40 + 60) % 40 - 20, sy2 + Math.sin(t * 0.5 + ph * 6) * 0.2, ZC + sz); _o.scale.setScalar(0.6 + ph); _o.updateMatrix(); snowM.setMatrixAt(i, _o.matrix); });
    snowM.instanceMatrix.needsUpdate = true; snowM.material.opacity = deepK ? 0.35 : 0.6;
    rays.forEach(r => { r.material.opacity = (deepK ? 0 : 0.1) * (0.7 + 0.3 * Math.sin(t * 0.6 + r.userData.ph)); r.position.x += 0; });
  }
  water.material.uniforms.time.value = t * 0.6;
  faceM.uniforms.time.value = t;
  // gauge
  const depthM = imm ? (deepK ? lerp(120, 300, ramp(t, T.deep + 0.2, E(7) - 0.4)) : t < T.imm0 ? 0 : 66) : Math.max(0, -sy * 11);
  const gOn = t >= T.sink0 && t < T.dio3 + 100 && !(t < T.imm0);
  gauge.style.opacity = gOn ? (imm && !deepK ? 0 : 1) : 0;
  gaugeV.textContent = Math.round(depthM / (deepK ? 10 : 1)) * (deepK ? 10 : 1) + ' m';
  gaugeS.textContent = deepK ? Math.round(1 + depthM / 10) + '× AIR PRESSURE' : '';
  // camera
  const [cp, ct, cf] = camAt(t, sy);
  camera.position.fromArray(cp); camera.lookAt(_t.fromArray(ct)); camera.fov = cf; camera.updateProjectionMatrix();
  camera.position.x += Math.sin(t * 0.7) * 0.02; camera.position.y += Math.sin(t * 0.53 + 1) * 0.015;
  if (window.CAM) { const c = window.CAM; camera.position.set(c[0], c[1], c[2]); camera.fov = c[6] || 44; camera.updateProjectionMatrix(); camera.lookAt(c[3], c[4], c[5]); }
  sunL.target.position.set(0, sy, ZC); sunL.position.copy(sunDir).multiplyScalar(30).add(sunL.target.position);
  composer.render();
  updateUI(t);
};
window.END = END;
window.__s = { sub, body, camera, scene, T, sky, water, face, back, bloom, renderer };
window.renderAt(0);
window.ready = true;
