// "What if the Sun exploded?" — no narration; counter + captions. Deterministic: window.renderAt(seconds).
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';
import { Water } from 'three/addons/objects/Water.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const W = 1080, H = 1920;
// ---------- timeline (seconds) ----------
export const T = {
  boom: 7.0,        // the Sun explodes (unseen)
  light: 26.2,      // its light arrives (8 min 20 s later)
  heat: 34.5, boil: 38.7,
  blast: 46.5, hit: 58.0, dark: 58.4, end: 62.0, END: 68.0,
};
const END = T.END;
const CAPS = [
  [4.3, 7.0, 'A calm evening by the sea.'],
  [7.3, 10.8, 'The Sun has just exploded.'],
  [11.0, 14.5, 'Nobody on Earth can tell.'],
  [14.7, 18.6, 'Its light takes 8 minutes to reach us.'],
  [18.8, 22.6, 'Even its gravity is still on the way.'],
  [22.8, 26.0, 'So the world carries on…'],
  [27.0, 30.5, 'Then the sky turns white.'],
  [30.7, 34.4, 'A billion times brighter than the Sun.'],
  [34.8, 38.5, 'The heat arrives with the light.'],
  [38.7, 42.5, 'The sea begins to boil.'],
  [42.7, 46.3, 'The air is being blasted into space.'],
  [46.7, 50.4, 'Hours later, the blast itself arrives.'],
  [50.6, 54.4, 'The Sun’s outer layers, flung across space.'],
  [54.6, 57.8, 'There is nowhere to hide.'],
];

// ---------- helpers ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const smooth = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const ramp = (t, a, b) => smooth((t - a) / (b - a));
const win = (t, a, b, f = 0.4) => ramp(t, a, a + f) * (1 - ramp(t, b - f, b));
const lerp = (a, b, x) => a + (b - a) * x;
let rng = 99; const rand = () => ((rng = (rng * 16807) % 2147483647) - 1) / 2147483646;
const fmt = n => Math.round(n).toLocaleString('en-US');

// ---------- renderer ----------
const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.55;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
document.body.prepend(renderer.domElement);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(48, W / H, 1, 30000);
const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 }));
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.35, 0.5, 0.9); composer.addPass(bloom);
composer.addPass(new OutputPass());

// ---------- sky + sun ----------
const SUN_EL = 3.0 * Math.PI / 180, SUN_AZ = 0.30;
const sunDir = new THREE.Vector3(Math.sin(SUN_AZ) * Math.cos(SUN_EL), Math.sin(SUN_EL), -Math.cos(SUN_AZ) * Math.cos(SUN_EL));
const sky = new Sky(); sky.scale.setScalar(20000); scene.add(sky);
const su = sky.material.uniforms;
su.turbidity.value = 2.5; su.rayleigh.value = 1.6; su.mieCoefficient.value = 0.003; su.mieDirectionalG.value = 0.78;
su.sunPosition.value.copy(sunDir); su.showSunDisc.value = 0; // the sprite is the controllable sun su.cloudCoverage.value = 0.35; su.cloudDensity.value = 0.35;
// environment for reflections, from the calm sky
const pmrem = new THREE.PMREMGenerator(renderer);
{ const s2 = new THREE.Scene(); const sk = new Sky(); sk.scale.setScalar(20000); Object.assign(sk.material.uniforms.sunPosition, { value: sunDir.clone() });
  for (const k of ['turbidity', 'rayleigh', 'mieCoefficient', 'mieDirectionalG']) sk.material.uniforms[k].value = su[k].value;
  s2.add(sk); scene.environment = pmrem.fromScene(s2).texture; }
scene.environmentIntensity = 0.6;
// white-out shell inside the sky box, and the exploding Sun's glare
const shellM = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, side: THREE.BackSide, depthWrite: false, fog: false, toneMapped: false });
const shell = new THREE.Mesh(new THREE.SphereGeometry(15000, 48, 24), shellM); shell.renderOrder = -2; scene.add(shell); // drawn before every other transparent
const glowTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.15, 'rgba(255,250,235,0.9)'); gr.addColorStop(0.4, 'rgba(255,220,170,0.3)'); gr.addColorStop(1, 'rgba(255,200,150,0)'); g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
const sunGlow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, toneMapped: false }));
sunGlow.position.copy(sunDir).multiplyScalar(12000); sunGlow.renderOrder = -1; scene.add(sunGlow);

const sunL = new THREE.DirectionalLight(0xffb070, 2.2); sunL.position.copy(sunDir).multiplyScalar(400).add(new THREE.Vector3(0, 30, 0));
sunL.castShadow = true; sunL.shadow.mapSize.set(2048, 2048); Object.assign(sunL.shadow.camera, { left: -160, right: 160, top: 160, bottom: -160, near: 10, far: 900 }); sunL.shadow.bias = -0.0005;
sunL.target.position.set(0, 0, 40); scene.add(sunL, sunL.target);
const hemi = new THREE.HemisphereLight(0x8aa6d8, 0x3a3028, 0.9); scene.add(hemi);
scene.fog = new THREE.FogExp2(0xc89a80, 0.00012);

// ---------- sea ----------
const waterNormals = (() => { // tileable normal map from summed integer-frequency waves
  const N = 512, c = document.createElement('canvas'); c.width = c.height = N; const g = c.getContext('2d'); const img = g.createImageData(N, N);
  const waves = Array.from({ length: 24 }, () => ({ kx: Math.round((rand() - 0.5) * 24), ky: Math.round((rand() - 0.5) * 24), p: rand() * 6.28, a: 0.3 + rand() }));
  const h = (x, y) => waves.reduce((s, w) => s + w.a / Math.hypot(w.kx, w.ky, 1) * Math.sin(2 * Math.PI * (w.kx * x + w.ky * y) / N + w.p), 0);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const dx = h(x + 1, y) - h(x - 1, y), dy = h(x, y + 1) - h(x, y - 1); const n = new THREE.Vector3(-dx * 6, -dy * 6, 1).normalize(); const i = (y * N + x) * 4;
    img.data[i] = (n.x * 0.5 + 0.5) * 255; img.data[i + 1] = (n.y * 0.5 + 0.5) * 255; img.data[i + 2] = (n.z * 0.5 + 0.5) * 255; img.data[i + 3] = 255;
  }
  g.putImageData(img, 0, 0); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
})();
const water = new Water(new THREE.PlaneGeometry(40000, 40000), { textureWidth: 512, textureHeight: 512, waterNormals, sunDirection: sunDir.clone(), sunColor: 0x5a3a24, waterColor: 0x0e2a3a, distortionScale: 2.6, fog: true });
water.rotation.x = -Math.PI / 2; scene.add(water);

// ---------- town (foreground, camera looks over the roofs to the harbour) ----------
const winTex = (emissive) => { // 16x16 windows, 64 px cells; corner pixel is plain wall
  const N = 1024, c = document.createElement('canvas'); c.width = c.height = N; const g = c.getContext('2d');
  g.fillStyle = emissive ? '#000' : '#fff'; g.fillRect(0, 0, N, N); let r = 7;
  for (let j = 0; j < 16; j++) for (let i = 0; i < 16; i++) {
    r = (r * 16807) % 2147483647; const lit = r % 100 < 34, warm = r % 7;
    if (emissive) { if (lit) { g.fillStyle = warm ? '#ffcf8a' : '#dfe8ff'; g.fillRect(i * 64 + 20, j * 64 + 14, 24, 34); } }
    else { g.fillStyle = '#3a4048'; g.fillRect(i * 64 + 20, j * 64 + 14, 24, 34); g.fillStyle = '#d8d0c4'; g.fillRect(i * 64 + 16, j * 64 + 48, 32, 4); }
  }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; if (!emissive) t.colorSpace = THREE.SRGBColorSpace; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
};
const wMap = winTex(false), wEm = winTex(true);
const wallMats = [0xe8dcc8, 0xd9b99a, 0xc9d1d6, 0xe6cfa3, 0xb9a48e, 0xf0e6da].map(c => new THREE.MeshStandardMaterial({ color: c, map: wMap, emissiveMap: wEm, emissive: 0xffffff, emissiveIntensity: 0.55, roughness: 0.85 }));
const roofM = new THREE.MeshStandardMaterial({ color: 0x9a4a32, roughness: 0.8 });
const flatM = new THREE.MeshStandardMaterial({ color: 0x77736c, roughness: 0.9 });
const groundM = new THREE.MeshStandardMaterial({ color: 0x5d5a55, roughness: 0.95 });
const town = new THREE.Group(); scene.add(town);
function building(x, z, w, d, h) {
  const g = new THREE.BoxGeometry(w, h, d); const uv = g.attributes.uv;
  const ou = Math.floor(rand() * 8) / 16, ov = Math.floor(rand() * 8) / 16;
  for (let f = 0; f < 6; f++) for (let k = 0; k < 4; k++) {
    const i = f * 4 + k; let u = uv.getX(i), v = uv.getY(i);
    if (f === 2 || f === 3) { u = 0.002; v = 0.002; } else { u = u * (f < 2 ? d : w) / 3.6 / 16 + ou; v = v * h / 3.4 / 16 + ov; }
    uv.setXY(i, u, v);
  }
  const m = new THREE.Mesh(g.translate(0, h / 2, 0), wallMats[Math.floor(rand() * wallMats.length)]); m.position.set(x, 0, z); m.castShadow = m.receiveShadow = true; town.add(m);
  if (rand() < 0.6) { // pitched roof
    const s = new THREE.Shape(); s.moveTo(-w / 2 - 0.4, 0); s.lineTo(0, Math.min(w, 9) * 0.38); s.lineTo(w / 2 + 0.4, 0); s.closePath();
    const r = new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: d + 0.8, bevelEnabled: false }).translate(0, 0, -d / 2 - 0.4), roofM); r.position.set(x, h, z); r.castShadow = true; town.add(r);
  } else { const r = new THREE.Mesh(new THREE.BoxGeometry(w + 0.3, 0.6, d + 0.3), flatM); r.position.set(x, h + 0.3, z); town.add(r);
    if (rand() < 0.5) { const tk = new THREE.Mesh(new THREE.CylinderGeometry(0.9, 0.9, 2.2, 12), flatM); tk.position.set(x + (rand() - 0.5) * w * 0.5, h + 1.7, z + (rand() - 0.5) * d * 0.5); tk.castShadow = true; town.add(tk); } }
  return m;
}
const ground = new THREE.Mesh(new THREE.BoxGeometry(700, 4, 260).translate(0, -1.2, 130), groundM); ground.receiveShadow = true; scene.add(ground);
const quay = new THREE.Mesh(new THREE.BoxGeometry(700, 3, 6).translate(0, 0.3, 3), new THREE.MeshStandardMaterial({ color: 0x8c8378, roughness: 0.9 })); quay.receiveShadow = true; scene.add(quay);
const chimneys = [];
for (let row = 0; row < 9; row++) {
  const z = 12 + row * 13 + (row > 3 ? 4 : 0);
  let x = -150;
  while (x < 150) { const w = 7 + rand() * 9, d = 8 + rand() * 3, h = 6 + rand() * (row < 2 ? 6 : 13) + row * 0.8;
    if (Math.abs(x + w / 2) > 4 || row % 3) { const b = building(x + w / 2, z, w, d, h); if (rand() < 0.25) chimneys.push(new THREE.Vector3(x + w / 2, h + 3, z)); }
    x += w + (rand() < 0.15 ? 6 : 0.3); }
}
// a church tower for a landmark
{ const t = building(-30, 40, 7, 7, 30); const sp = new THREE.Mesh(new THREE.ConeGeometry(5.2, 12, 4).rotateY(Math.PI / 4), roofM); sp.position.set(-30, 36, 40); sp.castShadow = true; town.add(sp); }
// breakwater + lighthouse, boats, headlands
const stoneM = new THREE.MeshStandardMaterial({ color: 0x6f6a63, roughness: 0.95 });
const bw = new THREE.Mesh(new THREE.BoxGeometry(6, 3, 160).translate(0, 0.5, 0), stoneM); bw.position.set(-70, 0, -80); bw.rotation.y = -0.5; scene.add(bw);
const lh = new THREE.Group(); lh.position.set(-108, 0, -150); scene.add(lh);
const lhM = new THREE.MeshStandardMaterial({ color: 0xf0ece6, roughness: 0.6 }), lhR = new THREE.MeshStandardMaterial({ color: 0xb23a2e, roughness: 0.6 });
for (let k = 0; k < 5; k++) { const s = new THREE.Mesh(new THREE.CylinderGeometry(2.6 - k * 0.25, 2.8 - k * 0.25, 4, 20), k % 2 ? lhR : lhM); s.position.y = 2 + k * 4; s.castShadow = true; lh.add(s); }
const lamp = new THREE.Mesh(new THREE.SphereGeometry(1.2, 16, 12), new THREE.MeshBasicMaterial({ color: 0xffe8b0, toneMapped: false })); lamp.position.y = 22; lh.add(lamp);
const boats = [];
const hullM = new THREE.MeshStandardMaterial({ color: 0xf4f1ec, roughness: 0.5 }), sailM = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.7, side: THREE.DoubleSide });
for (let k = 0; k < 14; k++) {
  const b = new THREE.Group(); b.position.set((rand() - 0.5) * 260, 0, -20 - rand() * 220); b.rotation.y = rand() * 6.28; scene.add(b); boats.push(b);
  b.add(new THREE.Mesh(new THREE.BoxGeometry(2.4, 1.2, 7).translate(0, 0.4, 0), hullM));
  if (rand() < 0.6) { const s = new THREE.Mesh(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(0, 1, -2.5), new THREE.Vector3(0, 10, -0.5), new THREE.Vector3(0, 1, 2.2)]), sailM); b.add(s); }
  b.userData.p = rand() * 6.28;
}
const hillM = new THREE.MeshStandardMaterial({ color: 0x4d5a3e, roughness: 1, flatShading: true });
for (const [x, z, s, h] of [[-1300, -2400, 900, 260], [-2200, -3600, 1400, 420], [1700, -3000, 1100, 300], [2600, -4200, 1500, 520]]) {
  const g = new THREE.ConeGeometry(s, h, 9, 3); const p = g.attributes.position; for (let i = 0; i < p.count; i++) if (p.getY(i) > -h / 2 + 1) p.setXYZ(i, p.getX(i) * (0.8 + 0.4 * rand()), p.getY(i), p.getZ(i) * (0.8 + 0.4 * rand()));
  g.computeVertexNormals(); const m = new THREE.Mesh(g, hillM); m.position.set(x, h / 2 - 5, z); scene.add(m);
}

// ---------- steam (sea) + smoke (town) ----------
const puffTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d');
  for (let k = 0; k < 14; k++) { const x = 40 + rand() * 48, y = 40 + rand() * 48, r = 22 + rand() * 24; const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, 'rgba(255,255,255,0.35)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
const steam = [], smoke = [];
for (let k = 0; k < 260; k++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: puffTex, transparent: true, depthWrite: false, color: 0xffffff, opacity: 0, fog: false }));
  s.userData = { x: (rand() - 0.5) * 900, z: -15 - Math.pow(rand(), 0.6) * 900, ph: rand(), sz: 14 + rand() * 30 }; scene.add(s); steam.push(s); }
for (let k = 0; k < 120; k++) { const c = chimneys[k % Math.max(1, chimneys.length)] || new THREE.Vector3(0, 20, 60);
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: puffTex, transparent: true, depthWrite: false, color: 0x2a2522, opacity: 0 }));
  s.userData = { o: c.clone(), ph: rand(), sz: 6 + rand() * 10, dx: (rand() - 0.5) * 6 }; scene.add(s); smoke.push(s); }

// ---------- blast wall ----------
const wallTex = (() => { const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const g = c.getContext('2d');
  const vg = g.createLinearGradient(0, 0, 0, 512); vg.addColorStop(0, '#000'); vg.addColorStop(0.55, '#3a0c02'); vg.addColorStop(0.85, '#c8480c'); vg.addColorStop(1, '#ffd08a'); g.fillStyle = vg; g.fillRect(0, 0, 1024, 512);
  for (let k = 0; k < 900; k++) { const x = rand() * 1024, y = rand() * 512, r = 10 + rand() * 60; const gr = g.createRadialGradient(x, y, 0, x, y, r);
    const hot = y / 512; gr.addColorStop(0, `rgba(255,${Math.round(90 + 140 * hot)},${Math.round(30 + 120 * hot * hot)},${(0.15 + 0.3 * rand()) * (0.3 + hot)})`); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r); }
  const t = new THREE.CanvasTexture(c); t.wrapS = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; return t; })();
const blastM = new THREE.MeshBasicMaterial({ map: wallTex, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false, toneMapped: false });
const blast = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1, 96, 1, true, Math.PI * 0.75, Math.PI * 0.5), blastM); blast.renderOrder = 1; scene.add(blast);
wallTex.repeat.set(7, 1);

// ---------- embers for the dark "HERE" screen ----------
const emberScene = new THREE.Scene(); emberScene.background = new THREE.Color(0x0b0b0d);
const emberCam = new THREE.PerspectiveCamera(50, W / H, 0.1, 100); emberCam.position.set(0, 0, 10);
const NE = 160, embers = new THREE.InstancedMesh(new THREE.SphereGeometry(0.04, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false }), NE);
const eS = Array.from({ length: NE }, () => ({ x: (rand() - 0.5) * 12, y: (rand() - 0.5) * 20, z: (rand() - 0.5) * 6, v: 0.3 + rand() * 0.8, s: 0.5 + rand() * 1.5, c: rand() }));
emberScene.add(embers);
const emberComposer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 }));
emberComposer.addPass(new RenderPass(emberScene, emberCam)); emberComposer.addPass(new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.9, 0.6, 0.1)); emberComposer.addPass(new OutputPass());

// ---------- UI ----------
const $ = s => document.querySelector(s);
const ui = { title: $('#title'), counter: $('#counter'), lab: $('#counter .lab'), num: $('#counter .num'), sub: $('#counter .sub'), cap: $('#cap'), flash: $('#flash'), dark: $('#dark'), end: $('#end') };
const mmss = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
function counter(t) { // [label, number, sub]
  if (t < T.boom) return ['THE SUN', '150,000,000 km', 'SETTING OVER THE SEA'];
  if (t < T.light) { // 0:00 -> 8:20 : fast time-lapse, then real-time-ish for the last ten seconds
    const a = 22.8, s = t < a ? 490 * Math.pow((t - T.boom) / (a - T.boom), 1.15) : lerp(490, 500, (t - a) / (T.light - a));
    return ['SINCE THE EXPLOSION', mmss(Math.min(s, 500)), 'ITS LIGHT IS STILL ON THE WAY']; }
  if (t < T.heat) { const k = ramp(t, T.light + 0.3, T.light + 5.5); return ['BRIGHTNESS', fmt(Math.pow(10, 9 * k)) + '×', 'COMPARED WITH THE SUN']; }
  if (t < T.blast) { const c = lerp(18, 100, ramp(t, T.heat + 0.5, T.boil + 3)); return ['SEA TEMPERATURE', Math.round(c) + '°C', c >= 99.5 ? 'BOILING' : 'AND RISING']; }
  if (t < T.dark) { const k = clamp((t - T.blast) / (T.hit - T.blast)), left = (1 - k) * 15000; // 4 h 10 min to cross 150 million km
    return ['THE BLAST WAVE', fmt(150e6 * (1 - k)) + ' km', `ARRIVES IN ${Math.floor(left / 3600)} HR ${String(Math.floor(left % 3600 / 60)).padStart(2, '0')} MIN`]; }
  return ['THE BLAST WAVE', 'HERE', ''];
}
function updateUI(t) {
  ui.title.style.opacity = win(t, 0.2, 4.1, 0.6);
  ui.counter.style.opacity = win(t, 0.9, T.end - 0.2, 0.5);
  const [l, n, s] = counter(t); ui.lab.textContent = l; ui.num.textContent = n; ui.sub.textContent = s;
  const c = CAPS.find(([a, b]) => t >= a && t < b);
  ui.cap.textContent = c ? c[2] : ''; ui.cap.style.opacity = c ? win(t, c[0], c[1], 0.35) : 0;
  ui.cap.style.color = t > T.light && t < T.light + 1.2 ? '#222' : '#fff';
  ui.flash.style.opacity = Math.max(win(t, T.light - 0.05, T.light + 1.6, 0.05) * (1 - ramp(t, T.light + 0.1, T.light + 1.6)), ramp(t, T.hit - 0.5, T.hit) * (1 - ramp(t, T.dark, T.dark + 0.4)));
  ui.end.style.opacity = ramp(t, T.end, T.end + 0.8);
}

// ---------- camera ----------
function setCamera(t) {
  const k = smooth(t / END);
  const shake = (t > T.light && t < T.light + 2 ? (1 - (t - T.light) / 2) * 0.6 : 0) + (t > T.hit - 4 && t < T.hit ? (t - T.hit + 4) / 4 * 1.2 : 0);
  camera.position.set(4 + Math.sin(t * 13.1) * shake, 62 - 6 * k + Math.sin(t * 17.3) * shake, 175 - 15 * k);
  camera.lookAt(-6, 8 + 2 * k, -300);
}

window.renderAt = function (t) {
  const flashK = t >= T.light ? Math.exp(-(t - T.light) / 2.5) : 0;    // initial white flash
  const bright = t >= T.light ? ramp(t, T.light, T.light + 4) : 0;       // supernova glare (stays)
  const heat = ramp(t, T.heat, T.blast);                                  // the world heats up
  const doom = ramp(t, T.blast, T.hit);                                   // blast approaching
  // sky / light
  su.rayleigh.value = lerp(1.6, 0.6, bright); su.turbidity.value = lerp(lerp(2.5, 10, bright), 3, heat); su.mieCoefficient.value = lerp(0.003, 0.0008, heat);
  su.cloudCoverage.value = lerp(0.35, 0.15, bright); su.time.value = t * 2;
  // sky: white flash -> white glare -> orange heat -> dark red as the blast nears
  shellM.color.setRGB(lerp(1, 0.45, doom), lerp(lerp(1, 0.6, heat), 0.1, doom), lerp(lerp(1, 0.35, heat), 0.04, doom));
  shellM.opacity = clamp(0.95 * flashK + bright * lerp(lerp(0.55, 0.6, heat), 0.97, doom));
  sunGlow.scale.setScalar(lerp(380, lerp(9000, 4000, heat), bright) * (1 + 1.5 * flashK));
  sunGlow.material.opacity = lerp(0.9, 1, bright) * (1 - doom); sunGlow.material.color.setRGB(1, lerp(0.62, 1, bright), lerp(0.38, 1, bright));
  sunL.intensity = lerp(2.2, 9, bright) * (1 + 2 * flashK) * lerp(1, 0.35, doom); sunL.color.setRGB(1, lerp(0.69, 0.95, bright) - 0.35 * heat, lerp(0.44, 0.9, bright) - 0.6 * heat);
  hemi.intensity = lerp(0.9, 2.5, bright) * lerp(1, 0.4, doom); hemi.color.setRGB(lerp(0.54, 1, bright), lerp(0.65, 0.8 - 0.3 * heat, bright), lerp(0.85, 0.7 - 0.5 * heat, bright));
  renderer.toneMappingExposure = lerp(0.42, 0.42, bright);
  scene.fog.color.setRGB(lerp(0.78, 1, bright) * lerp(1, 0.5, doom), lerp(0.6, 0.75 - 0.35 * heat, bright) * lerp(1, 0.25, doom), lerp(0.5, 0.65 - 0.5 * heat, bright) * lerp(1, 0.15, doom));
  scene.fog.density = lerp(0.00012, 0.0006, bright) + 0.0012 * heat;
  // town at night-ish lights -> heat glow
  for (const m of wallMats) { m.emissiveIntensity = lerp(0.55, 0.1, bright) + 0.9 * heat; m.emissive.setRGB(1, lerp(1, 0.45, heat), lerp(1, 0.15, heat)); }
  roofM.emissive.setRGB(0.9, 0.25, 0.05); roofM.emissiveIntensity = 0.5 * heat;
  // sea
  const wu = water.material.uniforms; wu.time.value = t * 0.7 * (1 + 3 * ramp(t, T.boil - 2, T.blast));
  wu.distortionScale.value = lerp(2.6, 9, ramp(t, T.boil - 2, T.blast));
  wu.waterColor.value.setRGB(lerp(0.055, 0.35, heat), lerp(0.16, 0.12, heat), lerp(0.23, 0.06, heat));
  wu.sunColor.value.setRGB(lerp(0.35, 1, bright), lerp(0.23, 0.95, bright), lerp(0.14, 0.9, bright));
  boats.forEach(b => { b.position.y = 0.2 * Math.sin(t * 1.3 + b.userData.p) - 3 * ramp(t, T.boil + 2, T.blast + 4); b.rotation.z = 0.05 * Math.sin(t * 1.1 + b.userData.p); });
  lamp.visible = t < T.light;
  // steam rising off the sea, smoke from the town
  const st = ramp(t, T.boil - 1.5, T.boil + 3);
  for (const s of steam) { const u = s.userData, life = ((t * 0.09 + u.ph) % 1); s.position.set(u.x + life * 20, 4 + life * 140 * (0.6 + st), u.z); s.scale.setScalar(u.sz * (1 + 2.5 * life)); s.material.opacity = st * 0.45 * Math.sin(life * Math.PI); s.material.color.setRGB(lerp(0.85, 0.32, doom), lerp(0.8, 0.17, doom), lerp(0.76, 0.12, doom)); }
  const sm = ramp(t, T.heat + 3, T.boil + 4);
  for (const s of smoke) { const u = s.userData, life = ((t * 0.12 + u.ph) % 1); s.position.set(u.o.x + u.dx * life - 10 * life, u.o.y + life * 50, u.o.z - 8 * life); s.scale.setScalar(u.sz * (1 + 3 * life)); s.material.opacity = sm * 0.8 * Math.sin(life * Math.PI); }
  // blast wall: arc of fire sweeping in from the horizon
  const dist = lerp(14000, -60, Math.pow(clamp((t - T.blast - 4) / (T.hit - T.blast - 4)), 2.2));
  blast.visible = t > T.blast + 3 && t < T.dark;
  const wh = lerp(250, 1400, Math.pow(doom, 1.5)); blast.scale.set(dist + 140, wh, dist + 140); blast.position.set(camera.position.x, wh / 2 - 10, camera.position.z);
  wallTex.offset.x = t * 0.01; blastM.opacity = clamp((t - T.blast - 3) / 2);
  bloom.strength = 0.3 + 0.5 * bright; bloom.threshold = lerp(1.6, 0.9, bright);

  if (t >= T.dark) { // dark screen with drifting embers
    const k = t - T.dark;
    eS.forEach((e, i) => { const o = new THREE.Object3D(); o.position.set(e.x + Math.sin(t + i) * 0.2, ((e.y + k * e.v + 10) % 20) - 10, e.z); o.scale.setScalar(e.s); o.updateMatrix(); embers.setMatrixAt(i, o.matrix);
      embers.setColorAt(i, new THREE.Color(1.6, 0.5 + 0.4 * e.c, 0.15).multiplyScalar(0.6 + 0.4 * Math.sin(t * 3 + i))); });
    embers.instanceMatrix.needsUpdate = true; embers.instanceColor.needsUpdate = true;
    emberComposer.render();
  } else { setCamera(t); composer.render(); }
  updateUI(t);
};
window.END = END; window.__s = { su, sunGlow, renderer, bloom, shellM, scene, water };
renderer.compile(scene, camera);
window.renderAt(0);
window.ready = true;
