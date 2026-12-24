// PSG's kick-off, as a vertical short told only with our own 3D figures. Every movement is an illustration of the tactic, not a copy of one match.
import * as THREE from 'three';
import { Stadium, player, ball, key, clamp, smooth, lerp, rng, KITS } from '../premier-league-crisis/stadium.js';
const W = 1080, H = 1920, TAN = Math.tan(Math.PI / 6), g = document.getElementById('c').getContext('2d'), LIME = '#b6ff2e', INK = '#07110c', RED = '#ff4438';
Object.assign(KITS, { psg: { shirt: '#14265e', sleeve: '#14265e', shorts: '#14265e', socks: '#c8102e', num: '#fff' }, opp: { shirt: '#e9ebe6', sleeve: '#e9ebe6', shorts: '#e9ebe6', socks: '#e9ebe6', num: '#33373a' }, miami: { shirt: '#f3a6c4', sleeve: '#f3a6c4', shorts: '#f3a6c4', socks: '#f3a6c4', num: '#111' },
  fra: { shirt: '#1d3b8f', sleeve: '#1d3b8f', shorts: '#f4f4f4', socks: '#d5202f', num: '#fff' }, mar: { shirt: '#c1121f', sleeve: '#0f7a4a', shorts: '#0f7a4a', socks: '#c1121f', num: '#fff' }, usa: { shirt: '#f6f6f6', sleeve: '#c8203a', shorts: '#1b2f6b', socks: '#f6f6f6', num: '#1b2f6b' }, dark: { shirt: '#f0c22b', sleeve: '#f0c22b', shorts: '#1c6b43', socks: '#f0c22b', num: '#1c6b43' } });
const r3 = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r3.setSize(W, H); r3.toneMapping = THREE.ACESFilmicToneMapping; r3.toneMappingExposure = 1.2;
const small = Object.assign(document.createElement('canvas'), { width: 270, height: 480 }), sg = small.getContext('2d');

// ---- text
const tw = (s, px, w = 800) => { g.font = `${w} ${px}px BC`; return g.measureText(s).width; };
function T(s, x, y, px, col = '#fff', { a = 'left', w = 800, sh = 0, al = 1, max = 0 } = {}) { g.save(); g.globalAlpha *= al; if (max) px = Math.min(px, px * max / tw(s, px, w)); g.font = `${w} ${px}px BC`; g.textAlign = a; g.fillStyle = col; if (sh) { g.shadowColor = 'rgba(0,8,4,.85)'; g.shadowBlur = sh; g.shadowOffsetY = 4; } g.fillText(s, x, y); g.restore(); }
const out = x => 1 - (1 - clamp(x)) ** 3, pop = x => { x = clamp(x); return x <= 0 ? 0 : 1 + 1.9 * (x - 1) ** 3 + .9 * (x - 1) ** 2; };
const at = (x, y, s, f) => { if (s <= 0) return; g.save(); g.translate(x, y); g.scale(s, s); f(); g.restore(); };
const slab = (x, y, w, h, col) => { g.fillStyle = col; const k = h * TAN; g.beginPath(); g.moveTo(x + k, y); g.lineTo(x + w + k, y); g.lineTo(x + w, y + h); g.lineTo(x, y + h); g.fill(); };
// headline rows rising out of a mask; each row [text, colour, start time]
function head(rows, u, { y = 440, px = 168, x = 70 } = {}) { for (const [s, col, a = 0] of rows) { const e = out((u - a) / .38), p = Math.min(px, px * 930 / tw(s, px)); if (u > a) { g.save(); g.beginPath(); g.rect(0, y - p * .92, W, p * 1.14); g.clip(); T(s, x, y + (1 - e) * p, p, col, { sh: 26 }); g.restore(); } y += p * .98; } }
function tag(s, u, y = 200, col = LIME, ink = INK) { const k = out(u / .35), w = tw(s, 46) + 56; if (k <= 0) return; g.save(); g.beginPath(); g.rect(60, y - 5, (w + 60) * k, 80); g.clip(); slab(62, y, w, 66, col); T(s, 62 + 47, y + 49, 46, ink); g.restore(); }
const note = (s, u, y = 1490) => T(s, 70, y, 38, '#fff', { w: 600, al: .8 * clamp(u * 3), sh: 14 });
function pin(p, s, u, { col = LIME, ink = INK, up = 2.25, px = 44 } = {}) { const [x, y, ok] = scr(p[0], (p[1] || 0) + up, p[2]); if (!ok) return; at(clamp(x, 130, W - 130), y, pop(u / .3), () => { const w = tw(s, px) + 34; g.fillStyle = col; g.beginPath(); g.roundRect(-w / 2, -px * 1.62, w, px * 1.28, 8); g.moveTo(-13, -px * .36); g.lineTo(13, -px * .36); g.lineTo(0, -2); g.fill(); T(s, 0, -px * .62, px, ink, { a: 'center' }); }); }
const shade = (top = .8, bot = .6) => { let l = g.createLinearGradient(0, 0, 0, 900); l.addColorStop(0, `rgba(4,14,9,${top})`); l.addColorStop(1, 'rgba(4,14,9,0)'); g.fillStyle = l; g.fillRect(0, 0, W, 900); l = g.createLinearGradient(0, 1300, 0, H); l.addColorStop(0, 'rgba(4,14,9,0)'); l.addColorStop(1, `rgba(4,14,9,${bot})`); g.fillStyle = l; g.fillRect(0, 1300, W, 620); };

// ---- worlds
let S; let BOSS, ZERO, BALLS; const V = new THREE.Vector3(), scr = (x, y, z) => { V.set(x, y, z).project(S.cam); return [(V.x + 1) / 2 * W, (1 - V.y) / 2 * H, V.z < 1]; };
const ringG = new THREE.RingGeometry(.62, .82, 40).rotateX(-Math.PI / 2), discG = new THREE.CircleGeometry(.62, 40).rotateX(-Math.PI / 2);
const glowM = (c, o) => new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: o, depthWrite: false, toneMapped: false });
const flagM = (s, x, z) => { const p = new THREE.Mesh(new THREE.CylinderGeometry(.03, .03, 1.6, 8), new THREE.MeshStandardMaterial({ color: '#f4f4f4' })); p.position.set(x, .8, z); const f = new THREE.Mesh(new THREE.PlaneGeometry(.55, .38), new THREE.MeshBasicMaterial({ color: LIME, side: 2, toneMapped: false })); f.position.set(x - .28, 1.42, z); s.add(p, f); return f; };
const LINE = [-30, -23, -16, -8, 8, 16, 23, 30], OPP = [[13, -5], [13, 6], [23, -22], [21, -8], [21, 8], [23, 22], [34, -24], [36, -8], [36, 8], [34, 24]];
const PRESS = [[42.6, -28.6], [36.6, -30.2], [47.4, -25.6], [42.5, -20.4], [33, -20], [36, -10], [28, -27], [30, -2]]; // where the line of eight ends up
const MATES = [[25, 0], [44, -19.2], [43.6, -27.4], [38, -31.4], [30, -16], [34, 6], [45, -34.9], [48.6, -26.2], [44, -8], [42, 12]]; // index 6 takes the throw
function world(name, opt, kit, okit) {
  const s = new Stadium(opt), P = LINE.map((z, i) => player(kit, [7, 2, 14, 87, 8, 29, 33, 5][i], i * 5 + 2)), D = player(kit, 10, 31, { skin: '#5b3a27', hair: '#1a1411' }), Vt = player(kit, 17, 12, { skin: '#e2ad86', hair: '#2a1c12' }), C1 = player(kit, 51, 44), C2 = player(kit, 4, 45), O = OPP.map((_, i) => player(okit, i + 2, i * 7 + 3)), K = player('keeper2', 1, 61, { gloves: 1 }), GK = player('keeper', 30, 62, { gloves: 1 });
  s.add(...P, D, Vt, C1, C2, ...O, K, GK); s.w = { P, D, Vt, C1, C2, O, K, GK, us: [...P, D, Vt, C1, C2] }; s.cam.aspect = W / H; s.cam.near = .4; s.scene.children.forEach(m => { if (m.position.y === -.05) m.position.y = -.8; }); s.scene.fog.color.set(opt.fog || '#1d1740'); s.scene.fog.near = 90;
  if (opt.sun) { const d = new THREE.DirectionalLight(opt.sun, opt.si || 1.6); d.position.set(60, 22, 40); s.scene.add(d); }
  s.rings = s.w.us.map(p => { const r = new THREE.Group(); r.add(new THREE.Mesh(ringG, glowM(LIME, .95)), new THREE.Mesh(discG, glowM(LIME, .22))); r.position.y = .04; p.root.add(r); return r; });
  s.flags = [flagM(s.scene, 52.5, -34), flagM(s.scene, 52.5, 34)];
  const strip = (w, d, x, z, c) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d).rotateX(-Math.PI / 2), glowM(c, .9)); m.position.set(x, .05, z); s.scene.add(m); return m; };
  s.side = strip(52.5, .55, 26.25, -34, LIME); s.end = strip(.55, 30, 52.5, -19, RED); s.zone = strip(35, 68, 35, 0, LIME);
  s.wall = new THREE.Mesh(new THREE.PlaneGeometry(26, 3.4), new THREE.MeshBasicMaterial({ color: LIME, transparent: true, opacity: .3, side: 2, depthWrite: false, toneMapped: false })); s.wall.position.set(43, 1.7, -34); s.scene.add(s.wall);
  s.reach = new THREE.Mesh(new THREE.CircleGeometry(13, 60).rotateX(-Math.PI / 2), glowM(LIME, .2)); s.reach.position.set(45, .06, -34.4); s.scene.add(s.reach);
  s.arcs = new THREE.Group(); s.scene.add(s.arcs); const R = rng(43); for (let i = 0; i < 43; i++) { const sd = i % 5 < 3 ? -1 : 1, a = new THREE.Vector3(-8, .2, (R() - .5) * 3), b = new THREE.Vector3(36 + R() * 14, .2, sd * (34.6 + R())), h = 15 + R() * 12, c = new THREE.QuadraticBezierCurve3(a, new THREE.Vector3((a.x + b.x) / 2, h * 1.7, (a.z + b.z) / 2), b); const m = new THREE.Mesh(new THREE.TubeGeometry(c, 40, .13, 6), glowM(i % 9 ? '#ffffff' : LIME, i % 9 ? .6 : 1)), d = new THREE.Mesh(new THREE.CircleGeometry(.7, 24).rotateX(-Math.PI / 2).translate(b.x, .08, b.z), glowM(LIME, .95)); m.add(d); s.arcs.add(m); }
  s.trail = new THREE.Mesh(new THREE.BufferGeometry(), glowM(LIME, .85)); s.scene.add(s.trail);
  for (const p of [...s.w.us, ...O, K]) p.hold = t => { p.stand(t); for (const a of [p.R, p.L]) { a.a.rotation.set(-2.75 + Math.sin(t * 2) * .06, 0, 0); a.f.rotation.x = -.75; } p.chest.rotation.x = -.14; };
  for (const p of [...s.w.us, ...O, K]) p.throwIt = t => { p.stand(t); for (const a of [p.R, p.L]) { a.a.rotation.set(-1.5, 0, 0); a.f.rotation.x = -.2; } p.chest.rotation.x = .3; };
  return s;
}
const empty = (s, v) => { for (const p of [...s.w.us, ...s.w.O, s.w.K, s.w.GK]) p.root.visible = v; s.ball.visible = v; };
const hide = s => { empty(s, true); BOSS && (BOSS.root.visible = false); ZERO && (ZERO.visible = false); BALLS && BALLS.forEach(b => b.visible = false); for (const k of ['side', 'end', 'zone', 'wall', 'reach', 'arcs', 'trail']) s[k].visible = false; s.rings.forEach(r => r.visible = true); };
const flight = (u, a, b, h) => [lerp(a[0], b[0], u), .13 + 4 * h * u * (1 - u), lerp(a[1], b[1], u)];
// the kick: rolled back at 0.3, struck at 1.6, lands at 4.0
function kick(s, t, { miss = 0, still = 0 } = {}) {
  hide(s); const w = s.w, B = miss ? [51, -23] : [43, -32.2], E = miss ? [58, -25] : [46.5, -38.5];
  LINE.forEach((z, i) => { w.P[i].path = [[1.3, -.7, z], [3.2, 12 + i % 3, lerp(z, PRESS[i][1], .3)], [6.6, ...PRESS[i]]]; w.P[i].face = Math.PI / 2; w.P[i].acts = []; });
  w.D.path = [[1, .3, .9], [2.4, 7, -4], [6.4, 43.2, -31.4]]; w.D.face = -Math.PI / 2; w.D.acts = [[.05, .75, 'kick', 0, -Math.PI / 2]];
  w.Vt.path = [[0, -12.5, 1.6], [1.3, -9.4, .5], [2, -8.3, 0], [3.6, -5, -1.4], [6.6, 14, -9]]; w.Vt.face = Math.PI / 2; w.Vt.acts = [[1.2, 1.98, 'kick', 0, Math.PI / 2 + .55]];
  w.C1.path = [[1.6, -16, -9], [6.6, 10, -12]]; w.C2.path = [[1.6, -16, 9], [6.6, 10, 8]]; w.C1.face = w.C2.face = Math.PI / 2; w.C1.acts = w.C2.acts = [];
  w.O.forEach((p, i) => { p.path = i === 6 && !miss ? [[2, ...OPP[6]], [4.6, 43, -31], [6.4, 45, -34.9]] : [[2, ...OPP[i]], [6.4, ...MATES[i]]]; p.face = -Math.PI / 2; p.acts = []; }); w.K.path = [[0, 50, 0]]; w.K.face = -Math.PI / 2; w.GK.path = [[0, -46, 0]]; w.GK.face = Math.PI / 2;
  const b = t < .4 ? [0, .13, 0] : t < 1.6 ? [lerp(0, -7.6, out((t - .4) / 1.2)), .13, 0] : t < 4 ? flight((t - 1.6) / 2.4, [-7.6, 0], B, 13) : (() => { const u = clamp((t - 4) / .9); return [lerp(B[0], E[0], u), .13 + Math.abs(Math.sin(u * Math.PI)) * 2.2, lerp(B[1], E[1], u)]; })();
  s.ball.set(...b, t < 1.6 ? -t * 2 : t * 2); s.b = b; if (still) s.rings.forEach(r => r.visible = false);
  if (t > 1.62 && t < 6) { const c = new THREE.CatmullRomCurve3(Array.from({ length: 16 }, (_, i) => new THREE.Vector3(...flight(lerp(Math.max(0, clamp((t - 1.6) / 2.4) - .45), clamp((t - 1.6) / 2.4), i / 15), [-7.6, 0], B, 13)))); s.trail.geometry.dispose(); s.trail.geometry = new THREE.TubeGeometry(c, 40, .07, 6); s.trail.visible = true; }
}
// the throw-in: everybody marked; ball leaves his hands at `go`
function trap(s, t, go = 99) {
  hide(s); const w = s.w, wob = (p, i, a = .5) => { const k = []; for (let q = -1; q < 14; q += .9) k.push([q, p[0] + Math.sin(q * 1.3 + i * 2) * a, p[1] + Math.cos(q * 1.1 + i) * a]); return k; };
  w.O.forEach((p, i) => { p.path = i === 6 ? [[0, 45, -34.9]] : wob(MATES[i], i, i < 6 && i > 0 ? .8 : .4); p.face = i === 6 ? 0 : Math.atan2(45 - MATES[i][0], -35 - MATES[i][1]); p.acts = i === 6 ? [[-5, go, 'hold'], [go, go + .5, 'throwIt']] : []; });
  PRESS.forEach((q, i) => { w.P[i].path = i === 0 ? [...wob([42.5, -28.8], 2, .6).filter(k => k[0] < go - .1), [go + .5, 43.9, -28.6], [go + 1.6, 46.5, -20], [go + 3, 50, -9]] : wob([q[0] - .3, q[1] + .3], i + (i === 1 ? 3 : i === 2 ? 7 : 1), .7); w.P[i].face = Math.atan2(45 - q[0], -35 - q[1]); w.P[i].acts = []; });
  w.D.path = wob([44.4, -31.2], 4, .5); w.D.face = Math.PI; w.D.acts = []; w.Vt.path = wob([26, -10], 5); w.C1.path = wob([12, -14], 6); w.C2.path = wob([12, 6], 7); w.Vt.face = w.C1.face = w.C2.face = Math.PI / 2; w.Vt.acts = []; w.K.path = wob([50, -3], 1); w.K.face = Math.PI; w.GK.path = [[0, -30, 0]];
  const h = [45, 2.32, -34.75], u = (t - go) / .5, b = u < 0 ? h : u < 1 ? [lerp(45, 43.9, u), 2.3 - 2.1 * u * u, lerp(-34.7, -28.6, u)] : (() => { const q = key(w.P[0].path, t + .1); return [q[0], .13, q[1]]; })(); s.ball.set(...b, u > 1 ? t * 3 : 0); s.b = b;
}
// an ordinary kick-off: rolled back, then the other team comes at you
function normal(s, t) {
  hide(s); const w = s.w; LINE.forEach((z, i) => { w.P[i].path = [[1, -.7, z], [5, i % 2 ? 9 : -9, z]]; w.P[i].face = Math.PI / 2; w.P[i].acts = []; });
  w.D.path = [[1, .3, .9], [5, 6, 3]]; w.D.face = -Math.PI / 2; w.D.acts = [[.05, .75, 'kick', 0, -Math.PI / 2]]; w.Vt.path = [[0, -9, 1], [4, -13, 4]]; w.Vt.face = Math.PI / 2; w.Vt.acts = []; w.C1.path = [[0, -19, -7], [5, -23, -7]]; w.C2.path = [[0, -19, 9]]; w.C1.face = w.C2.face = Math.PI / 2; w.C1.acts = w.C2.acts = [];
  w.O.forEach((p, i) => { const q = OPP[i]; p.path = [[1.2, ...q], [6.2, i < 2 ? -18 + i : q[0] - 24, i < 2 ? -4 - i * 5 : q[1] * .7]]; p.face = -Math.PI / 2; p.acts = []; }); w.K.path = [[0, 50, 0]]; w.K.face = -Math.PI / 2; w.GK.path = [[0, -46, 0]]; w.GK.face = Math.PI / 2;
  const b = t < .4 ? [0, .13, 0] : [lerp(0, -18.4, out((t - .4) / 2)), .13, lerp(0, -7, out((t - .4) / 2))]; s.ball.set(...b, -t * 3); s.b = b;
}
const camv = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));
function draw(t, noise = .5) { S.tick(t, noise); const c = S.cam; r3.render(S.scene, c); g.drawImage(r3.domElement, 0, 0); sg.filter = 'blur(5px) brightness(.72)'; sg.drawImage(r3.domElement, 0, 0, 270, 480); sg.filter = 'none'; g.save(); g.globalCompositeOperation = 'screen'; g.globalAlpha = .34; g.drawImage(small, 0, 0, W, H); g.restore(); shade(); }
const look = (c, l, f) => S.look(...c, ...l, f);

// ---- 3D props: the coach, standing numbers, a row of balls
const SUIT = new THREE.MeshStandardMaterial({ color: '#15171d', roughness: .8 }), TRIM = new THREE.MeshStandardMaterial({ color: '#c8102e', roughness: .7 });
const coachKit = { shirt: '#15171d', sleeve: '#15171d', shorts: '#15171d', socks: '#15171d', num: '#15171d' };
function coach() { const p = player(coachKit, 0, 40, { skin: '#d9a47e', hair: '#3a332e' }); // long sleeves and trousers over the footballer model
  for (const q of [p.R, p.L]) { q.a.children[2].material = SUIT; q.f.children[0].material = SUIT; q.l.children[1].material = SUIT; q.l.children[0].visible = false; q.s.children[0].material = SUIT; for (const m of [q.a.children[2], q.f.children[0]]) m.scale.set(1.35, 1, 1.35); q.l.children[1].scale.set(1.42, 1.05, 1.42); q.s.children[1].scale.set(1.3, 1, 1.3); q.s.children[0].scale.setScalar(1.3); }
  const col = new THREE.Mesh(new THREE.TorusGeometry(.066, .018, 10, 24).rotateX(Math.PI / 2), TRIM); col.position.set(0, .6, .01); p.chest.add(col); const zip = new THREE.Mesh(new THREE.BoxGeometry(.012, .42, .01), TRIM); zip.position.set(0, .36, .142); zip.rotation.x = -.06; p.chest.add(zip);
  p.wave = t => { p.stand(t); const b = Math.sin(t * 5); p.R.a.rotation.set(-1.55 + b * .1, 0, -.35); p.R.f.rotation.x = -.35 + b * .15; p.L.a.rotation.set(-.35, 0, .5); p.L.f.rotation.set(-1.9, 0, -.5); p.neck.rotation.set(.02, .1 + Math.sin(t) * .1, 0); };
  p.shrug = t => { p.stand(t); const b = .06 * Math.sin(t * 3); for (const [q, d] of [[p.R, -1], [p.L, 1]]) { q.a.rotation.set(-.55, 0, d * (.55 + b)); q.f.rotation.set(-1.15, 0, d * .7); } p.neck.rotation.set(.05, Math.sin(t * 1.3) * .2, .07); }; return p; }
function sign(s, txt, h, col = '#ffffff', edge = '#0c2919') { const px = 400, m = document.createElement('canvas').getContext('2d'); m.font = `800 ${px}px BC`; const w = Math.ceil(m.measureText(txt).width) + 40, tex = c => { const k = document.createElement('canvas'); k.width = w; k.height = 330; const q = k.getContext('2d'); q.font = `800 ${px}px BC`; q.textAlign = 'center'; q.fillStyle = c; q.fillText(txt, w / 2, 312); const t = new THREE.CanvasTexture(k); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
  const G = new THREE.Group(), geo = new THREE.PlaneGeometry(h * w / 330, h).translate(0, h / 2, 0), a = new THREE.MeshBasicMaterial({ map: tex(edge), alphaTest: .5, side: 2 }), f = new THREE.MeshBasicMaterial({ map: tex(col), alphaTest: .5, toneMapped: false }); for (let i = 0; i < 26; i++) { const q = new THREE.Mesh(geo, i === 25 ? f : a); q.position.z = i * h * .011; G.add(q); } G.visible = false; s.scene.add(G); return G; }

// ---- timing
const TM = await (await fetch('timing.json')).json(), norm = s => s.toLowerCase().replace(/[^a-z0-9]/g, ''), Ls = i => TM.lines.find(l => l.id === i);
const at_ = (l, w, n = 0) => { const q = TM.words.filter(x => x.line === l && norm(x.w) === norm(w))[n]; if (!q) { console.log('NO CUE', l, w); return Ls(l).s; } return q.s; };
const CUTS = [], EV = [], shot = (t, k, f) => CUTS.push([Math.max(0, t), k, f]), ev = (t, k) => EV.push([t, k]);
await Promise.all([document.fonts.load('800 50px BC'), document.fonts.load('600 50px BC')]);
const F = ['FIRST TOUCH', 'THE KICK-OFF'], psgCrowd = ['#14265e', '#c8102e', '#f4f4f4', '#1a1b24'];
const FIN = world('final', { sky: ['#241552', '#ff7a45'], crowd: psgCrowd, seat: '#16204a', boards: F, boardCol: LIME, fog: '#5a2c55', sun: '#ffb46a', si: 1.5 }, 'psg', 'opp');
const LAB = world('lab', { sky: ['#04140c', '#0f4a2c'], crowd: ['#14402a', '#1d5a38', '#0c2919'], seat: '#0a2417', boards: F, boardCol: LIME, fog: '#07301d' }, 'psg', 'opp');
const MIA = world('miami', { sky: ['#2b0f4d', '#ff5fa2'], crowd: ['#f3a6c4', '#111111', '#f4f4f4', '#14265e'], seat: '#3d1534', boards: F, boardCol: LIME, fog: '#6a2a5c', sun: '#ff9ac6', si: 1.2 }, 'psg', 'miami');
const day = { sky: ['#2f8fe8', '#cfeeff'], crowd: ['#e8412f', '#ffd23c', '#2f6fe0', '#f4f4f4', '#1f9d57'], seat: '#24508c', boards: F, boardCol: LIME, fog: '#a9d4f2', sun: '#fff2cf', si: 1.7 };
const WC = ['fra', 'mar', 'usa'].map(k => world(k, day, k, 'dark'));
Object.assign(KITS, { lyon: { shirt: '#f4f4f4', sleeve: '#f4f4f4', shorts: '#f4f4f4', socks: '#1d3b8f', num: '#c8102e' } });
const LYO = world('lyon', { sky: ['#0f1c52', '#5f7ce0'], crowd: ['#f4f4f4', '#c8102e', '#1d3b8f'], seat: '#152a66', boards: F, boardCol: LIME, fog: '#33468f', sun: '#cfd8ff', si: .8 }, 'lyon', 'dark');
BOSS = coach(); FIN.scene.add(BOSS.root); BOSS.root.visible = false; ZERO = sign(LAB, '0', 13, LIME); BALLS = Array.from({ length: 23 }, (_, i) => { const b = ball(.55), r = new THREE.Mesh(ringG, glowM(LIME, .95)); r.scale.setScalar(1.35); r.position.y = .05; b.add(r); b.ring = r; b.visible = false; LAB.scene.add(b); return b; });

// ---- the film
const from = (s, f) => { S = s; f(); }, wb = (l, w, n) => at_(l, w, n);
const k0 = wb(0, 'kick') - 1.75; // his foot meets the ball on the word "kick"
const hook = (u, t0) => { S = FIN; kick(S, u - t0); const q = smooth(clamp((u - t0) / 4)); look(camv([-16.4, 1.15, 3.9], [-16, 1.7, 4.2], q), camv([-6, 1.75, -.3], [4, 4.4, -5], q), 46); draw(u - t0 + 3, .7); };
shot(0, 'none', u => { hook(u, k0); tag('CHAMPIONS LEAGUE FINAL', u + .3); head([['WATCH THE', '#fff', -.2], ['FIRST KICK', LIME, -.1]], u); }); ev(k0 + 1.6, 'boot');
const s1 = Ls(1).s - .12, off1 = s1 - k0;
shot(s1, 'whoosh', u => { S = FIN; const t = 2.5 + u * 1.05; kick(S, t); const b = S.b; look([b[0] - 7, b[1] * .6 + 2.6, b[2] + 5.5], [b[0] + 2, b[1] * .8 + .8, b[2] - 2], 50); draw(t + 3, .8); const a = wb(1, 'straight') - s1, c = wb(1, 'On') - s1; head([['STRAIGHT', '#fff', a], ['OUT', LIME, a + .12]], u, { px: 220, y: 460 }); if (u > c) at(300, 860, pop((u - c) / .3), () => { slab(-240, -70, 480, 112, '#fff'); T('ON PURPOSE', 32, 20, 100, INK, { a: 'center' }); }); }); ev(wb(1, 'straight'), 'hit'); ev(wb(1, 'On'), 'hit');
const s2 = Ls(2).s - .1, n43 = wb(2, 'forty-three');
shot(s2, 'whoosh', u => { S = LAB; kick(S, .1, { still: 1 }); S.arcs.visible = true; const k = clamp((u - .5) / (n43 + .5 - s2 - .5)), n = Math.round(43 * k); S.arcs.children.forEach((m, i) => m.visible = i < n); const a = -.35 + u * .05; look([-30 + Math.sin(a) * 8, 44, Math.sin(a) * 20], [22, 0, 0], 50); draw(u, .2); tag('PSG, 2025–26', u); T(String(n), 66, 570, 330, LIME, { sh: 30 }); if (u > n43 - s2) T('KICK-OFFS, STRAIGHT OUT', 72, 655, 72, '#fff', { sh: 20, al: clamp((u - n43 + s2) * 4) }); note('League and Champions League, before the 2026 final. Source: ESPN', u - 1); });
for (let i = 0; i < 9; i++) ev(s2 + .5 + i * (n43 - s2) / 9, 'tick');
const s3 = wb(2, 'Not') - .1;
shot(s3, 'whoosh', u => { S = LAB; kick(S, .1, { still: 1 }); empty(S, false); ZERO.visible = true; const e = pop(u / .35); ZERO.position.set(20, (1 - Math.min(1, e)) * 30, 0); ZERO.rotation.y = -1.57 + .5 - u * .12; look([-9, 3.2, 1.5], [20, 9.6, 0], 52); draw(u, .3); tag('FROM 43 KICK-OFFS', u); head([['NOT ONE SHOT', '#fff', wb(2, 'shot') - s3], ['INSIDE A MINUTE', LIME, wb(2, 'minute') - s3]], u, { y: 400, px: 138 }); }); ev(s3 + .05, 'boom');
const s4 = Ls(3).s - .15;
shot(s4, 'whoosh', u => { S = FIN; kick(S, 4.2 + u * .5, { still: 1 }); BOSS.root.visible = true; BOSS.root.position.set(4, 0, 35.6); BOSS.root.rotation.y = Math.PI - .5; const w = wb(3, 'keep') - s4; u < w ? BOSS.wave(u + 1) : BOSS.shrug(u); look([2 + u * .1, 1.62, 32.3], [4.1, 1.62, 35.6], 30); draw(u + 2, .8); head([['SO WHY', '#fff'], ['KEEP DOING IT?', LIME, w]], u, { px: 170 }); });
const s5 = Ls(4).s - .12, s6 = wb(4, 'wait') - .08;
shot(s5, 'whoosh', u => { S = LAB; normal(S, u * .95 + .1); look(camv([-37, 15, -9], [-34, 12, -10], smooth(u / 3)), [-9, 0, -1.5], 46); draw(u, .3); tag('A NORMAL KICK-OFF', u, 200, '#fff'); head([['PASS IT BACK', '#fff', wb(4, 'pass') - s5]], u); });
shot(s6, 'whoosh', u => { S = LAB; normal(S, 2.6 + u * .85); look([-28 + u * .4, 1.9, -9.5], [0, 1.5, -2], 56); draw(u + 3, .3); head([['THEN THEY', '#fff'], ['PRESS YOU', RED, wb(4, 'press') - s6]], u); });
const s7 = Ls(5).s - .12, s8 = wb(5, 'hits') - .3;
shot(s7, 'whoosh', u => { S = FIN; const a = s8 - s7, t = lerp(.05, 1.5, clamp(u / a)); kick(S, t); look([-17, 3.1, -5.5], [-3, 1.2, .5], 48); draw(t + 1, .6); head([['PSG FLIP IT', LIME]], u, { px: 190 }); });
const sV = wb(5, 'Vitinha') - .12;
shot(sV, 'whoosh', u => { S = FIN; const t = .55 + u * .3; kick(S, t, { still: 1 }); empty(S, false); S.w.Vt.root.visible = S.ball.visible = true; const [px, pz] = key(S.w.Vt.path, t), a = 1.05 - u * .42; look([px + Math.sin(a) * 2.7, 1.25, pz + Math.cos(a) * 2.7], [px, 1.32, pz], 42); draw(t, .6); head([['VITINHA', LIME]], u, { px: 260, y: 480 }); });
shot(s8, 'push', u => { S = LAB; const t = 1.5 + u * .95; kick(S, t); const q = smooth(u / 3.5); look(camv([-30, 27, 14], [2, 32, 6], q), camv([10, 4, -6], [40, 6, -24], q), 50); draw(t, .3); pin([52, 0, -34], 'CORNER FLAG', u - (wb(5, 'corner') - s8), { up: 2 }); head([['LONG.', '#fff', .2], ['DEEP. OUT.', LIME, wb(5, 'out') - s8]], u); }); ev(s8 + .1, 'boot');
const s9 = Ls(6).s - .12, sE = wb(6, 'end'), sG = wb(6, 'goal'), s10 = wb(6, 'That') - .12;
shot(s9, 'whoosh', u => { S = LAB; const b = u > sE - s9 - .3; kick(S, b ? lerp(1.6, 4.5, clamp((u - sE + s9 + .3) / 1.6)) : lerp(1.9, 4.7, clamp(u / (sE - s9 - .5))), { miss: b, still: 1 }); S.side.visible = u > .6; S.end.visible = u > sE - s9; S.side.material.opacity = b ? .35 : .7 + .3 * Math.sin(u * 9); S.end.material.opacity = .7 + .3 * Math.sin(u * 9); look([30, 34, 2], [42, 0, -20], 52); draw(u, .3); head(b ? [['END LINE:', '#fff', sE - s9], ['GOAL KICK', RED, sG - s9]] : [['SIDE LINE:', '#fff', wb(6, 'side') - s9], ['THROW-IN', LIME, wb(6, 'side') - s9 + .3]], u); }); ev(sG, 'bad');
shot(s10, 'whoosh', u => { S = MIA; const t = 2.2 + u * .85; kick(S, t, { miss: 1 }); S.end.visible = t > 4; const b = S.b; look(camv([31, 5.6, -12], [35, 4, -13.5], smooth(u / 3)), camv([50, 3.6, -25], [52, 1.2, -24.5], smooth(u / 3)), 50); draw(t, .8); tag('CLUB WORLD CUP 2025', u); head([['PSG v INTER MIAMI', '#fff', wb(6, 'Inter') - s10 - .3], ['TOO LONG', RED, wb(6, 'Inter') - s10 + .25]], u, { px: 150 }); });
const s11 = Ls(7).s - .12;
shot(s11, 'whoosh', u => { S = FIN; trap(S, u); look([49.4 - u * .3, 1.45, -27.6], [45, 1.75, -35], 34); draw(u, .7); head([['A HORRIBLE', '#fff', .1], ['PLACE TO START', RED, wb(7, 'horrible') - s11 + .2]], u); });
const s12 = Ls(8).s - .12, s13 = wb(8, 'And') - .1;
shot(s12, 'whoosh', u => { S = LAB; trap(S, u); S.side.visible = true; look([50.5 - u * .5, 3.4, -41], [44, .9, -30], 50); draw(u, .3); const o = S.w.O[6].root.position; const h1 = wb(8, 'off') - s12, h2 = wb(8, "can't") - s12; if (u < h2 - .1) pin([o.x, 0, o.z], 'OFF THE PITCH', u - h1, { up: 2.75 }); head(u < h2 - .1 ? [['10 v 11', LIME, h1 + .2]] : [['CAN\'T PASS', '#fff', h2 - .1], ['TO HIMSELF', LIME, h2 + .1]], u, { px: 190 }); }); ev(wb(8, 'off'), 'pop'); ev(wb(8, "can't"), 'pop');
shot(s13, 'push', u => { S = LAB; trap(S, u + 3); S.reach.visible = true; const e = out((u - .4) / .8); S.reach.scale.setScalar(Math.max(.01, e)); look([33, 25, -14 + u], [44.5, 0, -28], 44); draw(u + 3, .3); head([['ONLY THIS FAR', LIME, wb(8, 'far') - s13]], u); });
const s14 = Ls(9).s - .12;
shot(s14, 'whoosh', u => { S = FIN; trap(S, u); S.wall.visible = true; const e = out((u - .2) / .6); S.wall.scale.y = Math.max(.01, e); S.wall.position.y = 1.7 * e; look([33 + u * .8, 3.6, -26], [46, 1.3, -34.5], 50); draw(u, .6); head([['THE LINE IS AN', '#fff', .15], ['EXTRA DEFENDER', LIME, wb(9, 'extra') - s14]], u); }); ev(s14 + .3, 'thud');
const s15 = Ls(10).s - .12;
shot(s15, 'whoosh', u => { S = LAB; const m = wb(10, 'mark') - s15; if (u < m) kick(S, 4.3 + 2.3 * smooth(u / m)); else trap(S, u + 2); S.trail.visible = false; look(camv([12, 40, -12], [28, 27, -17], smooth(u / 3)), camv([24, 0, -13], [42, 0, -26.5], smooth(u / 3)), 46); draw(u + 5, .3); if (u > m) [[0, 2], [1, 3], [2, 7], [3, 1]].forEach(([a, b], i) => { const p = S.w.P[a].root.position, o = S.w.O[b].root.position, k = out((u - m - i * .14) / .25), [x, y] = scr(o.x, .9, o.z); if (k > 0) { g.save(); g.strokeStyle = RED; g.lineWidth = 11; g.lineCap = 'round'; g.globalAlpha = k; const r = 27; g.beginPath(); g.moveTo(x - r, y - r); g.lineTo(x + r, y + r); g.moveTo(x + r, y - r); g.lineTo(x - r, y + r); g.stroke(); g.restore(); } }); head(u < m ? [['EVERYBODY UP', LIME]] : [['EVERY SHORT', '#fff', m], ['OPTION MARKED', LIME, m + .15]], u, { px: 130, y: 400 }); }); for (let i = 0; i < 4; i++) ev(wb(10, 'mark') + i * .14, 'pop');
const s16 = Ls(11).s - .12, now = wb(11, 'nowhere') - s16;
shot(s16, 'whoosh', u => { S = FIN; trap(S, u, now + .15); const q = smooth((u - now) / 1); look(camv([46.6, 2.9, -38.4], [47.4, 3.2, -37.6], q), camv([43.5, 1.1, -29], [44.5, .8, -26], q), 56); draw(u, .9); head([['NOWHERE', '#fff', now], ['TO GO', LIME, now + .15]], u, { px: 210, y: 450 }); }); ev(s16 + now + .65, 'win');
const NAMES = [['France.', 'FRANCE'], ['Morocco.', 'MOROCCO'], ['United', 'USA']], sw = Ls(12).s - .12, cs = NAMES.map(([w], i) => i ? wb(12, w) - .1 : sw);
cs.forEach((c, i) => shot(c, 'whoosh', u => { S = WC[i]; const t = (i ? 1.35 : .1) + u * (i ? 1.05 : .8); kick(S, t, { still: 0 }); const q = smooth(u / 2.6); i === 0 ? look(camv([-17, 1.3, 4.4], [-15.6, 1.5, 4.2], q), [-7, 1.7, -.2], 46) : i === 1 ? look([-1, 1.7, 9 - u], [-7, 1.5, 0], 50) : look([-12.6 + u, 1.2, -4.2], [-6, 1.6, .4], 54); draw(t, .9); tag('WORLD CUP 2026', i ? 1 : u); head([[NAMES[i][1], LIME, i ? 0 : wb(12, 'France.') - sw]], u, { px: 240, y: 480 }); })); 
const s17 = Ls(13).s - .12, nF = wb(13, 'four') - .05;
shot(s17, 'whoosh', u => { S = LAB; kick(S, .1, { still: 1 }); empty(S, false); const c = wb(13, 'twenty-three') - s17, f = nF - s17; BALLS.forEach((b, i) => { const r = i / 6 | 0, q = i % 6, on = u > f && [3, 9, 14, 20].includes(i), a = .2 + i * (c + .1) / 23 * .9, k = clamp((u - a) / .5); b.visible = u > a; const drop = k < .55 ? 7 * (1 - (k / .55) ** 2) : 1.1 * Math.sin((k - .55) / .45 * Math.PI) * (1 - k + .2), hop = on ? Math.abs(Math.sin((u - f) * 5)) * 1.1 * Math.exp(-(u - f) * .9) : 0; b.set(9 - r * 2.6, .55 + drop + hop, (q - 2.5) * 1.45 + (r === 3 ? .72 : 0), i + (on ? u : 0)); b.ring.visible = on; b.ball.material.color.set(u > f && !on ? '#46554b' : '#ffffff'); }); look([-8.6 + u * .15, 11, 0], [6.2, 0, 0], 50); draw(u, .3); tag('WORLD CUP 2026', u); head(u < f ? [['23 KICKS OUT', '#fff', c]] : [['ONLY 4', LIME, f], ['REALLY WORKED', '#fff', f + .2]], u, { px: 190, y: 450 }); note('Count: KU Leuven. Ball won back quickly, near the goal', u - f - .4, 1490); }); ev(nF, 'win'); for (let i = 0; i < 8; i++) ev(s17 + .35 + i * .16, 'tick');
const s18 = Ls(14).s - .12, sL = wb(14, 'copied') - .1;
shot(s18, 'whoosh', u => { S = FIN; kick(S, 4.2 + u * .4, { still: 1 }); BOSS.root.visible = true; BOSS.root.position.set(4, 0, 35.6); BOSS.root.rotation.y = Math.PI + .45; BOSS.shrug(u + 2); look([5.7 - u * .1, 1.6, 32.5], [4, 1.62, 35.6], 31); draw(u + 5, .7); head([['NOT EVEN', '#fff'], ['THEIR IDEA', LIME, .15]], u, { px: 200 }); });
shot(sL, 'whoosh', u => { S = LYO; const b = wb(14, 'Lyon') - sL; kick(S, 1.25 + u * 1.05); look([-15.5 + u * .4, 1.3, 4.6], [-6, 2 + u * .4, -.6], 50); draw(u, .9); head([['“WE COPIED', '#fff', 0], ['LYON”', LIME, b]], u, { px: 230, y: 480 }); }); ev(sL + .35, 'boot'); ev(sL, 'hit');
const s19 = Ls(15).s - .12, sg1 = wb(15, 'give') - .1, sg2 = wb(15, 'take') - .1;
shot(s19, 'whoosh', u => { S = LAB; trap(S, u); S.reach.visible = false; const a = sg2 - s19; S.zone.visible = u > a; const e = out((u - a) / .7); S.zone.scale.x = Math.max(.01, e); S.zone.position.x = 52.5 - 17.5 * e; S.zone.material.opacity = .26; look(camv([-22, 46, -6], [-8, 42, -4], smooth(u / 7)), [22, 0, -2], 48); draw(u, .3); const o = S.w.O[6].root.position; pin([o.x, 0, o.z], 'BALL', u - (sg1 - s19), { col: '#fff', up: 2.6 }); head(u < sg1 - s19 ? [['NOT A TRICK.', '#fff', .1], ['A TRADE.', LIME, wb(15, 'trade') - s19]] : [['GIVE THE BALL', '#fff', sg1 - s19], ['TAKE THE PITCH', LIME, a]], u, { px: 176 }); }); ev(sg2, 'win');
const s20 = Ls(16).s - .12, k2 = wb(16, 'kick') - 1.75 - s20;
shot(s20, 'whoosh', u => { hook(u, k2); head([['WOULD YOU', '#fff'], ['DO IT?', LIME, .2]], u, { px: 210, y: 450 }); }); ev(s20 + k2 + 1.6, 'boot');
CUTS.sort((a, b) => a[0] - b[0]); const END = TM.duration + .25;
window.CUTS = CUTS; window.EV = EV; window.END = END;
window.renderAt = t => { let i = CUTS.length - 1; while (i && CUTS[i][0] > t) i--; const u = t - CUTS[i][0]; g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.save(); if (CUTS[i][1] === 'push' || CUTS[i][1] === 'whoosh') { const z = 1 + .07 * Math.exp(-u * 11); g.translate(W / 2, H / 2); g.scale(z, z); g.translate(-W / 2, -H / 2); } CUTS[i][2](u); g.restore(); if (i && u < .1) { g.fillStyle = `rgba(255,255,255,${.22 * (1 - u / .1)})`; g.fillRect(0, 0, W, H); } if (S && CUTS[i][2].toString().includes('draw(') || CUTS[i][2].toString().includes('hook(')) T("3D ILLUSTRATION", 70, 1550, 30, '#fff', { w: 600, al: .55 }); };
window.thumb = () => { S = FIN; kick(S, 2.05); g.setTransform(1, 0, 0, 1, 0, 0); look([-11.6, .75, 3.1], [-7.2, 2.2, -.6], 58); S.tick(1.72, .8); kick(S, 2.5); S.trail.material.opacity = 1; S.players.forEach(p => p.update(1.72)); r3.render(S.scene, S.cam); g.drawImage(r3.domElement, 0, 0); shade(.75, .35); };
window.ready = true;
