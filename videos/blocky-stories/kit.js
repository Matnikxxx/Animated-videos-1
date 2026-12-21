// Shared kit for the blocky "what if" story channel: renderer, day/night sky, original blocky toy characters
// (own design: chunky block body, drawn face), expressions, poses, and town props. Units: ~1 = one stud-ish metre.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
export { THREE };

export const W = 1080, H = 1920;
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const smooth = x => { x = clamp(x); return x * x * x * (x * (x * 6 - 15) + 10); };
export const ramp = (t, a, b) => smooth((t - a) / (b - a));
export const win = (t, a, b, f = 0.3) => ramp(t, a, a + f) * (1 - ramp(t, b - f, b));
export const lerp = (a, b, x) => a + (b - a) * x;
export const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
let seed = 777; export const rand = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;

// ---------- timing ----------
export async function loadTiming(url = 'timing.json') {
  const T = await (await fetch(url)).json();
  const norm = w => w.toLowerCase().replace(/[^a-z0-9]/g, '');
  T.L = i => T.lines[i].s; T.E = i => T.lines[i].e;
  T.Wt = (line, word, n = 0) => { const ws = T.words.filter(w => w.line === line && norm(w.w) === norm(word)); if (!ws[n]) throw new Error(`cue word not found: ${line} ${word}`); return ws[n].s; };
  T.END = T.duration + 1.6; return T;
}

// ---------- renderer / scene ----------
export function setup() {
  const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true });
  renderer.setSize(W, H); renderer.setPixelRatio(1);
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
  document.body.prepend(renderer.domElement);
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.1, 2000);
  const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 }));
  composer.addPass(new RenderPass(scene, camera));
  const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.35, 0.5, 0.9); composer.addPass(bloom);
  composer.addPass(new OutputPass());
  // sky dome: gradient + soft clouds (day) or stars (night); mix with `night` 0..1
  const sky = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { night: { value: 0 } },
    vertexShader: 'varying vec3 d; void main(){ d = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.); }',
    fragmentShader: `varying vec3 d; uniform float night;
      float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
      float n(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x), mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x), f.y); }
      void main(){ float y = max(d.y, 0.);
        vec3 day = mix(vec3(0.72,0.86,1.0), vec3(0.18,0.5,0.98), pow(y, 0.6));
        vec2 uv = d.xz / max(d.y, 0.08) * 1.2; float cl = n(uv)*0.55 + n(uv*2.3)*0.3 + n(uv*5.1)*0.15;
        day = mix(day, vec3(1.), smoothstep(0.55, 0.8, cl) * smoothstep(0.02, 0.25, y) * 0.95);
        vec3 nt = mix(vec3(0.08,0.1,0.32), vec3(0.01,0.02,0.09), pow(y, 0.5));
        vec2 sp = floor(d.xz / max(d.y,0.05) * 120.); nt += vec3(step(0.9975, h(sp)) * smoothstep(0.05,0.3,y));
        gl_FragColor = vec4(mix(day, nt, night), 1.); }` });
  scene.add(new THREE.Mesh(new THREE.SphereGeometry(900, 32, 16), sky));
  const sun = new THREE.DirectionalLight(0xfff2de, 2.4); sun.position.set(30, 50, 25); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -40, right: 40, top: 40, bottom: -40, near: 1, far: 200 });
  sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.03; scene.add(sun, sun.target);
  const hemi = new THREE.HemisphereLight(0xcfe6ff, 0x6a7a50, 1.1); scene.add(hemi);
  scene.fog = new THREE.Fog(0xbfd8f0, 60, 320);
  // day <-> night: call each frame
  const setNight = k => { sky.uniforms.night.value = k; sun.intensity = lerp(2.4, 0.35, k); sun.color.setHSL(lerp(0.1, 0.62, k), 0.6, lerp(0.9, 0.7, k));
    hemi.intensity = lerp(1.1, 0.35, k); hemi.color.setHSL(lerp(0.58, 0.64, k), 0.6, lerp(0.85, 0.45, k));
    scene.fog.color.setRGB(lerp(0.75, 0.05, k), lerp(0.85, 0.07, k), lerp(0.94, 0.22, k)); renderer.toneMappingExposure = lerp(1.05, 1.25, k); };
  const follow = p => { sun.position.set(p.x + 30, 50, p.z + 25); sun.target.position.copy(p); };
  return { renderer, scene, camera, composer, bloom, setNight, follow, sun };
}

// ---------- materials ----------
const plastic = (c, extra = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.55, metalness: 0, ...extra });
export const M = plastic;
function canvasTex(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }

// faces: drawn on the front of the head block. expr: happy, smile, sad, shocked, angry, scared, smug, sleep
const FACES = {};
function faceTex(expr, skin) {
  const key = expr + skin; if (FACES[key]) return FACES[key];
  FACES[key] = canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = skin; g.fillRect(0, 0, w, h);
    g.fillStyle = '#1b1b1f'; g.strokeStyle = '#1b1b1f'; g.lineCap = 'round'; g.lineWidth = 12;
    const eye = (x, y, sx = 15, sy = 22) => { g.beginPath(); g.ellipse(x, y, sx, sy, 0, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(x + 4, y - 7, 5, 0, 7); g.fill(); g.fillStyle = '#1b1b1f'; };
    const brow = (x, y, tilt) => { g.beginPath(); g.moveTo(x - 24, y + tilt); g.lineTo(x + 24, y - tilt); g.stroke(); };
    const ex = [88, 168], ey = 108;
    if (expr === 'sleep') { for (const x of ex) { g.beginPath(); g.arc(x, ey, 18, 0.15 * Math.PI, 0.85 * Math.PI); g.stroke(); } }
    else if (expr === 'shocked' || expr === 'scared') { for (const x of ex) { g.fillStyle = '#fff'; g.beginPath(); g.arc(x, ey, 24, 0, 7); g.fill(); g.fillStyle = '#1b1b1f'; g.beginPath(); g.arc(x, ey, 11, 0, 7); g.fill(); } }
    else for (const x of ex) eye(x, ey);
    if (expr === 'angry') { brow(ex[0], 70, -10); brow(ex[1], 70, 10); }
    else if (expr === 'sad' || expr === 'scared') { brow(ex[0], 68, 9); brow(ex[1], 68, -9); }
    else if (expr === 'shocked') { brow(ex[0], 58, 0); brow(ex[1], 58, 0); }
    else if (expr === 'smug') { brow(ex[0], 74, 0); brow(ex[1], 66, -8); }
    g.lineWidth = 11;
    if (expr === 'happy') { g.fillStyle = '#5a1f1f'; g.beginPath(); g.moveTo(80, 160); g.quadraticCurveTo(128, 228, 176, 160); g.closePath(); g.fill(); g.fillStyle = '#fff'; g.fillRect(92, 160, 72, 12); }
    else if (expr === 'smile') { g.beginPath(); g.arc(128, 150, 42, 0.2 * Math.PI, 0.8 * Math.PI); g.stroke(); }
    else if (expr === 'smug') { g.beginPath(); g.moveTo(92, 178); g.quadraticCurveTo(140, 190, 172, 162); g.stroke(); }
    else if (expr === 'sad' || expr === 'angry') { g.beginPath(); g.arc(128, 205, 36, 1.2 * Math.PI, 1.8 * Math.PI); g.stroke(); }
    else if (expr === 'shocked' || expr === 'scared') { g.fillStyle = '#4a1818'; g.beginPath(); g.ellipse(128, 182, 20, 28, 0, 0, 7); g.fill(); }
    else if (expr === 'sleep') { g.beginPath(); g.moveTo(108, 178); g.lineTo(148, 178); g.stroke(); }
    if (expr === 'happy' || expr === 'smile') { g.fillStyle = 'rgba(255,110,110,.35)'; g.beginPath(); g.arc(62, 150, 16, 0, 7); g.arc(194, 150, 16, 0, 7); g.fill(); }
  });
  return FACES[key];
}

// ---------- characters ----------
// opts: skin, shirt, pants, shoes, hair ('short'|'long'|'bald'|'bun'|'spiky'), hairColor, hat ('cap'|'top'|'crown'|null), hatColor,
//       outfit extras: tie, chain (gold), glasses, beard, scale
const SKINS = ['#f2c9a0', '#e0ac7e', '#c68a5a', '#8d5a3b', '#5e3a26', '#ffd9b8'];
export function makeChar(o = {}) {
  const skin = o.skin || SKINS[(rand() * SKINS.length) | 0];
  const root = new THREE.Group(), body = new THREE.Group(); root.add(body);
  const sk = plastic(skin), sh = plastic(o.shirt || '#2f7cf6'), pa = plastic(o.pants || '#2b3442'), sho = plastic(o.shoes || '#1d1d22');
  const box = (w, h, d, m, x, y, z, p = body) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; p.add(b); return b; };
  // legs pivot at the hip, arms at the shoulder
  const leg = s => { const g = new THREE.Group(); g.position.set(s * 0.26, 1.0, 0); body.add(g); box(0.48, 0.82, 0.5, pa, 0, -0.41, 0, g); box(0.5, 0.2, 0.6, sho, 0, -0.9, 0.04, g); return g; };
  const arm = s => { const g = new THREE.Group(); g.position.set(s * 0.73, 1.92, 0); body.add(g); box(0.44, 0.62, 0.48, sh, 0, -0.26, 0, g); box(0.4, 0.42, 0.44, sk, 0, -0.78, 0, g); return g; };
  const L = leg(-1), R = leg(1);
  box(1.0, 1.0, 0.56, sh, 0, 1.5, 0);
  const AL = arm(-1), AR = arm(1);
  const head = new THREE.Group(); head.position.set(0, 2.0, 0); body.add(head);
  const faceMats = () => [sk, sk, sk, sk, new THREE.MeshStandardMaterial({ map: faceTex(o.face || 'smile', skin), roughness: 0.55 }), sk];
  const hd = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.86, 0.86), faceMats()); hd.position.y = 0.48; hd.castShadow = true; head.add(hd);
  const hc = plastic(o.hairColor || '#2a1d14');
  if (o.hair === 'long') { box(0.98, 0.3, 0.94, hc, 0, 0.98, -0.02, head); box(0.98, 0.95, 0.24, hc, 0, 0.45, -0.38, head); for (const s of [-1, 1]) box(0.14, 0.75, 0.75, hc, s * 0.5, 0.55, -0.06, head); }
  else if (o.hair === 'bun') { box(0.96, 0.28, 0.92, hc, 0, 0.97, -0.02, head); box(0.4, 0.36, 0.4, hc, 0, 1.2, -0.25, head); }
  else if (o.hair === 'spiky') { box(0.96, 0.24, 0.92, hc, 0, 0.98, -0.02, head); for (let i = 0; i < 5; i++) { const s = box(0.2, 0.28, 0.2, hc, -0.36 + i * 0.18, 1.18, 0.1, head); s.rotation.z = (i - 2) * 0.15; } }
  else if (o.hair !== 'bald') { box(0.96, 0.26, 0.92, hc, 0, 0.97, -0.02, head); box(0.96, 0.4, 0.2, hc, 0, 0.75, -0.36, head); box(0.96, 0.12, 0.12, hc, 0, 0.86, 0.43, head); }
  const hat = plastic(o.hatColor || '#d33a2c');
  if (o.hat === 'cap') { box(0.98, 0.26, 0.94, hat, 0, 1.03, -0.01, head); box(0.9, 0.06, 0.38, hat, 0, 0.92, 0.6, head); }
  if (o.hat === 'top') { box(0.98, 0.06, 0.98, hat, 0, 0.94, 0, head); box(0.66, 0.6, 0.66, hat, 0, 1.25, 0, head); }
  if (o.hat === 'crown') { const gold = plastic('#ffcc33', { metalness: 0.8, roughness: 0.25 }); box(0.8, 0.22, 0.8, gold, 0, 1.06, 0, head); for (const [x, z] of [[-0.3, 0.3], [0.3, 0.3], [-0.3, -0.3], [0.3, -0.3]]) box(0.16, 0.22, 0.16, gold, x, 1.25, z, head); }
  if (o.glasses) { const gm = plastic('#111'); for (const s of [-1, 1]) box(0.28, 0.2, 0.04, gm, s * 0.2, 0.55, 0.45, head); box(0.8, 0.04, 0.04, gm, 0, 0.6, 0.45, head); }
  if (o.beard) box(0.86, 0.26, 0.1, hc, 0, 0.18, 0.43, head);
  if (o.tie) box(0.16, 0.55, 0.04, plastic(o.tie), 0, 1.62, 0.3);
  if (o.chain) { const g = plastic('#ffcc33', { metalness: 0.9, roughness: 0.2, emissive: '#553300' }); box(0.6, 0.06, 0.04, g, 0, 1.8, 0.3); box(0.18, 0.18, 0.05, g, 0, 1.55, 0.3); }
  if (o.belly) box(0.9, 0.6, 0.25, sh, 0, 1.35, 0.3);
  root.scale.setScalar(o.scale || 1);
  const c = { root, body, head, L, R, AL, AR, hd, skin, face: o.face || 'smile' };
  c.setFace = expr => { if (expr === c.face) return; c.face = expr; hd.material[4].map = faceTex(expr, skin); hd.material[4].needsUpdate = true; };
  return c;
}

// pose(c, name, t, k): name idle|walk|run|wave|point|cheer|shocked|sad|sit|think|cry|dance ; t = time (s); k = blend 0..1 handled by caller
export function pose(c, name, t, speed = 1) {
  const s = Math.sin(t * 7 * speed), b = Math.sin(t * 2.2);
  const P = { body: [0, 0, 0], y: 0, L: 0, R: 0, AL: [0, 0, 0], AR: [0, 0, 0], head: [0, 0, 0] };
  if (name === 'walk') { P.L = s * 0.6; P.R = -s * 0.6; P.AL = [-s * 0.6, 0, 0]; P.AR = [s * 0.6, 0, 0]; P.y = Math.abs(s) * 0.06; }
  else if (name === 'run') { const r = Math.sin(t * 12 * speed); P.L = r * 1.0; P.R = -r * 1.0; P.AL = [-r * 1.1, 0, 0]; P.AR = [r * 1.1, 0, 0]; P.y = Math.abs(r) * 0.15; P.body = [0.15, 0, 0]; }
  else if (name === 'wave') { P.AR = [0, 0, 2.6 + Math.sin(t * 9) * 0.35]; P.head = [0, 0, 0.08]; }
  else if (name === 'point') { P.AR = [-1.5, 0, 0]; }
  else if (name === 'cheer') { const j = Math.abs(Math.sin(t * 6)); P.AL = [0, 0, -2.7]; P.AR = [0, 0, 2.7]; P.y = j * 0.35; P.L = -j * 0.3; P.R = -j * 0.3; }
  else if (name === 'shocked') { P.AL = [-0.3, 0, -0.9]; P.AR = [-0.3, 0, 0.9]; P.head = [-0.15, 0, 0]; P.body = [-0.08, 0, 0]; }
  else if (name === 'sad') { P.head = [0.35, 0, 0]; P.AL = [0.1, 0, -0.05]; P.AR = [0.1, 0, 0.05]; P.body = [0.12, 0, 0]; }
  else if (name === 'cry') { P.head = [0.3, 0, 0]; P.AL = [-2.3, 0, 0.5]; P.AR = [-2.3, 0, -0.5]; P.body = [0.15 + Math.sin(t * 14) * 0.03, 0, 0]; }
  else if (name === 'think') { P.AR = [-2.2, 0, -0.6]; P.head = [-0.1, 0.25, 0.1]; }
  else if (name === 'sit') { P.L = -1.57; P.R = -1.57; P.y = -0.5; P.AL = [-0.6, 0, 0]; P.AR = [-0.6, 0, 0]; }
  else if (name === 'dance') { const d = Math.sin(t * 8); P.AL = [0, 0, -1.4 - d * 0.8]; P.AR = [0, 0, 1.4 - d * 0.8]; P.body = [0, d * 0.3, d * 0.12]; P.y = Math.abs(d) * 0.12; }
  else if (name === 'scared') { const sh = Math.sin(t * 40) * 0.02; P.AL = [-1.4, 0, -0.3]; P.AR = [-1.4, 0, 0.3]; P.body = [-0.1, 0, sh]; P.L = 0.1; P.R = -0.1; }
  else { P.AL = [0, 0, -0.06 - b * 0.03]; P.AR = [0, 0, 0.06 + b * 0.03]; P.y = b * 0.015; P.head = [0, Math.sin(t * 0.7) * 0.12, 0]; }
  c.body.rotation.set(...P.body); c.body.position.y = P.y; c.L.rotation.x = P.L; c.R.rotation.x = P.R;
  c.AL.rotation.set(...P.AL); c.AR.rotation.set(...P.AR); c.head.rotation.set(...P.head);
}

// ---------- props ----------
const mbox = (w, h, d, m, x, y, z, p) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; p.add(b); return b; };
export const box = mbox;
export function ground(scene, color = '#58b84a', size = 800) {
  const g = new THREE.Mesh(new THREE.PlaneGeometry(size, size, 60, 60).rotateX(-Math.PI / 2), plastic(color, { roughness: 0.9 }));
  g.receiveShadow = true; scene.add(g); return g;
}
// straight road along x at z, with sidewalks either side
export function road(scene, z = 0, len = 400, w = 8) {
  const g = new THREE.Group(); scene.add(g); g.position.z = z;
  mbox(len, 0.2, w, plastic('#3a3d44', { roughness: 0.9 }), 0, 0.0, 0, g);
  for (let x = -len / 2; x < len / 2; x += 6) mbox(3, 0.04, 0.25, plastic('#ffd23a'), x, 0.12, 0, g);
  for (const s of [-1, 1]) mbox(len, 0.35, 3, plastic('#c9ccd2'), 0, 0.08, s * (w / 2 + 1.5), g);
  return g;
}
// house: style 'normal' | 'mansion' | 'shack' ; returns group (front faces +z)
export function house(style = 'normal', o = {}) {
  const g = new THREE.Group(), wall = plastic(o.wall || (style === 'shack' ? '#8a6a4a' : style === 'mansion' ? '#f4efe6' : '#f2d27a'));
  const roof = plastic(o.roof || (style === 'shack' ? '#6b5a48' : style === 'mansion' ? '#3c4a66' : '#c2412f'));
  const win = plastic('#9fd3ff', { roughness: 0.1, metalness: 0.2, emissive: o.lit ? '#ffcc66' : '#000', emissiveIntensity: o.lit ? 1.4 : 0 });
  const trim = plastic('#ffffff'), door = plastic(o.door || '#2e5fd8');
  if (style === 'mansion') {
    mbox(22, 10, 12, wall, 0, 5, 0, g); mbox(23, 1, 13, roof, 0, 10.5, 0, g); mbox(8, 4, 13, wall, 0, 12.5, 0, g); mbox(9, 0.8, 14, roof, 0, 15, 0, g);
    for (let i = -3; i <= 3; i++) if (i) for (const y of [3, 7.3]) mbox(1.8, 2.2, 0.2, win, i * 2.9, y, 6.05, g);
    mbox(3, 4.4, 0.3, door, 0, 2.2, 6.1, g); for (const x of [-3.2, -1.8, 1.8, 3.2]) mbox(0.7, 9.6, 0.7, trim, x, 4.8, 7.4, g); mbox(8, 0.8, 3, trim, 0, 9.9, 7.2, g);
    mbox(9, 0.4, 3, trim, 0, 0.2, 7.5, g);
  } else if (style === 'shack') {
    const s = mbox(7, 4.2, 6, wall, 0, 2.1, 0, g); s.rotation.z = 0.02;
    const r = mbox(8, 0.4, 7.5, roof, 0, 4.5, 0, g); r.rotation.z = 0.08;
    mbox(1.8, 3, 0.15, plastic('#5a4030'), -1.2, 1.5, 3.05, g); mbox(1.4, 1.2, 0.15, plastic('#2a2f3a'), 1.8, 2.5, 3.05, g);
    for (let i = 0; i < 6; i++) mbox(0.1, 4.1, 0.1, plastic('#5e4632'), -3.3 + i * 1.3, 2.05, 3.03, g);
  } else {
    mbox(10, 5.5, 8, wall, 0, 2.75, 0, g);
    const r1 = mbox(11.5, 0.4, 5.4, roof, 0, 6.6, 2.1, g); r1.rotation.x = 0.55; const r2 = mbox(11.5, 0.4, 5.4, roof, 0, 6.6, -2.1, g); r2.rotation.x = -0.55;
    mbox(1.8, 3.2, 0.2, door, 0, 1.6, 4.05, g); for (const x of [-3, 3]) { mbox(2, 1.8, 0.2, win, x, 3, 4.05, g); mbox(2.3, 0.2, 0.3, trim, x, 1.95, 4.15, g); }
    mbox(3.4, 0.3, 2, trim, 0, 0.15, 5, g);
  }
  return g;
}
export function tree(s = 1) {
  const g = new THREE.Group(); mbox(0.8 * s, 3 * s, 0.8 * s, plastic('#7a5534'), 0, 1.5 * s, 0, g);
  const leaf = plastic(['#3f9a3a', '#4fae45', '#358a3a'][(rand() * 3) | 0]);
  const a = new THREE.Mesh(new THREE.SphereGeometry(2.2 * s, 10, 8), leaf); a.position.y = 4.4 * s; a.castShadow = true; g.add(a);
  const b = new THREE.Mesh(new THREE.SphereGeometry(1.5 * s, 10, 8), leaf); b.position.set(1.2 * s, 3.8 * s, 0.5 * s); b.castShadow = true; g.add(b);
  return g;
}
export function lamp(on = 1) {
  const g = new THREE.Group(); mbox(0.25, 5, 0.25, plastic('#2b2e35'), 0, 2.5, 0, g);
  const bulb = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.9, 0.7), plastic('#fff3c4', { emissive: '#ffcf70', emissiveIntensity: 2.5 * on })); bulb.position.y = 5.3; g.add(bulb);
  if (on) { const l = new THREE.PointLight(0xffc070, 12 * on, 14, 1.6); l.position.y = 5; g.add(l); }
  return g;
}
export function car(color = '#e23b3b') {
  const g = new THREE.Group(), b = plastic(color, { roughness: 0.3 }), gl = plastic('#20303f', { roughness: 0.1 });
  mbox(4.4, 1.1, 2.1, b, 0, 0.9, 0, g); mbox(2.4, 0.9, 1.9, gl, -0.2, 1.9, 0, g);
  for (const x of [-1.4, 1.4]) for (const z of [-1, 1]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 0.35, 14).rotateX(Math.PI / 2), plastic('#141414')); w.position.set(x, 0.45, z); g.add(w); }
  for (const z of [-0.65, 0.65]) mbox(0.08, 0.25, 0.45, plastic('#fff6d0', { emissive: '#fff2b0', emissiveIntensity: 1.5 }), 2.22, 1.0, z, g);
  return g;
}
// a pile/stack of cash, coins etc.
export function cash(n = 6) { const g = new THREE.Group(), m = plastic('#3fae4a'), band = plastic('#e9f5e0');
  for (let i = 0; i < n; i++) { const s = mbox(1.2, 0.18, 0.6, m, (rand() - 0.5) * 0.2, 0.09 + i * 0.19, (rand() - 0.5) * 0.2, g); s.rotation.y = (rand() - 0.5) * 0.3; mbox(0.2, 0.19, 0.62, band, 0, 0, 0, s); } return g; }
export function coin() { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 0.1, 24).rotateX(Math.PI / 2), plastic('#ffc933', { metalness: 0.9, roughness: 0.25, emissive: '#664400' })); m.castShadow = true; return m; }

// ---------- camera helper: shot list ----------
// shots: [{ t, pos:[x,y,z], tgt:[x,y,z], fov?, dolly?:[dx,dy,dz] }] ; returns setter(t)
export function shots(camera, list, getTarget) {
  return t => { let k = 0; while (k + 1 < list.length && t >= list[k + 1].t) k++;
    const s = list[k], nx = list[k + 1] ? list[k + 1].t : s.t + 4, u = clamp((t - s.t) / (nx - s.t));
    const d = s.dolly || [0, 0, 0], p = s.pos, g = getTarget ? getTarget(s, t) : s.tgt;
    camera.position.set(p[0] + d[0] * u, p[1] + d[1] * u, p[2] + d[2] * u); camera.lookAt(g[0], g[1], g[2]);
    camera.fov = s.fov || 40; camera.updateProjectionMatrix(); return k; };
}

// flat sign with text (canvas texture); returns mesh facing +z
export function sign(text, w = 6, h = 1.5, bg = '#1e3a8a', fg = '#ffffff', font = 'bold 120px sans-serif') {
  const t = canvasTex(1024, Math.round(1024 * h / w), (g, cw, ch) => { g.fillStyle = bg; g.fillRect(0, 0, cw, ch); g.fillStyle = fg; g.font = font;
    g.textAlign = 'center'; g.textBaseline = 'middle'; let f = parseInt(font.match(/(\d+)px/)[1]);
    while (g.measureText(text).width > cw * 0.9 && f > 20) { f -= 4; g.font = font.replace(/\d+px/, f + 'px'); } g.fillText(text, cw / 2, ch / 2); });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: t, roughness: 0.6 })); return m;
}
export { canvasTex };

// screen-space overlays: speech bubbles over 3D anchors, and centre badges. Needs #ui div and the CSS in story.css.
export function overlays(camera) {
  const ui = document.getElementById('ui'), items = [], v = new THREE.Vector3();
  const bubble = (html, obj, t0, t1, lift = 0.6) => { const el = document.createElement('div'); el.className = 'bub'; el.innerHTML = html; ui.appendChild(el); items.push({ el, obj, t0, t1, lift, kind: 'b' }); };
  const badge = (html, t0, t1, y = 330, cls = '') => { const el = document.createElement('div'); el.className = 'badge ' + cls; el.innerHTML = html; ui.appendChild(el); items.push({ el, t0, t1, y, kind: 'g' }); };
  const update = t => { for (const it of items) {
    const on = t >= it.t0 && t < it.t1; it.el.style.display = on ? 'block' : 'none'; if (!on) continue;
    const a = clamp((t - it.t0) / 0.18), pop = a < 1 ? 0.4 + 0.75 * a - 0.15 * Math.sin(a * Math.PI) : 1 + 0.03 * Math.sin((t - it.t0) * 5);
    const f = clamp((it.t1 - t) / 0.12);
    if (it.kind === 'b') { it.obj.getWorldPosition(v); v.y += it.lift; v.project(camera);
      if (v.z > 1) { it.el.style.display = 'none'; continue; }
      const x = clamp((v.x * 0.5 + 0.5) * W, 250, W - 250), y = clamp((-v.y * 0.5 + 0.5) * H, 260, H - 700);
      it.el.style.left = x + 'px'; it.el.style.top = y + 'px'; it.el.style.transform = `translate(-50%,-100%) scale(${pop * f})`; }
    else { it.el.style.top = it.y + 'px'; it.el.style.transform = `translateX(-50%) scale(${pop * f}) rotate(-3deg)`; } } };
  return { bubble, badge, update };
}
