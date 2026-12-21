// "In this town, someone is stealing the numbers" — part 2 of kind-numbers. Sets: A Max's street (x=0), C downtown + the machine (x=-200), P park (x=-400).
// Deterministic: window.renderAt(seconds). Shot cuts and beats come from cues.json + timing.json (narration word times).
import { THREE, setup, loadTiming, makeChar, pose, ground, road, house, tree, lamp, car, box, M, overlays, canvasTex,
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
add(house('normal', { wall: '#9ad0f5' }), 0, 0, -10);
add(house('normal', { wall: '#b9b2a6', roof: '#555b66', door: '#5a4030' }), 17, 0, -10);
add(house('normal', { wall: '#f5a9b8' }), -16, 0, -10);
for (let x = 10.5; x <= 23; x += 1.5) box(0.25, 1.4, 0.25, M('#f4f4f4'), x, 0.7, 0.8, scene); box(13, 0.2, 0.12, M('#f4f4f4'), 16.6, 1.1, 0.8, scene);
for (const x of [-8, 8, 26]) add(tree(), x, 0, -3);
add(lamp(0), -10, 0, 4.6); add(lamp(0), 12, 0, 4.6);
add(car('#e23b3b'), -6, 0.1, 9.5);
const max = makeChar({ skin: '#f2c9a0', shirt: '#2ecc71', pants: '#23304a', hair: 'spiky', hairColor: '#e0a030', face: 'sleep', scale: 0.9 }); scene.add(max.root);
const mom = ch({ skin: '#f2c9a0', shirt: '#9b59b6', pants: '#34495e', hair: 'long', hairColor: '#6b3e1e', face: 'smile', scale: 1.1 }, -2.2, -0.5, 0.3);
const mail = ch({ skin: '#8d5a3b', shirt: '#3c78d8', pants: '#1f2a44', hat: 'cap', hatColor: '#1f2a44', face: 'happy', scale: 1.1 }, 2.2, 1.2, -0.3);
const bagMail = box(0.5, 0.6, 0.25, M('#8b5a2b'), 0.65, 1.3, 0.1, mail.body), bagMax = box(0.6, 0.6, 0.35, M('#8b5a2b'), 0, 1.15, 0.5, max.body);
const grump = ch({ skin: '#e0ac7e', shirt: '#7a5c3e', pants: '#3b3b3b', hair: 'bald', beard: true, hairColor: '#888', face: 'angry', scale: 1.15 }, 14, -0.6, 0);
const jog = ch({ skin: '#c68a5a', shirt: '#ff7f50', pants: '#222', hair: 'short', face: 'happy', scale: 1.05 }, -12, 3.8, P / 2);
const folk = [
  ch({ skin: '#5e3a26', shirt: '#f1c40f', pants: '#2b5fbf', hair: 'short', hairColor: '#111', face: 'smile', scale: 1.0 }, -3.3, 2.2, 0.4),
  ch({ skin: '#ffd9b8', shirt: '#e74c3c', pants: '#333', hair: 'bun', hairColor: '#a0522d', face: 'smile', scale: 0.95 }, 3.7, 2.6, -0.4),
  ch({ skin: '#e0ac7e', shirt: '#1abc9c', pants: '#444', hair: 'long', hairColor: '#111', face: 'smile', scale: 0.85 }, -1.2, 4.8, 0.2),
  ch({ skin: '#c68a5a', shirt: '#ff9ccf', pants: '#3b3b5a', hair: 'spiky', hairColor: '#222', face: 'smile', scale: 0.8 }, 1.7, 5.1, -0.2),
];

// ---------- C: downtown + the machine ----------
const CX = -200;
add(house('mansion'), CX, 0, -16); road(scene, 8, 120).position.x = CX;
const gold = car('#ffcc33'); gold.scale.setScalar(1.15); add(gold, CX + 4, 0.1, 0.2);
const rich = ch({ skin: '#f2c9a0', shirt: '#f5f5f5', pants: '#f5f5f5', hair: 'short', hairColor: '#111', chain: true, glasses: true, tie: '#d4af37', face: 'smug', scale: 1.15 }, CX - 1, 0, 0.3);
for (const x of [CX - 12, CX + 26]) add(tree(1.1), x, 0, -4);
for (const x of [CX - 8, CX + 8]) add(lamp(0), x, 0, 5.4);
const MX = CX + 18, MZ = -10;
const mach = new THREE.Group(), metal = M('#5a606c', { metalness: 0.15, roughness: 0.5 });
box(7, 6, 6, metal, 0, 3, 0, mach); box(7.1, 0.6, 6.1, M('#ffcc33'), 0, 1.2, 0, mach); box(7.1, 0.6, 6.1, M('#ffcc33'), 0, 5.2, 0, mach);
const lights = [-2.4, -0.8, 0.8, 2.4].map(x => box(0.5, 0.5, 0.2, M('#ff2020', { emissive: '#ff2020', emissiveIntensity: 2 }), x, 4.2, 3.05, mach));
const funnel = new THREE.Mesh(new THREE.CylinderGeometry(4, 1.2, 4, 24, 1, true), M('#9aa0aa', { metalness: 0.15, roughness: 0.4, side: THREE.DoubleSide, emissive: '#ff2a10', emissiveIntensity: 0.25 }));
funnel.position.y = 8; mach.add(funnel);
const neck = new THREE.Mesh(new THREE.CylinderGeometry(1.2, 1.2, 1.2, 16), metal); neck.position.y = 6.3; mach.add(neck);
const tank = new THREE.Mesh(new THREE.CylinderGeometry(1.3, 1.3, 4.5, 20), M('#ffcc33', { emissive: '#ffb000', emissiveIntensity: 1.6, roughness: 0.2 }));
tank.position.set(4.8, 2.25, 0); mach.add(tank);
box(1.2, 0.6, 0.6, metal, 3.8, 3.8, 0, mach); box(0.8, 0.8, 8, metal, -3, 1, -5, mach);
add(mach, MX, 0, MZ);
const cage = new THREE.Group(), bar = M('#2b2e35', { metalness: 0.6, roughness: 0.4 });
for (let i = 0; i < 7; i++) { const o = -1.2 + i * 0.4; for (const [x, z] of [[o, 1.2], [o, -1.2], [1.2, o], [-1.2, o]]) box(0.08, 3, 0.08, bar, x, 1.5, z, cage); }
box(2.5, 0.15, 2.5, bar, 0, 3, 0, cage); box(2.5, 0.15, 2.5, bar, 0, 0.07, 0, cage); box(0.8, 0.6, 0.8, M('#8b5a2b'), 0, 0.3, -0.2, cage);
const KX = CX + 12, KZ = -7; add(cage, KX, 0, KZ);
const oldman = ch({ skin: '#e0ac7e', shirt: '#8a8f7a', pants: '#5a4a3a', hair: 'bald', beard: true, hairColor: '#eeeeee', face: 'sad', scale: 1.05 }, KX, KZ, 0);
// explosion
const fire = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), new THREE.MeshBasicMaterial({ color: '#ffa020', transparent: true, depthWrite: false, toneMapped: false }));
fire.position.set(MX, 4, MZ); scene.add(fire);
const debris = Array.from({ length: 16 }, (_, i) => { const b = box(0.4 + rand() * 0.9, 0.3 + rand() * 0.8, 0.4 + rand() * 0.8, i % 3 ? metal : M('#ffcc33'), MX, 4, MZ, scene);
  b.userData.v = V3((rand() - 0.5) * 18, 8 + rand() * 10, (rand() - 0.3) * 14); b.userData.r = V3(rand() * 8, rand() * 8, rand() * 8); return b; });

// ---------- P: park ----------
const PX = -400;
box(2.4, 0.12, 30, M('#d8c9a3', { roughness: 1 }), PX, 0.02, 2, scene);
for (const [x, z, s] of [[-7, -5, 1.3], [7, -6, 1.1], [-10, 3, 1.2], [9, 2, 1.4], [-4, -12, 1.2], [5, -13, 1.0]]) add(tree(s), PX + x, 0, z);
const bench = new THREE.Group(); box(3.2, 0.14, 1.0, M('#8b5a2b'), 0, 0.58, 0, bench); box(3.2, 0.7, 0.14, M('#8b5a2b'), 0, 1.0, -0.45, bench);
for (const x of [-1.4, 1.4]) box(0.14, 0.58, 0.9, M('#333'), x, 0.29, 0, bench); add(bench, PX, 0, -2);
add(lamp(0), PX + 2.4, 0, -2.6);
const noteTex = canvasTex(512, 720, (g, w, h) => { g.fillStyle = '#fffbe8'; g.fillRect(0, 0, w, h); g.fillStyle = '#1b1b1f'; g.textAlign = 'center';
  g.font = 'bold 74px sans-serif'; ['SOMEONE', 'IS STEALING', 'THE', 'NUMBERS.'].forEach((s, i) => g.fillText(s, w / 2, 130 + i * 100));
  g.fillStyle = '#c99700'; g.font = 'bold 58px sans-serif'; g.fillText('FOLLOW', w / 2, 590); g.fillText('THE GOLD', w / 2, 660); });
const note = new THREE.Mesh(new THREE.PlaneGeometry(0.46, 0.65), new THREE.MeshStandardMaterial({ map: noteTex, roughness: 0.9 }));
note.rotation.set(-P / 2, 0, 0.12); note.position.set(PX + 0.2, 0.66, -1.95); scene.add(note);
const pigeons = Array.from({ length: 7 }, (_, i) => { const g = new THREE.Group(); box(0.34, 0.24, 0.5, M('#8a8f99'), 0, 0.2, 0, g); const h = box(0.18, 0.18, 0.18, M('#6d7380'), 0, 0.38, 0.25, g);
  add(g, PX - 1.6 + (i % 4) * 1.0 + rand() * 0.3, 0, 0.6 + Math.floor(i / 4) * 0.9 + rand() * 0.3, rand() * 6); g.userData.h = h; return g; });

// ---------- flying numbers (sprites): stolen red ones stream into the machine, gold ones rain on the town ----------
const digitTex = ['+1', '7', '42', '100', '5', '+1', '900', '12'].map(s => canvasTex(256, 128, (g, w, h) => { g.font = 'bold 96px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.lineWidth = 14; g.strokeStyle = '#111'; g.strokeText(s, w / 2, h / 2); g.fillStyle = '#fff'; g.fillText(s, w / 2, h / 2); }));
const spr = (color, i) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: digitTex[i % digitTex.length], color, transparent: true, depthWrite: false })); s.scale.set(2, 1, 1); scene.add(s); return s; };
const streams = Array.from({ length: 46 }, (_, i) => { const s = spr('#ff5040', i); const a = rand() * P * 2, r = 18 + rand() * 22;
  s.userData = { p: V3(MX + Math.cos(a) * r, 22 + rand() * 16, MZ + Math.sin(a) * r), ph: rand() }; return s; });
const rain = Array.from({ length: 170 }, (_, i) => { const s = spr('#ffd84a', i); s.userData = { x: -12 + rand() * 24, z: -6 + rand() * 18, y0: 18 + rand() * 40 }; return s; });

// ---------- numbers above heads ----------
const ui = document.getElementById('ui'), nums = [], _v = new THREE.Vector3();
const fmt = n => Math.round(n).toLocaleString('en-US');
// piecewise-linear value through [[t, v], ...]
const track = pts => t => { if (t <= pts[0][0]) return pts[0][1]; for (let i = 1; i < pts.length; i++) if (t < pts[i][0]) return lerp(pts[i - 1][1], pts[i][1], smooth((t - pts[i - 1][0]) / (pts[i][0] - pts[i - 1][0]))); return pts.at(-1)[1]; };
function num(c, val, cls, from = 0) { const el = document.createElement('div'); el.className = 'num'; ui.appendChild(el); nums.push({ c, val, cls, from, el }); }
const TOWN = t => t >= B.goldAll ? 'gold' : t >= B.red ? 'red' : '';
const back = B.rain + 1.6; // numbers refilled by the rain
const fall = (v0, low, at, up) => track([[B.down, v0], [at, low], [B.soon, low * 0.9], [B.shake, (up ?? v0) * 0.7], [back, (up ?? v0) * 1.08]]);
num(mom, t => fall(4000, 2000, B.two + 0.4, 4000)(t) + (t >= B.plus2 ? 1 : 0), TOWN);
num(mail, t => fall(9000, 40, B.mailLow + 0.3, 9000)(t) + (t >= B.plus1 ? 1 : 0), TOWN);
num(grump, track([[B.zero - 0.8, 1], [B.zero, 0], [B.rain, 0], [back, 150]]), t => t >= B.color ? 'gold' : t >= B.zero && t < B.color ? 'grey' : TOWN(t));
num(jog, fall(2341, 310, B.zero), TOWN);
[700, 1520, 88, 240].forEach((v, i) => num(folk[i], fall(v, v * 0.15, B.empty + i), TOWN));
num(max, t => fall(512, 190, L(11), 900)(t) + (t >= B.plus1 ? 1 : 0) + (t >= B.plus2 ? 1 : 0), TOWN);
num(rich, track([[B.million - 0.05, 3], [B.million + 0.05, 1000000], [B.boom - 0.2, 1004000], [B.boom + 0.3, 3]]), t => t >= B.million && t < B.boom + 0.3 ? 'gold' : 'grey');
function updateNums(t) {
  for (const n of nums) {
    const show = t >= n.from && n.c.root.visible;
    n.el.style.display = show ? 'block' : 'none'; if (!show) continue;
    n.c.head.getWorldPosition(_v); _v.y += 1.25 * n.c.root.scale.y; const d = camera.position.distanceTo(_v); _v.project(camera);
    if (_v.z > 1 || Math.abs(_v.x) > 1.3 || Math.abs(_v.y) > 1.3) { n.el.style.display = 'none'; continue; }
    const s = clamp(9 / d, 0.45, 1.6) * (1 + 0.12 * Math.sin(clamp((t - n.from) / 0.3) * P));
    n.el.textContent = fmt(n.val(t)); n.el.className = 'num ' + n.cls(t);
    n.el.style.left = ((_v.x * 0.5 + 0.5) * 1080) + 'px'; n.el.style.top = ((-_v.y * 0.5 + 0.5) * 1920) + 'px';
    n.el.style.transform = `translate(-50%,-100%) scale(${s}) translateY(${Math.sin(t * 2 + n.from) * 6}px)`;
  }
}

// ---------- overlays ----------
O.badge('IN THIS TOWN...', 0.05, CUT[1], 300, 'yel');
O.badge('THEY TURNED RED!', B.red, CUT[3], 300, 'red');
O.badge('ZERO?!', B.zero, CUT[7], 300, 'red');
O.badge('WHERE IS HE?', B.empty, CUT[10], 300, 'yel');
O.badge('FOLLOW THE GOLD', B.gold, CUT[12], 300, 'yel');
O.badge('1,000,000?!', B.million + 0.1, CUT[17], 300, 'yel');
O.bubble('It can only<br>steal...', oldman.head, Wt(10, 'whispered'), CUT[22], 1.0);
O.badge("IT CAN'T MAKE<br>NEW ONES!", B.cant, CUT[23], 300, 'yel');
O.badge('HELP PEOPLE!', B.help, CUT[26], 300, 'grn');
O.badge('+1', B.plus1, B.plus1 + 1.1, 300, 'grn'); O.badge('+1', B.plus2, B.plus2 + 1.1, 300, 'grn');
O.badge('BOOM!', B.boom, B.boom + 1.2, 300, 'red');
O.bubble("I'm not the<br>only one.", rich.head, B.im, CUT[37], 1.0);
O.badge('PART 3?', B.follow, END, 1500, 'yel');
const flash = document.getElementById('flash'), fade = document.getElementById('fade'), tint = document.getElementById('tint');

// ---------- cameras: one per cut [pos, target, fov, dolly]; a number = tracking shot (index into TR) ----------
const A = (x, y, z) => [x, y, z];
const WIDE = [A(0.5, 5.5, 21), A(0, 2.8, -1), 48, A(-1, 0, 0)];
const SH = [
  WIDE,                                                            // 0 street: everyone has a number
  [A(0, 2.2, 1.6), A(0, 1.8, -4.6), 40, A(0, 0, -0.8)],            // 1 Max at the door: this morning...
  [A(-6, 4, 16), A(1, 2.5, -1), 46, A(1, 0, -1)],                  // 2 every number turns red
  [A(0, 3.0, 14), A(0, 2.6, 0), 40, A(0, 0, -1.5)],                // 3 going down
  [A(-1.2, 2.9, 5.1), A(-2.2, 3.1, -0.5), 38, A(0, 0, -0.6)],      // 4 mom: 4,000 -> 2,000
  [A(1.0, 2.8, 6.6), A(2.2, 3.0, 1.2), 38, A(0, 0, -0.6)],         // 5 mailman: almost everything
  [A(12.6, 2.9, 5.6), A(14, 3.2, -0.6), 36, A(0, 0, -1)],          // 6 grumpy neighbour: zero
  [A(12.2, 2.6, 6.5), A(14, 2.4, -0.6), 38, A(0, 0, -0.8)],          // 7 he turns grey
  0,                                                               // 8 Max runs to the park
  [A(PX + 0.5, 2.6, 9), A(PX, 1.2, -2), 40, A(0, -0.3, -1.5)],     // 9 the bench is empty
  [A(PX + 1.2, 2.0, 2.2), A(PX, 0.7, -2), 36, A(-0.3, -0.2, -0.5)], // 10 a note
  [A(PX + 0.22, 1.95, -1.25), A(PX + 0.2, 0.66, -1.95), 34, A(0, -0.15, 0)], // 11 the note, read
  [A(PX - 0.5, 2.2, 7), A(PX - 0.8, 2.4, 3.5), 34, A(0, 0, -0.6)], // 12 Max looks around
  WIDE,                                                            // 13 every number falling
  [A(CX + 1, 3.6, 13), A(CX + 0.5, 2.8, -1), 44, A(0, -0.5, -2)],  // 14 except one
  [A(CX - 0.4, 3.0, 4.2), A(CX - 1, 3.3, 0.3), 36, A(0, 0, -0.6)], // 15 the millionaire used to have three
  [A(CX - 0.5, 1.0, 3.4), A(CX - 1, 3.9, 0.3), 52, A(0, 0, 0.5)],  // 16 one million
  1,                                                               // 17 Max follows him
  [A(CX + 9, 4, 15), A(MX - 1, 6, MZ + 1), 50, A(0, 0.5, 1.5)],    // 18 the machine
  [A(MX - 7, 12, MZ + 14), A(MX, 9, MZ), 40, A(0, 0, 1)],           // 19 sucking numbers out of the sky
  [A(KX - 1.5, 2.6, KZ + 7), A(KX, 1.6, KZ), 40, A(0, 0, -1)],     // 20 a cage
  [A(KX + 0.2, 1.9, KZ + 2.5), A(KX + 0.2, 1.9, KZ), 36, A(0, 0, -0.3)], // 21 the old man whispers
  [A(CX + 10.1, 2.2, -1.0), A(CX + 9.8, 2.0, -5.5), 36, A(0, 0, -0.5)], // 22 Max: an idea
  2,                                                               // 23 Max runs back into town
  [A(CX + 14, 2.6, 0), A(CX + 15, 2.4, -5), 40, A(0, 0, -0.8)],    // 24 the millionaire gloats
  [A(2, 3.5, 14), A(0, 2, 0), 44, A(-1, 0, -1)],                   // 25 he helped people
  [A(2.6, 2.4, 7.5), A(2.8, 1.8, 1.4), 38, A(0, 0, -0.8)],         // 26 carries the bag
  [A(-1.4, 2.7, 7.5), A(-1.8, 2.1, -0.45), 36, A(0, 0, -0.8)],     // 27 hugs his mom
  WIDE,                                                            // 28 the whole town helping
  [A(MX - 6, 5, MZ + 12), A(MX, 4, MZ), 44, A(0, 0, -1)],          // 29 the machine shakes
  [A(CX + 9, 4, 15), A(MX - 1, 5, MZ + 1), 50, A(0, 0, 1)],        // 30 shaking, millionaire scared
  [A(CX + 8, 5, 22), A(MX - 1, 5, MZ), 55, A(0, 0, 2)],            // 31 boom
  [A(0.5, 2.6, 16), A(0, 4.5, 0), 50, A(0, 0, -2)],                // 32 numbers rain down
  WIDE,                                                            // 33 every number gold again
  [A(12.6, 2.9, 5.6), A(14, 3.2, -0.6), 36, A(0, 0, -1)],          // 34 the neighbour's colour comes back
  3,                                                               // 35 the millionaire runs off
  [A(CX - 4.6, 2.9, 8), A(CX - 5, 3.1, 4), 34, A(0, 0, -0.8)],     // 36 looks back and smiles
  [A(0.6, 2.2, 7.2), A(0.5, 2.4, 3.5), 34, A(0, 0, -1)],           // 37 Max: part three?
];
// tracking: [who, camera offset, target offset]
const TR = [[() => max, A(1.2, 2.2, -6), A(0, 1.7, 0)], [() => max, A(-2.5, 2.4, 5.5), A(1, 1.6, -1)], [() => max, A(1.2, 2.3, 6.5), A(0.6, 1.9, 0)], [() => rich, A(-1.5, 2.6, 7), A(-0.5, 2.0, 0)]];
if (SH.length !== CUT.length) throw new Error(`shots ${SH.length} != cuts ${CUT.length}`);
const STREET = [0, 1, 2, 3, 4, 5, 6, 7, 13, 23, 25, 26, 27, 28, 32, 33, 34, 37], PARK = [8, 9, 10, 11, 12];
const anchors = k => STREET.includes(k) ? V3(4, 0, 0) : PARK.includes(k) ? V3(PX, 0, 0) : V3(CX + 8, 0, -4);

// ---------- grey-out (the neighbour loses his colour) ----------
const mats = []; grump.root.traverse(o => { if (o.isMesh) for (const m of [o.material].flat()) if (m.color && !mats.includes(m)) mats.push(m); });
const orig = mats.map(m => m.color.clone());
function setGrey(k) { mats.forEach((m, i) => { const c = orig[i], l = (c.r * 0.3 + c.g * 0.59 + c.b * 0.11) * 0.8; m.color.setRGB(lerp(c.r, l, k), lerp(c.g, l, k), lerp(c.b, l, k)); }); }

// ---------- story ----------
const face = (c, e) => c.setFace(e);
function story(t, k) {
  const red = t >= B.red && t < B.goldAll, after = t >= B.goldAll, saved = k >= 28;
  const u = (a, b) => clamp((t - a) / (b - a));
  // Max
  let mp = 'idle', mf = 'smile', pos = [0.5, 0, -1.5], ry = 0;
  if (k === 0) { pos = [0.5, 0, -1.5]; mf = 'happy'; mp = 'wave'; }
  else if (k === 1) { pos = [0, 0, -4.6]; mf = t < B.morning ? 'sleep' : 'shocked'; mp = t < B.morning ? 'idle' : 'shocked'; }
  else if (k <= 6) { pos = [0.5, 0, -1.5]; mf = 'scared'; mp = 'scared'; }
  else if (k === 7) { pos = [11.3, 0, 1.4]; ry = 2.4; mf = 'shocked'; mp = 'shocked'; }
  else if (k === 8) { pos = [PX - 0.4, 0, lerp(14, 4.5, u(CUT[8], CUT[9]))]; ry = P; mp = 'run'; mf = 'scared'; }
  else if (k <= 11) { pos = [PX - 0.8, 0, 3.5]; ry = P; mf = 'sad'; }
  else if (k === 12) { pos = [PX - 0.8, 0, 3.5]; mf = 'scared'; mp = 'scared'; }
  else if (k <= 16) { pos = [CX - 4, 0, 3.6]; ry = 2.3; mf = 'shocked'; mp = k === 16 ? 'shocked' : 'idle'; }
  else if (k === 17) { const a = u(CUT[17], CUT[18]); pos = [lerp(CX + 5, CX + 10, a), 0, lerp(5, 0, a)]; ry = 2.16; mp = 'walk'; mf = 'scared'; }
  else if (k <= 19) { pos = [CX + 11, 0, 2]; ry = 2.6; mf = 'shocked'; mp = 'shocked'; }
  else if (k <= 21) { pos = [CX + 9.8, 0, -5.5]; ry = 2.17; mf = 'shocked'; mp = 'shocked'; }
  else if (k === 22) { pos = [CX + 9.8, 0, -5.5]; mf = t < B.idea ? 'sad' : 'happy'; mp = t < B.idea ? 'think' : 'point'; }
  else if (k === 23) { pos = [lerp(-14, -3, u(CUT[23], CUT[24])), 0, 3.8]; ry = P / 2; mp = 'run'; mf = 'happy'; }
  else if (k === 26) { pos = [3.4, 0, 1.6]; ry = -0.4; mf = 'happy'; mp = 'walk'; }
  else if (k === 27) { pos = [-1.35, 0, -0.45]; ry = -P / 2 + 0.5; mf = 'happy'; }
  else if (k === 37) { pos = [0.5, 0, 3.5]; mf = 'scared'; mp = 'shocked'; }
  else { pos = [0, 0, 3.5]; mf = 'happy'; mp = k === 25 ? 'wave' : 'cheer'; }
  max.root.position.set(...pos); max.root.rotation.y = ry; face(max, mf); pose(max, mp, t);
  if (k === 12) max.head.rotation.y = Math.sin((t - CUT[12]) * 3) * 0.6;
  if (k === 26) { max.AL.rotation.set(-1.3, 0, 0); max.AR.rotation.set(-1.3, 0, 0); }
  if (k === 27) { max.AL.rotation.set(-1.4, 0, -0.5); max.AR.rotation.set(-1.4, 0, 0.5); }
  bagMax.visible = k === 26; bagMail.visible = k !== 26 && k < 28;

  // street people
  const scaredOr = (c, f, p, dt) => { face(c, red && !saved ? 'scared' : f); pose(c, red && !saved ? 'scared' : p, t + dt); };
  mom.root.rotation.y = k === 27 ? P / 2 - 0.5 : 0.3;
  scaredOr(mom, 'happy', after ? 'cheer' : 'idle', 0); if (k === 27) { mom.AL.rotation.set(-1.4, 0, -0.5); mom.AR.rotation.set(-1.4, 0, 0.5); face(mom, 'happy'); }
  scaredOr(mail, 'happy', after ? 'cheer' : 'idle', 1); if (k === 26) { face(mail, 'happy'); pose(mail, 'idle', t); }
  if (k === 5) { face(mail, 'sad'); pose(mail, 'sad', t); }
  const g = ramp(t, B.grey - 0.4, B.grey + 0.6) * (1 - ramp(t, B.color, B.color + 0.8)); setGrey(g);
  face(grump, t >= B.color ? 'happy' : t >= B.zero ? 'sad' : 'scared'); pose(grump, t >= B.color ? 'wave' : t >= B.zero ? 'sad' : 'scared', t + 2);
  const jx = [0, 2, 13, 28, 33].includes(k) ? -12 + (t - CUT[k]) * 2.4 : -12; jog.root.position.x = jx; scaredOr(jog, 'happy', 'run', 0.5); if (red && !saved) pose(jog, 'run', t, 0.7);
  folk.forEach(c => c.root.visible = ![26, 27, 37].includes(k));
  folk.forEach((c, i) => { scaredOr(c, 'happy', after ? (i % 2 ? 'cheer' : 'dance') : saved ? ['wave', 'point', 'wave', 'cheer'][i] : 'idle', i);
    if (k === 32) { face(c, 'shocked'); pose(c, 'cheer', t + i); } });
  if (k === 32) { face(mom, 'shocked'); face(mail, 'shocked'); }

  // downtown + machine
  let rp = [CX - 1, 0, 0.3], rry = 0.3, rf = 'smug', rpo = 'idle';
  if (k === 16) rpo = 'cheer';
  if (k >= 18 && k <= 31) { rp = [CX + 15, 0, -5]; rry = -0.3; rpo = k === 24 ? 'cheer' : 'idle'; if (k >= 30 || (k === 29 && t > B.shake)) { rf = 'scared'; rpo = 'scared'; } }
  if (k === 35) { rp = [lerp(CX + 3, CX - 5, u(CUT[35], CUT[36])), 0, 4]; rry = -P / 2; rpo = 'run'; rf = 'scared'; }
  if (k >= 36) { rp = [CX - 5, 0, 4]; rry = 0.25; rf = 'smug'; }
  rich.root.position.set(...rp); rich.root.rotation.y = rry; face(rich, rf); pose(rich, rpo, t);
  const boom = t >= B.boom, sk = ramp(t, B.shake - 1.2, B.boom) * (boom ? 0 : 1);
  mach.visible = !boom; mach.position.set(MX + Math.sin(t * 61) * 0.25 * sk, Math.abs(Math.sin(t * 47)) * 0.2 * sk, MZ + Math.cos(t * 53) * 0.25 * sk);
  lights.forEach((l, i) => l.material.emissiveIntensity = 1 + 2 * (Math.sin(t * (6 + 20 * sk) + i) > 0));
  funnel.rotation.y = t * 1.5;
  cage.visible = !boom; oldman.root.position.set(KX + 0.2, boom ? 0 : 0.08, KZ);
  if (boom) { face(oldman, 'happy'); pose(oldman, 'cheer', t); } else { face(oldman, 'sad'); pose(oldman, 'sit', t); }
  const fb = t - B.boom; fire.visible = fb > 0 && fb < 1.4; fire.scale.setScalar(1 + 10 * smooth(clamp(fb / 0.6))); fire.material.opacity = 1 - clamp(fb / 1.4);
  fire.material.color.setHSL(lerp(0.12, 0.03, clamp(fb / 1.2)), 1, 0.55);
  debris.forEach(b => { b.visible = fb > 0 && fb < 3; if (!b.visible) return; const d = b.userData;
    b.position.set(MX + d.v.x * fb, Math.max(0.2, 4 + d.v.y * fb - 9.8 * fb * fb), MZ + d.v.z * fb); b.rotation.set(d.r.x * fb, d.r.y * fb, d.r.z * fb); });
  // stolen numbers stream into the funnel
  const sOn = [18, 19, 20, 24, 29, 30].includes(k) && !boom;
  streams.forEach(s => { s.visible = sOn; if (!sOn) return; const d = s.userData, a = (t * 0.35 + d.ph) % 1, e = a * a;
    const sw = (1 - a) * 3; s.position.set(lerp(d.p.x, MX, e) + Math.sin(t * 2 + d.ph * 9) * sw, lerp(d.p.y, 10, e), lerp(d.p.z, MZ, e) + Math.cos(t * 2 + d.ph * 9) * sw);
    const sc = lerp(2.4, 0.6, e) * (1 + sk); s.scale.set(sc, sc / 2, 1); s.material.opacity = Math.min(1, a * 6); });
  // gold numbers rain on the town
  const rOn = (k >= 32 && k <= 34);
  rain.forEach(s => { const d = s.userData, y = d.y0 - (t - B.rain + 0.4) * 9; s.visible = rOn && y > 0.3 && y < 40; if (!s.visible) return;
    s.position.set(d.x, y, d.z); s.scale.set(1.6, 0.8, 1); });
  // park
  oldman.root.visible = true; note.visible = true;
  pigeons.forEach((p, i) => { const pk = Math.max(0, Math.sin(t * 5 + i * 1.7)); p.userData.h.position.y = 0.38 - pk * 0.15; });

  const tk = k >= 8 && k <= 12 ? 0.14 : k >= 14 && k <= 31 ? 0.12 : 0.22;
  tint.style.opacity = k === 37 ? 0.2 : red ? tk * ramp(t, B.red, B.red + 0.4) : 0;
}

// ---------- render ----------
const camPos = V3(), camTgt = V3();
window.renderAt = function (t) {
  const k = shotOf(t), t0 = CUT[k], t1 = CUT[k + 1] ?? END, u0 = clamp((t - t0) / (t1 - t0)), u = smooth(u0) * 0.6 + u0 * 0.4;
  const red = t >= B.red && t < B.goldAll;
  setNight(k === 37 ? 0.35 : red ? 0.18 * ramp(t, B.red, B.red + 0.5) : 0); follow(anchors(k));
  story(t, k);
  if (typeof SH[k] !== 'number') { const [p, g, fov, d] = SH[k]; camPos.set(p[0] + d[0] * u, p[1] + d[1] * u, p[2] + d[2] * u); camTgt.set(...g); camera.fov = fov; }
  else { const [who, co, to] = TR[SH[k]], m = who().root.position; camPos.set(m.x + co[0], co[1], m.z + co[2]); camTgt.set(m.x + to[0], to[1], m.z + to[2]); camera.fov = 42; }
  const sh = Math.max(win(t, B.red, B.red + 0.4, 0.1), win(t, B.million, B.million + 0.35, 0.1), ramp(t, B.shake - 1, B.boom) * (t < B.boom + 1.2 ? 1 : 0) * 0.6,
    win(t, B.boom, B.boom + 1.0, 0.1) * 2.5, win(t, B.im, B.im + 0.3, 0.1));
  camPos.x += Math.sin(t * 53) * 0.04 * sh; camPos.y += Math.cos(t * 47) * 0.04 * sh;
  camera.position.copy(camPos); camera.lookAt(camTgt); camera.updateProjectionMatrix();
  if (window.CAM) { const c = window.CAM; camera.position.set(c[0], c[1], c[2]); camera.fov = c[6] || 40; camera.updateProjectionMatrix(); camera.lookAt(c[3], c[4], c[5]); }
  flash.style.opacity = [B.red, B.million, B.boom, B.goldAll].reduce((m, b) => Math.max(m, t >= b ? (b === B.boom ? 0.9 : 0.5) * (1 - clamp((t - b) / (b === B.boom ? 0.5 : 0.25))) : 0), 0);
  fade.style.opacity = Math.max(1 - clamp(t / 0.3), ramp(t, END - 0.7, END));
  composer.render(); O.update(t); updateNums(t);
};
window.renderAt(0); window.ready = true;
