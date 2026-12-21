// "The town where lies make you shrink" — blocky story short. Sets: A street (x=0), B school (x=200), C town square (x=-200), D Leo's house at night (x=400).
// Deterministic: window.renderAt(seconds). Shot cuts and beats come from cues.json + timing.json (narration word times).
import { THREE, setup, loadTiming, makeChar, pose, ground, road, house, tree, lamp, car, cash, coin, sign, box, M, overlays, canvasTex,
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
const outfits = [['#e74c3c', '#2c3e50'], ['#3498db', '#34495e'], ['#f1c40f', '#7f4f24'], ['#9b59b6', '#222'], ['#1abc9c', '#2d3436'], ['#ff7f50', '#3d3d6b'],
  ['#ff5fa8', '#fff'], ['#2ecc71', '#4a4036'], ['#ecf0f1', '#2b5fbf'], ['#e67e22', '#1e272e']];
const hairs = ['short', 'long', 'spiky', 'bun', 'short', 'bald'], hairCols = ['#2a1d14', '#6b3e1e', '#e0a030', '#111', '#a0522d'];
const randChar = (o = {}) => { const [sh, pa] = outfits[(rand() * outfits.length) | 0];
  return makeChar({ shirt: sh, pants: pa, hair: hairs[(rand() * hairs.length) | 0], hairColor: hairCols[(rand() * hairCols.length) | 0],
    hat: rand() < 0.2 ? 'cap' : null, hatColor: outfits[(rand() * 10) | 0][0], ...o }); };

// ---------- set A: street with height chart, lineup of honest giants and tiny liars ----------
road(scene, 9, 260);
for (const [x, st] of [[-22, 'normal'], [-8, 'mansion'], [14, 'normal'], [30, 'normal'], [46, 'shack']]) add(house(st, st === 'normal' ? { wall: ['#f2d27a', '#9ad0f5', '#f5a9b8'][(rand() * 3) | 0] } : {}), x, 0, -12);
for (const x of [-15, 6, 22, 39]) add(tree(), x, 0, -3);
for (const x of [-12, 12, 40]) add(lamp(0), x, 0, 5.8);
add(car('#2f7cf6'), 20, 0.1, 10.5); add(car('#ffcc33'), -10, 0.1, 7.5, P);
const ruler = canvasTex(512, 1024, (g, w, h) => { g.fillStyle = '#fff8e8'; g.fillRect(0, 0, w, h); g.fillStyle = '#222'; g.font = 'bold 44px sans-serif';
  for (let i = 0; i <= 60; i++) { const y = h - i * (h / 60); g.fillRect(0, y - 2, i % 5 ? 90 : 190, 4); if (i % 10 === 0 && i) g.fillText(i / 10 + ' ft', 210, y + 14); } });
const chart = add(new THREE.Mesh(new THREE.BoxGeometry(3, 6, 0.3), [M('#ddd'), M('#ddd'), M('#ddd'), M('#ddd'), new THREE.MeshStandardMaterial({ map: ruler }), M('#ddd')]), 0, 3, -0.6);
chart.receiveShadow = true;
const bob = makeChar({ skin: '#f2c9a0', shirt: '#3fae4a', pants: '#34495e', hair: 'short', hairColor: '#6b3e1e', face: 'smug' }); add(bob.root, 0, 0, 0.4);
const honest = [], liars = [];
for (let i = 0; i < 3; i++) honest.push(add(randChar({ face: 'smile', scale: 1.45 + i * 0.05 }).root, 26 + i * 2.3, 0, 2));
for (let i = 0; i < 4; i++) liars.push(add(randChar({ face: 'smug', scale: 0.38 + rand() * 0.08 }).root, 33.6 + i * 1.1, 0, 2 + (i % 2) * 0.6));

// ---------- set B: school ----------
const school = add(house('mansion', { wall: '#d9583b', roof: '#2d3a4f', door: '#f3c623' }), 200, 0, -12);
add(sign('SCHOOL', 10, 2.2, '#ffffff', '#1e3a8a'), 200, 12.2, -5.7);
box(40, 0.25, 26, M('#8d939c', { roughness: 0.95 }), 200, -0.08, 4, scene);
for (const x of [182, 218]) add(tree(1.2), x, 0, 0);
const leo = makeChar({ skin: '#e0ac7e', shirt: '#2f7cf6', pants: '#23304a', hair: 'spiky', hairColor: '#3b2414', face: 'smile', scale: 1.38 });
scene.add(leo.root);
const handMic = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.05, 0.6, 8), M('#111')); handMic.position.set(0, -1.0, 0.2); handMic.rotation.x = 0.5; leo.AR.add(handMic);
const kids = [];
for (let i = 0; i < 7; i++) { const c = randChar({ face: 'happy', scale: 0.78 + rand() * 0.08 }); const a = P * 0.6 + i * 0.27, r = 3.6 + (i % 2) * 1.2;
  add(c.root, 200 + Math.sin(a) * r, 0, 8 + Math.cos(a) * r * 0.6); c.root.lookAt(200, 0, 8); kids.push(c); }
const girl = makeChar({ skin: '#ffd9b8', shirt: '#ff5fa8', pants: '#ffffff', hair: 'bun', hairColor: '#ff7b00', face: 'smile', scale: 0.82 });
add(girl.root, 203.4, 0, 11.2); girl.root.lookAt(200, 0, 8);

// ---------- set C: town square, stage, podium, the giant box ----------
const CX = -200;
box(70, 0.25, 50, M('#c9b99a', { roughness: 0.95 }), CX, -0.08, 2, scene);
box(16, 1.2, 7, M('#7a4a2b'), CX, 0.6, -6, scene); for (let i = 0; i < 3; i++) box(3, 0.4, 0.8, M('#6a3f24'), CX - 6, 0.2 + i * 0.4, -1.6 - i * 0.8, scene);
box(16, 9.6, 0.4, M('#1e3a8a'), CX, 6.0, -9.6, scene);
const banner1 = add(sign('MAYOR GRANT  ★  VOTE HONEST', 14, 2, '#c0392b', '#fff'), CX, 9.4, -9.35);
const banner2 = add(sign('★ OUR NEW MAYOR ★', 14, 2, '#27ae60', '#fff'), CX, 9.4, -9.34); banner2.visible = false;
const podium = new THREE.Group(); add(podium, CX, 1.2, -2.9);
box(1.8, 2.6, 1.0, M('#203a6b'), 0, 1.3, 0, podium); box(2.0, 0.15, 1.2, M('#d4af37', { metalness: 0.6, roughness: 0.3 }), 0, 2.6, 0, podium);
const seal = add(sign('★', 1.1, 1.1, '#d4af37', '#203a6b', 'bold 700px sans-serif'), 0, 1.5, 0.51); podium.add(seal);
const mic = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.7, 8), M('#111')); mic.position.set(0.6, 2.95, 0.1); mic.rotation.x = -0.4; podium.add(mic);
// the giant box: pivot on its +x bottom edge so it can tip over
const boxPivot = new THREE.Group(); add(boxPivot, CX + 0.8, 1.2, -4.4);
const bigBox = box(1.6, 2.35, 1.6, M('#b98a52'), -0.8, 1.175, 0, boxPivot); box(1.62, 0.1, 1.62, M('#8a6236'), -0.8, 1.6, 0, boxPivot);
const mayor = makeChar({ skin: '#f2c9a0', shirt: '#1f2a44', pants: '#1f2a44', hat: 'top', hatColor: '#111', tie: '#c0392b', chain: true, beard: true, hairColor: '#ddd', face: 'smile', belly: true });
mayor.root.scale.setScalar(0.2); scene.add(mayor.root);
const cup = new THREE.Group(); box(0.24, 0.5, 0.24, M('#ffffff'), 0, 0.25, 0, cup); box(0.25, 0.14, 0.25, M('#8b5a2b'), 0, 0.33, 0, cup); box(0.06, 0.2, 0.14, M('#fff'), 0.15, 0.27, 0, cup);
add(cup, CX + 0.45, 3.55, -4.2);
const bribe = cash(5); bribe.scale.setScalar(0.35); add(bribe, CX - 0.45, 3.55, -4.2);
const newMayor = makeChar({ skin: '#8d5a3b', shirt: '#ffffff', pants: '#2c3e50', hair: 'long', hairColor: '#111', face: 'happy', scale: 1.9 });
box(1.05, 0.22, 0.06, M('#e74c3c'), 0, 1.55, 0.3, newMayor.body).rotation.z = 0.6; add(newMayor.root, CX, 1.2, -4.6); newMayor.root.visible = false;
const crowd = [];
for (let r = 0; r < 4; r++) for (let i = 0; i < 7; i++) { const x = CX - 7.5 + i * 2.5 + (r % 2) * 1.2, z = 3 + r * 2.6;
  if (Math.abs(x - (CX + 3)) < 1.2 && r === 1) continue; // Leo's spot
  const c = randChar({ face: 'smile', scale: rand() < 0.35 ? 0.8 : 1 + rand() * 0.2 }); add(c.root, x + (rand() - 0.5) * 0.6, 0, z + (rand() - 0.5) * 0.6, P + (rand() - 0.5) * 0.4); crowd.push(c); }
for (const x of [CX - 30, CX + 30]) add(tree(1.3), x, 0, -2);
for (const [x, z] of [[CX - 24, -20], [CX + 24, -20]]) add(house('normal'), x, 0, z);
const cones = [];
for (let i = 0; i < 9; i++) { const g = new THREE.Group(); const c = new THREE.Mesh(new THREE.ConeGeometry(0.28, 0.8, 10).rotateX(P), M('#e0a458')); c.position.y = 0.4; g.add(c);
  const s = new THREE.Mesh(new THREE.SphereGeometry(0.33, 12, 8), M(['#ff8fb1', '#fff3d6', '#8b5a2b'][i % 3])); s.position.y = 0.92; g.add(s); scene.add(g); cones.push(g); }

// ---------- set D: Leo's house at night ----------
const DX = 400;
add(house('normal', { wall: '#9ad0f5', lit: true }), DX + 2, 0, -6); add(lamp(1), DX + 7, 0, 4); add(lamp(1), DX - 9, 0, 4); add(tree(), DX - 7, 0, -1);
road(scene, 13, 60).position.x = DX; box(2.4, 0.1, 9, M('#bcbcbc'), DX + 2, 0.02, 2.5, scene);
const friend = makeChar({ skin: '#c68a5a', shirt: '#ff8a1f', pants: '#2b5fbf', hat: 'cap', hatColor: '#2b5fbf', face: 'smile', scale: 1.0 }); scene.add(friend.root);
const redL = new THREE.PointLight(0xff2a2a, 0, 18, 1.5); redL.position.set(DX + 1, 4, 9); scene.add(redL);
const porch = new THREE.PointLight(0xffc98a, 0, 16, 1.4); porch.position.set(DX + 2, 5, 10); scene.add(porch);

// ---------- effects: poofs, coins ----------
const puffM = new THREE.MeshStandardMaterial({ color: 0xd8d8d8, roughness: 1, transparent: true, opacity: 0.85 });
const puffs = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), puffM, 120); puffs.frustumCulled = false; scene.add(puffs);
const poofs = [[B.shrink1, bob.root], [B.shrink2, bob.root], [B.friendShrink, friend.root]];
const pdir = Array.from({ length: 40 }, () => [rand() * 2 * P, rand() * 0.8 + 0.2, rand() * 0.5 + 0.5]);
const coins = Array.from({ length: 36 }, () => { const c = coin(); c.scale.setScalar(0.45); scene.add(c); return { c, x: (rand() - 0.5) * 7, z: (rand() - 0.5) * 4, d: rand() * 1.6, r: rand() * 6 }; });
const _o = new THREE.Object3D(), _v = new THREE.Vector3();
function effects(t) {
  let n = 0;
  for (const [t0, obj] of poofs) { const a = t - t0; if (a < 0 || a > 0.9) continue; obj.getWorldPosition(_v);
    for (const [ang, h, sp] of pdir) { if (n >= 120) break; const r = (0.6 + a * 3.2 * sp) * obj.scale.x; _o.position.set(_v.x + Math.cos(ang) * r, _v.y + h * 3 * obj.scale.x + a * 0.8, _v.z + Math.sin(ang) * r);
      _o.scale.setScalar((0.22 + a * 0.35) * (1 - a / 0.9) * Math.max(obj.scale.x, 0.6)); _o.updateMatrix(); puffs.setMatrixAt(n++, _o.matrix); } }
  for (; n < 120; n++) { _o.scale.setScalar(0); _o.updateMatrix(); puffs.setMatrixAt(n, _o.matrix); } puffs.instanceMatrix.needsUpdate = true;
  for (const k of coins) { const a = t - B.coins - k.d * 0.4; k.c.visible = a > 0 && a < 3; if (!k.c.visible) continue;
    k.c.position.set(CX + k.x, Math.max(1.3, 9 - a * a * 4.9), -5 + k.z); k.c.rotation.set(t * 4 + k.r, t * 3, 0); }
}

// ---------- overlays ----------
O.badge('-1 INCH', B.shrink1 + 0.05, B.shrink2 - 0.05, 330, 'red'); O.badge('-1 INCH', B.shrink2, E(0) + 0.15, 330, 'red');
O.badge('HONEST = <span style="color:#4dff6a">TALL</span>', Wt(1, 'honest'), CUT[2], 330); O.badge('LIARS = <span style="color:#ff3b3b">TINY</span>', Wt(1, 'liars'), E(1) + 0.15, 330);
O.badge('LIES TOLD: 0', Wt(2, 'never'), E(2) + 0.1, 330, 'grn');
O.bubble('Your haircut looks<br>really weird.', leo.head, Wt(3, 'say'), E(3) + 0.2, 1.4);
O.bubble('FREE ICE CREAM<br>FOR EVERY KID!', mayor.head, Wt(4, 'promised'), CUT[10], 0.4);
O.badge('A GIANT BOX?!', Wt(5, 'giant'), E(5) + 0.15, 330, 'yel');
O.badge('LIES TOLD:<small>3,147</small>', B.lies, E(7) + 0.15, 330, 'red');
O.bubble('KEEP MY SECRET!', mayor.head, Wt(8, 'Keep'), CUT[18], 0.4); O.bubble("I'LL MAKE YOU RICH!", mayor.head, Wt(8, "I'll"), E(8) + 0.2, 0.4);
O.badge('JUST ONE LIE?', Wt(9, 'Just'), E(9) + 0.15, 330, 'yel');
O.bubble('THE MAYOR IS A<br>TINY LIAR!', leo.head, B.truth, E(10) + 0.2, 1.4);
O.bubble("I'm so proud<br>of you!", friend.head, Wt(13, "I'm"), E(13) + 0.2, 1.3);
O.badge('-1 INCH', B.friendShrink + 0.1, E(14) + 0.2, 330, 'red');
O.badge('PART 2?', Wt(15, 'Follow'), END, 330, 'yel');
const flash = document.getElementById('flash'), fade = document.getElementById('fade');

// ---------- cameras: one entry per cut [pos, target, fov, dolly] (world coords) ----------
const A = (x, y, z) => [x, y, z];
const SH = [
  [A(0, 2.3, 9), A(0, 1.9, 0), 40, A(0, -0.3, -3)],              // 0 Bob + height chart
  [A(31.5, 3.6, 22), A(31.5, 2.4, 2), 40, A(-1.5, 0, 0)],            // 1 honest giants
  [A(33.2, 1.1, 9.5), A(33.6, 1.5, 2), 40, A(0, 0, -1.5)],          // 2 tiny liars
  [A(200, 0.8, 16), A(200, 2.8, 8), 44, A(0, 0.6, -3)],            // 3 Leo hero
  [A(201.4, 3.6, 13), A(200, 3.3, 8), 34, A(0, 0, -0.8)],          // 4 Leo close
  [A(205.5, 4, 18), A(200, 1.8, 8), 44, A(-2.5, 0, 0)],            // 5 kids laugh
  [A(198.6, 3.7, 15), A(200, 3.1, 8), 36, A(0, 0, -1)],            // 6 Leo sad
  [A(199.8, 3.6, 18), A(201.6, 2.8, 9.4), 40, A(0, 0, -1.5)],   // 7 awkward
  [A(CX, 7, 26), A(CX, 3.2, -3), 44, A(0, -1.5, -6)],              // 8 square wide
  [A(CX, 4.0, 4), A(CX - 0.1, 3.88, -4.4), 8, A(0, 0, -0.8)],        // 9 mayor speech
  [A(CX, 6, -2), A(CX, 2.2, 9), 50, A(0, -0.5, 0.8)],                  // 10 crowd cheer
  [A(CX + 2.6, 5.0, 2.4), A(CX + 3, 3.4, 6), 40, A(0, 0, -0.4)], // 11 Leo thinks
  [A(CX + 8, 3, -4.3), A(CX, 2.7, -4.0), 40, A(-1.5, 0, 0)],       // 12 side reveal: giant box
  [A(CX - 12, 3.4, -2.5), A(CX - 3, 2.8, -7.6), 40, A(2, 0, 0)],// 13 sneaking
  [A(CX - 0.6, 4.7, -4.3), A(CX - 0.5, 4.5, -7.6), 34, A(0, 0, -0.8)],// 14 jaw drop
  [A(CX + 1.3, 4.25, -4.4), A(CX, 3.85, -4.3), 34, A(-0.2, 0, 0)], // 15 coffee cup mayor
  [A(CX - 0.9, 4.05, -3.3), A(CX - 0.1, 3.95, -4.4), 34, A(0.1, 0, 0)],// 16 lies count
  [A(CX + 3.4, 4.4, -4.6), A(CX - 0.05, 4.1, -5.6), 40, A(-0.4, 0, 0)],   // 17 begging, looking up at Leo
  [A(CX + 5.5, 4.6, -4.6), A(CX, 3.9, -5.4), 40, A(-1, 0, 0)],     // 18 coins
  [A(CX + 1.2, 5.0, -2.8), A(CX, 4.6, -6.6), 36, A(0, 0, -0.4)],   // 19 Leo tempted
  [A(CX + 0.3, 4.75, -2.6), A(CX, 4.6, -6.6), 30, A(0, 0, -0.6)],// 20 one inch
  [A(CX, 5.5, 12), A(CX - 2, 3.5, -3.5), 38, A(0, 0, -2)],          // 21 walks on stage
  [A(CX - 1.4, 5.0, 2.2), A(CX - 2.1, 4.3, -3), 36, A(0, 0, -0.6)],// 22 grabs mic
  [A(CX - 3.8, 2.0, 0.3), A(CX - 2.1, 5.0, -3), 40, A(0.4, 0, 0)], // 23 the truth
  [A(CX, 3.2, -1.5), A(CX, 2.4, 8), 46, A(0, 0, 0.8)],             // 24 crowd gasps
  [A(CX + 9, 3.4, 0), A(CX + 0.5, 2.6, -4.4), 40, A(0, 0, 0)],  // 25 box tips
  null,                                                            // 26 tracking: mayor runs
  [A(CX, 6, 24), A(CX, 4, -3), 44, A(0, -1, -5)],                  // 27 new mayor wide
  [A(CX, 5.5, 9), A(CX, 6.2, -4), 46, A(0, 0, -1.5)],              // 28 new mayor
  [A(DX, 4, 21), A(DX, 2.5, 4), 44, A(0, -0.5, -4)],               // 29 night house
  [A(DX + 3.2, 3.2, 12.5), A(DX + 0.8, 2.8, 6.3), 38, A(0, 0, -0.8)],// 30 hug
  [A(DX + 1.2, 3.6, 10.5), A(DX, 3.35, 6), 30, A(0, 0, -0.5)],     // 31 Leo smile
  [A(DX + 0.8, 2.6, 13.5), A(DX + 0.8, 2.1, 6.3), 36, A(0, 0, -1)],// 32 friend shrinks
  [A(DX + 2.2, 3.6, 12.5), A(DX, 3.35, 6), 30, A(-0.8, 0, -2.5)],      // 33 Leo shocked
];
if (SH.length !== CUT.length) throw new Error(`shots ${SH.length} != cuts ${CUT.length}`);
const anchors = k => k < 3 ? V3(20, 0, 0) : k < 8 ? V3(200, 0, 4) : k < 29 ? V3(CX, 0, -2) : V3(DX, 0, 4);

// ---------- story: who stands where, doing what ----------
const face = (c, e) => c.setFace(e);
function story(t, k) {
  // A: Bob shrinks twice
  const s1 = ramp(t, B.shrink1, B.shrink1 + 0.25), s2 = ramp(t, B.shrink2, B.shrink2 + 0.25);
  const bump = Math.max(win(t, B.shrink1, B.shrink1 + 0.35, 0.15), win(t, B.shrink2, B.shrink2 + 0.35, 0.15)) * 0.06;
  bob.root.scale.set(1 - s1 * 0.12 - s2 * 0.12 + bump, 1 - s1 * 0.12 - s2 * 0.12 - bump, 1 - s1 * 0.12 - s2 * 0.12);
  face(bob, t < B.shrink1 ? 'smug' : 'shocked'); pose(bob, t < B.shrink1 ? 'idle' : 'shocked', t);
  honest.forEach((r, i) => { r.rotation.y = 0.1 * (i - 1); });
  // B: school
  leo.root.visible = true; let lp = 'idle', lf = 'smile';
  if (k < 8) { leo.root.position.set(200, 0, 8); leo.root.rotation.y = 0;
    if (k === 3 || k === 4) { lp = 'wave'; lf = 'happy'; }
    if (k >= 5) { lf = t > Wt(3, 'laughed') ? 'sad' : 'smile'; lp = t > Wt(3, 'laughed') ? 'sad' : 'idle'; }
    if (k === 7) { leo.root.rotation.y = Math.atan2(3.4, 3.2); lp = 'point'; lf = 'smile'; } }
  kids.forEach((c, i) => { const laugh = k >= 5 && k <= 6; face(c, laugh ? 'happy' : 'smile'); pose(c, laugh ? (i % 2 ? 'point' : 'cheer') : 'idle', t + i * 0.37); });
  face(girl, t > Wt(3, 'say') + 0.9 ? 'angry' : 'smile'); pose(girl, t > Wt(3, 'say') + 0.9 ? 'shocked' : 'idle', t);
  // C: square
  const tip = ramp(t, B.boxTip, B.boxTip + 0.55); boxPivot.rotation.z = -tip * P / 2;
  const fall = clamp((t - B.boxTip - 0.15) / 0.6);
  if (k >= 8 && k < 29) {
    if (k <= 12) { leo.root.position.set(CX + 3, 0, 6); leo.root.rotation.y = P; lf = k === 11 || k === 12 ? 'sad' : 'happy'; lp = k === 11 ? 'think' : k === 10 ? 'cheer' : 'idle'; if (k === 11) lf = 'smug'; }
    else if (k === 13) { const u = clamp((t - CUT[13]) / (CUT[14] - CUT[13])); leo.root.position.set(lerp(CX - 7, CX - 0.5, u), 1.2, -7.6); leo.root.rotation.y = P / 2; lp = 'walk'; lf = 'sad'; }
    else if (k === 14) { leo.root.position.set(CX - 0.5, 1.2, -7.6); leo.root.rotation.y = 0; lf = t > B.jaw ? 'shocked' : 'sad'; lp = t > B.jaw ? 'shocked' : 'idle'; }
    else if (k <= 20) { leo.root.position.set(CX, 1.2, -6.6); leo.root.rotation.y = 0; lf = k <= 16 ? 'shocked' : k === 19 ? 'smug' : k === 20 ? 'angry' : 'sad'; lp = k === 19 ? 'think' : k <= 16 ? 'shocked' : 'idle'; }
    else if (k === 21) { const u = clamp((t - CUT[21]) / (CUT[22] - CUT[21] - 0.2)); leo.root.position.set(lerp(CX - 6, CX - 2.1, u), 1.2, -3.0); leo.root.rotation.y = u < 1 ? P / 2 : 0; lp = u < 1 ? 'walk' : 'idle'; lf = 'angry'; }
    else if (k <= 26) { leo.root.position.set(CX - 2.1, 1.2, -3.0); leo.root.rotation.y = 0; lf = 'angry'; lp = k >= 23 ? 'point' : 'idle'; }
    else { leo.root.position.set(CX + 3.3, 1.2, -3.6); leo.root.rotation.y = -0.3; lf = 'happy'; lp = 'cheer'; }
  }
  // mayor: on the box until it tips, then falls, then runs away
  const mz = -4.4; mayor.root.visible = t < CUT[27];
  if (t < B.boxTip + 0.15) { mayor.root.position.set(CX - 0.1, 3.55, mz); mayor.root.rotation.set(0, k === 15 ? 0.9 : k === 17 || k === 18 ? P : 0, 0);
    face(mayor, k >= 15 && k <= 16 ? (k === 16 ? 'smug' : 'scared') : k >= 17 ? 'scared' : 'happy'); pose(mayor, k === 9 ? 'wave' : k >= 17 ? 'cry' : k === 15 ? 'shocked' : 'idle', t); }
  else if (fall < 1) { mayor.root.position.set(CX - 0.1 + fall * 2.4, 3.55 + Math.sin(fall * P) * 1.2 - fall * 2.35, mz); mayor.root.rotation.set(0, 0, -fall * 5); face(mayor, 'scared'); pose(mayor, 'scared', t); }
  else { const u = Math.max(0, t - CUT[26]); mayor.root.position.set(CX + 3.5 + Math.sin(u * 2) * 0.4, k >= 26 ? 0 : 1.2, k >= 26 ? -1 + u * 4.5 : mz); mayor.root.rotation.set(0, 0, 0);
    if (k < 26) mayor.root.position.x = CX + 2.3; face(mayor, 'scared'); pose(mayor, k >= 26 ? 'run' : 'scared', t, 1.4); }
  cup.visible = k <= 16; bribe.visible = t > B.coins - 0.3 && t < B.boxTip;
  boxPivot.visible = t < CUT[27]; newMayor.root.visible = t >= CUT[27]; banner1.visible = t < CUT[27]; banner2.visible = t >= CUT[27];
  pose(newMayor, 'wave', t); mic.visible = true;
  crowd.forEach((c, i) => { const ph = t + i * 0.29;
    if (k === 10 || k >= 27) { face(c, 'happy'); pose(c, i % 3 ? 'cheer' : 'wave', ph); }
    else if (k >= 24 && k <= 26) { face(c, i % 4 ? 'shocked' : 'angry'); pose(c, i % 4 ? 'shocked' : 'point', ph); }
    else { face(c, 'smile'); pose(c, 'idle', ph); } });
  cones.forEach((g, i) => { const a = clamp((t - B.icecream - i * 0.08) / 0.25); g.visible = k === 10 && a > 0; const c = crowd[(i * 3) % crowd.length].root;
    g.position.set(c.position.x, c.scale.y * 3.1 + 0.6 + Math.sin(t * 5 + i) * 0.15, c.position.z); g.scale.setScalar(smooth(a) * 1.2); g.rotation.y = t * 2 + i; });
  // D: night porch
  if (k >= 29) { leo.root.position.set(DX, 0, 6); leo.root.rotation.y = P / 2;
    lf = t > B.friendShrink + 0.2 ? 'shocked' : 'smile'; lp = t > B.friendShrink + 0.2 ? 'shocked' : k >= 30 && k <= 31 ? 'hug' : 'idle'; }
  const fu = clamp((t - CUT[29] - 0.3) / 2.2); friend.root.position.set(lerp(DX + 9, DX + 1.75, fu), 0, 6); friend.root.rotation.y = -P / 2;
  const fs = ramp(t, B.friendShrink, B.friendShrink + 0.25), fb = win(t, B.friendShrink, B.friendShrink + 0.35, 0.15) * 0.07;
  friend.root.scale.set(1 - fs * 0.13 + fb, 1 - fs * 0.13 - fb, 1 - fs * 0.13);
  face(friend, t > B.friendShrink + 0.3 ? 'smug' : 'happy'); pose(friend, fu < 1 ? 'walk' : (k >= 30 && t < B.friendShrink) ? 'hug' : 'idle', t);
  porch.intensity = k >= 29 ? 45 : 0; redL.intensity = t > B.friendShrink ? 30 * (0.6 + 0.4 * Math.sin(t * 9)) : 0;
  face(leo, lf); if (lp === 'hug') { pose(leo, 'idle', t); leo.AL.rotation.set(-1.45, 0, 0.25); leo.AR.rotation.set(-1.45, 0, -0.25); } else pose(leo, lp, t);
  if (k >= 30 && t < B.friendShrink && fu >= 1) { friend.AL.rotation.set(-1.5, 0, 0.3); friend.AR.rotation.set(-1.5, 0, -0.3); }
  handMic.visible = k >= 22 && k <= 26; if (k === 22 || k === 23) { leo.AR.rotation.set(-2.0, 0, 0.2); } // holding the mic up
}

// ---------- render ----------
const camPos = V3(), camTgt = V3();
window.renderAt = function (t) {
  const k = shotOf(t), t0 = CUT[k], t1 = CUT[k + 1] ?? END, u = smooth(clamp((t - t0) / (t1 - t0))) * 0.6 + clamp((t - t0) / (t1 - t0)) * 0.4;
  setNight(k >= 29 ? 1 : 0); follow(anchors(k));
  story(t, k); effects(t);
  if (SH[k]) { const [p, g, fov, d] = SH[k]; camPos.set(p[0] + d[0] * u, p[1] + d[1] * u, p[2] + d[2] * u); camTgt.set(...g); camera.fov = fov; }
  else { const m = mayor.root.position; camPos.set(m.x + 2.2, 0.7, m.z + 2.6); camTgt.set(m.x, 0.35, m.z); camera.fov = 46; }
  // punch-in shake on big beats
  const sh = Math.max(win(t, B.jaw, B.jaw + 0.4, 0.1), win(t, B.gasp, B.gasp + 0.4, 0.1), win(t, B.friendShrink, B.friendShrink + 0.5, 0.1), win(t, B.shrink1, B.shrink1 + 0.3, 0.1));
  camPos.x += Math.sin(t * 53) * 0.05 * sh; camPos.y += Math.cos(t * 47) * 0.05 * sh;
  camera.position.copy(camPos); camera.lookAt(camTgt); camera.updateProjectionMatrix();
  if (window.CAM) { const c = window.CAM; camera.position.set(c[0], c[1], c[2]); camera.fov = c[6] || 40; camera.updateProjectionMatrix(); camera.lookAt(c[3], c[4], c[5]); }
  flash.style.opacity = [B.jaw, B.gasp, B.friendShrink].reduce((m, b) => Math.max(m, t >= b ? 0.55 * (1 - clamp((t - b) / 0.25)) : 0), 0);
  fade.style.opacity = Math.max(1 - clamp(t / 0.3), ramp(t, END - 0.7, END));
  O.update(t); composer.render();
};
window.renderAt(0); window.ready = true;
