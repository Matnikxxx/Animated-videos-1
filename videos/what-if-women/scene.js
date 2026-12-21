// "What if every woman on Earth disappeared?" — no narration; counter + captions over a sequence of 3D sets.
// Deterministic: window.renderAt(seconds). Population figures: UN WPP 2024 (start) + a simple men-only ageing model (see PUBLISHING.md).
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { Sky } from 'three/addons/objects/Sky.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const [W, H] = window.SIZE || [1080, 1920];
// ---------- timeline ----------
const S = { // scene start times (s)
  crowd: 0, vanish: 10.5, hospital: 19, nursery: 30, school: 41, port: 52, kitchen: 63, lab: 75, ruins: 87, snow: 99, out: 113, end: 119, END: 127,
};
const END = S.END;
const CAPS = [
  [5.0, 9.3, 'A normal night. 8.2 billion people on Earth.'],
  [12.0, 15.5, 'In one instant, every woman is gone.'],
  [15.7, 19.0, 'Half of humanity. Over 4 billion people.'],
  [19.5, 23.0, 'Hospitals are hit first.'],
  [23.2, 26.6, 'Two in three health workers were women.'],
  [26.8, 30.0, 'So were 85% of all nurses.'],
  [30.5, 34.0, 'About 250 babies were born every minute.'],
  [34.2, 37.6, 'Now there will never be another.'],
  [37.8, 41.0, 'This boy was born one minute before it happened.'],
  [41.5, 45.0, 'Schools lose most of their teachers.'],
  [45.2, 48.6, '94% of preschool teachers were women.'],
  [48.8, 52.0, 'Over a billion boys still need someone to care for them.'],
  [52.5, 56.0, 'About 40% of the world’s workers have vanished.'],
  [56.2, 59.6, 'Farms, factories and shops fall silent.'],
  [59.8, 63.0, 'Supply chains start to break.'],
  [63.5, 67.0, 'Cooking. Cleaning. Raising kids. Caring for parents.'],
  [67.2, 71.0, 'Women did 3 of every 4 hours of this unpaid work.'],
  [71.2, 75.0, 'Now it all falls on the men left behind.'],
  [75.5, 79.0, 'Scientists race to save the human species.'],
  [79.2, 83.0, 'But every person begins as an egg, inside a womb.'],
  [83.2, 87.0, 'Without women, no new person can ever be made.'],
  [87.5, 91.0, 'Year 50. The youngest person alive is 50.'],
  [91.2, 95.0, 'There is no one young left to keep the world running.'],
  [95.2, 99.0, 'Year 80. Fewer than 300 million people remain.'],
  [99.5, 103.0, 'Year 100. Fewer than 2 million.'],
  [103.2, 107.0, 'Year 114.'],
  [107.2, 112.6, 'The baby from that nursery is the last human on Earth.'],
  [114.0, 118.4, 'And then there was no one.'],
];
// population of men only after the vanishing (simple ageing model, no births): [year, people]
const POP = [[0, 4137000000], [1, 4110943471], [5, 4002537567], [10, 3844924222], [20, 3452656222], [30, 2970366044], [40, 2422414399], [50, 1835701110], [60, 1245928926], [70, 702703370], [80, 277888047], [90, 51959506], [100, 1748509], [105, 86571], [110, 883], [112, 74], [114, 1]];
const popAt = y => { if (y <= 0) return POP[0][1]; for (let i = 1; i < POP.length; i++) if (y <= POP[i][0]) { const [y0, p0] = POP[i - 1], [y1, p1] = POP[i]; return Math.exp(Math.log(p0) + (Math.log(p1) - Math.log(p0)) * (y - y0) / (y1 - y0)); } return 1; };
// story-time (years since the vanishing) at each video second
const YEARS = [[S.vanish, 0], [S.hospital, 0.001], [S.lab, 0.02], [S.lab + 6, 1], [S.ruins, 1.2], [S.ruins + 1, 50], [S.ruins + 8, 52], [S.ruins + 8.4, 80], [S.snow, 82], [S.snow + 0.5, 100], [S.snow + 4.2, 101], [S.snow + 4.4, 114], [S.out, 114.2]];

// ---------- helpers ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const smooth = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const ramp = (t, a, b) => smooth((t - a) / (b - a));
const win = (t, a, b, f = 0.4) => ramp(t, a, a + f) * (1 - ramp(t, b - f, b));
const lerp = (a, b, x) => a + (b - a) * x;
const keys = (t, ks) => { if (t <= ks[0][0]) return ks[0][1]; for (let i = 1; i < ks.length; i++) if (t <= ks[i][0]) return lerp(ks[i - 1][1], ks[i][1], (t - ks[i - 1][0]) / (ks[i][0] - ks[i - 1][0])); return ks[ks.length - 1][1]; };
let rng = 2024; const rand = () => ((rng = (rng * 16807) % 2147483647) - 1) / 2147483646;
const pick = a => a[Math.floor(rand() * a.length)];
const fmt = n => Math.round(n).toLocaleString('en-US');

// ---------- renderer ----------
const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
document.body.prepend(renderer.domElement);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(45, W / H, 0.05, 4000);
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 }));
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.4, 0.5, 0.92); composer.addPass(bloom);
composer.addPass(new OutputPass());

// ---------- shared materials / textures ----------
const matCache = {};
const std = (c, o = {}) => { const k = c + JSON.stringify(o); return matCache[k] ||= new THREE.MeshStandardMaterial({ color: c, roughness: 0.7, ...o }); };
const glow = (c, i = 1) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(i), toneMapped: false });
function mesh(geo, m, parent, x = 0, y = 0, z = 0, shadow = true) { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = shadow; parent.add(o); return o; }
const boxG = (w, h, d) => new THREE.BoxGeometry(w, h, d);
function canvasTex(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
const winTex = (litPct, seed, warm = '#ffcf8a') => canvasTex(512, 512, (g) => { // 8x8 windows
  g.fillStyle = '#000'; g.fillRect(0, 0, 512, 512); let r = seed;
  for (let j = 0; j < 8; j++) for (let i = 0; i < 8; i++) { r = (r * 16807) % 2147483647; if (r % 100 < litPct) { g.fillStyle = r % 9 ? warm : '#cfe0ff'; g.fillRect(i * 64 + 14, j * 64 + 12, 36, 40); } }
});
const facadeTex = canvasTex(512, 512, (g) => { g.fillStyle = '#fff'; g.fillRect(0, 0, 512, 512); for (let j = 0; j < 8; j++) for (let i = 0; i < 8; i++) { g.fillStyle = '#20242a'; g.fillRect(i * 64 + 14, j * 64 + 12, 36, 40); } });
facadeTex.wrapS = facadeTex.wrapT = THREE.RepeatWrapping;
function building(parent, x, z, w, d, h, color, lit, seed) {
  const em = winTex(lit, seed); em.wrapS = em.wrapT = THREE.RepeatWrapping; em.repeat.set(w / 8, h / 8);
  const map = facadeTex.clone(); map.repeat.set(w / 8, h / 8); map.needsUpdate = true;
  const m = new THREE.MeshStandardMaterial({ color, map, emissiveMap: em, emissive: 0xffffff, emissiveIntensity: 1.2, roughness: 0.8 });
  return mesh(boxG(w, h, d), m, parent, x, h / 2, z);
}

// ---------- people ----------
const SKIN = [0xf1c7a5, 0xe0ac86, 0xc68e64, 0x9a6640, 0x70482c, 0x4e3220];
const HAIR = [0x1c1612, 0x3a2618, 0x6b4a2a, 0xb08a52, 0x2a2a2a];
const CLOTH = [0x2f4b7c, 0x8c2f39, 0x3d6b4f, 0xd9a441, 0x5a3e7a, 0x22252b, 0xe8e2d6, 0x6f8fa6, 0xb5543b, 0x31343a];
// a single figure (for close shots). pose: 'stand' | 'sit' | 'headInHands' | 'baby'
function person({ skin = pick(SKIN), top = pick(CLOTH), legs = 0x2b2f36, hair = pick(HAIR), grey = 0, s = 1, pose = 'stand', coat = false } = {}) {
  const g = new THREE.Group(); g.scale.setScalar(s);
  const sk = std(skin, { roughness: 0.6 }), tp = std(coat ? 0xf2f2f0 : top), lg = std(legs), hr = std(grey ? new THREE.Color(hair).lerp(new THREE.Color(0xd8d8d8), grey).getHex() : hair, { roughness: 0.9 });
  const sit = pose !== 'stand';
  for (const sx of [-0.1, 0.1]) {
    if (!sit) mesh(new THREE.CapsuleGeometry(0.075, 0.72, 4, 10), lg, g, sx, 0.47, 0);
    else { mesh(new THREE.CapsuleGeometry(0.075, 0.36, 4, 10), lg, g, sx, 0.25, 0.2); const th = mesh(new THREE.CapsuleGeometry(0.08, 0.36, 4, 10), lg, g, sx, 0.5, 0.05); th.rotation.x = Math.PI / 2; }
  }
  const ty = sit ? 0.86 : 1.18;
  const torso = mesh(new THREE.CapsuleGeometry(0.17, coat ? 0.5 : 0.36, 4, 14), tp, g, 0, ty, 0); torso.scale.z = 0.7;
  if (coat) mesh(new THREE.CylinderGeometry(0.2, 0.26, 0.5, 14), tp, g, 0, ty - 0.35, 0);
  const head = new THREE.Group(); head.position.set(0, ty + 0.42, 0); g.add(head);
  mesh(new THREE.SphereGeometry(0.115, 20, 14), sk, head).scale.set(0.95, 1.1, 1);
  const hc = mesh(new THREE.SphereGeometry(0.122, 20, 12, 0, Math.PI * 2, 0, Math.PI * 0.55), hr, head, 0, 0.02, -0.005); hc.scale.set(1, 1.05, 1.03);
  const eye = std(0x1a1410, { roughness: 0.3 });
  for (const ex of [-0.04, 0.04]) mesh(new THREE.SphereGeometry(0.014, 8, 6), eye, head, ex, 0.015, 0.104, false);
  mesh(new THREE.ConeGeometry(0.018, 0.05, 8), sk, head, 0, -0.015, 0.115, false).rotation.x = Math.PI / 2;
  mesh(new THREE.SphereGeometry(0.118, 16, 12), hr, head, 0, 0.0, -0.03).scale.set(1, 1.02, 0.9);
  g.userData.head = head; g.userData.ty = ty;
  const arms = [];
  for (const sx of [-1, 1]) {
    const a = new THREE.Group(); a.position.set(sx * 0.22, ty + 0.2, 0); g.add(a); arms.push(a);
    mesh(new THREE.CapsuleGeometry(0.058, 0.5, 4, 10), tp, a, 0, -0.3, 0);
    mesh(new THREE.SphereGeometry(0.06, 12, 10), sk, a, 0, -0.6, 0);
    a.rotation.z = sx * 0.08;
  }
  if (pose === 'headInHands') { head.rotation.x = 0.6; head.position.z += 0.3; head.position.y -= 0.08; for (const [i, a] of arms.entries()) { a.scale.y = 0.8; a.rotation.x = -2.1; a.rotation.z = (i ? -1 : 1) * 0.35; } torso.rotation.x = 0.35; torso.position.z += 0.06; }
  if (pose === 'sit') for (const a of arms) a.rotation.x = -0.9;
  g.userData.arms = arms;
  return g;
}
function baby(blanket = 0x8fb8e8) { // swaddled newborn lying along +x
  const g = new THREE.Group();
  const b = mesh(new THREE.CapsuleGeometry(0.07, 0.2, 6, 14), std(blanket, { roughness: 0.95 }), g, 0, 0.07, 0); b.rotation.z = Math.PI / 2; b.scale.set(1, 1, 0.85);
  mesh(new THREE.SphereGeometry(0.068, 18, 14), std(0xf0c4a4, { roughness: 0.6 }), g, 0.18, 0.08, 0);
  mesh(new THREE.SphereGeometry(0.07, 16, 10, 0, Math.PI * 2, 0, Math.PI * 0.5), std(blanket, { roughness: 0.95 }), g, 0.19, 0.085, 0).rotation.z = -1.2;
  return g;
}

// ---------- sets (each far apart; only the active one is visible) ----------
const sets = {};
function newSet(name, x, bg, fog) { const g = new THREE.Group(); g.position.x = x; g.visible = false; scene.add(g); sets[name] = { g, bg: new THREE.Color(bg), fog }; return g; }

// ===== 1. city square at night with a crowd (and later: snow, empty) =====
const city = newSet('crowd', 0, 0x0b1222, [0x141c30, 0.012]);
const cityGround = mesh(boxG(140, 0.2, 140), std(0x2b2c30, { roughness: 0.55, metalness: 0.1 }), city, 0, -0.1, 0);
{ // tiled plaza
  const t = canvasTex(512, 512, g => { g.fillStyle = '#5c5a58'; g.fillRect(0, 0, 512, 512); g.strokeStyle = '#3b3a39'; g.lineWidth = 4; for (let i = 0; i <= 8; i++) { g.beginPath(); g.moveTo(i * 64, 0); g.lineTo(i * 64, 512); g.stroke(); g.beginPath(); g.moveTo(0, i * 64); g.lineTo(512, i * 64); g.stroke(); } });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(30, 30); cityGround.material = new THREE.MeshStandardMaterial({ map: t, roughness: 0.45, metalness: 0.15, color: 0x9a9a9a });
}
const cityB = [];
for (const [x, z, w, d, h] of [[-28, -20, 14, 14, 60], [-30, 2, 12, 16, 42], [-29, 22, 14, 14, 75], [28, -22, 14, 14, 52], [30, 0, 12, 14, 88], [29, 22, 14, 14, 46], [-12, -38, 16, 12, 70], [8, -40, 14, 12, 95], [26, -42, 12, 12, 64], [-34, -42, 12, 12, 58]])
  cityB.push(building(city, x, z, w, d, h, pick([0x3a3f4a, 0x4a4540, 0x2e3440, 0x55504a]), 55, Math.floor(rand() * 1e6)));
const screenTex = (c1, c2, text) => canvasTex(512, 768, (g) => { const gr = g.createLinearGradient(0, 0, 512, 768); gr.addColorStop(0, c1); gr.addColorStop(1, c2); g.fillStyle = gr; g.fillRect(0, 0, 512, 768);
  g.fillStyle = 'rgba(255,255,255,0.9)'; g.font = 'bold 92px sans-serif'; g.textAlign = 'center'; text.split('\n').forEach((l, i) => g.fillText(l, 256, 320 + i * 110)); });
const screens = [];
for (const [x, y, z, ry, w, h, tex] of [[-21.9, 26, -20, Math.PI / 2, 10, 15, screenTex('#ff3d7f', '#5a1bff', 'CITY\nLIGHTS')], [21.9, 30, -22, -Math.PI / 2, 10, 15, screenTex('#00c2ff', '#004d7a', 'NEW\nYEAR')], [22.9, 20, 0, -Math.PI / 2, 9, 13, screenTex('#ffb000', '#ff4d00', 'LIVE\nSHOW')], [-22.9, 18, 2, Math.PI / 2, 9, 13, screenTex('#2bd96b', '#05603a', 'MUSIC\nFEST')]]) {
  const m = mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex, toneMapped: false, color: 0xb0b0b0 }), city, x, y, z, false); m.rotation.y = ry; screens.push(m);
}
const lampPosts = [];
for (let i = 0; i < 10; i++) { const x = i < 5 ? -16 : 16, z = -24 + (i % 5) * 12;
  mesh(new THREE.CylinderGeometry(0.12, 0.15, 6, 10), std(0x1d1f22, { metalness: 0.6 }), city, x, 3, z);
  const bulb = mesh(new THREE.SphereGeometry(0.4, 16, 12), glow(0xffd9a0, 3), city, x, 6.2, z, false); lampPosts.push(bulb); }
const cityLights = [];
for (const [x, z, c] of [[-10, -10, 0xffb070], [10, 10, 0xff7ab0], [0, -25, 0x80b0ff], [12, -12, 0xffd090], [-12, 12, 0x9ad0ff]]) { const l = new THREE.PointLight(c, 60, 45, 1.6); l.position.set(x, 9, z); city.add(l); cityLights.push(l); }
const cityHemi = new THREE.HemisphereLight(0x3a4a7a, 0x1a1a1a, 0.6); city.add(cityHemi);
const cityKey = new THREE.DirectionalLight(0xa0b8ff, 0.5); cityKey.position.set(-20, 40, 25); city.add(cityKey);
// crowd: instanced parts; ~half are women (longer hair, skirts/dresses)
const NC = 1500, crowd = [];
const cG = { legs: new THREE.CapsuleGeometry(0.17, 0.7, 3, 8).translate(0, 0.52, 0), torso: new THREE.CapsuleGeometry(0.19, 0.38, 3, 10).translate(0, 1.2, 0), head: new THREE.SphereGeometry(0.12, 12, 10).translate(0, 1.62, 0),
  hair: new THREE.SphereGeometry(0.13, 12, 8, 0, Math.PI * 2, 0, Math.PI * 0.55).translate(0, 1.64, 0), longHair: new THREE.CapsuleGeometry(0.11, 0.25, 3, 8).translate(0, 1.5, -0.06), arm: new THREE.CapsuleGeometry(0.055, 0.55, 3, 6) };
const cM = (n, g) => { const m = new THREE.InstancedMesh(g, new THREE.MeshStandardMaterial({ roughness: 0.75 }), n); m.castShadow = false; m.receiveShadow = false; city.add(m); return m; };
const IM = { legs: cM(NC, cG.legs), torso: cM(NC, cG.torso), head: cM(NC, cG.head), hair: cM(NC, cG.hair), longHair: cM(NC, cG.longHair), armL: cM(NC, cG.arm), armR: cM(NC, cG.arm) };
for (let i = 0; i < NC; i++) {
  let x, z; do { x = (rand() - 0.5) * 30; z = (rand() - 0.5) * 48; } while (Math.abs(x) < 2.5 && z > 6 && z < 14); // a gap near the camera
  const woman = rand() < 0.5;
  crowd.push({ x, z, ry: (rand() - 0.5) * 1.2 + Math.PI * 0.0, woman, s: woman ? 0.93 + rand() * 0.08 : 0.98 + rand() * 0.1, ph: rand() * 6.28, cheer: rand() < 0.35, gone: 10.6 + rand() * 1.0,
    top: pick(CLOTH), legs: woman && rand() < 0.5 ? pick(CLOTH) : pick([0x22252b, 0x2b3a55, 0x3a3330, 0x4a4a4a]), skin: pick(SKIN), hair: pick(HAIR) });
}
const c0 = new THREE.Color();
crowd.forEach((p, i) => { IM.legs.setColorAt(i, c0.set(p.legs)); IM.torso.setColorAt(i, c0.set(p.top)); IM.head.setColorAt(i, c0.set(p.skin)); IM.hair.setColorAt(i, c0.set(p.hair)); IM.longHair.setColorAt(i, c0.set(p.hair)); IM.armL.setColorAt(i, c0.set(p.top)); IM.armR.setColorAt(i, c0.set(p.top)); });
// light motes for the vanishing
const NM = 2400, motes = new THREE.InstancedMesh(new THREE.SphereGeometry(0.035, 6, 5), new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }), NM);
motes.frustumCulled = false; city.add(motes);
const women = crowd.filter(p => p.woman);
const moteS = Array.from({ length: NM }, (_, k) => ({ p: women[k % women.length], dx: (rand() - 0.5) * 0.5, dy: rand() * 1.7, dz: (rand() - 0.5) * 0.5, v: 0.6 + rand() * 1.6, sw: rand() * 6.28 }));
// snow (year 100+)
const NS = 1600, snow = new THREE.InstancedMesh(new THREE.SphereGeometry(0.018, 6, 5), new THREE.MeshBasicMaterial({ color: 0xc8d0dc }), NS); snow.frustumCulled = false; city.add(snow);
const snowS = Array.from({ length: NS }, () => ({ x: (rand() - 0.5) * 30, y: rand() * 20, z: (rand() - 0.5) * 30 + 5, v: 0.5 + rand() * 0.7, ph: rand() * 6.28 }));
const snowCover = mesh(boxG(140, 0.05, 140), std(0x8a96a6, { roughness: 0.9 }), city, 0, 0.03, 0); snowCover.visible = false;
const lastMan = person({ skin: SKIN[1], top: 0x3b3430, legs: 0x2a2624, hair: 0x6b5a48, grey: 0.95, pose: 'sit', s: 0.96 }); lastMan.position.set(0.6, 0.0, 6.5); lastMan.rotation.y = 0.15; city.add(lastMan); lastMan.visible = false;
const bench = new THREE.Group(); bench.position.set(0.6, 0, 6.35); city.add(bench); bench.visible = false;
mesh(boxG(1.8, 0.08, 0.5), std(0x5a4632), bench, 0, 0.46, 0.05); mesh(boxG(1.8, 0.5, 0.06), std(0x5a4632), bench, 0, 0.8, -0.2);
for (const x of [-0.8, 0.8]) mesh(boxG(0.08, 0.46, 0.45), std(0x222222, { metalness: 0.6 }), bench, x, 0.23, 0.05);
const lantern = new THREE.Group(); lantern.position.set(1.25, 0.5, 6.55); city.add(lantern); lantern.visible = false;
mesh(boxG(0.16, 0.24, 0.16), new THREE.MeshPhysicalMaterial({ color: 0xffffff, transmission: 0.8, roughness: 0.1, transparent: true, opacity: 0.4 }), lantern, 0, 0.12, 0, false);
const flame = mesh(new THREE.SphereGeometry(0.03, 10, 8), glow(0xffb050, 4), lantern, 0, 0.1, 0, false); flame.scale.y = 1.6;
const lanternL = new THREE.PointLight(0xffa040, 6, 10, 1.8); lanternL.position.set(0, 0.2, 0); lantern.add(lanternL);

// ---- thumbnail-only hero shot (window.THUMB): a woman dissolving into light beside a man reaching for her ----
if (window.THUMB) {
  renderer.localClippingEnabled = true;
  const man = person({ skin: SKIN[2], top: 0x2f4b7c, legs: 0x22252b, hair: 0x1c1612 }); man.position.set(-0.5, 0, 10); man.rotation.y = 1.15; city.add(man);
  man.userData.arms[1].rotation.x = -1.35; man.userData.arms[1].rotation.z = 0.25; man.userData.head.rotation.y = 0.15;
  const her = person({ skin: SKIN[1], top: 0xb5343b, legs: 0xb5343b, hair: 0x3a2618 }); her.position.set(0.45, 0, 10); her.rotation.y = -1.0; city.add(her);
  const hm = std(0x3a2618, { roughness: 0.85 });
  mesh(new THREE.CapsuleGeometry(0.1, 0.32, 4, 12), hm, her.userData.head, 0, -0.18, -0.06).scale.set(1.15, 1, 0.8);
  mesh(new THREE.ConeGeometry(0.34, 0.75, 20, 1, true), std(0xb5343b, { side: THREE.DoubleSide }), her, 0, 0.72, 0);
  her.updateMatrixWorld(true);
  const n = new THREE.Vector3(-0.5, -1, 0).normalize(), c = 1.38; // keep y < 1.38 - 0.5x (woman-local)
  const plane = new THREE.Plane(n, c).applyMatrix4(her.matrixWorld);
  her.traverse(o => { if (o.isMesh) { o.material = o.material.clone(); o.material.clippingPlanes = [plane]; o.material.side = THREE.DoubleSide; } });
  const NP = 1800, dust = new THREE.InstancedMesh(new THREE.SphereGeometry(0.008, 6, 5), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.5, 1.15, 0.7), toneMapped: false }), NP);
  const o = new THREE.Object3D(); let k = 0;
  while (k < NP) {
    const x = (rand() - 0.5) * 0.5, y = 1.0 + rand() * 0.85, z = (rand() - 0.5) * 0.26;
    const cut = c - 0.5 * x; if (y < cut - 0.03) continue;                 // only the missing part
    if (y > 1.47 && (Math.abs(x) > 0.13 || Math.abs(z) > 0.13)) continue;  // head silhouette
    if (y <= 1.47 && Math.abs(x) > 0.25) continue;
    const d = Math.pow(rand(), 1.1) * 1.4, onEdge = Math.abs(y - cut) < 0.06;
    o.position.set(x + d * 0.55 + (rand() - 0.5) * d * 0.4, y + d * 0.55 + (rand() - 0.5) * d * 0.3, z + d * 0.6 + (rand() - 0.5) * d * 0.3);
    o.scale.setScalar((onEdge ? 1.4 : 1) * (1.3 - Math.min(1, d) * 0.8) * (0.5 + rand()));
    o.updateMatrix(); dust.setMatrixAt(k++, o.matrix);
  }
  her.add(dust);
  const halo = new THREE.PointLight(0xffc27a, 1.2, 4, 1.6); halo.position.set(0.2, 1.5, 0.3); her.add(halo);
}

// ===== 2. hospital corridor =====
const hosp = newSet('hospital', 1000, 0x10090a, [0x1a0d0e, 0.02]);
{
  const L = 40;
  mesh(boxG(4, 0.1, L), std(0x9aa3a8, { roughness: 0.25, metalness: 0.05 }), hosp, 0, -0.05, -L / 2 + 4);
  mesh(boxG(4, 0.1, L), std(0xd8dcde), hosp, 0, 3.05, -L / 2 + 4);
  for (const sx of [-1, 1]) {
    mesh(boxG(0.1, 3.1, L), std(0xc9d2d4), hosp, sx * 2, 1.55, -L / 2 + 4);
    mesh(boxG(0.06, 0.12, L), std(0x5d8fa0), hosp, sx * 1.96, 0.95, -L / 2 + 4); // handrail
    for (let k = 0; k < 6; k++) { const z = 1 - k * 6;
      const door = mesh(boxG(0.06, 2.1, 1.3), std(0x7f9fb0), hosp, sx * 1.95, 1.05, z); if (k % 2) door.position.x = sx * 1.98;
      mesh(boxG(0.04, 0.4, 0.5), new THREE.MeshBasicMaterial({ color: 0x9ae0ff, toneMapped: false }), hosp, sx * 1.92, 1.6, z + 0.2, false); }
  }
  for (let k = 0; k < 8; k++) mesh(boxG(1.2, 0.04, 0.6), glow(0xf0f6ff, 0.9), hosp, 0, 3.0, 2 - k * 4.5, false);
  // trolley, bed, wheelchair, scattered papers, IV stand
  const tr = new THREE.Group(); tr.position.set(0.9, 0, -3); tr.rotation.y = 0.4; hosp.add(tr);
  for (const y of [0.35, 0.9]) mesh(boxG(0.6, 0.04, 0.9), std(0xb8c0c6, { metalness: 0.7, roughness: 0.3 }), tr, 0, y, 0);
  for (const [x, z] of [[-0.28, -0.42], [0.28, -0.42], [-0.28, 0.42], [0.28, 0.42]]) mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.9), std(0xb8c0c6, { metalness: 0.7 }), tr, x, 0.45, z);
  for (let k = 0; k < 6; k++) mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.12, 10), std(pick([0xffffff, 0x3c7ad9, 0xe8503a])), tr, -0.2 + k * 0.08, 0.98, 0.1 * (k % 3));
  const bed = new THREE.Group(); bed.position.set(-1.0, 0, -9); bed.rotation.y = -0.25; hosp.add(bed);
  mesh(boxG(0.95, 0.18, 2.0), std(0xe9eef0), bed, 0, 0.62, 0); mesh(boxG(0.9, 0.12, 1.9), std(0xa7c8de, { roughness: 0.9 }), bed, 0, 0.75, 0);
  mesh(boxG(0.95, 0.5, 0.05), std(0xb8c0c6, { metalness: 0.6 }), bed, 0, 0.9, -1.0);
  for (const [x, z] of [[-0.4, -0.9], [0.4, -0.9], [-0.4, 0.9], [0.4, 0.9]]) mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.55), std(0x999999, { metalness: 0.7 }), bed, x, 0.28, z);
  const wc = new THREE.Group(); wc.position.set(1.1, 0, -14); wc.rotation.y = -1.9; hosp.add(wc);
  for (const sx of [-0.3, 0.3]) mesh(new THREE.TorusGeometry(0.3, 0.025, 8, 24), std(0x333333, { metalness: 0.6 }), wc, sx, 0.32, 0).rotation.y = Math.PI / 2;
  mesh(boxG(0.5, 0.06, 0.45), std(0x2a4a6a), wc, 0, 0.5, 0); mesh(boxG(0.5, 0.5, 0.05), std(0x2a4a6a), wc, 0, 0.78, -0.22);
  const paperM = std(0xf4f4ee, { roughness: 0.9 });
  for (let k = 0; k < 26; k++) { const p = mesh(new THREE.PlaneGeometry(0.21, 0.29), paperM, hosp, (rand() - 0.5) * 3, 0.01, 2 - rand() * 16, false); p.rotation.set(-Math.PI / 2, 0, rand() * 6.28); }
  const iv = new THREE.Group(); iv.position.set(-1.5, 0, -1); hosp.add(iv);
  mesh(new THREE.CylinderGeometry(0.015, 0.015, 1.9), std(0xcccccc, { metalness: 0.8 }), iv, 0, 0.95, 0); mesh(boxG(0.12, 0.2, 0.04), new THREE.MeshPhysicalMaterial({ color: 0xe8f4ff, transmission: 0.6, roughness: 0.2 }), iv, 0.06, 1.75, 0);
}
const alarms = [];
for (let k = 0; k < 4; k++) { const l = new THREE.PointLight(0xff2020, 0, 14, 1.6); l.position.set(0, 2.7, -k * 9); hosp.add(l); alarms.push(l);
  mesh(new THREE.SphereGeometry(0.12, 12, 8), glow(0xff3030, 2), hosp, 0.0, 2.95, -k * 9 + 0.6, false); }
const hospFill = new THREE.HemisphereLight(0xdde8ff, 0x3a2a2a, 0.2); hosp.add(hospFill);
const hospLight = new THREE.PointLight(0xe8f0ff, 10, 18, 1.4); hospLight.position.set(0, 2.8, 0); hosp.add(hospLight);

// ===== 3. maternity nursery =====
const nurs = newSet('nursery', 2000, 0x0a0f1c, [0x101624, 0.03]);
let heroBaby, heroCard;
{
  mesh(boxG(10, 0.1, 10), std(0xb89a7a, { roughness: 0.6 }), nurs, 0, -0.05, -2);
  mesh(boxG(10, 3, 0.1), std(0xe9e2f0), nurs, 0, 1.5, -6);
  mesh(boxG(0.1, 3, 10), std(0xdce8f0), nurs, -4, 1.5, -2); mesh(boxG(0.1, 3, 10), std(0xdce8f0), nurs, 4, 1.5, -2);
  // window with night city
  const cityNight = canvasTex(1024, 512, g => { g.fillStyle = '#081024'; g.fillRect(0, 0, 1024, 512); for (let k = 0; k < 70; k++) { const x = rand() * 1024, w = 30 + rand() * 60, h = 100 + rand() * 300; g.fillStyle = '#111a30'; g.fillRect(x, 512 - h, w, h);
    for (let j = 512 - h + 8; j < 500; j += 16) for (let i = x + 5; i < x + w - 8; i += 12) if (rand() < 0.3) { g.fillStyle = rand() < 0.8 ? '#ffd08a' : '#a8c8ff'; g.fillRect(i, j, 6, 8); } } });
  mesh(new THREE.PlaneGeometry(3.6, 1.8), new THREE.MeshBasicMaterial({ map: cityNight, toneMapped: false, color: 0x999999 }), nurs, 0.5, 1.7, -5.94, false);
  for (const [w, h, x, y] of [[3.8, 0.1, 0.5, 2.62], [3.8, 0.1, 0.5, 0.78], [0.1, 1.9, -1.4, 1.7], [0.1, 1.9, 2.4, 1.7], [0.06, 1.8, 0.5, 1.7]]) mesh(boxG(w, h, 0.12), std(0xffffff), nurs, x, y, -5.9);
  const cribM = std(0xf4f1ec, { roughness: 0.5 }), sheet = std(0xffffff, { roughness: 0.95 });
  let n = 0;
  for (let row = 0; row < 2; row++) for (let col = 0; col < 4; col++) {
    const cg = new THREE.Group(); cg.position.set(-2.7 + col * 1.6, 0, -1.2 - row * 2.2); nurs.add(cg); n++;
    mesh(boxG(1.0, 0.06, 0.6), cribM, cg, 0, 0.75, 0); mesh(boxG(0.94, 0.06, 0.54), sheet, cg, 0, 0.8, 0);
    for (const [x, z] of [[-0.48, -0.28], [0.48, -0.28], [-0.48, 0.28], [0.48, 0.28]]) mesh(new THREE.CylinderGeometry(0.02, 0.02, 1.0), cribM, cg, x, 0.5, z);
    for (let k = 0; k < 9; k++) for (const z of [-0.28, 0.28]) mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.3), cribM, cg, -0.4 + k * 0.1, 0.95, z, false);
    mesh(boxG(1.0, 0.03, 0.03), cribM, cg, 0, 1.1, 0.28); mesh(boxG(1.0, 0.03, 0.03), cribM, cg, 0, 1.1, -0.28);
    if ((row === 0 && col === 1) || (row === 1 && col === 3) || (row === 1 && col === 0)) { const b = baby(); b.position.set(-0.1, 0.8, 0); cg.add(b); if (row === 0 && col === 1) heroBaby = b; }
    // name cards: empty cribs keep their cards
    const card = canvasTex(256, 128, g => { g.fillStyle = (row === 0 && col === 1) ? '#cfe3ff' : '#ffffff'; g.fillRect(0, 0, 256, 128); g.fillStyle = '#334'; g.font = 'bold 34px sans-serif'; g.textAlign = 'center';
      g.fillText((row === 0 && col === 1) ? 'BABY BOY' : '—', 128, 58); g.font = '26px sans-serif'; g.fillText((row === 0 && col === 1) ? '11:59 PM' : '', 128, 98); });
    const cm = mesh(new THREE.PlaneGeometry(0.3, 0.15), new THREE.MeshStandardMaterial({ map: card, roughness: 0.6 }), cg, 0, 1.0, 0.295, false); if (row === 0 && col === 1) heroCard = cm;
  }
  const lamp = new THREE.PointLight(0xffc890, 3, 9, 1.6); lamp.position.set(-1.0, 2.6, 0); nurs.add(lamp);
  mesh(new THREE.SphereGeometry(0.2, 16, 12), glow(0xffd8a8, 1.2), nurs, -1.0, 2.8, 0, false);
  nurs.add(new THREE.HemisphereLight(0x8aa0d0, 0x403028, 0.2));
  // mobile above the hero crib
  const mob = new THREE.Group(); mob.position.set(-1.1, 1.75, -1.2); nurs.add(mob); sets.nursery.mobile = mob;
  for (let k = 0; k < 5; k++) { const a = k / 5 * 6.28; mesh(new THREE.SphereGeometry(0.05, 12, 8), std([0xffd36b, 0x8fc6ff, 0xff9fb5, 0xa6e3a1, 0xc9a7ff][k]), mob, Math.cos(a) * 0.22, -0.2, Math.sin(a) * 0.22, false);
    mesh(new THREE.CylinderGeometry(0.002, 0.002, 0.2), std(0xffffff), mob, Math.cos(a) * 0.22, -0.1, Math.sin(a) * 0.22, false); }
  mesh(new THREE.TorusGeometry(0.22, 0.008, 6, 32), std(0xffffff), mob, 0, 0, 0, false).rotation.x = Math.PI / 2;
}

// ===== 4. classroom =====
const school = newSet('school', 3000, 0xbad4ea, [0xcfdfee, 0.015]);
{
  mesh(boxG(12, 0.1, 12), std(0xa77b52, { roughness: 0.55 }), school, 0, -0.05, -3);
  mesh(boxG(12, 3.4, 0.1), std(0xe8e0c8), school, 0, 1.7, -8);
  mesh(boxG(0.1, 3.4, 12), std(0xe8e0c8), school, -5, 1.7, -3);
  const board = canvasTex(1024, 420, g => { g.fillStyle = '#23402f'; g.fillRect(0, 0, 1024, 420); g.strokeStyle = 'rgba(255,255,255,0.85)'; g.fillStyle = 'rgba(255,255,255,0.85)'; g.font = '56px cursive';
    g.fillText('Monday', 60, 90); g.fillText('2 + 3 = 5', 60, 190); g.fillText('7 + 4 = 11', 60, 280); g.font = '44px cursive'; g.fillText('Spelling: friend, family, home', 420, 120); });
  mesh(new THREE.PlaneGeometry(5, 2.05), new THREE.MeshStandardMaterial({ map: board, roughness: 0.9 }), school, 0, 1.75, -7.93);
  mesh(boxG(5.2, 0.08, 0.12), std(0x8a6a48), school, 0, 0.7, -7.9);
  // windows on the right wall: bright daylight panes
  for (let k = 0; k < 3; k++) { mesh(new THREE.PlaneGeometry(2.2, 1.8), glow(0xe8f4ff, 1.4), school, 5.0, 1.9, -6 + k * 3, false).rotation.y = -Math.PI / 2;
    mesh(boxG(0.12, 1.9, 0.08), std(0xffffff), school, 4.98, 1.9, -6 + k * 3); }
  const sun = new THREE.DirectionalLight(0xfff0d8, 3.2); sun.position.set(12, 8, -2); sun.target.position.set(-2, 0, -3); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -8, right: 8, top: 8, bottom: -8 }); school.add(sun, sun.target);
  school.add(new THREE.HemisphereLight(0xeaf2ff, 0x8a6a4a, 1.1));
  // teacher's desk (empty) + chair pushed back
  mesh(boxG(1.6, 0.06, 0.8), std(0x7a5534), school, -2.6, 0.78, -6.6); mesh(boxG(1.5, 0.74, 0.04), std(0x6a4a2c), school, -2.6, 0.4, -6.95);
  mesh(new THREE.SphereGeometry(0.16, 20, 14), std(0x3a7fc0), school, -2.2, 1.0, -6.5); mesh(boxG(0.2, 0.06, 0.28), std(0xc03a2a), school, -2.9, 0.83, -6.5);
  const tc = mesh(boxG(0.45, 0.05, 0.45), std(0x3a3a3a), school, -1.6, 0.48, -6.0); tc.rotation.y = 0.6;
  // rows of desks with boys (some empty seats where girls sat)
  for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) {
    const x = -2.7 + c * 1.6, z = -4.2 + r * 1.5;
    mesh(boxG(0.9, 0.05, 0.55), std(0xc8a46e), school, x, 0.7, z); mesh(boxG(0.05, 0.68, 0.5), std(0x555555, { metalness: 0.5 }), school, x - 0.4, 0.34, z); mesh(boxG(0.05, 0.68, 0.5), std(0x555555, { metalness: 0.5 }), school, x + 0.4, 0.34, z);
    mesh(boxG(0.42, 0.04, 0.4), std(0x3f6fa0), school, x, 0.44, z + 0.48); mesh(boxG(0.42, 0.4, 0.04), std(0x3f6fa0), school, x, 0.66, z + 0.68);
    if ((r * 4 + c) % 2 === 0) { const p = person({ pose: 'sit', s: 0.66 }); p.position.set(x, 0.12, z + 0.5); p.rotation.y = Math.PI; school.add(p); }
    else if (rand() < 0.6) mesh(boxG(0.3, 0.04, 0.22), std(pick([0xe8503a, 0x3c7ad9, 0xf2c14e])), school, x + 0.1, 0.74, z); // a girl's notebook left behind
  }
  const clock = canvasTex(256, 256, g => { g.fillStyle = '#fff'; g.beginPath(); g.arc(128, 128, 120, 0, 7); g.fill(); g.strokeStyle = '#222'; g.lineWidth = 8; g.stroke(); g.lineWidth = 6; g.beginPath(); g.moveTo(128, 128); g.lineTo(128, 50); g.moveTo(128, 128); g.lineTo(180, 140); g.stroke(); });
  mesh(new THREE.CircleGeometry(0.3, 32), new THREE.MeshBasicMaterial({ map: clock }), school, 3.2, 2.9, -7.93, false);
}

// ===== 5. container port at dusk =====
const port = newSet('port', 4000, 0x6a7590, [0x8a8fa0, 0.0035]);
{
  const sky = new Sky(); sky.scale.setScalar(3000); port.add(sky);
  const su = sky.material.uniforms; su.turbidity.value = 6; su.rayleigh.value = 2.5; su.mieCoefficient.value = 0.005; su.mieDirectionalG.value = 0.8; su.cloudCoverage.value = 0.5; su.showSunDisc.value = 0;
  su.sunPosition.value.set(0.3, 0.08, -1).normalize(); sets.port.sky = sky;
  mesh(boxG(400, 0.1, 400), new THREE.MeshStandardMaterial({ color: 0x1f3644, roughness: 0.15, metalness: 0.3 }), port, 0, -1.5, -150);
  mesh(boxG(200, 2, 80), std(0x6d6d6b, { roughness: 0.9 }), port, 0, -0.5, 30);
  const cont = new THREE.InstancedMesh(boxG(12.2, 2.6, 2.45), new THREE.MeshStandardMaterial({ roughness: 0.6, metalness: 0.3 }), 900); cont.castShadow = cont.receiveShadow = true; port.add(cont);
  const COLS = [0xb5372b, 0x2f5f9a, 0x2c7a4b, 0xd08a2a, 0x6b6b6b, 0x8a2f6a, 0x1f7a8a, 0xc9c2b0];
  const o = new THREE.Object3D(); let n = 0;
  for (let bx = 0; bx < 4; bx++) for (let row = 0; row < 10; row++) for (let st = 0; st < 5; st++) {
    if (rand() < 0.15 + st * 0.08) continue;
    o.position.set(-50 + bx * 14, 0.5 + 1.3 + st * 2.6, 40 - row * 2.6); o.rotation.set(0, 0, 0); o.updateMatrix(); cont.setMatrixAt(n, o.matrix); cont.setColorAt(n++, new THREE.Color(pick(COLS))); }
  // ship with containers
  const ship = new THREE.Group(); ship.position.set(10, -1.5, -10); port.add(ship);
  mesh(boxG(28, 6, 120), std(0x22262c, { metalness: 0.4 }), ship, 0, 2, -20); mesh(boxG(28.2, 1.5, 120.2), std(0x8a2a22), ship, 0, -0.3, -20);
  mesh(boxG(18, 14, 10), std(0xe8e8e4), ship, 0, 12, 34);
  for (let row = 0; row < 18; row++) for (let st = 0; st < 4; st++) for (let c = 0; c < 9; c++) { if (n >= 900) break; if (rand() < 0.2) continue;
    o.position.set(10 - 10.8 + c * 2.7, 3.5 + 1.3 + st * 2.6, -85 + row * 6.3); o.rotation.set(0, Math.PI / 2, 0); o.updateMatrix(); cont.setMatrixAt(n, o.matrix); cont.setColorAt(n++, new THREE.Color(pick(COLS))); }
  cont.count = n; ship.updateMatrixWorld();
  // re-place ship containers in ship frame (they were added in port space; ship offset applied)
  // gantry cranes (idle, booms raised)
  const craneM = std(0x2f6fa8, { metalness: 0.5, roughness: 0.5 });
  for (const z of [10, -25, -60]) {
    const cr = new THREE.Group(); cr.position.set(-8, 0.5, z); port.add(cr);
    for (const [x, zz] of [[-8, -6], [8, -6], [-8, 6], [8, 6]]) mesh(boxG(1.2, 40, 1.2), craneM, cr, x, 20, zz);
    mesh(boxG(18, 2, 14), craneM, cr, 0, 40, 0);
    const boom = new THREE.Group(); boom.position.set(8, 40, 0); cr.add(boom); mesh(boxG(40, 1.6, 2.4), craneM, boom, 20, 0, 0); boom.rotation.z = 1.2;
    mesh(boxG(60, 1.6, 2.4), craneM, cr, -22, 38, 0);
    mesh(boxG(3, 3, 4), std(0x333333), cr, 0, 36, 0);
  }
  const dusk = new THREE.DirectionalLight(0xffb27a, 2.2); dusk.position.set(60, 30, -200); dusk.target.position.set(0, 0, 0); dusk.castShadow = true; dusk.shadow.mapSize.set(2048, 2048);
  Object.assign(dusk.shadow.camera, { left: -90, right: 90, top: 90, bottom: -90, near: 10, far: 500 }); port.add(dusk, dusk.target);
  port.add(new THREE.HemisphereLight(0x8aa0c8, 0x3a3028, 0.9));
  // a lone worker's hard hat on the ground
  mesh(new THREE.SphereGeometry(0.2, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2), std(0xf2c20f), port, 2, 0.5, 38);
}

// ===== 6. kitchen at night =====
const kit = newSet('kitchen', 5000, 0x0a0c12, [0x0e1016, 0.03]);
{
  mesh(boxG(8, 0.1, 8), std(0x8a8f96, { roughness: 0.5 }), kit, 0, -0.05, -2);
  mesh(boxG(8, 3, 0.1), std(0xd8cdb8), kit, 0, 1.5, -5); mesh(boxG(0.1, 3, 8), std(0xcfc4ae), kit, -3.5, 1.5, -2);
  // counters + cabinets + sink with dishes
  mesh(boxG(5, 0.9, 0.7), std(0xe8e2d6), kit, 0, 0.45, -4.6); mesh(boxG(5.05, 0.05, 0.75), std(0x3a3a3a, { roughness: 0.3 }), kit, 0, 0.92, -4.6);
  mesh(boxG(5, 0.8, 0.4), std(0xe8e2d6), kit, 0, 2.1, -4.75);
  mesh(boxG(0.8, 0.12, 0.5), std(0x9aa0a6, { metalness: 0.8, roughness: 0.2 }), kit, 0.8, 0.9, -4.6);
  const dish = std(0xf4f4f0, { roughness: 0.3 });
  for (let k = 0; k < 9; k++) mesh(new THREE.CylinderGeometry(0.13, 0.1, 0.02, 20), dish, kit, 0.7 + (k % 2) * 0.1, 0.98 + k * 0.025, -4.6 + (k % 3 - 1) * 0.03);
  for (let k = 0; k < 4; k++) mesh(new THREE.CylinderGeometry(0.045, 0.04, 0.11, 14), std(pick([0xd04a3a, 0x3a6ad0, 0xf2f2f2])), kit, -0.6 + k * 0.18, 1.0, -4.45);
  mesh(new THREE.CylinderGeometry(0.17, 0.15, 0.14, 20), std(0x333333, { metalness: 0.6 }), kit, -1.4, 1.0, -4.55); // pot
  // fridge with a child's drawing
  mesh(boxG(0.9, 2.0, 0.7), std(0xdfe3e6, { metalness: 0.3, roughness: 0.3 }), kit, -2.9, 1.0, -4.5);
  const draw = canvasTex(256, 320, g => { g.fillStyle = '#fff'; g.fillRect(0, 0, 256, 320); g.lineWidth = 6; g.strokeStyle = '#e84a3a'; g.beginPath(); g.arc(80, 120, 26, 0, 7); g.stroke(); g.beginPath(); g.moveTo(80, 146); g.lineTo(80, 230); g.moveTo(80, 170); g.lineTo(40, 200); g.moveTo(80, 170); g.lineTo(120, 200); g.moveTo(80, 230); g.lineTo(55, 290); g.moveTo(80, 230); g.lineTo(105, 290); g.stroke();
    g.strokeStyle = '#3a6ad0'; g.beginPath(); g.arc(170, 150, 18, 0, 7); g.stroke(); g.beginPath(); g.moveTo(170, 168); g.lineTo(170, 230); g.moveTo(170, 230); g.lineTo(150, 285); g.moveTo(170, 230); g.lineTo(190, 285); g.moveTo(170, 190); g.lineTo(120, 200); g.stroke();
    g.fillStyle = '#e8b21a'; g.beginPath(); g.arc(215, 45, 25, 0, 7); g.fill(); g.fillStyle = '#333'; g.font = 'bold 30px cursive'; g.fillText('MOM + ME', 40, 50); });
  const dr = mesh(new THREE.PlaneGeometry(0.32, 0.4), new THREE.MeshStandardMaterial({ map: draw, roughness: 0.9 }), kit, -2.9, 1.35, -4.14, false); dr.rotation.z = 0.05;
  // table, father with head in hands, laundry basket, bills
  mesh(boxG(1.6, 0.06, 0.9), std(0x8a6644), kit, 0.2, 0.76, -1.8);
  for (const [x, z] of [[-0.5, -2.15], [0.9, -2.15], [-0.5, -1.45], [0.9, -1.45]]) mesh(boxG(0.06, 0.74, 0.06), std(0x7a5636), kit, x, 0.37, z);
  const dad = person({ top: 0x5a6b7a, legs: 0x2a3140, pose: 'headInHands' }); dad.position.set(0.2, 0.0, -1.15); dad.rotation.y = Math.PI; kit.add(dad);
  mesh(boxG(0.45, 0.05, 0.45), std(0x5a4632), kit, 0.2, 0.47, -1.15);
  for (let k = 0; k < 5; k++) { const p = mesh(new THREE.PlaneGeometry(0.21, 0.29), std(0xf4f4ee), kit, -0.2 + k * 0.12, 0.795 + k * 0.001, -1.9 + (k % 2) * 0.1, false); p.rotation.set(-Math.PI / 2, 0, rand() - 0.5); }
  mesh(new THREE.CylinderGeometry(0.06, 0.05, 0.1, 16), std(0xf0f0f0), kit, 0.75, 0.84, -1.75); // mug
  const basket = new THREE.Group(); basket.position.set(1.8, 0, -2.6); kit.add(basket);
  mesh(new THREE.CylinderGeometry(0.32, 0.26, 0.45, 20, 1, true), std(0xc8a06a, { side: THREE.DoubleSide }), basket, 0, 0.23, 0);
  for (let k = 0; k < 7; k++) mesh(new THREE.SphereGeometry(0.15, 10, 8), std(pick(CLOTH), { roughness: 1 }), basket, (rand() - 0.5) * 0.3, 0.4 + rand() * 0.15, (rand() - 0.5) * 0.3).scale.y = 0.5;
  // kid's toys on the floor
  for (let k = 0; k < 5; k++) mesh(boxG(0.12, 0.12, 0.12), std(pick([0xe84a3a, 0x3a6ad0, 0xf2c14e, 0x2ab05a])), kit, -1.2 + rand() * 0.8, 0.06, -0.5 - rand() * 0.6).rotation.y = rand() * 3;
  const pend = new THREE.PointLight(0xffc27a, 9, 7, 1.6); pend.position.set(0.2, 2.2, -1.8); kit.add(pend);
  mesh(new THREE.ConeGeometry(0.25, 0.25, 20, 1, true), std(0x222222, { side: THREE.DoubleSide }), kit, 0.2, 2.45, -1.8);
  mesh(new THREE.SphereGeometry(0.07, 12, 8), glow(0xffd8a0, 4), kit, 0.2, 2.33, -1.8, false);
  kit.add(new THREE.HemisphereLight(0x6a7aa0, 0x2a2018, 0.35));
}

// ===== 7. lab with artificial-womb tanks =====
const lab = newSet('lab', 6000, 0x030608, [0x05090b, 0.04]);
const tankFluid = [];
let labScreenTex, labScreenCtx;
{
  mesh(boxG(14, 0.1, 14), std(0x1a1f24, { roughness: 0.25, metalness: 0.4 }), lab, 0, -0.05, -4);
  mesh(boxG(14, 4, 0.1), std(0x161a1f), lab, 0, 2, -9);
  for (let k = 0; k < 6; k++) {
    const x = (k % 2 ? 1.6 : -1.6), z = -1.5 - Math.floor(k / 2) * 2.8;
    const tk = new THREE.Group(); tk.position.set(x, 0, z); lab.add(tk);
    mesh(new THREE.CylinderGeometry(0.55, 0.6, 0.35, 32), std(0x2a2f36, { metalness: 0.8, roughness: 0.3 }), tk, 0, 0.17, 0);
    mesh(new THREE.CylinderGeometry(0.55, 0.55, 0.25, 32), std(0x2a2f36, { metalness: 0.8, roughness: 0.3 }), tk, 0, 2.35, 0);
    const fl = mesh(new THREE.CylinderGeometry(0.47, 0.47, 1.85, 32), new THREE.MeshBasicMaterial({ color: 0x2aff9a, transparent: true, opacity: 0.35, depthWrite: false }), tk, 0, 1.28, 0, false); fl.renderOrder = -1;
    mesh(new THREE.CylinderGeometry(0.5, 0.5, 1.9, 32, 1, true), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.05, metalness: 0.2, transparent: true, opacity: 0.12, depthWrite: false }), tk, 0, 1.28, 0, false);
    const l = new THREE.PointLight(0x2aff9a, 4, 5, 1.6); l.position.set(0, 1.3, 0.7); tk.add(l);
    tankFluid.push({ fl, l });
  }
  const c = document.createElement('canvas'); c.width = 768; c.height = 432; labScreenCtx = c.getContext('2d'); labScreenTex = new THREE.CanvasTexture(c); labScreenTex.colorSpace = THREE.SRGBColorSpace;
  mesh(new THREE.PlaneGeometry(2.6, 1.46), new THREE.MeshBasicMaterial({ map: labScreenTex, toneMapped: false }), lab, 0, 2.5, -8.9, false);
  const sci = person({ coat: true, top: 0xf2f2f0, legs: 0x2a2f36, hair: 0x3a2a1a }); sci.position.set(0.3, 0, -3.2); sci.rotation.y = 2.7; lab.add(sci);
  lab.add(new THREE.HemisphereLight(0x4a6a8a, 0x101010, 0.3));
  const top = new THREE.SpotLight(0xd8e8ff, 30, 14, 0.6, 0.6, 1.5); top.position.set(0, 6, -2); top.target.position.set(0, 0, -4); top.castShadow = true; lab.add(top, top.target);
}
function drawLab(t, fail) {
  const g = labScreenCtx; g.fillStyle = fail ? '#2a0508' : '#041a12'; g.fillRect(0, 0, 768, 432);
  g.strokeStyle = fail ? '#ff3b3b' : '#2aff9a'; g.lineWidth = 4; g.strokeRect(10, 10, 748, 412);
  g.fillStyle = fail ? '#ff5a5a' : '#2aff9a'; g.font = 'bold 40px monospace'; g.fillText('GESTATION TRIAL', 40, 80);
  g.font = 'bold 74px monospace'; g.fillText('#' + fmt(1200 + Math.floor((t - S.lab) * 380)), 40, 190);
  g.font = 'bold 54px monospace'; g.fillText(fail ? 'FAILED' : 'RUNNING…', 40, 300);
  g.font = '30px monospace'; g.fillText(fail ? 'NO EGG CELLS · NO WOMB' : 'SEARCHING FOR A WAY', 40, 380);
  labScreenTex.needsUpdate = true;
}

// ===== 8. ruined city, decades later =====
const ruins = newSet('ruins', 7000, 0x3a2a26, [0x4a3a32, 0.02]);
let fireL, flames = [];
{
  const sky = new Sky(); sky.scale.setScalar(3000); ruins.add(sky);
  const su = sky.material.uniforms; su.turbidity.value = 10; su.rayleigh.value = 3; su.mieCoefficient.value = 0.01; su.mieDirectionalG.value = 0.85; su.cloudCoverage.value = 0.6; su.showSunDisc.value = 0; su.sunPosition.value.set(0.3, 0.03, -1).normalize();
  mesh(boxG(60, 0.2, 120), std(0x3a3a38, { roughness: 0.95 }), ruins, 0, -0.1, -30);
  const grass = new THREE.InstancedMesh(new THREE.ConeGeometry(0.03, 0.25, 3), std(0x34481e, { roughness: 1 }), 3000); const o = new THREE.Object3D();
  for (let k = 0; k < 3000; k++) { o.position.set((rand() - 0.5) * 24, 0.15, -rand() * 70 + 8); o.rotation.set((rand() - 0.5) * 0.4, rand() * 3, (rand() - 0.5) * 0.4); o.scale.setScalar(0.5 + rand() * 1.5); o.updateMatrix(); grass.setMatrixAt(k, o.matrix); }
  ruins.add(grass);
  for (let k = 0; k < 10; k++) { const sx = k % 2 ? 1 : -1, z = -Math.floor(k / 2) * 14 - 4, h = 12 + rand() * 30;
    const b = building(ruins, sx * (12 + rand() * 2), z, 10, 12, h, pick([0x4a4540, 0x3a3632, 0x5a524a]), 0, 1); b.material.emissiveIntensity = 0;
    const ivy = mesh(boxG(10.2, h * (0.3 + rand() * 0.4), 0.3), std(0x2f4a22, { roughness: 1 }), ruins, b.position.x - sx * 0.2, 0, z + 6.1); ivy.position.y = ivy.geometry.parameters.height / 2; }
  // abandoned cars
  for (let k = 0; k < 4; k++) { const car = new THREE.Group(); car.position.set((rand() - 0.5) * 8, 0, -6 - k * 9); car.rotation.y = (rand() - 0.5) * 0.8; ruins.add(car);
    const cm = std(pick([0x6a2a22, 0x2a4a6a, 0x5a5a4a, 0x3a3a3a]), { roughness: 0.8, metalness: 0.3 });
    mesh(boxG(1.8, 0.7, 4.2), cm, car, 0, 0.6, 0); mesh(boxG(1.6, 0.6, 2.2), cm, car, 0, 1.2, -0.2);
    for (const [x, z] of [[-0.9, 1.3], [0.9, 1.3], [-0.9, -1.3], [0.9, -1.3]]) mesh(new THREE.CylinderGeometry(0.33, 0.33, 0.25, 16), std(0x111111), car, x, 0.33, z).rotation.z = Math.PI / 2; }
  // fire barrel + old men
  const fb = new THREE.Group(); fb.position.set(0, 0, 2); ruins.add(fb);
  mesh(new THREE.CylinderGeometry(0.32, 0.32, 0.85, 20), std(0x5a3a22, { metalness: 0.6, roughness: 0.7 }), fb, 0, 0.42, 0);
  for (let k = 0; k < 7; k++) { const f = mesh(new THREE.ConeGeometry(0.13, 0.6, 10), glow(k % 2 ? 0xff7a20 : 0xffc040, 2.5), fb, (rand() - 0.5) * 0.3, 1.05, (rand() - 0.5) * 0.3, false); flames.push(f); }
  fireL = new THREE.PointLight(0xff8a3a, 22, 14, 1.6); fireL.position.set(0, 1.4, 0); fb.add(fireL);
  for (let k = 0; k < 4; k++) { const a = k / 4 * 6.28 + 0.4, p = person({ hair: 0x5a4a3a, grey: 0.9, top: pick([0x4a3a30, 0x3a4a5a, 0x5a5a4a, 0x2a2a2a]), pose: k % 2 ? 'sit' : 'stand', s: 0.97 });
    p.position.set(Math.cos(a) * 1.3, k % 2 ? 0.0 : 0, 2 + Math.sin(a) * 1.3); p.rotation.y = -a - Math.PI / 2; ruins.add(p);
    if (k % 2) mesh(boxG(0.45, 0.45, 0.45), std(0x5a4632), ruins, p.position.x, 0.22, p.position.z); }
  ruins.add(new THREE.HemisphereLight(0x8a7a8a, 0x2a2018, 0.6));
}

// ---------- UI ----------
const $ = s => document.querySelector(s);
const ui = { title: $('#title'), counter: $('#counter'), lab: $('#counter .lab'), num: $('#counter .num'), sub: $('#counter .sub'), cap: $('#cap'), flash: $('#flash'), dark: $('#dark'), end: $('#end') };
function storyLabel(t) {
  if (t < S.vanish) return 'TODAY';
  const y = keys(t, YEARS);
  if (y < 1 / 365 * 1.5) return 'DAY 1'; if (y < 0.02) return `DAY ${Math.max(1, Math.round(y * 365))}`;
  if (y < 0.9) return `MONTH ${Math.max(1, Math.round(y * 12))}`; return `YEAR ${Math.round(y)}`;
}
function counter(t) {
  if (t >= S.kitchen && t < S.lab) return ['UNPAID CARE WORK', fmt(12500000000 * ramp(t, S.kitchen + 0.4, S.kitchen + 4)), 'HOURS A DAY THAT WOMEN DID'];
  if (t < S.vanish) return ['WORLD POPULATION', fmt(8232000000 + (t - 0) * 2.4), storyLabel(t)];
  if (t < S.vanish + 1.6) return ['WORLD POPULATION', fmt(lerp(8232000000, 4137000000, smooth((t - S.vanish) / 1.6))), 'DAY 1'];
  if (t >= S.out) { const k = ramp(t, S.out + 0.5, S.out + 1.5); return ['WORLD POPULATION', k < 1 ? '1' : '0', k < 1 ? 'YEAR 114' : 'YEAR 114']; }
  const y = keys(t, YEARS); return ['WORLD POPULATION', fmt(Math.max(1, popAt(y) - (y < 0.02 ? (t - S.vanish) * 3 : 0))), storyLabel(t)];
}
function updateUI(t) {
  ui.title.style.opacity = win(t, 0.2, 4.6, 0.6);
  ui.counter.style.opacity = win(t, 1.0, S.end - 0.3, 0.5);
  const [l, n, s] = counter(t); ui.lab.textContent = l; ui.num.textContent = n; ui.sub.textContent = s;
  const c = CAPS.find(([a, b]) => t >= a && t < b);
  ui.cap.textContent = c ? c[2] : ''; ui.cap.style.opacity = c ? win(t, c[0], c[1], 0.35) : 0;
  // dip to black between sets
  let d = 0; for (const s0 of [S.hospital, S.nursery, S.school, S.port, S.kitchen, S.lab, S.ruins, S.snow]) d = Math.max(d, 1 - clamp(Math.abs(t - s0) / 0.35));
  ui.dark.style.opacity = Math.max(d, ramp(t, S.out + 2.5, S.out + 4.5));
  ui.flash.style.opacity = 0.55 * win(t, S.vanish, S.vanish + 1.4, 0.15) * (1 - ramp(t, S.vanish + 0.2, S.vanish + 1.4));
  ui.end.style.opacity = ramp(t, S.end, S.end + 0.8);
}

// ---------- per-set animation + cameras ----------
const order = ['crowd', 'hospital', 'nursery', 'school', 'port', 'kitchen', 'lab', 'ruins', 'snow'];
const startOf = { crowd: S.crowd, hospital: S.hospital, nursery: S.nursery, school: S.school, port: S.port, kitchen: S.kitchen, lab: S.lab, ruins: S.ruins, snow: S.snow };
const _o = new THREE.Object3D(), _c = new THREE.Color();
function cam(set, p, tg, fov = 45) { const ox = sets[set === 'snow' ? 'crowd' : set].g.position.x; camera.position.set(p[0] + ox, p[1], p[2]); camera.lookAt(tg[0] + ox, tg[1], tg[2]); camera.fov = fov; camera.updateProjectionMatrix(); }
const L2 = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));

window.renderAt = function (t) {
  let cur = 'crowd'; for (const n of order) if (t >= startOf[n]) cur = n;
  const setKey = cur === 'snow' ? 'crowd' : cur;
  for (const [k, s] of Object.entries(sets)) s.g.visible = k === setKey;
  const st = sets[setKey]; scene.background = st.bg.clone(); scene.fog = new THREE.FogExp2(st.fog[0], st.fog[1]);
  renderer.toneMappingExposure = 1.0; scene.environmentIntensity = 0.15; bloom.strength = 0.4;
  const lt = t - startOf[cur];

  if (cur === 'crowd' || cur === 'snow') {
    const isSnow = cur === 'snow';
    // crowd
    let i = 0;
    for (const p of crowd) {
      let sc = p.s * (isSnow ? 0 : 1);
      if (p.woman && t >= p.gone) sc *= 1 - clamp((t - p.gone) / 0.25);
      if (window.THUMB && Math.abs(p.x) < 3.5 && p.z > 7) sc = 0; // clear the hero shot's foreground
      const bob = Math.abs(Math.sin(t * 5 + p.ph)) * 0.08 * (p.cheer && t < S.vanish ? 1 : 0.2);
      _o.position.set(p.x, bob, p.z); _o.rotation.set(0, p.ry + Math.PI, 0); _o.scale.setScalar(sc); _o.updateMatrix();
      for (const k of ['legs', 'torso', 'head', 'hair']) IM[k].setMatrixAt(i, _o.matrix);
      _o.scale.setScalar(p.woman ? sc : 0); _o.updateMatrix(); IM.longHair.setMatrixAt(i, _o.matrix);
      for (const [k, sx] of [['armL', -1], ['armR', 1]]) {
        const up = p.cheer && t < S.vanish + 1 ? 1 : 0; const a = up ? sx * (2.6 + 0.3 * Math.sin(t * 6 + p.ph)) : sx * 0.15;
        _o.position.set(p.x + Math.cos(p.ry) * sx * -0.25 * sc, bob + 1.35 * sc, p.z - Math.sin(p.ry) * sx * -0.25 * sc); _o.rotation.set(0, p.ry + Math.PI, a); _o.scale.setScalar(sc); _o.updateMatrix();
        _o.matrix.multiply(new THREE.Matrix4().makeTranslation(0, -0.3, 0)); IM[k].setMatrixAt(i, _o.matrix);
      }
      i++;
    }
    for (const m of Object.values(IM)) m.instanceMatrix.needsUpdate = true;
    // motes rising from where each woman stood
    const mt = t - S.vanish;
    motes.visible = mt > 0 && mt < 7;
    if (motes.visible) moteS.forEach((m, k) => { const e = t - m.p.gone; const on = e > 0 && e < 5;
      _o.position.set(m.p.x + m.dx + Math.sin(e * 2 + m.sw) * 0.2 * e, m.dy + e * m.v, m.p.z + m.dz); _o.rotation.set(0, 0, 0); _o.scale.setScalar(on ? (1 - e / 5) * (1.5 - 0.5 * Math.min(1, e)) : 0); _o.updateMatrix(); motes.setMatrixAt(k, _o.matrix);
      motes.setColorAt(k, _c.setRGB(2.2, 1.8, 1.2)); });
    motes.instanceMatrix.needsUpdate = true; if (motes.instanceColor) motes.instanceColor.needsUpdate = true;
    // screens + lights go dark in the snow
    screens.forEach(s => s.visible = !isSnow); lampPosts.forEach(b => b.visible = !isSnow); cityLights.forEach(l => l.intensity = isSnow ? 0 : 60);
    cityB.forEach(b => b.material.emissiveIntensity = isSnow ? 0.0 : 1.2);
    snowCover.visible = snow.visible = lastMan.visible = bench.visible = lantern.visible = isSnow;
    cityHemi.intensity = isSnow ? 0.25 : 0.6; cityHemi.color.set(isSnow ? 0x8aa0c8 : 0x3a4a7a);
    if (isSnow) {
      scene.background = new THREE.Color(0x1a2233); scene.fog = new THREE.FogExp2(0x2a3446, 0.045);
      snowS.forEach((s, k) => { _o.position.set(s.x + Math.sin(t + s.ph) * 0.3, ((s.y - t * s.v) % 20 + 20) % 20, s.z); _o.scale.setScalar(1); _o.updateMatrix(); snow.setMatrixAt(k, _o.matrix); }); snow.instanceMatrix.needsUpdate = true;
      const out = ramp(t, S.out + 0.6, S.out + 1.6); flame.scale.setScalar(1 - out); flame.scale.y = 1.6 * (1 - out); lanternL.intensity = 6 * (1 - out) * (0.9 + 0.1 * Math.sin(t * 13));
      lastMan.userData.head.rotation.x = 0.35;
      const k = clamp((t - S.snow) / (S.out + 3 - S.snow));
      cam('snow', L2([3.6, 1.7, 10.2], [2.4, 1.3, 8.6], smooth(k)), [0.4, 0.9, 6.3], 42);
    } else {
      const k = clamp(t / S.hospital);
      cam('crowd', L2([0, 16, 34], [0, 11, 24], smooth(k)), [0, 0, -6], 45);
    }
  }
  if (cur === 'hospital') { const k = lt / 11; alarms.forEach((l, j) => l.intensity = 10 * (0.5 + 0.5 * Math.sign(Math.sin(t * 5 + j)))); hospLight.intensity = 3 + 2 * Math.sin(t * 40) * (Math.sin(t * 3) > 0.7 ? 1 : 0);
    cam('hospital', L2([0.3, 1.6, 4.5], [0.1, 1.5, 0.5], smooth(k)), [0, 1.2, -14], 50); }
  if (cur === 'nursery') { const k = lt / 11; sets.nursery.mobile.rotation.y = t * 0.4; heroBaby.rotation.x = 0.03 * Math.sin(t * 1.5);
    cam('nursery', L2([0.2, 2.3, 1.4], [-0.55, 2.0, -0.25], smooth(k)), [-1.15, 0.85, -1.2], 45); }
  if (cur === 'school') { const k = lt / 11; renderer.toneMappingExposure = 0.9;
    cam('school', L2([3.4, 2.4, 3.6], [2.4, 2.0, 1.6], smooth(k)), [-1.2, 0.9, -5], 50); }
  if (cur === 'port') { const k = lt / 11; renderer.toneMappingExposure = 0.45; bloom.strength = 0.2;
    cam('port', L2([75, 48, 95], [62, 40, 75], smooth(k)), [-5, 6, -15], 50); }
  if (cur === 'kitchen') { const k = lt / 12;
    cam('kitchen', L2([2.6, 1.9, -0.2], [2.0, 1.7, -0.6], smooth(k)), [-0.4, 1.0, -1.9], 48); }
  if (cur === 'lab') { const k = lt / 12; const fail = t > Wfail; bloom.strength = 0.8;
    tankFluid.forEach(({ fl, l }, j) => { const f = ramp(t, Wfail + j * 0.15, Wfail + 0.4 + j * 0.15); const c = new THREE.Color(0x2aff9a).lerp(new THREE.Color(0xff2a3a), f); fl.material.color.copy(c); l.color.copy(c); l.intensity = 4 * (0.85 + 0.15 * Math.sin(t * 3 + j)); fl.material.opacity = 0.35 + 0.05 * Math.sin(t * 2 + j); });
    drawLab(t, fail);
    cam('lab', L2([0, 1.8, 3.2], [0, 1.7, 1.2], smooth(k)), [0, 1.5, -8], 48); }
  if (cur === 'ruins') { const k = lt / 12; renderer.toneMappingExposure = 0.8;
    flames.forEach((f, j) => { f.scale.y = 0.7 + 0.5 * Math.abs(Math.sin(t * (6 + j) + j)); }); fireL.intensity = 22 * (0.85 + 0.15 * Math.sin(t * 17));
    cam('ruins', L2([3.5, 2.6, 8], [2.4, 2.0, 6], smooth(k)), [0, 0.9, 0], 45); }

  if (window.CAM) { const [p, q, f] = window.CAM, ox = sets[setKey].g.position.x; camera.position.set(p[0] + ox, p[1], p[2]); camera.lookAt(q[0] + ox, q[1], q[2]); camera.fov = f || 45; camera.updateProjectionMatrix(); } // stills/thumbnail override
  composer.render();
  updateUI(t);
};
const Wfail = 81.2; // tanks turn red on "egg, inside a womb"
window.END = END;
window.renderAt(0);
window.ready = true;
