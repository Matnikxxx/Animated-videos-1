// "In this town, mean words make it rain" — blocky story short. Sets: Y school yard (x=0), N Jake's street at night (x=200),
// R Jake's bedroom (x=400), C school hallway (x=-200). A mirror is a hole in the wall with a twin room behind it.
// Deterministic: window.renderAt(seconds). Shot cuts and beats come from cues.json + timing.json (narration word times).
import { THREE, setup, loadTiming, makeChar, pose, ground, road, house, tree, lamp, sign, box, M, overlays, canvasTex,
  clamp, smooth, ramp, win, lerp, V3, rand } from '../blocky-stories/kit.js';

const TM = await loadTiming(), CUES = await (await fetch('cues.json')).json();
const { L, E, Wt, END } = TM;
const cue = ([l, w, off, n = 0]) => Wt(l, w, n) + off;
const CUT = CUES.cuts.map(cue), B = Object.fromEntries(Object.entries(CUES.beats).map(([k, v]) => [k, cue(v)]));
const shotOf = t => { let k = 0; while (k + 1 < CUT.length && t >= CUT[k + 1]) k++; return k; };
window.END = END;

const { scene, camera, composer, setNight, follow } = setup();
const O = overlays(camera);
ground(scene);
const P = Math.PI;
const add = (o, x, y, z, ry = 0) => { o.position.set(x, y, z); o.rotation.y = ry; scene.add(o); return o; };
const ch = (o, x, z, ry = 0) => { const c = makeChar(o); add(c.root, x, 0, z, ry); return c; };
// piecewise value through [[t, v], ...] with smooth steps
const track = pts => t => { if (t <= pts[0][0]) return pts[0][1]; for (let i = 1; i < pts.length; i++) if (t < pts[i][0]) return lerp(pts[i - 1][1], pts[i][1], smooth((t - pts[i - 1][0]) / (pts[i][0] - pts[i - 1][0]))); return pts.at(-1)[1]; };

// ---------- characters ----------
const sam = ch({ skin: '#f2c9a0', shirt: '#e74c3c', pants: '#2b3a67', hair: 'short', hairColor: '#6b3e1e', face: 'happy', scale: 0.9 }, 0, 0);
const jake = ch({ skin: '#e0ac7e', shirt: '#6b7280', pants: '#2a2a33', hair: 'long', hairColor: '#1b1b1f', face: 'sad', scale: 0.9 }, 0, 0);
const twin = ch({ skin: '#e0ac7e', shirt: '#6b7280', pants: '#2a2a33', hair: 'long', hairColor: '#1b1b1f', face: 'sad', scale: 0.9 }, 0, 0); // reflection
const KIDS = [['#f1c40f', 'spiky', '#222', '#5e3a26'], ['#ff5fa8', 'long', '#f1d16a', '#ffd9b8'], ['#1abc9c', 'bun', '#3b2414', '#c68a5a'],
  ['#3498db', 'short', '#111', '#8d5a3b'], ['#9b59b6', 'long', '#6b3e1e', '#f2c9a0'], ['#e67e22', 'short', '#a0522d', '#e0ac7e']];
const kids = KIDS.map(([shirt, hair, hc, skin], i) => ch({ skin, shirt, pants: ['#2b5fbf', '#fff', '#333', '#444', '#2b3442', '#3b3b5a'][i], hair, hairColor: hc, face: 'smile', scale: 0.85 + (i % 3) * 0.03 }, 0, 0));
const [leo, mia, ava] = kids;

// ---------- Y: school yard ----------
add(house('mansion', { wall: '#d9583b', roof: '#2d3a4f', door: '#f3c623' }), 0, 0, -20);
add(sign('SCHOOL', 10, 2.2, '#ffffff', '#1e3a8a'), 0, 12.2, -13.7);
box(40, 0.2, 26, M('#8d939c', { roughness: 0.95 }), 0, -0.05, -2, scene);
for (const x of [-16, 16]) add(tree(1.2), x, 0, -6);
const table = (x, z) => { const g = new THREE.Group(), w = M('#8b5a2b'); box(4, 0.15, 1.4, w, 0, 1.1, 0, g); for (const s of [-1, 1]) { box(4, 0.12, 0.45, w, 0, 0.58, s * 1.1, g); box(0.15, 1.1, 0.15, M('#333'), s * 1.7, 0.55, 0, g); } return add(g, x, 0, z); };
table(6, 2); table(-6, 0);
const drawTex = canvasTex(256, 192, (g, w, h) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.strokeStyle = '#2b5fbf'; g.lineWidth = 8; g.lineJoin = 'round';
  g.beginPath(); g.moveTo(128, 20); g.lineTo(160, 90); g.lineTo(160, 150); g.lineTo(96, 150); g.lineTo(96, 90); g.closePath(); g.stroke();
  g.strokeStyle = '#e74c3c'; g.beginPath(); g.moveTo(110, 160); g.lineTo(128, 185); g.lineTo(146, 160); g.stroke(); g.fillStyle = '#f1c40f';
  for (const [x, y] of [[40, 40], [210, 60], [60, 140], [215, 150]]) { g.beginPath(); g.arc(x, y, 8, 0, 7); g.fill(); } });
const drawing = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.46), new THREE.MeshStandardMaterial({ map: drawTex, roughness: 0.9 }));
drawing.rotation.x = -1.0; drawing.position.set(6.7, 1.3, 3.4); scene.add(drawing);
const umb = new THREE.Group(); { const c = new THREE.Mesh(new THREE.ConeGeometry(1.5, 0.55, 16, 1, true), M('#e74c3c', { side: THREE.DoubleSide })); c.position.y = 0.3; umb.add(c);
  box(0.06, 1.6, 0.06, M('#222'), 0, -0.5, 0, umb); } scene.add(umb);

// ---------- N: Jake's street at night ----------
const NX = 200;
road(scene, 7, 60).position.x = NX;
add(house('normal', { wall: '#a7b8c9', lit: true }), NX, 0, -10); add(house('normal', { wall: '#c9b59a', lit: true }), NX + 16, 0, -10); add(house('normal', { wall: '#b9a7c9' }), NX - 16, 0, -10);
for (const x of [NX - 8, NX + 8]) add(lamp(1), x, 0, 4.6); add(tree(), NX + 8, 0, -4);

// ---------- R: Jake's bedroom (open-topped box) + C: hallway ----------
const RX = 400;
function mirrorRoom(cx, cz, w, wallCol, floorCol) { // back wall at z=cz with a 1.4 x 2.2 hole at x=cx, y 1.1..3.3; a darker copy of the room behind it
  const wm = M(wallCol), fm = M(floorCol);
  box(w, 0.2, 10, fm, cx, -0.05, cz + 5, scene);
  box((w - 1.4) / 2, 4.6, 0.3, wm, cx - (w + 1.4) / 4, 2.3, cz, scene); box((w - 1.4) / 2, 4.6, 0.3, wm, cx + (w + 1.4) / 4, 2.3, cz, scene);
  box(1.4, 1.1, 0.3, wm, cx, 0.55, cz, scene); box(1.4, 1.3, 0.3, wm, cx, 3.95, cz, scene);
  for (const s of [-1, 1]) box(0.3, 4.6, 10, wm, cx + s * w / 2, 2.3, cz + 5, scene);
  const fr = M('#d4af37'); box(1.7, 0.15, 0.4, fr, cx, 1.05, cz + 0.05, scene); box(1.7, 0.15, 0.4, fr, cx, 3.35, cz + 0.05, scene);
  for (const s of [-1, 1]) box(0.15, 2.45, 0.4, fr, cx + s * 0.78, 2.2, cz + 0.05, scene);
  const glass = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 2.2), new THREE.MeshStandardMaterial({ color: '#cfe6ff', transparent: true, opacity: 0.18, roughness: 0.05, metalness: 0.3 }));
  glass.position.set(cx, 2.2, cz + 0.16); scene.add(glass);
  const back = M(new THREE.Color(wallCol).multiplyScalar(0.75)); // the room seen in the mirror
  box(w, 0.2, 6, M(new THREE.Color(floorCol).multiplyScalar(0.75)), cx, -0.05, cz - 3, scene); box(w, 4.6, 0.3, back, cx, 2.3, cz - 6, scene);
  for (const s of [-1, 1]) box(0.3, 4.6, 6, back, cx + s * 2, 2.3, cz - 3, scene);
}
mirrorRoom(RX, -4, 8, '#3d4f7a', '#6b5a48');
box(2.2, 0.6, 3.4, M('#2e5fd8'), RX + 2.6, 0.3, -1.8, scene); box(2.2, 0.25, 0.9, M('#f4f4f4'), RX + 2.6, 0.72, -3.0, scene);
box(1.6, 1.0, 0.8, M('#8b5a2b'), RX - 2.8, 0.5, -3.2, scene);
const roomLight = new THREE.PointLight(0xffc98a, 14, 14, 1.4); roomLight.position.set(RX - 2.4, 3.2, 0); scene.add(roomLight);
const CX = -200;
mirrorRoom(CX, -6, 14, '#e8e2d0', '#c9c2b0');
for (let i = 0; i < 6; i++) for (const s of [-1, 1]) box(0.9, 3, 0.5, M(['#3498db', '#e74c3c'][i % 2]), CX + s * (2.4 + i * 0.95), 1.5, -5.6, scene);
add(sign('BE KIND', 4, 1, '#ffe433', '#1b1b1f'), CX, 4.1, -5.8);

// ---------- clouds ----------
const rainMat = new THREE.LineBasicMaterial({ color: '#9cc8ff', transparent: true, opacity: 0.85 });
function makeCloud(n = 90) {
  const g = new THREE.Group(), mat = M('#ffffff', { roughness: 1 });
  for (const [x, y, z, r] of [[0, 0, 0, 0.75], [0.7, -0.1, 0.1, 0.55], [-0.7, -0.1, -0.05, 0.58], [0.3, 0.3, -0.2, 0.55], [-0.3, 0.25, 0.2, 0.5], [0, -0.15, 0.45, 0.5]]) {
    const s = new THREE.Mesh(new THREE.SphereGeometry(r, 14, 10), mat); s.position.set(x, y, z); g.add(s); }
  const bolt = new THREE.Group(), bm = new THREE.MeshBasicMaterial({ color: '#fff7a8', toneMapped: false });
  let p = V3(0, -0.4, 0); for (let i = 0; i < 6; i++) { const q = V3(p.x + (i % 2 ? 0.35 : -0.3), p.y - 0.45, p.z); const d = q.clone().sub(p), m = new THREE.Mesh(new THREE.BoxGeometry(0.09, d.length(), 0.09), bm);
    m.position.copy(p).add(q).multiplyScalar(0.5); m.rotation.z = -Math.atan2(d.x, -d.y); bolt.add(m); p = q; } g.add(bolt);
  const glow = new THREE.PointLight(0xdfe8ff, 0, 18, 1.5); g.add(glow);
  scene.add(g);
  const pos = new Float32Array(n * 6), seeds = Array.from({ length: n }, () => [rand() * 2 - 1, rand() * 2 - 1, rand()]);
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); const rain = new THREE.LineSegments(geo, rainMat); rain.frustumCulled = false; scene.add(rain);
  // size 0 = none; dark 0..1; wet 0..1 share of drops; bolt 0..1 (lightning on)
  const set = (at, size, dark, wet, flash, t) => {
    g.visible = size > 0.02; rain.visible = g.visible && wet > 0.01; if (!g.visible) { bolt.visible = false; glow.intensity = 0; return; }
    g.position.copy(at); g.scale.setScalar(size); g.rotation.y = Math.sin(t * 0.4) * 0.3;
    mat.color.setRGB(lerp(1, 0.28, dark), lerp(1, 0.3, dark), lerp(1, 0.36, dark));
    bolt.visible = flash > 0.5; glow.intensity = flash * 15;
    const top = at.y - 0.3 * size, rad = 0.85 * size, m = Math.floor(n * wet);
    for (let i = 0; i < n; i++) { const [a, b, c] = seeds[i], y = top - ((t * 9 + c * top) % top), o = i * 6;
      if (i >= m) { pos.fill(0, o, o + 6); continue; }
      pos[o] = pos[o + 3] = at.x + a * rad; pos[o + 2] = pos[o + 5] = at.z + b * rad * 0.7; pos[o + 1] = y; pos[o + 4] = Math.max(0, y - 0.35); }
    geo.attributes.position.needsUpdate = true;
  };
  return { set };
}
const cJake = makeCloud(140), cTwin = makeCloud(140), cMia = makeCloud(), cK4 = makeCloud(50), cK5 = makeCloud(50);
const _h = V3();
const over = (c, lift = 1.5) => { c.head.getWorldPosition(_h); return _h.clone().add(V3(0, lift * c.root.scale.y, 0)); };

// rainbow + sun ray
const bow = new THREE.Group(); ['#ff3b3b', '#ff9f1a', '#ffe433', '#4dff6a', '#3ba7ff', '#8a5cff'].forEach((c, i) => {
  const r = new THREE.Mesh(new THREE.TorusGeometry(2.6 - i * 0.16, 0.085, 8, 48, P), new THREE.MeshBasicMaterial({ color: c, toneMapped: false, transparent: true })); bow.add(r); });
scene.add(bow);
const ray = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.9, 14, 20, 1, true), new THREE.MeshBasicMaterial({ color: '#fff2a8', transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide, toneMapped: false }));
scene.add(ray);

// ---------- overlays ----------
O.badge('IN THIS TOWN...', 0.05, CUT[1], 300, 'yel');
O.badge('MEAN = RAIN', B.cloudPop, CUT[1], 470, 'red');
O.badge('KIND = SUN', B.kind, CUT[2], 300, 'grn');
O.badge('0 CLOUDS. EVER.', Wt(2, 'never'), CUT[4], 300, 'yel');
O.badge('BAD LUCK?', Wt(4, 'bad'), CUT[9], 300, 'red');
O.bubble('I like your<br>drawing!', sam.head, Wt(7, 'I'), CUT[15], 1.0);
O.badge('IT CAME BACK<br>EVEN BIGGER', B.back, CUT[17], 300, 'red');
O.badge('WHO IS BEING<br>MEAN TO HIM?', L(9) + 0.3, CUT[19], 300, 'yel');
O.bubble("You're useless.", jake.head, B.useless - 0.15, B.nobody - 0.1, 1.0);
O.bubble('Nobody will<br>ever like you.', jake.head, B.nobody - 0.1, CUT[25], 1.0);
O.badge('IT WAS HIM.', B.wasJake - 0.1, CUT[27], 300, 'red');
O.bubble("You're funny!", ava.head, B.funny - 0.3, CUT[31], 1.0);
O.bubble("You're good<br>at soccer!", leo.head, B.soccer - 0.4, CUT[32], 1.0);
O.bubble('You can sit<br>with us!', mia.head, B.sit - 0.4, CUT[33], 1.0);
O.bubble('Now you<br>say one.', sam.head, B.now - 0.2, CUT[36], 1.0);
O.bubble("I'm actually<br>pretty cool.", jake.head, Wt(20, "I'm") - 0.1, CUT[38], 1.0);
const flash = document.getElementById('flash'), fade = document.getElementById('fade');

// ---------- cameras: one per cut [pos, target, fov, dolly] ----------
const A = (x, y, z) => [x, y, z];
const kidCam = c => { const p = c.root.position, d = V3(CX - p.x, 0, -2.6 - p.z).normalize().multiplyScalar(3); return [A(p.x + d.x, 2.0, p.z + d.z), A(p.x, 1.9, p.z), 36, A(0, 0, 0)]; };
const SH = [
  [A(0.5, 3.2, 10), A(-1, 2.2, 2.5), 42, A(0, 0, -1.5)],        // 0 mean words: a cloud pops over Mia
  [A(-1.2, 2.6, 8), A(-1.5, 2.4, 2.5), 40, A(0, 0, -1)],         // 1 Ava is kind: the cloud goes
  [A(0, 5, 18), A(0, 2.6, 0), 46, A(0, -0.5, -2)],               // 2 most kids: a tiny drizzle
  [A(0.4, 2.2, 5.2), A(0.2, 2.0, 1.5), 36, A(0, 0, -0.6)],       // 3 Sam: never a cloud
  [A(14, 3, 12), A(10, 2.2, 4), 44, A(-1.5, 0, 0)],              // 4 a new kid walks in
  [A(8.4, 2.2, 7.2), A(8, 2.1, 4), 38, A(0, 0, -0.6)],           // 5 Jake
  [A(8.6, 1.0, 8.5), A(8, 4.2, 4), 55, A(0, 0, 0.5)],            // 6 a giant thunderstorm
  [A(8.5, 3.2, 10), A(6.5, 1.8, 2.8), 44, A(0, 0, -1.2)],            // 7 nobody would sit next to him
  [A(-4.4, 2.4, 6.5), A(-5.6, 1.6, 1), 40, A(0, 0, -0.6)],         // 8 they whisper: bad luck
  [A(6.2, 2.8, 10), A(6, 1.6, 2.8), 40, A(0, 0, -1)],           // 9 Sam sits down next to him
  [A(6.3, 3.6, 8.5), A(6.05, 2.2, 2.8), 42, A(0, 0, -0.6)],         // 10 the umbrella
  [A(6.1, 1.9, 7), A(6.05, 1.8, 2.8), 40, A(0, 0, -0.4)],       // 11 the rain goes around it
  [A(6.9, 1.7, 6), A(6.7, 1.6, 2.8), 36, A(0, 0, -0.3)],      // 12 Jake doesn't look up
  [A(5.2, 1.7, 6), A(5.4, 1.6, 2.8), 36, A(0, 0, -0.3)],       // 13 Sam: an idea
  [A(6.4, 2.2, 5.4), A(6.7, 1.3, 3.3), 40, A(0, 0, -0.3)],       // 14 the drawing
  [A(6.2, 2.4, 10), A(6.3, 2.8, 2.8), 46, A(0, 0, -1)],           // 15 the sun comes out
  [A(6.6, 1.2, 8), A(6.4, 3.6, 2.8), 52, A(0, 0, 0.6)],        // 16 the storm comes back bigger
  [A(5.2, 1.7, 6), A(5.4, 1.6, 2.8), 36, A(0, 0, -0.3)],       // 17 Sam: who?
  [A(-4, 6, 18), A(4, 2, 2), 44, A(0.5, 0.3, 0)],                // 18 nobody near him
  [A(NX - 9, 3.4, 15), A(NX - 8, 2.2, 3), 52, A(3, 0, 0)],          // 19 night: Sam follows him home
  [A(NX - 8.5, 2.8, 0), A(NX - 3.8, 2.3, -5.5), 40, A(0, 0, -0.5)], // 20 Sam peeks through the window
  [A(NX - 1.6, 2.3, -3.2), A(NX - 4.6, 2.1, -5.0), 38, A(0, 0, -0.2)], // 21 expecting a mean dad
  [A(RX + 2, 4.4, 5), A(RX, 1.8, -2), 46, A(0, 0, -0.8)],    // 22 Jake is all alone
  [A(RX + 1.4, 2.8, 2.5), A(RX, 2.3, -5), 40, A(0, 0, -0.6)],  // 23 the mirror
  [A(RX + 0.9, 2.4, 0.6), A(RX, 2.1, -6), 36, A(-0.1, 0, -0.3)], // 24 "you're useless"
  [A(RX - 1.8, 1.4, 2.5), A(RX, 4.2, -1.4), 56, A(0.4, 0, 0)],   // 25 lightning cracks
  [A(NX - 1.8, 2.3, -3.4), A(NX - 4.6, 2.1, -5.0), 34, A(0, 0, -0.3)], // 26 the meanest person to Jake
  [A(CX + 0.5, 5.5, 10), A(CX, 1.4, -1.5), 44, A(0, 0, -1.5)],              // 27 morning: Sam gathers the class
  [A(CX - 3, 2.8, 6), A(CX + 3, 1.8, -1), 44, A(0, 0, -0.5)],      // 28 Jake walks in
  [A(CX + 2.5, 4.6, 7.5), A(CX - 0.3, 1.6, -1), 46, A(0, 0, -0.6)], // 29 every kid
  () => kidCam(ava), // 30 "you're funny"
  () => kidCam(leo), // 31 "good at soccer"
  () => kidCam(mia), // 32 "sit with us"
  [A(CX + 0.9, 1.6, 0), A(CX, 3.4, -2.6), 52, A(0, 0, -0.6)],  // 33 smaller and smaller
  [A(CX + 0.3, 2.1, 0.6), A(CX, 2.3, -2.6), 36, A(0, 0, -0.4)],  // 34 one tiny cloud
  [A(CX + 0.9, 2.2, 1.8), A(CX + 0.7, 2.0, -2.4), 40, A(0, 0, -0.4)], // 35 "now you say one"
  [A(CX + 1.2, 2.6, 0.5), A(CX, 2.3, -6.5), 42, A(0, 0, -0.6)],  // 36 the hallway mirror
  [A(CX + 1.2, 2.2, -5.4), A(CX, 2.1, -3.4), 40, A(-0.1, 0, -0.2)], // 37 "I'm actually pretty cool"
  [A(CX, 2.4, 8.5), A(CX, 3.2, -2.5), 48, A(0, 0.4, -2.5)],      // 38 the rainbow
];
if (SH.length !== CUT.length) throw new Error(`shots ${SH.length} != cuts ${CUT.length}`);
const where = k => k <= 18 ? 'Y' : k <= 21 || k === 26 ? 'N' : k <= 25 ? 'R' : 'C';
const anchor = { Y: V3(2, 0, 0), N: V3(NX, 0, 0), R: V3(RX, 0, 0), C: V3(CX, 0, 0) };

// ---------- Jake's storm over time ----------
const jSize = track([[0, 1.6], [B.sun - 0.2, 1.6], [B.sun + 0.3, 0.6], [B.back - 0.3, 0.6], [B.back + 0.2, 2.1], [B.funny, 2.1], [B.funny + 0.4, 1.75],
  [B.soccer + 0.4, 1.4], [B.sit + 0.4, 1.1], [B.s1 + 0.3, 0.85], [B.s2 + 0.3, 0.6], [B.tiny + 0.3, 0.4], [B.rainbow - 0.3, 0.45], [B.rainbow + 0.3, 0]]);
const jDark = track([[0, 1], [B.sun - 0.2, 1], [B.sun + 0.3, 0.15], [B.back - 0.3, 0.15], [B.back + 0.2, 1], [B.sit, 1], [B.tiny + 0.3, 0.1]]);
const jWet = track([[0, 1], [B.sun - 0.2, 1], [B.sun + 0.2, 0], [B.back - 0.3, 0], [B.back + 0.2, 1], [B.s2, 1], [B.tiny + 0.3, 0]]);
const STRIKES = [B.thunder, B.back + 0.1, 38.0, 41.9, 44.2, 48.1, B.useless, B.nobody, B.l1, B.l2, B.l3, B.l3 + 0.45, B.wasJake];
const strike = t => STRIKES.some(s => t >= s && t < s + 0.16) || (t > B.thunder && t < B.funny && (Math.sin(t * 3.1) > 0.985));

// ---------- story ----------
const face = (c, e) => c.setFace(e);
const put = (c, x, z, ry = 0, p = 'idle', f = 'smile', t = 0) => { c.root.visible = true; c.root.position.set(x, 0, z); c.root.rotation.y = ry; pose(c, p, t); face(c, f); };
function story(t, k) {
  const w = where(k), u = (a, b) => clamp((t - a) / (b - a));
  for (const c of [sam, jake, twin, ...kids]) { c.root.visible = false; c.root.position.y = 0; c.head.rotation.set(0, 0, 0); }
  let jSit = false;
  if (w === 'Y') {
    // Sam
    if (k <= 1) put(sam, 3.5, 3.5, -0.3, 'idle', 'smile', t);
    else if (k <= 3) put(sam, 0.2, 1.5, 0, 'wave', 'happy', t);
    else if (k <= 8) put(sam, 0.5, 1.5, 0.6, k >= 7 ? 'think' : 'idle', k >= 7 ? 'sad' : 'happy', t);
    else if (k === 9) { const a = u(CUT[9], CUT[9] + 1.4); put(sam, lerp(2.5, 5.4, a), 2.8, a < 1 ? P / 2 : 0, a < 1 ? 'walk' : 'sit', 'smile', t); if (a >= 1) sam.root.position.y = 0.05; }
    else { put(sam, 5.4, 2.8, 0, 'sit', k === 11 ? 'shocked' : k >= 16 ? 'sad' : 'smile', t); sam.root.position.y = 0.05;
      if (k === 13 || k === 17) { sam.AR.rotation.set(-2.2, 0, -0.6); sam.head.rotation.set(-0.1, 0.25, 0.1); } if (k === 14) sam.AR.rotation.set(-1.3, 0, 0.3); }
    // Jake: walks in, then sits alone at the table
    if (k === 4) { const a = u(CUT[4], CUT[5]); put(jake, lerp(14, 8.6, a), lerp(6, 4.2, a), -1.6, 'walk', 'sad', t); }
    else if (k >= 5 && k <= 6) put(jake, 8, 4, 0, 'sad', 'sad', t);
    else if (k >= 7) { put(jake, 6.7, 2.8, 0, 'sit', k === 15 ? 'smile' : 'sad', t); jake.root.position.y = 0.05; jSit = true; jake.head.rotation.x = 0.35; if (k === 15) jake.head.rotation.x = -0.1;
      jake.AL.rotation.set(-1.1, 0, 0.2); jake.AR.rotation.set(-1.1, 0, -0.2); }
    // kids
    if (k <= 1) { put(leo, -3, 3, 0.4, t < B.cloudPop + 0.6 ? 'point' : 'idle', 'smug', t); leo.root.rotation.y = 1.2; put(mia, -1.2, 2.6, -0.4, t > B.cloudPop ? 'sad' : 'idle', t > B.cloudPop && t < B.kind ? 'sad' : 'happy', t);
      if (k === 1) put(ava, 0.2, 3.2, -1.3, t > B.kind - 0.4 ? 'wave' : 'walk', 'happy', t); }
    else if (k === 2) { [[-3.5, 2], [-1.6, 3.2], [2, 3.4], [3.4, 2.2], [-5.2, 3.4], [5, 3.6]].forEach(([x, z], i) => put(kids[i], x, z, 0, i === 3 || i === 4 ? 'sad' : 'idle', i === 3 || i === 4 ? 'sad' : 'happy', t + i)); }
    else if (k >= 7 && k <= 18) { [[-7.2, 1.1], [-5.2, 1.1], [-7.2, -1.1], [-5.2, -1.1]].forEach(([x, z], i) => { put(kids[i], x, z, z > 0 ? P : 0, 'sit', k === 8 ? 'scared' : 'smile', t + i); kids[i].root.position.y = 0.05; });
      if (k === 8 || k === 18) { put(kids[4], -3.6, 2.4, -0.6, 'point', 'scared', t); put(kids[5], -3.2, 0.6, -1.0, 'scared', 'scared', t); } }
  } else if (w === 'N') {
    if (k === 19) { put(jake, lerp(NX - 10, NX - 2, u(CUT[19], CUT[20])), 3.5, P / 2, 'walk', 'sad', t); put(sam, lerp(NX - 17, NX - 9, u(CUT[19], CUT[20])), 4.2, P / 2, 'walk', 'scared', t); }
    else put(sam, NX - 4.6, -5.0, P / 2, 'idle', k === 26 ? 'shocked' : k === 21 ? 'scared' : 'shocked', t);
    if (k === 26) pose(sam, 'shocked', t);
  } else if (w === 'R') {
    const f = t >= B.useless - 0.2 ? 'angry' : 'sad';
    put(jake, RX, -1.4, P, 'sad', f, t); put(twin, RX, -6.6, 0, 'sad', f, t); jake.head.rotation.x = twin.head.rotation.x = 0.1;
  } else {
    const walkIn = k === 28 ? u(CUT[28], CUT[29]) : k > 28 ? 1 : 0;
    const jf = t >= B.cool - 0.6 ? 'happy' : t >= B.s1 ? 'smile' : t >= B.funny ? 'shocked' : 'sad';
    if (k >= 36) { put(jake, CX, -3.4, P, 'idle', jf, t); put(twin, CX, -8.6, 0, t >= B.rainbow - 0.2 ? 'cheer' : 'idle', jf, t); }
    else put(jake, lerp(CX + 6, CX, smooth(walkIn)), lerp(1, -2.6, smooth(walkIn)), walkIn < 1 ? -2.4 : 0, walkIn > 0 && walkIn < 1 ? 'walk' : 'idle', jf, t);
    if (k === 38) { put(jake, CX, -2.6, 0, 'cheer', 'happy', t); }
    put(sam, CX + 1.4, -2.2, -0.5, k === 27 ? 'wave' : k === 38 ? 'cheer' : 'idle', 'happy', t);
    if (k === 35) { sam.root.rotation.y = -1.0; sam.head.rotation.y = -0.3; }
    if (k === 36 || k === 37) { sam.root.position.set(CX - 1.5, 0, -3.0); sam.root.rotation.y = 2.4; }
    [[-1.8, 1.2], [-0.4, 1.6], [1.2, 1.4], [-3.2, 0.4], [2.8, 0.6], [0.4, 2.8]].forEach(([x, z], i) => {
      const cheer = t >= B.rainbow; put(kids[i], CX + x, z, Math.atan2(-x, -2.6 - z), cheer ? (i % 2 ? 'cheer' : 'dance') : k === 27 ? 'idle' : 'idle', cheer ? 'happy' : 'smile', t + i); });
    const pairs = [[ava, B.funny], [leo, B.soccer], [mia, B.sit]];
    for (const [c, b] of pairs) if (t > b - 0.5 && t < b + 1.2) pose(c, 'wave', t);
    if (k === 27) { kids.forEach(c => { c.root.rotation.y = Math.atan2(CX + 1.4 - c.root.position.x, -2.2 - c.root.position.z); }); }
  }
  const jw = jake.root.visible;
  // clouds
  const jt = over(jake); jt.y += 0.55 * jSize(t);
  const fl = strike(t) ? 1 : 0;
  cJake.set(jt, jw && t > CUT[4] ? jSize(t) : 0, jDark(t), jWet(t), fl, t);
  if (twin.root.visible) { const tt = over(twin); tt.y += 0.55 * jSize(t); cTwin.set(tt, jSize(t), jDark(t), jWet(t), fl, t); } else cTwin.set(V3(), 0, 0, 0, 0, t);
  const mSize = k <= 1 ? (t < B.cloudPop ? 0 : t < B.kind ? 0.8 * smooth(clamp((t - B.cloudPop) / 0.25)) : 0.8 * (1 - smooth(clamp((t - B.kind) / 0.5)))) : 0;
  cMia.set(over(mia, 1.4), mia.root.visible ? mSize : 0, 0.55, 1, 0, t);
  cK4.set(over(kids[3], 1.3), k === 2 ? 0.5 : 0, 0.3, 0.6, 0, t); cK5.set(over(kids[4], 1.3), k === 2 ? 0.45 : 0, 0.3, 0.6, 0, t);
  // umbrella over Sam and Jake (the rain still gets them)
  umb.visible = w === 'Y' && k >= 10 && k <= 18; if (umb.visible) { const o = smooth(u(B.umb - 0.3, B.umb + 0.3)); umb.position.set(6.05, 2.3 + 0.7 * o, 2.9); umb.scale.setScalar(0.3 + 0.7 * o); umb.rotation.z = -0.15; }
  drawing.visible = w === 'Y' && k >= 7;
  // sun ray through the storm, and the rainbow at the end
  const sr = win(t, B.sun - 0.1, B.back - 0.2, 0.25); ray.visible = sr > 0.01 && w === 'Y'; ray.material.opacity = 0.15 * sr; ray.position.set(6.6, 8.5, 2.8);
  const rb = smooth(clamp((t - B.rainbow + 0.1) / 0.6)); bow.visible = rb > 0 && w === 'C'; bow.children.forEach(r => r.material.opacity = rb);
  bow.position.set(CX, 2.9 + 0.3 * rb, -2.6); bow.scale.setScalar(0.4 + 0.6 * rb);
}

// ---------- render ----------
const camPos = V3(), camTgt = V3();
window.renderAt = function (t) {
  const k = shotOf(t), t0 = CUT[k], t1 = CUT[k + 1] ?? END, u0 = clamp((t - t0) / (t1 - t0)), u = smooth(u0) * 0.6 + u0 * 0.4;
  const w = where(k);
  setNight(w === 'N' || w === 'R' ? 0.92 : 0); follow(anchor[w]);
  roomLight.intensity = w === 'R' ? 14 : 0;
  story(t, k);
  const [p, g, fov, d] = typeof SH[k] === 'function' ? SH[k]() : SH[k]; camPos.set(p[0] + d[0] * u, p[1] + d[1] * u, p[2] + d[2] * u); camTgt.set(...g); camera.fov = fov;
  const sh = Math.max(strike(t) && t < B.funny ? 1 : 0, win(t, B.back, B.back + 0.4, 0.1));
  camPos.x += Math.sin(t * 53) * 0.04 * sh; camPos.y += Math.cos(t * 47) * 0.04 * sh;
  camera.position.copy(camPos); camera.lookAt(camTgt); camera.updateProjectionMatrix();
  if (window.CAM) { const c = window.CAM; camera.position.set(c[0], c[1], c[2]); camera.fov = c[6] || 40; camera.updateProjectionMatrix(); camera.lookAt(c[3], c[4], c[5]); }
  flash.style.opacity = Math.max(strike(t) && t < B.funny ? 0.35 : 0, [B.sun, B.rainbow].reduce((m, b) => Math.max(m, t >= b ? 0.5 * (1 - clamp((t - b) / 0.3)) : 0), 0));
  fade.style.opacity = Math.max(1 - clamp(t / 0.3), ramp(t, END - 0.7, END));
  composer.render(); O.update(t);
};
window.renderAt(0); window.ready = true;
