// The tiny hole that tells a gas pump to stop. The station is in metres; the cut-open nozzle and tank are in centimetres, with the blurred station behind them.
import * as THREE from 'three';
import { V, M, PI, R, W, H, cam, draw, look, clamp, sm, mix, lv, env, spot, light, grade, hash } from './kit.js';
import { nozzle, TIP, HOLE, THROAT, AIR, UP, CH, PIN } from './nozzle.js';
import { tank, level } from './tank.js';
import { station } from './station.js';
import { stand, kai, phone, OFF } from './people.js';
const S = station(), N = nozzle(); N.g.scale.setScalar(.01); N.g.position.copy(OFF); S.s.add(N.g, kai.g, phone); S.setHose(V(-.325, .01, 0).add(OFF)); N.glow.visible = false;
// the cut-open world
const L = new THREE.Scene(), C = nozzle({ cut: 1 }), TK = tank(), F = nozzle(); L.add(C.g, TK.g, F.g); L.environment = env('poly_haven_studio'); L.environmentIntensity = .62; const key = spot(L, '#fff0dc', 5200, .5, V(-20, 50, 60), V(0, 0, 0), .6, 300), rim = light(L, '#5aa8ff', 2600, 60, 20, -40, 260), warm = light(L, '#ff9a4a', 1500, -50, -30, 50, 260);
const blurred = (p, q, fov, dim, px = 26) => { stand('phone', 1); kai.g.visible = false; phone.visible = false; N.g.visible = false; look(p, q, fov); draw(S.s, { a: false }); const c = document.createElement('canvas'); c.width = 540; c.height = 960; const x = c.getContext('2d'); x.filter = `blur(${px}px) brightness(${dim}) saturate(1.5)`; x.drawImage(R.domElement, -60, -106, 660, 1172); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; kai.g.visible = N.g.visible = true; return t; };
const BGa = blurred(V(-1.5, 1.35, 2.4), V(-.9, 1.25, -2), 55, .8), BGb = blurred(V(-.9, 1.5, 3.6), V(-1.4, 1.9, -4), 50, .72), BGt = blurred(V(-1.2, .5, 2.5), V(-.2, .4, -1), 50, .36, 34);

// ---- words, shots, labels
const T = (await (await fetch('timing.json')).json()).words, W_ = (l, w, n = 0) => { const f = T.filter(x => x.line === l && x.w.toLowerCase().replace(/[^a-z]/g, '') === w)[n]; if (!f) throw new Error(`no word ${l} ${w}`); return f.s; }, at = (l, w, n) => W_(l, w, n) - .08, L0 = l => T.find(x => x.line === l).s - .08;
const ui = document.getElementById('ui'), labs = {}, label = (id, text, cls, p, k = 1) => { let e = labs[id]; if (!e) { e = labs[id] = document.createElement('div'); e.className = 'lab ' + cls; e.textContent = text; ui.append(e); } e.style.display = k > 0 ? 'block' : 'none'; const q = p.isVector3 ? p.clone().project(cam) : p, w = e.offsetWidth / 2 + 24; e.style.left = clamp((q.x + 1) * 540, w, 1080 - w) + 'px'; e.style.top = clamp((1 - q.y) * 960, 260, 1160) + 'px'; e.style.transform = `translate(-50%,-100%) scale(${k})`; }, pop = (a, t) => { const x = clamp((t - a) / .22); return x <= 0 ? 0 : 1 + Math.sin(x * PI) * .18 * (1 - x) - (1 - x) ** 3; };
const CUTS = window.CUTS = [], EV = window.EV = [], shot = (a, f) => CUTS.push([a, f]), hit = (t, k) => EV.push([t, k]), END = window.END = 57.4;
const gal = t => 3.2 + Math.max(0, t) * .1667;
// out: the station. o: nozzle state + who stands how
function out(t, how, o = {}) { S.tick(t); N.set({ squeeze: o.squeeze ?? 1, trip: o.trip ?? 0, t }); N.g.position.copy(OFF).add(o.jolt ? V(0, Math.sin(t * 90) * .0035 * o.jolt, 0) : V()); S.P1.userData.show(o.gal ?? gal(t)); S.spill(o.spill || 0, t); kai.g.visible = how !== null; if (how) stand(how, t, o); else phone.visible = false; }
const drawS = (o = {}) => draw(S.s, { bl: .2, ...o });
// cut: the nozzle cut in half, tank on or off
function cut(t, o = {}, k = null, bg = BGa, tk = {}) { F.g.visible = false; C.g.visible = true; C.set({ squeeze: 1, flow: 1, air: 1, t, suck: .1 + .07 * Math.sin(t * 7), ...o }); TK.g.visible = k !== null; if (k !== null) TK.set({ k, t, ...tk }); L.background = bg; }
const drawL = (o = {}) => draw(L, { a: false, bl: .2, ...o }), onP = (P, u) => { const i = clamp(u) * (P.length - 1), a = Math.floor(i), b = Math.min(P.length - 1, a + 1); return V(mix(P[a][0], P[b][0], i - a), mix(P[a][1], P[b][1], i - a), 0); };
const ease = x => sm(0, 1, x), SKIN = V(CH.x, CH.y + .7, 0), shk = (u, a, k = .25) => u < a ? V() : V(Math.sin(u * 95), Math.sin(u * 121 + 1), 0).multiplyScalar(k * Math.exp(-(u - a) * 9));

// 0 what it does, before any reason: whole, open, and the stop
const a0 = at(0, 'computer'), b0 = at(0, 'no', 1), c0 = at(0, 'no', 2), d0 = at(0, 'and'), e0 = at(0, 'tank');
shot(0, (u, t) => { out(t, null); look(V(-.33 + u * .05, 1.06, .62 - u * .06), V(-.13, .96, 0), 36); drawS(); }); hit(.05, 'flow');
shot(a0, (u, t) => { cut(t, {}, .3); look(V(3, 3.5, 43 - u * 5), V(-1.5, 1.8, 0), 46); drawL(); }); hit(a0, 'open');
shot(b0, (u, t) => { cut(t, {}, .3); look(V(2.4, 4.6, 23 - u * 2), V(1.6, 4.6, 0), 46); drawL(); }); hit(b0, 'tick');
shot(c0, (u, t) => { cut(t, {}, .3); look(V(7.5 + u, 2.4, 15 - u), V(6.6, 2.6, 0), 46); drawL(); }); hit(c0, 'tick');
shot(d0, (u, t) => { const k = mix(.84, .955, sm(0, 1, u / .9)); cut(t, {}, k, BGt); look(V(30, -8, 44 - u * 3), V(30, -10, 0), 46); drawL(); }); hit(d0, 'rise');
shot(e0, (u, t) => { const x = at(0, 'full') - e0, k = sm(x, x + .05, u); out(t, null, { trip: k, squeeze: 1 - .9 * sm(x + .04, x + .14, u), jolt: u > x ? Math.exp(-(u - x) * 9) : 0, gal: 11.84 }); look(V(-.3, .98 - u * .01, .5 - u * .03), V(-.16, .93, 0), 40); drawS(); label('ck0', 'CLICK', 'big', V(-.16, 1.1, 0), pop(x, u)); }); hit(at(0, 'full'), 'click');
// 1 what you do
const s1 = L0(1), b1 = at(1, 'and');
shot(s1, (u, t) => { out(t, 'hold', { squeeze: sm(.1, .5, u), ry: 1.0 }); look(V(-.62 + u * .05, 1.28, .78 - u * .05), V(-.3, .99, -.06), 40); drawS(); }); hit(at(1, 'lock'), 'ratchet');
shot(b1, (u, t) => { out(t, 'phone'); look(V(-.2 - u * .03, 1.47, .72 - u * .05), V(-.62, 1.45, -.34), 33); drawS(); }); hit(at(1, 'phone'), 'pop');
// 2 how much, into the dark
const s2 = L0(2), b2 = at(2, 'pouring'), c2 = at(2, 'and');
shot(s2, (u, t) => { out(t, null, { gal: 6.2 + u * 1.4 }); look(V(-.52 - u * .06, 1.68, -.34), V(-1.62, 1.68, -.5), 46); drawS(); }); hit(s2, 'flow');
shot(b2, (u, t) => { cut(t, {}, .26 + u * .03, BGt); look(V(66 - u * 4, -24, 112 - u * 5), V(62, -28, 0), 46); drawL(); }); hit(b2, 'pour');
shot(c2, (u, t) => { out(t, 'phone'); look(V(.9 - u * .15, 1.9, 5.2 - u * .35), V(-.95, 1.25, -1), 46); drawS(); });
// 3 what could go wrong
const s3 = L0(3), b3 = at(3, 'standing');
shot(s3, (u, t) => { out(t, null, { spill: .12 + u * .1 }); look(V(-.5 + u * .03, 1.1, .62), V(-.06, .78, 0), 42); drawS(); }); hit(s3, 'spill');
shot(b3, (u, t) => { out(t, 'phone', { spill: .34 + .42 * sm(0, 1.6, u), face: u > .7 ? 'shock' : 'calm' }); look(V(-1.0 + u * .05, .36, 1.35 - u * .1), V(-.55, .2, -.2), 42); drawS(); }); hit(b3, 'splash');
// 4 the hole
const s4 = L0(4), b4 = at(4, 'theres'), tipL = (t, g, u) => { C.g.visible = TK.g.visible = false; F.g.visible = true; F.set({ squeeze: 0, t }); F.glow.visible = g > 0; F.glow.scale.setScalar(1 + .12 * Math.sin(t * 7)); L.background = BGb; };
shot(s4, (u, t) => { tipL(t, 0); look(V(33 - u * 2, -12 + u * .6, 31 - u * 5), V(23.6, -5.2, 0), 42); drawL(); }); hit(at(4, 'tip'), 'whoosh');
shot(b4, (u, t) => { const g = at(4, 'tiny') - b4; tipL(t, u > g); look(V(25.5 - u * .6, -14.6, 9.5 - u * 1.6), V(25.9, -7.2, 0), 40); drawL(); label('hole', 'TINY HOLE', 'big blue', V(25.3, -5.0, 1), pop(g, u)); }); hit(at(4, 'tiny'), 'ting');
// 5 the pipe: in at the tip, then a ride back along it
const s5 = L0(5), b5 = at(5, 'and');
shot(s5, (u, t) => { cut(t, { flow: 0, fill: 0 }, null, BGb); look(V(24.5 - u * .6, -5.6, 13.5 - u * .7), V(23.8, -5.3, 0), 44); drawL(); label('pipe', 'THIN PIPE', 'blue', V(21, -1.1, 0), pop(at(5, 'thin') - s5, u)); }); hit(at(5, 'thin'), 'pop');
shot(b5, (u, t) => { const e = ease(u / 2.5), A = e < .78 ? onP(AIR, e / .78) : onP(UP, (e - .78) / .22); cut(t, { flow: 0, fill: 0 }, null, BGb); look(V(A.x + .6, A.y + .8, 12 + 2 * Math.sin(e * PI)), A, 44); drawL(); }); hit(b5, 'suck');
// 6 the narrow gap
const s6 = L0(6), b6 = at(6, 'so'), c6 = at(6, 'and');
shot(s6, (u, t) => { cut(t, { air: 0, sp: 6 }); const e = ease(u / 2.4); look(V(mix(-2, 5, e), mix(4.6, 3.4, e), mix(21, 14, e)), V(mix(-1, 5.2, e), mix(3.4, 2.9, e), 0), 46); drawL(); label('gap', 'NARROW GAP', '', V(6.2, 4.3, 0), pop(at(6, 'narrow') - s6, u)); }); hit(at(6, 'narrow'), 'pop');
shot(b6, (u, t) => { cut(t, { air: 0, sp: 13 }); look(V(6.3 + u * .3, 3.0, 9 - u * .6).add(shk(u, .3, .05)), V(6.1, 2.6, 0), 46); drawL(); label('fast', 'FASTER', 'big red', V(6, 4.4, 0), pop(at(6, 'speeds') - b6, u)); }); hit(at(6, 'speeds'), 'whoosh');
shot(c6, (u, t) => { cut(t, { sp: 13, air: sm(.1, .6, u) }); look(V(5.9, 2.2 + u * .1, 8.6 - u * .5), V(5.9, 2.15, 0), 46); drawL(); label('air', 'AIR', 'big blue', V(7.2, .6, 0), pop(at(6, 'air') - c6, u)); }); hit(c6, 'suck'); hit(at(6, 'air'), 'pop');
// 7 breathing
const s7 = L0(7), b7 = at(7, 'through');
shot(s7, (u, t) => { const q = .5 + .5 * Math.sin(u * 5.2 - 1.2); cut(t, { suck: .05 + .24 * q }, .3); look(V(2.6, 4.2, 30 - u * 2.4), V(2.2, 3.7, 0), 46); drawL(); }); hit(s7 + .25, 'breath'); hit(s7 + 1.45, 'breath');
shot(b7, (u, t) => { cut(t, {}, .5, BGb); look(V(26.2 - u * .3, -7.4, 10 - u * .8), V(25.9, -6.5, 0), 44); drawL(); label('h2', 'AIR IN', 'blue', V(25.2, -8.2, 0), pop(at(7, 'one') - b7, u)); }); hit(b7, 'breath');
// 8 the tank fills
const s8 = L0(8), b8 = at(8, 'the'), c8 = at(8, 'and');
shot(s8, (u, t) => { cut(t, {}, mix(.34, .8, sm(0, 1, u / 1.0)), BGt); look(V(66, -25 + u * 3, 106 - u * 6), V(62, -28 + u * 3, 0), 46); drawL(); }); hit(s8, 'rise');
shot(b8, (u, t) => { cut(t, {}, mix(.81, .955, sm(0, 1.1, u)), BGt); look(V(36 - u * 2, -12, 46 - u * 3), V(33 - u * 2, -12.5, 0), 46); drawL(); });
const cover = k => mix(.955, 1, k); shot(c8, (u, t) => { const g = at(8, 'hole') - c8, q = sm(-.1, g + .12, u); cut(t, { air: 1 - sm(g - .05, g + .12, u) }, cover(q * .97), BGb, { wv: .25, bubbles: sm(g - .1, g + .3, u) }); look(V(26.3, -6.9, 12.5 - u * 1.2), V(26.3, -6.9, 0), 44); drawL(); }); hit(at(8, 'hole'), 'glug');
// 9 no air
const s9 = L0(9);
shot(s9, (u, t) => { cut(t, { air: 0 }, 1, BGb, { wv: .3, bubbles: .6 * (1 - sm(.3, 1.3, u)) }); look(V(26.1, -7.1, 8.6 - u * .7), V(26.1, -6.9, 0), 44); drawL(); label('na', 'NO AIR', 'big red', V(25.6, -4.9, 0), pop(at(9, 'cant') - s9, u)); }); hit(at(9, 'cant'), 'hit');
// 10 the skin jumps, the pin slips, click
const s10 = L0(10), b10 = at(10, 'so'), c10 = at(10, 'the'), d10 = at(10, 'a', 1), e10 = at(10, 'click');
shot(s10, (u, t) => { cut(t, { sp: 13, air: 0, suck: .08 }, 1); look(V(5.5 + Math.sin(u * 40) * .02, 4.4, 15 - u), V(5.2, 4.3, 0), 46); drawL(); }); hit(at(10, 'sucks'), 'suck');
shot(b10, (u, t) => { const x = at(10, 'skin') - b10; cut(t, { sp: 13, air: 0, suck: mix(.05, .42, sm(.2, 1.9, u)) + .015 * Math.sin(t * 44) * sm(.6, 1.6, u) }, 1); look(V(1.4, 8.2, 13.5 - u * 1.1), V(1.1, 7.3, 0), 46); drawL(); label('sk', 'RUBBER SKIN', 'pink', V(1, 9.7, 0), pop(at(10, 'rubber') - b10, u)); }); hit(at(10, 'rubber'), 'pop'); hit(b10 + .5, 'creak');
shot(c10, (u, t) => { const x = at(10, 'jumps') - c10; cut(t, { sp: 13, air: 0, suck: mix(.42, 1, sm(x - .02, x + .06, u)) }, 1); look(V(1.2, 7.6, 12 - u * .6).add(shk(u, x)), V(1, 7.1, 0), 46); drawL(); }); hit(at(10, 'jumps'), 'snap');
shot(d10, (u, t) => { cut(t, { sp: 13, air: 0, suck: 1, trip: .1 * sm(.2, .45, u) }, 1); look(V(1.3, -.2, 9.5 - u), V(1, -.5, 0), 46); drawL(); }); hit(at(10, 'slips'), 'slide');
shot(e10, (u, t) => { const k = sm(.06, .11, u), q = 1 - sm(.1, .16, u); cut(t, { suck: 1, air: 0, trip: k, squeeze: mix(.86, 1, q), flow: q, sp: 9 }, 1); look(V(-1, .8, 31 - u * 1.5).add(shk(u, .06, .5)), V(-1, 1.0, 0), 46); drawL(); label('ck', 'CLICK', 'big', V(-1, 11.5, 0), pop(.08, u)); }); hit(e10 + .06, 'click');
// 11 choking
const s11 = L0(11), b11 = at(11, 'thats', 0);
shot(s11, (u, t) => { const x = at(11, 'click') - s11; out(t, 'phone', { trip: sm(x, x + .05, u), jolt: u > x ? Math.exp(-(u - x) * 9) : 0, squeeze: 1, head: [mix(.42, .16, sm(x + .1, x + .4, u)), mix(.05, .35, sm(x + .1, x + .4, u)), .03], ex: .3 * sm(x, x + .3, u), face: u > x + .15 ? 'wonder' : 'calm', gal: 11.84 }); look(V(-.5, 1.32, 1.35 - u * .08), V(-.48, 1.24, -.2), 42); drawS(); }); hit(at(11, 'click'), 'click');
shot(b11, (u, t) => { cut(t, { flow: 0, air: 0, suck: 1, trip: 1, squeeze: .86 }, 1, BGb, { on: 0, wv: .2, bubbles: 1 - sm(.6, 1.6, u) * .8 }); look(V(25.4, -7.2, 15 - u * 1.3), V(25.4, -6.6, 0), 44); drawL(); }); hit(b11, 'glug');
// 12 squeezing again
const s12 = L0(12), b12 = at(12, 'for'), c12 = at(12, 'youre');
shot(s12, (u, t) => { out(t, 'hold', { squeeze: .2 + .8 * sm(.35, .7, u), ry: 1.0, gal: 11.84 + .12 * sm(.6, 1.2, u), head: [.34, .2, .05] }); look(V(-1.05 + u * .05, 1.5, .95), V(-.45, 1.18, -.2), 44); drawS(); }); hit(at(12, 'squeeze'), 'ratchet');
shot(b12, (u, t) => { const p = (u * 1.7) % 1, sq = sm(0, .3, p) * (1 - sm(.55, .6, p)); cut(t, { flow: sq > .5 ? 1 : 0, air: 0, suck: sq > .9 ? .4 : .1, squeeze: sq }, 1); look(V(-4, 0, 30 - u), V(-4, -1.2, 0), 46); drawL(); }); hit(b12 + .32, 'click2'); hit(b12 + .92, 'click2');
shot(c12, (u, t) => { cut(t, { flow: 1, air: 0, sp: 10 }, 1, BGb, { wv: .8, bubbles: 1 }); look(V(27 - u * .5, -6.8 + Math.sin(u * 9) * .1, 19 - u * 2), V(25, -5.4, 0), 44); drawL(); label('hd', 'HEAD UNDER', 'red', V(25, 1.6, 0), pop(at(12, 'head') - c12, u)); }); hit(c12, 'splash'); hit(at(12, 'head'), 'hit');
// 13 leave it alone, and back to the first picture
const s13 = L0(13), b13 = at(13, 'let'), c13 = at(13, 'it', 1);
shot(s13, (u, t) => { const x = at(13, 'click') - s13; out(t, 'rest', { ry: .7, trip: sm(x, x + .05, u), jolt: u > x ? Math.exp(-(u - x) * 9) : 0, head: [.18, .3, .04], ex: .25, face: u > x ? 'smile' : 'calm', gal: 11.84 }); look(V(-.16, 1.42, .95 - u * .05), V(-.52, 1.36, -.3), 38); drawS(); }); hit(at(13, 'click'), 'click');
shot(b13, (u, t) => { cut(t, { flow: 0, fill: 0, air: 1 }, null, BGb); look(V(25.9, -7.2, 11.5 - u), V(25.5, -6.4, 0), 44); drawL(); }); hit(b13 + .1, 'breath');
shot(c13, (u, t) => { out(t, null, { gal: 3.2 }); const e = ease(u / 1.9); look(lv(V(-.62, 1.2, 1.25), V(-.33, 1.06, .62), e), lv(V(-.25, 1.02, -.1), V(-.13, .96, 0), e), 36); drawS(); }); hit(c13, 'whoosh');
CUTS.sort((a, b) => a[0] - b[0]);
window.renderAt = t => { for (const k in labs) labs[k].style.display = 'none'; S.spill(0, 0); let i = CUTS.length - 1; while (i && CUTS[i][0] > t + 1e-6) i--; CUTS[i][1](t - CUTS[i][0], t); };
window.ready = true;
