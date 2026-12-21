// "The numbers above everyone's head" — blocky story short. Sets: A Max's street (x=0), B school (x=200), C downtown (x=-200), P park (x=-400).
// Deterministic: window.renderAt(seconds). Shot cuts and beats come from cues.json + timing.json (narration word times).
import { THREE, setup, loadTiming, makeChar, pose, ground, road, house, tree, lamp, car, sign, box, M, overlays,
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

// ---------- A: Max's street ----------
road(scene, 7, 200);
add(house('normal', { wall: '#9ad0f5' }), 0, 0, -10);                    // Max's house, door at z≈-6
add(house('normal', { wall: '#b9b2a6', roof: '#555b66', door: '#5a4030' }), 17, 0, -10); // grumpy neighbour
add(house('normal', { wall: '#f5a9b8' }), -16, 0, -10);
for (let x = 10.5; x <= 23; x += 1.5) { box(0.25, 1.4, 0.25, M('#f4f4f4'), x, 0.7, 0.8, scene); } box(13, 0.2, 0.12, M('#f4f4f4'), 16.6, 1.1, 0.8, scene);
for (const x of [-8, 8, 26]) add(tree(), x, 0, -3);
add(lamp(0), -10, 0, 4.6); add(lamp(0), 12, 0, 4.6);
const mbox = new THREE.Group(); box(0.15, 1.2, 0.15, M('#444'), 0, 0.6, 0, mbox); box(0.5, 0.45, 0.8, M('#1e5bd8'), 0, 1.35, 0, mbox); add(mbox, 6.4, 0, 3.0);
add(car('#e23b3b'), -6, 0.1, 9.5);
const max = makeChar({ skin: '#f2c9a0', shirt: '#2ecc71', pants: '#23304a', hair: 'spiky', hairColor: '#e0a030', face: 'sleep', scale: 0.9 }); scene.add(max.root);
const mom = ch({ skin: '#f2c9a0', shirt: '#9b59b6', pants: '#34495e', hair: 'long', hairColor: '#6b3e1e', face: 'smile', scale: 1.1 }, -5, -2, 0.3);
const mail = ch({ skin: '#8d5a3b', shirt: '#3c78d8', pants: '#1f2a44', hat: 'cap', hatColor: '#1f2a44', face: 'happy', scale: 1.1 }, 5, 2.6, -0.4);
box(0.5, 0.6, 0.25, M('#8b5a2b'), 0.65, 1.3, 0.1, mail.body);
const grump = ch({ skin: '#e0ac7e', shirt: '#7a5c3e', pants: '#3b3b3b', hair: 'bald', beard: true, hairColor: '#888', face: 'angry', scale: 1.15 }, 14, -0.6, 0);
const jog = ch({ skin: '#c68a5a', shirt: '#ff7f50', pants: '#222', hair: 'short', face: 'happy', scale: 1.05 }, -12, 3.8, P / 2);

// ---------- B: school ----------
add(house('mansion', { wall: '#d9583b', roof: '#2d3a4f', door: '#f3c623' }), 200, 0, -14);
add(sign('SCHOOL', 10, 2.2, '#ffffff', '#1e3a8a'), 200, 12.2, -7.7);
box(44, 0.25, 30, M('#8d939c', { roughness: 0.95 }), 200, -0.08, 2, scene);
for (const x of [181, 219]) add(tree(1.2), x, 0, -2);
const popGirl = ch({ skin: '#ffd9b8', shirt: '#ff5fa8', pants: '#ffffff', hair: 'long', hairColor: '#f1d16a', glasses: true, face: 'smug', scale: 0.9 }, 198, 6, 0.2);
const fr1 = ch({ skin: '#f2c9a0', shirt: '#ff9ccf', pants: '#4a4a6a', hair: 'bun', hairColor: '#2a1d14', face: 'happy', scale: 0.88 }, 196.4, 5.4, 0.5);
const fr2 = ch({ skin: '#8d5a3b', shirt: '#c39bd3', pants: '#222', hair: 'long', hairColor: '#111', face: 'happy', scale: 0.88 }, 199.7, 5.3, -0.3);
const bookKid = ch({ skin: '#e0ac7e', shirt: '#f1c40f', pants: '#2b5fbf', hair: 'short', hairColor: '#111', glasses: true, face: 'smile', scale: 0.85 }, 190, 3, 0.3);
const books = [0, 1, 2].map(i => { const b = box(0.55, 0.14, 0.42, M(['#e74c3c', '#3498db', '#2ecc71'][i]), 0, 0, 0, scene); return b; });
const hungry = ch({ skin: '#c68a5a', shirt: '#a3a3a3', pants: '#5a4a3a', hair: 'bun', hairColor: '#3b2414', face: 'sad', scale: 0.85 }, 202.3, 4, P / 2);
const lunch = box(0.5, 0.36, 0.3, M('#e74c3c'), 0, 0, 0, scene);

// ---------- C: downtown ----------
const CX = -200;
add(house('mansion'), CX, 0, -16); road(scene, 8, 120).position.x = CX;
const gold = car('#ffcc33'); gold.scale.setScalar(1.15); add(gold, CX + 4, 0.1, 0.2);
const rich = ch({ skin: '#f2c9a0', shirt: '#f5f5f5', pants: '#f5f5f5', hair: 'short', hairColor: '#111', chain: true, glasses: true, tie: '#d4af37', face: 'smug', scale: 1.15 }, CX - 1, 0, 0.3);
for (const x of [CX - 12, CX + 12]) add(tree(1.1), x, 0, -4);
for (const x of [CX - 8, CX + 8]) add(lamp(0), x, 0, 5.4);

// ---------- P: park ----------
const PX = -400;
box(2.4, 0.12, 30, M('#d8c9a3', { roughness: 1 }), PX, 0.02, 2, scene);
for (const [x, z, s] of [[-7, -5, 1.3], [7, -6, 1.1], [-10, 3, 1.2], [9, 2, 1.4], [-4, -12, 1.2], [5, -13, 1.0]]) add(tree(s), PX + x, 0, z);
const bench = new THREE.Group(); box(3.2, 0.14, 1.0, M('#8b5a2b'), 0, 0.58, 0, bench); box(3.2, 0.7, 0.14, M('#8b5a2b'), 0, 1.0, -0.45, bench);
for (const x of [-1.4, 1.4]) box(0.14, 0.58, 0.9, M('#333'), x, 0.29, 0, bench); add(bench, PX, 0, -2);
add(lamp(0), PX + 2.4, 0, -2.6);
const oldman = ch({ skin: '#e0ac7e', shirt: '#8a8f7a', pants: '#5a4a3a', hair: 'bald', beard: true, hairColor: '#eeeeee', face: 'smile', scale: 1.05 }, PX, -1.85, 0);
const pigeons = Array.from({ length: 7 }, (_, i) => { const g = new THREE.Group(); box(0.34, 0.24, 0.5, M('#8a8f99'), 0, 0.2, 0, g); const h = box(0.18, 0.18, 0.18, M('#6d7380'), 0, 0.38, 0.25, g);
  box(0.06, 0.05, 0.1, M('#e0a030'), 0, 0.36, 0.38, h.parent); add(g, PX - 1.6 + (i % 4) * 1.0 + rand() * 0.3, 0, 0.6 + Math.floor(i / 4) * 0.9 + rand() * 0.3, rand() * 6); g.userData.h = h; return g; });
const crumbs = Array.from({ length: 10 }, () => box(0.06, 0.04, 0.06, M('#e8d6a8'), PX - 1.5 + rand() * 3, 0.03, 0.4 + rand() * 1.8, scene));

// ---------- numbers above heads ----------
const ui = document.getElementById('ui'), nums = [], _v = new THREE.Vector3();
const fmt = n => Math.round(n).toLocaleString('en-US');
// num(char, value(t) -> number, cls(t) -> '' | 'gold' | 'grey' | 'red', from)
function num(c, val, cls = () => '', from = B.pop1) { const el = document.createElement('div'); el.className = 'num'; ui.appendChild(el); nums.push({ c, val, cls, from, el }); }
const RED = t => t >= B.red ? 'red' : '';
num(mom, () => 4000, RED, B.pop1 - 0.1); num(mail, () => 9000, RED, B.pop1); num(jog, () => 2341, RED, B.pop1 + 0.15);
num(grump, t => t >= B.nOne ? 1 : 0, t => t >= B.red ? 'red' : t >= B.nOne ? '' : 'grey', B.pop1 + 0.25);
num(popGirl, () => 12, RED); num(fr1, () => 230, RED); num(fr2, () => 185, RED); num(bookKid, () => 341, RED); num(hungry, () => 96, RED);
num(rich, () => 3, () => 'grey');
num(oldman, t => t < L(6) ? 100000 : lerp(0, 100000, smooth(clamp((t - L(6) - 0.2) / (B.big - L(6) - 0.2)) ** 0.7)), t => t >= B.red ? 'red' : 'gold');
num(max, t => t < B.plus1 ? 7 : t < B.plus2 ? 8 : t < B.sorry ? 9 : t < B.count0 ? 10 : lerp(10, 512, smooth(clamp((t - B.count0) / (B.count1 - B.count0)))), RED, CUT[18] - 0.1);
function updateNums(t) {
  for (const n of nums) {
    const show = t >= n.from && n.c.root.visible && !(n.c === oldman && t >= CUT[30]);
    n.el.style.display = show ? 'block' : 'none'; if (!show) continue;
    n.c.head.getWorldPosition(_v); _v.y += 1.25 * n.c.root.scale.y; const d = camera.position.distanceTo(_v); _v.project(camera);
    if (_v.z > 1 || Math.abs(_v.x) > 1.3 || Math.abs(_v.y) > 1.3) { n.el.style.display = 'none'; continue; }
    const s = clamp(9 / d, 0.45, 1.6) * (0.4 + 0.6 * smooth((t - n.from) / 0.25) + 0.12 * Math.sin(clamp((t - n.from) / 0.3) * P));
    n.el.textContent = fmt(n.val(t)); n.el.className = 'num ' + n.cls(t);
    n.el.style.left = ((_v.x * 0.5 + 0.5) * 1080) + 'px'; n.el.style.top = ((-_v.y * 0.5 + 0.5) * 1920) + 'px';
    n.el.style.transform = `translate(-50%,-100%) scale(${s}) translateY(${Math.sin(t * 2 + n.from) * 6}px)`;
  }
}

// ---------- overlays ----------
O.badge('IN THIS TOWN...', 0.05, CUT[1], 300, 'yel');
O.badge('BUT WHAT DO<br>THEY MEAN?', B.pop1 + 0.2, CUT[2], 300, 'yel');
O.badge('ONLY 12?!', B.twelve + 0.1, E(2) + 0.2, 300, 'red');
O.badge('$ MONEY? $', B.money, CUT[8], 300, 'grn');
O.badge('ONLY 3?!', B.three + 0.1, E(4) + 0.2, 300, 'red');
O.bubble('Nobody ever<br>asks.', oldman.head, Wt(7, 'Nobody'), E(7) + 0.2, 1.0);
O.badge('= KIND THINGS<small>THEY HAVE EVER DONE</small>', B.kind, E(8) + 0.2, 300, 'yel');
O.badge('+1', B.plus1, B.plus1 + 1.1, 300, 'grn'); O.badge('+1', B.plus2, B.plus2 + 1.1, 300, 'grn'); O.badge('+1', B.nOne, B.nOne + 1.1, 300, 'grn');
O.bubble("I'm sorry about<br>everything.", max.head, B.sorry - 0.2, CUT[25] + 0.6, 1.3);
O.badge('PART 2?', Wt(16, 'Follow'), END, 300, 'yel');
const flash = document.getElementById('flash'), fade = document.getElementById('fade'), tint = document.getElementById('tint');

// ---------- cameras: one per cut [pos, target, fov, dolly]; null = tracking ----------
const A = (x, y, z) => [x, y, z];
const SH = [
  [A(0, 2.2, 1.6), A(0, 1.8, -4.6), 40, A(0, 0, -0.8)],        // 0 Max wakes at the door
  [A(0.5, 5.5, 21), A(0, 2.8, -1), 48, A(-1, 0, 0)],           // 1 street: numbers pop up
  [A(-4, 2.9, 3.6), A(-5, 3.1, -2), 38, A(0, 0, -0.6)],        // 2 mom
  [A(3.8, 2.8, 8), A(5, 3.0, 2.6), 38, A(0, 0, -0.6)],         // 3 mailman
  [A(12.6, 2.9, 5.6), A(14, 3.2, -0.6), 36, A(0, 0, -1)],      // 4 grumpy neighbour: zero
  [A(200, 4, 21), A(199, 2.6, 4), 44, A(0, -1, -4)],           // 5 school wide
  [A(198.6, 2.4, 10.5), A(198, 2.8, 6), 36, A(0, 0, -0.8)],    // 6 popular girl: 12
  [A(204.6, 2.1, 13), A(203.5, 1.8, 9.5), 36, A(0, 0, -0.6)],  // 7 Max: money?
  [A(CX - 3, 2.2, 11), A(CX - 5.5, 1.7, 4), 42, A(1, 0, 0)],   // 8 Max walks downtown
  [A(CX + 1, 3.6, 13), A(CX + 0.5, 2.8, -1), 44, A(0, -0.5, -2)], // 9 millionaire wide
  [A(CX - 0.4, 3.0, 4.2), A(CX - 1, 3.3, 0.3), 36, A(0, 0, -0.6)], // 10 millionaire: 3
  [A(PX, 4, 14), A(PX, 1.6, -1), 44, A(0, -1, -3)],            // 11 park wide
  [A(PX + 1.8, 1.7, 3.6), A(PX, 1.9, -1.5), 40, A(-0.3, 0, -0.3)], // 12 feeding pigeons
  [A(PX + 0.2, 0.7, 2.6), A(PX, 3.6, -2), 52, A(0, 0, 0.6)],   // 13 low angle: number climbs
  [A(PX - 0.4, 2.3, 0.1), A(PX - 3, 2.1, 1.6), 38, A(-0.4, 0, 0.25)], // 14 Max shocked
  [A(PX - 1.8, 2.6, 9), A(PX - 1.6, 1.5, 0), 42, A(0, 0, -1)], // 15 two-shot
  [A(PX - 1.3, 1.9, 1.7), A(PX, 2.2, -1.85), 36, A(0, 0, -0.3)], // 16 old man smiles
  [A(PX, 5.5, 13), A(PX, 2, -1), 46, A(0, -1, -2)],            // 17 kind things: wide
  [A(PX - 1.4, 0.55, 0.7), A(PX - 3, 2.5, 1.6), 55, A(0, 0, 0)], // 18 Max looks up at his own number
  [A(PX - 0.4, 2.3, 0.1), A(PX - 3, 2.1, 1.6), 36, A(-0.3, 0, 0.2)], // 19 seven
  [A(191, 2.8, 10.5), A(191, 1.2, 3.5), 40, A(0, 0, -1.5)],    // 20 books drop
  [A(188.4, 2.0, 7.2), A(190.6, 1.4, 3.8), 38, A(0.3, 0, -0.4)], // 21 +1
  [A(203.3, 2.2, 9), A(203.3, 1.5, 4), 38, A(0, 0, -1)],       // 22 lunch
  [A(204.6, 1.9, 6), A(202.3, 1.7, 4), 34, A(0, 0, -0.4)],     // 23 hungry girl smiles
  [A(16.5, 2.6, 7), A(13.5, 1.9, 1), 42, A(-0.5, 0, -1)],      // 24 sorry
  [A(13.6, 2.9, 3.6), A(14, 3.2, -0.6), 36, A(0, 0, -0.6)],    // 25 zero -> one
  null,                                                        // 26 tracking: Max walks, count climbs
  [A(0.6, 2.0, 9), A(0, 2.2, 3.8), 40, A(0, 0, -1.2)],         // 27 512
  [A(0, 2.2, 1.6), A(0, 1.8, -4.6), 40, A(0, 0, -0.8)],        // 28 red morning: Max at the door
  [A(0.5, 5.5, 21), A(0, 2.8, -1), 48, A(-1, 0, 0)],           // 29 every number red
  [A(PX, 2.6, 10), A(PX, 1.6, -2), 40, A(0, -0.5, -4)],        // 30 park: the old man
  [A(PX + 0.1, 1.8, 2.3), A(PX, 1.7, -1.85), 32, A(0, 0, -0.4)], // 31 nothing above his head
  [A(0, 2.3, -0.6), A(0, 2.2, -4.6), 36, A(0, 0, -0.8)],       // 32 Max shocked
];
if (SH.length !== CUT.length) throw new Error(`shots ${SH.length} != cuts ${CUT.length}`);
const anchors = k => [0, 1, 2, 3, 4, 24, 25, 26, 27, 28, 29, 32].includes(k) ? V3(4, 0, 0) : [5, 6, 7, 20, 21, 22, 23].includes(k) ? V3(200, 0, 4) : [8, 9, 10].includes(k) ? V3(CX, 0, 0) : V3(PX, 0, 0);

// ---------- story ----------
const face = (c, e) => c.setFace(e);
function story(t, k) {
  const redMorning = k >= 28;
  // Max: where he is in each shot
  let mp = 'idle', mf = 'smile', pos = [0, 0, -4.6], ry = 0;
  if (k === 0 || k === 28 || k === 32) { pos = [0, 0, -4.6]; mf = k === 0 ? (t < B.see ? 'smile' : 'happy') : k === 28 ? (t < Wt(14, 'woke') ? 'sleep' : 'shocked') : 'scared'; mp = mf === 'sleep' ? 'idle' : k === 0 ? 'wave' : 'shocked'; }
  else if (k <= 4 || k === 29) { pos = [0.5, 0, -1.5]; mf = redMorning ? 'scared' : 'shocked'; mp = 'shocked'; }
  else if (k <= 7) { pos = [203.5, 0, 9.5]; ry = k === 7 ? 0.4 : -2.14; mf = k === 7 ? 'smug' : 'shocked'; mp = k === 7 ? 'think' : 'idle'; }
  else if (k === 8) { const u = clamp((t - CUT[8]) / (CUT[9] - CUT[8])); pos = [lerp(CX - 9, CX - 4, u), 0, 4]; ry = P / 2; mp = 'walk'; mf = 'happy'; }
  else if (k <= 10) { pos = [CX - 4, 0, 3.6]; ry = 2.3; mf = k === 10 ? 'shocked' : 'smile'; mp = k === 10 ? 'shocked' : 'idle'; }
  else if (k === 11) { const u = clamp((t - CUT[11]) / (CUT[12] - CUT[11])); pos = [lerp(PX - 8, PX - 3, u), 0, 1.6]; ry = P / 2; mp = u < 1 ? 'walk' : 'idle'; mf = 'smile'; }
  else if (k <= 19) { pos = [PX - 3, 0, 1.6]; ry = 2.1; mf = k === 14 || k === 13 ? 'shocked' : k === 19 ? 'sad' : k === 18 ? 'shocked' : 'smile'; mp = k === 14 ? 'shocked' : k === 19 ? 'sad' : 'idle'; }
  else if (k <= 21) { pos = [191.2, 0, 4.4]; ry = -2.4; mf = 'smile'; mp = k === 21 ? 'point' : 'idle'; }
  else if (k <= 23) { pos = [204, 0, 4]; ry = -P / 2; mf = 'happy'; mp = t < B.plus2 + 0.3 ? 'point' : 'wave'; }
  else if (k <= 25) { pos = [12.4, 0, 2.6]; ry = P; mf = k === 25 ? 'happy' : 'sad'; mp = k === 25 ? 'cheer' : 'idle'; }
  else if (k === 26) { const u = clamp((t - CUT[26]) / (CUT[27] - CUT[26])); pos = [lerp(-12, 0, u), 0, 3.8]; ry = P / 2; mp = 'walk'; mf = 'happy'; }
  else if (k === 27) { pos = [0, 0, 3.8]; mp = 'cheer'; mf = 'happy'; }
  else if (k === 30 || k === 31) { pos = [0, 0, -4.6]; }
  max.root.position.set(...pos); max.root.rotation.y = ry; face(max, mf); pose(max, mp, t); if (k === 18) max.head.rotation.x = -0.45;

  // street people
  face(mom, redMorning ? 'scared' : 'smile'); pose(mom, redMorning ? 'scared' : k === 2 ? 'wave' : 'idle', t);
  face(mail, redMorning ? 'shocked' : 'happy'); pose(mail, redMorning ? 'shocked' : 'idle', t + 1);
  face(grump, redMorning ? 'scared' : t >= B.nOne ? 'smile' : 'angry'); pose(grump, redMorning ? 'scared' : t >= B.nOne && k === 25 ? 'wave' : 'idle', t + 2);
  grump.AL.rotation.set(-1.2, 0, 0.6); if (t < B.nOne && !redMorning) grump.AR.rotation.set(-1.2, 0, -0.6); // arms crossed while grumpy
  const jx = k === 1 || k === 29 ? -12 + (t - CUT[k]) * 2.4 : -12; jog.root.position.x = jx; face(jog, redMorning ? 'scared' : 'happy'); pose(jog, redMorning ? 'scared' : 'run', t, 0.7);
  // school
  face(popGirl, k === 6 ? 'smug' : 'smile'); pose(popGirl, k === 6 ? 'wave' : 'idle', t);
  for (const [i, f] of [fr1, fr2].entries()) { face(f, 'happy'); pose(f, 'idle', t + i); }
  const dropped = t >= B.drop, picked = t >= B.plus1 - 0.3;
  face(bookKid, dropped && !picked ? 'shocked' : picked ? 'happy' : 'smile'); pose(bookKid, dropped && !picked ? 'shocked' : picked ? 'cheer' : 'idle', t);
  books.forEach((b, i) => { const kp = bookKid.root.position; const a = clamp((t - B.drop) / 0.35);
    if (!dropped || picked) b.position.set(kp.x + 0.05, 1.05 + i * 0.15, kp.z + 0.45); else b.position.set(kp.x + 0.2 + i * 0.35, lerp(1.05 + i * 0.15, 0.08, a * a), kp.z + 0.6 + i * 0.25);
    b.rotation.y = dropped && !picked ? i * 0.7 : 0; });
  const gave = t >= B.plus2 - 0.4;
  face(hungry, gave ? 'happy' : 'sad'); pose(hungry, gave ? 'cheer' : 'sad', t);
  if (k >= 22 && k <= 23) { const hand = new THREE.Vector3(); (gave ? hungry : max).AR.getWorldPosition(hand); lunch.position.set(gave ? 202.75 : 203.55, gave ? 1.75 : 0.85, gave ? 4.25 : 4.35); lunch.visible = true; } else lunch.visible = false;
  if (k === 22 || (k === 23 && !gave)) max.AR.rotation.set(-1.5, 0, 0);
  // downtown
  face(rich, 'smug'); pose(rich, k === 10 ? 'point' : 'idle', t);
  // park
  oldman.root.visible = true; pose(oldman, 'sit', t); oldman.root.position.y = 0.08;
  oldman.AR.rotation.set(-0.9 + (k <= 13 ? Math.sin(t * 3) * 0.25 : 0), 0, 0.1);
  face(oldman, k === 31 ? 'sleep' : 'smile'); oldman.head.rotation.x = k === 31 ? 0.15 : 0;
  pigeons.forEach((g, i) => { const pk = Math.max(0, Math.sin(t * 5 + i * 1.7)); g.userData.h.position.y = 0.38 - pk * 0.15; g.userData.h.position.z = 0.25 + pk * 0.08; g.visible = k < 28 || k > 29; });

  tint.style.opacity = redMorning && k !== 30 && k !== 31 ? 0.28 : redMorning ? 0.18 : 0;
}

// ---------- render ----------
const camPos = V3(), camTgt = V3();
window.renderAt = function (t) {
  const k = shotOf(t), t0 = CUT[k], t1 = CUT[k + 1] ?? END, u0 = clamp((t - t0) / (t1 - t0)), u = smooth(u0) * 0.6 + u0 * 0.4;
  setNight(k >= 28 ? 0.25 : 0); follow(anchors(k));
  story(t, k);
  if (SH[k]) { const [p, g, fov, d] = SH[k]; camPos.set(p[0] + d[0] * u, p[1] + d[1] * u, p[2] + d[2] * u); camTgt.set(...g); camera.fov = fov; }
  else { const m = max.root.position; camPos.set(m.x + 1.2, 2.3, m.z + 6.5); camTgt.set(m.x + 0.6, 1.9, m.z); camera.fov = 42; }
  const sh = Math.max(win(t, B.see, B.see + 0.35, 0.1), win(t, B.big, B.big + 0.4, 0.1), win(t, B.red, B.red + 0.45, 0.1), win(t, B.nothing, B.nothing + 0.4, 0.1));
  camPos.x += Math.sin(t * 53) * 0.04 * sh; camPos.y += Math.cos(t * 47) * 0.04 * sh;
  camera.position.copy(camPos); camera.lookAt(camTgt); camera.updateProjectionMatrix();
  if (window.CAM) { const c = window.CAM; camera.position.set(c[0], c[1], c[2]); camera.fov = c[6] || 40; camera.updateProjectionMatrix(); camera.lookAt(c[3], c[4], c[5]); }
  flash.style.opacity = [B.see, B.big, B.red, B.nothing].reduce((m, b) => Math.max(m, t >= b ? 0.5 * (1 - clamp((t - b) / 0.25)) : 0), 0);
  fade.style.opacity = Math.max(1 - clamp(t / 0.3), ramp(t, END - 0.7, END));
  composer.render(); O.update(t); updateNums(t);
};
window.renderAt(0); window.ready = true;
