// A goalkeeper is sent off for picking up a dropped ball just outside his box, all in 3D. Metres. He defends the goal at x = 52.5; the box starts at x = 36.
import * as THREE from 'three';
import { Stadium, player, clamp, smooth, lerp, KITS } from '../premier-league-crisis/stadium.js';
import { base, out, pop, glow } from '../_shared/pitch3d.js';
const AC = '#2fe6c8', INK = '#05282a', HOT = '#ff2f46', K = await base({ accent: AC, ink: INK }), { T, head, tag, note, pin, look, at, line, shot, hit } = K, PI = Math.PI, R2 = PI / 2, draw = (t, n) => K.draw(t, n, { tint: '4,14,40' });
const plain = (a, c = a, n = '#fff', sl = a, so = a) => ({ shirt: a, sleeve: sl, shorts: c, socks: so, num: n });
Object.assign(KITS, { dun: plain('#f4f6fb', '#1b2450', '#1b2450', '#f4f6fb', '#f4f6fb'), ran: plain('#1d55d8', '#f6f8ff', '#fff', '#1d55d8', '#14213f'), yel: plain('#f6e02c', '#d8b80c', '#1b2450'), ref: plain('#20242e', '#15181f', '#20242e', '#20242e', '#15181f') });
function rig(p) {
  p.bend = 0; p.holdB = () => { const b = p.bend; p.reset(); p.chest.rotation.x = .04 + 1.12 * b; p.hips.position.y = .93 - .3 * b; p.neck.rotation.x = lerp(.1, -.35, b); for (const x of [p.R, p.L]) { x.a.rotation.x = lerp(-.95, -1.24, b); x.f.rotation.x = lerp(-.5, -.08, b); x.l.rotation.x = -1.02 * b - .03; x.s.rotation.x = 1.5 * b + .05; } p.R.a.rotation.z = .16; p.L.a.rotation.z = -.16; p.R.l.rotation.z = -.1; p.L.l.rotation.z = .1; };
  p.hug = t => { p.bend = 0; p.holdB(); for (const x of [p.R, p.L]) { x.a.rotation.x = -.75; x.f.rotation.x = -1.35; } p.R.a.rotation.z = .3; p.L.a.rotation.z = -.3; p.neck.rotation.x = .2; p.chest.rotation.z = Math.sin(t * 3) * .05; };
  p.shrug = t => { p.reset(); for (const [x, s] of [[p.R, -1], [p.L, 1]]) { x.a.rotation.set(-.35, 0, s * .5); x.f.rotation.set(-1.35, 0, s * .75); } p.neck.rotation.set(-.08, Math.sin(t * 2.2) * .25, .12); p.chest.position.y = .05; };
  const c = p.card = new THREE.Mesh(new THREE.BoxGeometry(.13, .19, .008), new THREE.MeshBasicMaterial({ color: HOT, toneMapped: false })); c.position.set(0, -.42, .02); p.R.f.add(c); c.visible = false;
  p.show = t => { p.reset(); p.R.a.rotation.set(-2.95, 0, -.12); p.R.f.rotation.x = -.08; p.L.a.rotation.z = .16; p.neck.rotation.x = -.06; }; p.dropIt = () => { p.reset(); p.chest.rotation.x = .3; p.R.a.rotation.x = -1.15; p.R.f.rotation.x = -.1; p.L.a.rotation.z = .2; p.neck.rotation.x = .35; };
  p.blow = () => { p.reset(); p.R.a.rotation.set(-1.25, 0, .5); p.R.f.rotation.set(-1.75, 0, 0); p.L.a.rotation.set(-2.6, 0, .3); }; p.point = t => { p.reset(); p.R.a.rotation.set(-1.45 + Math.sin(t * 5) * .05, 0, -.1); p.L.a.rotation.z = .2; }; return p;
}
function world(o) {
  const s = new Stadium(o), P = (k, n, sd, q) => rig(player(k, n, sd, q)), w = s.w = { G: P('yel', 1, 12, { gloves: 1, skin: '#eec3a0', hair: '#4a2f1e' }), F: P('ref', '', 6, { skin: '#eec3a0', hair: '#6b4526' }), S: P('ran', 9, 8, { skin: '#f0cba4', hair: '#0e0c0c' }), D: [4, 5, 3, 6, 8, 2, 10, 7, 11, 9].map((n, i) => P('dun', n, i * 5 + 2)), R: [7, 4, 10, 6, 11].map((n, i) => P('ran', n, i * 7 + 3)) };
  s.add(w.G, w.F, w.S, ...w.D, ...w.R); s.cam.aspect = 9 / 16; s.cam.near = .2; s.scene.children.forEach(m => { if (m.position.y === -.05) m.position.y = -.8; }); s.scene.fog.color.set(o.fog); s.scene.fog.near = 75;
  for (const p of s.players) { const up = p.update; p.update = t => { up(t); if (p.nod !== undefined) { p.neck.rotation.x = p.nod; p.root.updateMatrixWorld(); } }; }
  const d = new THREE.DirectionalLight(o.sun, o.si); d.position.set(...o.sp); s.scene.add(d); s.scene.children.find(m => m.isMesh && m.material.map).material.color.set(o.grass); s.extra = []; return s;
}
const RC = ['#1d55d8', '#f4f6fb', '#14307e', '#e23a48', '#1d55d8'];
const NIGHT = world({ sky: ['#050b2c', '#27419c'], crowd: RC, seat: '#123a9c', fog: '#2a4590', sun: '#dfe9ff', si: 1.5, sp: [20, 26, 18], grass: '#b8d4c8', boards: ['IBROX', 'TEN MINUTES'], boardCol: '#3f7bff' }); K.weather(NIGHT, 'rain');
const LAW = world({ sky: ['#1b0b4a', '#8b3fd0'], crowd: ['#3a2480', '#5a3ab0', '#2a1a66', '#7a58d0'], seat: '#2c1a70', fog: '#5a35a8', sun: '#e6d2ff', si: 1.7, sp: [20, 26, 22], grass: '#a8b4e4', boards: ['THE DROPPED BALL', 'THE LAW'], boardCol: AC });
const CARD = world({ sky: ['#2a0418', '#b8203c'], crowd: RC, seat: '#4a1030', fog: '#70183a', sun: '#ffd0b8', si: 1.7, sp: [20, 24, 20], grass: '#c8b4b4', boards: ['RED CARD', 'TEN MEN'], boardCol: HOT });
const put = (s, m) => { s.scene.add(m); s.extra.push(m); m.visible = false; return m; };
const reset = (s, t) => { K.use(s); s.at = t; for (const p of s.players) { p.root.visible = false; p.acts = []; p.face = undefined; p.path = null; p.nod = undefined; p.bend = 0; p.card.visible = false; } s.ball.visible = false; s.extra.forEach(m => m.visible = false); s.gR.bulge(0, 1, 0); return s.w; };
const show = (p, path, face, acts = []) => { p.root.visible = true; p.path = path; p.face = face; p.acts = acts; return p; }, one = (p, x, z, f, a) => show(p, [[0, x, z]], f, a), pose = (p, x, z, f, a) => one(p, x, z, f, [[-9, 99, a, 0, f]]), bal = (s, x, y, z, r = 0) => { s.ball.visible = true; s.ball.set(x, y, z, r); };

// ---- props: the edge of the box as a glowing line, a pulse on the grass, huge cards, standing words, a tick
const BX = 35.1, BZ = 3, EDGE = 36;
const edge = s => { const G = put(s, new THREE.Group()), a = new THREE.Mesh(new THREE.PlaneGeometry(.34, 40.3).rotateX(-R2), glow(AC)), f = new THREE.Mesh(new THREE.PlaneGeometry(16.5, 40.3).rotateX(-R2), glow(AC, .16)); a.position.set(EDGE, .04, 0); f.position.set(EDGE + 8.25, .03, 0); G.add(a, f); return G; }, EN = edge(NIGHT), EL = edge(LAW), EC = edge(CARD);
const pulse = s => { const G = put(s, new THREE.Group()), ms = [0, 1, 2].map(() => { const m = new THREE.Mesh(new THREE.RingGeometry(.86, 1, 64).rotateX(-R2), glow(AC)); G.add(m); return m; }); G.go = (x, z, u, R = 3.5, col = AC) => { G.visible = u > 0; G.position.set(x, .05, z); ms.forEach((m, i) => { const q = clamp((u - i * .16) / .9); m.scale.setScalar(.05 + R * out(q)); m.material.opacity = 1 - q; m.material.color.set(col); }); }; return G; }, PN = pulse(NIGHT), PL = pulse(LAW), PC = pulse(CARD);
const slab = (s, c) => { const sh = new THREE.Shape(), w = 1.5, h = 2.15, r = .22; sh.moveTo(-w + r, -h); sh.lineTo(w - r, -h); sh.quadraticCurveTo(w, -h, w, -h + r); sh.lineTo(w, h - r); sh.quadraticCurveTo(w, h, w - r, h); sh.lineTo(-w + r, h); sh.quadraticCurveTo(-w, h, -w, h - r); sh.lineTo(-w, -h + r); sh.quadraticCurveTo(-w, -h, -w + r, -h); return put(s, new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: .16, bevelSize: .05, bevelThickness: .05, bevelSegments: 4 }), new THREE.MeshStandardMaterial({ color: c, roughness: .34, emissive: c, emissiveIntensity: .42 }))); }, RED = slab(CARD, '#f0182f'), YEL = slab(CARD, '#ffd21f');
const sg = (s, t, h, c, e) => put(s, K.sign(t, h, c, e)), FREE = sg(LAW, 'FREE KICK?', 1.5, '#fff', '#6a3ac0'), THREE0 = sg(CARD, '3–0', 4.2, '#fff', '#123a9c');
const tick = put(LAW, (() => { const G = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color: AC, emissive: AC, emissiveIntensity: .6, roughness: .3 }); for (const [l, x, y, r] of [[.9, -.42, -.18, -.75], [1.9, .38, .2, .9]]) { const b = new THREE.Mesh(new THREE.BoxGeometry(l, .34, .3), m); b.position.set(x, y, 0); b.rotation.z = r; G.add(b); } return G; })());
// the keeper at (x,z) with the ball: k = 0 on the grass .. 1 at his chest. yaw -R2 looks up the field
const keep = (s, x, z, k, yaw = -R2, pz) => { const w = s.w; w.G.bend = 1 - k; one(w.G, x, z, yaw, [[-9, 99, pz ?? 'holdB', 0, yaw]]); const f = pz === 'hug' ? .3 : lerp(.56, .52, k); bal(s, x + Math.sin(yaw) * f, pz === 'hug' ? 1.2 : lerp(.14, 1.24, smooth(k)), z + Math.cos(yaw) * f, 0); };
const KX = BX + .56, HX = .62; // he stands behind the ball, still outside the box
const rest = (s, t = 0) => { const w = s.w; [[43, -6], [41, 7], [46, 2.4], [45, -2], [38, -10], [39.5, 11]].forEach(([x, z], i) => one(w.D[i], x, z, -R2 + (i - 2) * .1)); [[40.5, -4], [42.5, 4.6], [28, 10], [26, -8]].forEach(([x, z], i) => one(w.R[i], x, z, i < 2 ? -R2 : R2)); };

// the corner is cleared and hits the referee. t = 0 is the kick, .55 the hit
const HITT = .5;
function clear(s, t) { const w = reset(s, t); show(w.D[0], [[-2, 47.5, .4], [0, 47, .6]], -R2, [[-.35, .55, 'kick', 0, -R2 + .2]]); one(w.D[1], 48.5, -3, -R2); one(w.D[2], 46, 4.5, -R2); show(w.R[0], [[-2, 43, -1], [1, 45, -.4]], R2); show(w.R[1], [[-2, 42, 5], [1, 44, 4]], R2); one(w.G, 51.4, 0, -R2); one(w.S, 31, 6, R2);
  const v = t - HITT; one(w.F, BX - .25, BZ, 1.15, v > 0 ? [[t - 1, 99, 'shrug', 0, 1.15]] : []); if (v > 0) { w.F.root.position.y = 0; }
  const q = clamp(t / HITT); v < 0 ? bal(s, lerp(46.4, BX + .05, t < 0 ? 0 : q), t < 0 ? .13 : .13 + 1.05 * q + .5 * Math.sin(q * PI), lerp(.7, BZ - .05, t < 0 ? 0 : q), t * 14) : bal(s, BX + .1 + 1.5 * (1 - Math.exp(-v * 2.6)), Math.max(.13, 1.18 + v * 1.6 - 5.5 * v * v), BZ - .5 * (1 - Math.exp(-v * 3)), v * 6); return v; }

// ---- the film
const wl = at, ls = i => line(i).s - .08;
// 0 the hook
const a0 = wl(0, 'And') - .1, b0 = wl(0, 'red') - .12;
shot(0, u => { const w = reset(NIGHT, u); EN.visible = true; keep(NIGHT, KX, BZ, smooth((u - .05) / .55)); one(w.S, 34, BZ - 1.5, R2 - .2); rest(NIGHT); look([30.9 + u * .35, .95 + u * .12, BZ + 1.1], [KX, 1.32, BZ], 46); draw(u, .7); head([['PICKS UP', '#fff', .1], ['THE BALL', AC, .4]], u, { px: 230 }); }); hit(.05, 'boom'); hit(.45, 'pop');
shot(a0, u => { const w = reset(CARD, u); pose(w.F, 33.4, BZ + .3, R2, 'show'); w.F.card.visible = true; rest(CARD); look([35.9 - u * .2, 1.15, BZ + .1], [33.4, 1.88, BZ + .3], 50); draw(u, .9); head([['RED CARD', HOT, b0 - a0]], u, { px: 250, y: 560 }); }); hit(a0 + .05, 'whistle'); hit(b0, 'bad');
// 1 nothing happened
const s1 = ls(1), b1 = wl(1, 'No', 1) - .1, c1 = wl(1, 'Nobody') - .1;
shot(s1, u => { reset(NIGHT, u); EN.visible = false; look([44 + u * .8, 1.3, 1], [53, 1.5, 0], 52); draw(u, .4); head([['NO SHOT', '#fff', .05]], u, { px: 280, y: 480 }); }); hit(s1 + .05, 'tick');
shot(b1, u => { const w = reset(NIGHT, u); keep(NIGHT, KX, BZ, 1); one(w.S, 32.2, BZ + .4, R2); look([34, 1.5, BZ + 8.2 - u * .4], [34, 1.5, BZ], 50); draw(u, .4); head([['NO FOUL', '#fff', .05]], u, { px: 280, y: 480 }); }); hit(b1 + .05, 'tick');
shot(c1, u => { const w = reset(NIGHT, u); rest(NIGHT); keep(NIGHT, KX, BZ, 1); one(w.S, 32.2, BZ + .4, R2); one(w.F, 33.2, BZ + 3.2, 2.4); look([24 + u, 12, 17 - u], [38, .5, 1], 50); draw(u, .5); head([['NOBODY', '#fff', .05], ['FELL OVER', AC, wl(1, 'fell') - c1 - .1]], u, { px: 230 }); }); hit(c1 + .05, 'tick');
// 2 Ibrox
const s2 = ls(2), b2 = wl(2, 'Ten') - .1, c2 = wl(2, 'Dundee') - .1, d2 = wl(2, 'and') - .05;
shot(s2, u => { reset(NIGHT, u); rest(NIGHT); look([-38 + u * 5, 17 - u, 32 - u * 2], [22, 5, -6], 60); draw(u, 1); head([['IBROX', AC, .05]], u, { px: 340, y: 520 }); tag('SCOTLAND', u); }); hit(s2, 'roar');
shot(b2, u => { const w = reset(NIGHT, u); show(w.R[4], [[-1, 50.5, 35.4], [.5, 52, 34.2]], 2.6, [[.15, 1.3, 'kick', 0, -2.7]]); const q = clamp((u - .62) / .9); bal(NIGHT, lerp(52.3, 47, q), .13 + 7 * Math.sin(q * 2.4), lerp(33.8, 2, q), u * 9); rest(NIGHT); look([54.5, 1.4, 38.5], [49.5, 1.7, 22], 54); draw(u, 1); head([['10 MINUTES', '#fff', .05]], u, { px: 230 }); }); hit(b2 + .62, 'boot');
shot(c2, u => { clear(NIGHT, u - .62); look([41.4 + u * .2, 1.1, 2.6], [47.2, 1.05, .5], 52); draw(u, .8); tag('DUNDEE CLEAR IT', u); }); hit(c2 + .62, 'boot');
shot(d2, u => { const h = wl(2, 'referee') - d2 - .12, t = u < h ? HITT - (h - u) * .62 : HITT + (u - h) * .55; clear(NIGHT, t); PN.go(BX, BZ, (u - h) * .9, 2.2); look([39.4 - u * .15, 1.25, BZ + 2.2], [BX - .2, 1.3, BZ - .1], 46); draw(u, .9); if (u > h) head([['THE REFEREE', AC, h]], u, { px: 200, y: 420 }); }); hit(wl(2, 'referee') - .12, 'thud'); hit(wl(2, 'referee') - .1, 'bad');
// 3 stop the game, drop the ball
const s3 = ls(3), b3 = wl(3, 'stop') - .1, c3 = wl(3, 'and') - .08;
shot(s3, u => { const w = reset(LAW, u); pose(w.F, 33.6, BZ, R2, 'shrug'); bal(LAW, BX, .13, BZ); look([37 - u * .2, 1.0, BZ + 1.3], [33.7, 1.35, BZ], 46); draw(u, .4); });
shot(b3, u => { const w = reset(LAW, u); pose(w.F, 33.6, BZ, R2, 'blow'); rest(LAW); look([35.3 - u * .12, 1.45, BZ - .55], [33.6, 1.66, BZ], 46); draw(u, .5); head([['STOP', HOT, .1]], u, { px: 380, y: 520 }); }); hit(b3 + .1, 'whistle');
shot(c3, u => { const w = reset(LAW, u), f = wl(3, 'drop') - c3, v = Math.max(0, u - f); pose(w.F, BX - .62, BZ, R2, 'dropIt'); const y = Math.max(.13, 1.12 - 5.2 * v * v); bal(LAW, BX, y + (v > .44 ? .28 * Math.abs(Math.sin((v - .44) * 8)) * Math.exp(-(v - .44) * 4) : 0), BZ); PL.go(BX, BZ, v - .44, 1.6); look([39.4, 1.05, BZ + 1.7], [BX - .25, 1.45, BZ], 50); draw(u, .4); head([['DROP', '#fff', .05], ['THE BALL', AC, f]], u, { px: 250, y: 420 }); }); hit(wl(3, 'drop') + .44, 'boot');
// 4 just outside
const s4 = ls(4), b4 = wl(4, 'Just') - .1;
shot(s4, u => { reset(LAW, u); bal(LAW, BX, .13, BZ); EL.visible = true; PL.go(BX, BZ, (u - wl(4, 'here') + s4) % .8, 2); look([24 + u * 1.5, 19, 15 - u], [38.5, 0, 1], 48); draw(u, .4); pin({ x: BX, z: BZ }, 'HERE', u - (wl(4, 'here') - s4 - .1), { up: .5, px: 80 }); });
shot(b4, u => { reset(LAW, u); bal(LAW, BX, .13, BZ); EL.visible = true; look([BX + .5, .7, BZ + 3.6 - u * .25], [BX + .5, .62, BZ], 46); draw(u, .4); head([['OUTSIDE', '#fff', .05], ['THE BOX', AC, .35]], u, { px: 270, y: 460 }); }); hit(b4 + .35, 'pop');
// 5 what he thinks
const s5 = ls(5), b5 = wl(5, 'So') - .1;
shot(s5, u => { const w = reset(LAW, u); one(w.G, KX, BZ, -R2); bal(LAW, BX, .13, BZ); const f = wl(5, 'free') - s5 - .1, k = pop((u - f) / .3); FREE.visible = k > .02; FREE.position.set(KX + 1.2, 2.45, BZ); FREE.rotation.y = -R2; FREE.scale.setScalar(Math.max(.01, k) * .36); look([31.0 + u * .25, 1.3, BZ + .5], [KX, 1.85, BZ], 50); draw(u, .4); pin({ x: KX, z: BZ }, 'GOODMAN', f - u > 0 ? u - .1 : 0, { px: 62 }); }); hit(wl(5, 'free') - .1, 'pop');
shot(b5, u => { const w = reset(LAW, u); EL.visible = true; keep(LAW, KX, BZ, smooth((u - .2) / .6)); look([34.2, .75, BZ + 3.3 - u * .2], [KX - .25, 1.0, BZ], 46); draw(u, .5); }); hit(b5 + .3, 'curve');
// 6 the game is on
const s6 = ls(6), b6 = wl(6, 'The') - .08, c6 = wl(6, 'the', 1) - .1;
shot(s6, u => { const w = reset(LAW, u); keep(LAW, KX, BZ, 1); look([32.7 + u * .15, 1.55, BZ + .7], [KX, 1.86, BZ], 48); draw(u, .4); head([['NOT A', '#fff', .1], ['FREE KICK', HOT, .4]], u, { px: 230, y: 460 }); }); hit(s6 + .4, 'bad');
shot(b6, u => { reset(LAW, u); const h = wl(6, 'touched') - b6, q = u / h; bal(LAW, BX, q < 1 ? .13 + 1.5 * (1 - q * q) : .13 + .2 * Math.abs(Math.sin((u - h) * 7)) * Math.exp(-(u - h) * 4), BZ, u); PL.go(BX, BZ, u - h, 3.2); look([BX - 2.1, .42, BZ + 1.3], [BX, .42, BZ], 46); draw(u, .4); }); hit(wl(6, 'touched'), 'thud');
shot(c6, u => { const w = reset(LAW, u); bal(LAW, BX, .13, BZ); PL.go(BX, BZ, u, 14); rest(LAW); w.R.slice(0, 4).forEach((p, i) => show(p, [[0, 22 + i * 2, -9 + i * 6], [2, 30 + i, -5 + i * 4]], R2)); look([19 + u * 1.4, 9, 13], [36, .5, 1], 52); draw(u, 1); head([['GAME ON', AC, .1]], u, { px: 290, y: 480 }); }); hit(c6 + .05, 'boom'); hit(c6, 'roar');
// 7 three facts
const s7 = ls(7), b7 = wl(7, 'outside') - .1, c7 = wl(7, 'with') - .08;
shot(s7, u => { reset(CARD, u); keep(CARD, KX, BZ, 1); look([32.4 + u * .2, 1.3, BZ + 1.1], [KX, 1.35, BZ], 46); draw(u, .5); head([['A KEEPER', '#fff', .2]], u, { px: 260, y: 440 }); }); hit(s7 + .2, 'tick');
shot(b7, u => { reset(CARD, u); EC.visible = true; keep(CARD, KX, BZ, 1); look([33 + u * .4, 9.5, BZ + 7], [37, 0, BZ - .6], 46); draw(u, .5); head([['OUTSIDE', HOT, .05]], u, { px: 290, y: 440 }); }); hit(b7 + .05, 'tick');
shot(c7, u => { reset(CARD, u); keep(CARD, KX, BZ, 1); look([33.9 + u * .12, 1.5, BZ + .55], [KX - .4, 1.24, BZ], 40); draw(u, .5); head([['LIVE BALL', AC, wl(7, 'live') - c7 - .08]], u, { px: 280, y: 440 }); }); hit(wl(7, 'live') - .08, 'hit');
// 8 why it is red
const s8 = ls(8), b8 = wl(8, 'and', 1) - .05, c8 = wl(8, 'So') - .08, d8 = wl(8, 'Its', 1) - .1;
shot(s8, u => { const w = reset(CARD, u); keep(CARD, KX, BZ, 1); show(w.S, [[-1, 28.5, BZ + 1.4], [.9, 33.5, BZ + .35]], R2); look([29.4 + u * 1.5, 1.95, BZ + 1.9], [KX, 1.2, BZ - .2], 52); draw(u, .9); pin({ x: lerp(28.5, 33.5, clamp((u + 1) / 1.9)), z: BZ + .5 }, 'STRIKER', u - .2, { px: 62 }); }); hit(s8, 'curve');
shot(b8, u => { const w = reset(CARD, u); keep(CARD, KX, BZ, 1); EC.visible = false; look([33.6 + u * .5, 2.5, BZ + 1.7], [52.5, .9, -.6], 50); draw(u, .7); head([['EMPTY', '#fff', .1], ['GOAL', AC, .35]], u, { px: 290, y: 440 }); }); hit(b8 + .35, 'tick');
const slam = (m, u, x = 33, y = 1.75) => { m.visible = true; const e = clamp(u / .2), h = (1 - e * e) * 7; m.position.set(x, y + h, BZ); m.rotation.set(0, R2 + .16 - u * .05, .05); m.scale.setScalar(.6); };
shot(c8, u => { reset(CARD, u); const g = wl(8, 'yellow') - c8 + .3; slam(YEL, u); if (u > g) { YEL.position.y += -12 * (u - g) ** 2; YEL.rotation.z = (u - g) * 2.4; } look([40.2, 1.5, BZ - .5], [33, 2.3, BZ], 46); draw(u, .7); head([['NOT YELLOW', '#fff', .2]], u, { px: 220, y: 400 }); }); hit(c8 + .2, 'thud');
shot(d8, u => { reset(CARD, u); slam(RED, u); look([39.2 - u * .25, 1.3, BZ - .4 + Math.sin(u * 40) * .05 * Math.exp(-u * 8)], [33, 2.3, BZ], 46); draw(u, 1); head([["IT'S RED", HOT, .12]], u, { px: 300, y: 400 }); }); hit(d8 + .2, 'boom'); hit(d8 + .2, 'roar');
// 9 ten men
const s9 = ls(9), b9 = wl(9, 'Rangers') - .1;
shot(s9, u => { const w = reset(CARD, u), g = .62; w.D.forEach((p, i) => one(p, 30 + (i % 2) * 1.5, (i - 4.5) * .92, -R2)); if (u < g || (u * 16 | 0) % 2 && u < g + .5) pose(w.G, 28.9, 0, -R2, 'sad'); look([22.2 + u * .25, 1.9, .3], [30, 1.15, 0], 54); draw(u, .5); tag(`${Math.round(10 + 80 * clamp((u - .5) / 1.5))}'`, u, 230); head([['10 MEN', HOT, .1], ['80 MINUTES', '#fff', wl(9, 'eighty') - s9 - .1]], u, { px: 220, y: 490 }); }); hit(s9 + .62, 'vanish');
shot(b9, u => { const w = reset(CARD, u); THREE0.visible = true; const e = clamp(u / .22); THREE0.position.set(38, (1 - e * e) * 8 + 2.3, 0); THREE0.rotation.y = -R2; THREE0.scale.setScalar(.62); [...w.R, w.S].forEach((p, i) => pose(p, 33.5, (i - 2.5) * 1.05, -R2, 'cheer')); look([25.6 + u * .3, 1.35, .3], [34, 2.7, 0], 54); draw(u, 1); tag('RANGERS WIN', u); }); hit(b9 + .22, 'boom'); hit(b9, 'roar');
// 10 the silly part
const s10 = ls(10), b10 = wl(10, 'One') - .1, c10 = wl(10, 'and', 1) - .05;
shot(s10, u => { const w = reset(LAW, u); pose(w.F, 33.8, BZ + 1.6, 1.2, 'shrug'); pose(w.G, KX, BZ, -R2 + .2, 'shrug'); look([32 + u * .3, 1.35, BZ + 4.6], [34.9, 1.35, BZ + .6], 48); draw(u, .5); head([['THE SILLY', '#fff', .05], ['PART', AC, .4]], u, { px: 260, y: 420 }); }); hit(s10, 'hit');
shot(b10, u => { const w = reset(LAW, u), k = smooth((u - .15) / .5); EL.visible = true; show(w.G, [[0, KX + lerp(0, 1.35, k), BZ]], -R2, [[-9, 99, 'holdB', 0, -R2]]); w.G.bend = 0; const x = KX + 1.35 * k; bal(LAW, x - .52, 1.24, BZ); look([36.1, 1.05, BZ + 6.2], [36.1, 1.5, BZ], 50); draw(u, .5); head([['ONE STEP', '#fff', .05], ['BACK', AC, .35]], u, { px: 270, y: 440 }); }); hit(b10 + .25, 'boot');
shot(c10, u => { const w = reset(LAW, u); EL.visible = true; keep(LAW, 37.4, BZ, 1, -R2, 'hug'); const k = pop((u - .25) / .3); tick.visible = k > .02; tick.position.set(38.3, 1.75, BZ + .85); tick.rotation.y = -R2; tick.scale.setScalar(Math.max(.01, k) * .62); look([33.4 + u * .25, 1.25, BZ + .5], [37.4, 1.7, BZ], 48); draw(u, .6); head([['ALLOWED', AC, .25]], u, { px: 280, y: 420 }); }); hit(c10 + .25, 'win');
// 11 why it was there
const s11 = ls(11), b11 = wl(11, 'Because') - .08;
shot(s11, u => { reset(NIGHT, u); EN.visible = true; bal(NIGHT, BX, .13, BZ); look([BX - 2.6 + u * .5, .55, BZ + 1.8 - u * .2], [BX + .3, .3, BZ], 46); draw(u, .5); head([['WHY WAS IT', '#fff', .1], ['OUTSIDE?', AC, .5]], u, { px: 230, y: 440 }); });
shot(b11, u => { const h = wl(11, 'hit') - b11 - .02, t = u < h ? HITT - (h - u) * .5 : HITT + (u - h) * .4; clear(NIGHT, t); EN.visible = true; PN.go(BX, BZ, (u - h) * .8, 2.4, HOT); look([38.6, 1.35, BZ - 2.5 + u * .2], [BX - .2, 1.35, BZ], 46); draw(u, .9); head([['IT HIT HIM', HOT, h]], u, { px: 260, y: 420 }); }); hit(wl(11, 'hit'), 'thud'); hit(wl(11, 'hit') + .02, 'boom');
// 12 you decide
const s12 = ls(12), a12 = wl(12, 'So') - .08, b12 = wl(12, 'Red') - .1, c12 = wl(12, 'Or') - .08;
shot(s12, u => { const w = reset(CARD, u); w.D.slice(0, 4).forEach((p, i) => pose(p, 34.4 + (i % 2) * .5, BZ - 1.9 + i * 1.25, -R2, 'point')); pose(w.F, 31.4, BZ, R2, 'shrug'); look([29.6, 1.75, BZ + 1.7], [34, 1.35, BZ], 52); draw(u, .7); head([['APPEAL', '#fff', wl(12, 'appealed') - s12 - .15]], u, { px: 300, y: 440 }); });
shot(a12, u => { const w = reset(NIGHT, u); EN.visible = true; keep(NIGHT, KX, BZ, 1); pose(w.F, 33.1, BZ + 1.3, R2 - .3, 'show'); w.F.card.visible = true; one(w.S, 32, BZ - 1.6, R2); look([29.2 + u * .5, 1.6, BZ + .1], [KX, 1.3, BZ], 48); draw(u, .7); head([['YOU DECIDE', AC, .05]], u, { px: 240, y: 440 }); }); hit(a12, 'hit');
shot(b12, u => { reset(CARD, u); slam(RED, u); look([39.2, 1.3, BZ - .4], [33, 2.3, BZ], 46); draw(u, .8); head([['RED CARD?', '#fff', .05]], u, { px: 270, y: 400 }); }); hit(b12 + .2, 'thud');
shot(c12, u => { const w = reset(NIGHT, u); pose(w.G, KX, BZ, -R2, 'shrug'); EN.visible = true; bal(NIGHT, BX - .1, .13, BZ + .3); look([31.4 + u * .12, 1.4, BZ + .5], [KX, 1.85, BZ], 50); draw(u, .5); head([['HONEST', '#fff', wl(12, 'honest') - c12 - .1], ['MISTAKE?', AC, wl(12, 'mistake') - c12 - .1]], u, { px: 260, y: 430 }); });
window.thumb = () => { const w = reset(CARD, 0); keep(CARD, KX, BZ, 1); pose(w.F, 35, BZ + 1.05, R2 + 2.9, 'show'); w.F.card.visible = true; w.F.card.scale.setScalar(1.7); w.F.R.a.rotation.x = -2.45; w.F.R.a.rotation.z = -.3; w.F.root.updateMatrixWorld(true); look([32.5, 1.4, BZ + .2], [KX, 2.0, BZ + .3], 50); K.draw(0, 1); };
K.start();
