// How does your heart pump blood? window.renderAt(seconds). Shots are cued off the spoken words in timing.json.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { plate, motes } from '../_shared/plate.js';
import * as HT from './heart.js';
const { clamp, smooth, lerp, ramp, V3, PI, LUB, DUB, squeeze } = HT, sin = Math.sin, cos = Math.cos, W = 1080, H = 1920, TM = await (await fetch('timing.json')).json(), norm = w => w.toLowerCase().replace(/[^a-z0-9]/g, '');
const L = i => TM.lines[i].s, E = i => TM.lines[i].e, mid = i => i ? (E(i - 1) + L(i)) / 2 : 0, Wt = (l, w, n = 0) => { const a = TM.words.filter(x => x.line === l && norm(x.w) === norm(w)); if (!a[n]) throw new Error(`cue word not found: ${l} ${w}`); return a[n].s; };
const END = TM.duration + 1.2, pop = u => u >= 1 ? 1 : u <= 0 ? 0 : 1 + 2.4 * (u - 1) ** 3 + 1.4 * (u - 1) ** 2;
await document.fonts.load('900 40px M');
const r = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true }); r.setSize(W, H); document.body.prepend(r.domElement); r.toneMapping = THREE.ACESFilmicToneMapping; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(34, W / H, .05, 200); scene.environment = new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(), .03).texture; scene.environmentIntensity = .55;
const key = new THREE.DirectionalLight('#fff2e2', 2.9); key.position.set(-2.4, 3.6, 4.5); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, { left: -2.4, right: 2.4, top: 2.4, bottom: -2.4, near: .5, far: 14 }); key.shadow.bias = -.0006; key.shadow.normalBias = .025; const rim = new THREE.DirectionalLight('#ff9a5a', 2.6); rim.position.set(3.5, 1.5, -3); const rim2 = new THREE.DirectionalLight('#5aa0ff', 1.8); rim2.position.set(-3.5, 0, -2.5); scene.add(key, rim, rim2);
const [gw, gc, gb] = await Promise.all(['whole', 'cut', 'body'].map(HT.sculpt)), whole = new THREE.Group(), wm = HT.muscle(gw), wv = HT.vessels(1); whole.add(wm, wv); const cut = HT.cutaway(gc), cv = HT.vessels(.34); cut.add(cv); const cells = HT.blood(); cut.add(cells, cells.mark); const body = HT.glassBody(gb, gw), lung = HT.lungs(); scene.add(whole, cut, body, lung);
// painted backgrounds, drawn first with their own fixed camera
const BP = {}, bs = new THREE.Scene(), bc = new THREE.PerspectiveCamera(53.13, W / H, .1, 60); for (const k of ['he_run', 'he_rest', 'he_sleep', 'he_town']) { BP[k] = await plate(k).catch(() => null); if (BP[k]) bs.add(BP[k]); } const fr = motes(60, 'ember'); fr.u.k.value = .35;
const comp = new EffectComposer(r, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: +(new URLSearchParams(location.search).get('aa') ?? 4) })), p0 = new RenderPass(bs, bc), p1 = new RenderPass(scene, cam); p1.clear = false; p1.clearDepth = true; const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), .22, .5, 1.1); comp.addPass(p0); comp.addPass(p1); comp.addPass(bloom); comp.addPass(new OutputPass());

// ---------- the beat. Slow "teaching" beats while one drop is followed, normal ones elsewhere: [from, seconds per beat]
const T5a = Wt(5, 'Now') - .1, BT = [[0, .95], [mid(3), 2.2], [Wt(4, 'squeezes') - .37 * 2.6, 2.6], [mid(6), 1.1], [mid(7), 2.3], [Wt(9, 'squeezes') - .5 * 2.2, 2.2], [mid(10), 1.5], [mid(12), 1.05], [Wt(13, 'spark') - .1, 5.4], [mid(14), .95], [Wt(14, 'run') - .3, .42], [mid(15), .95]]; BT.sort((a, b) => a[0] - b[0]);
const phase = t => { let n = 0; for (let i = 0; i < BT.length; i++) { const [a, P] = BT[i], b = BT[i + 1]?.[0] ?? 1e9; if (t < b) { const x = (t - a) / P; return [n + Math.floor(x), x % 1]; } n += Math.round((b - a) / P + .5) + 1; } };
const SH = [], shot = (t, fov, a, b, f, o = {}) => SH.push({ t, fov, a, b, f, ...o }), OFF = [whole, cut, body, lung];
const bg = (k, dim = .42, o = {}) => { if (k !== 'he_sleep' && dim < .5) k = 'he_town'; /* close-ups get the empty promenade, so no legs show under the heart */ for (const n in BP) if (BP[n]) BP[n].visible = n === k; const q = BP[k]; if (q) { q.u.dim.value = dim; q.u.sat.value = o.sat ?? .85; q.u.amt.value = .5; } bc.position.set(o.x || 0, o.y || 0, -(o.z || 0)); };
const wh = (t, o = {}) => { whole.visible = true; whole.rotation.set(o.rx || 0, o.ry || 0, 0); whole.scale.setScalar(o.s || 1); whole.position.set(0, o.y || 0, 0); const [, p] = phase(t), s = squeeze(p); wm.u.uV.value = s.v; wm.u.uA.value = s.a; wm.u.uG.value = o.g || 0; wm.u.uF.value = o.f ?? -9; wm.visible = wv.visible = true; };
const cu = (t, o = {}) => { cut.visible = true; cut.rotation.y = o.ry || 0; const [n, p] = o.ph || phase(t), s = cut.beat(p, o.over); cells.visible = true; cells.up(n, p, t, { sides: o.sides || 'RL' }); cells.mark.visible = false; cut.u.uG.value = o.g || 0; cut.u.uF.value = o.f ?? -9; cv.blue.opacity = cv.red.opacity = .34; return [n, p, s]; };
const bd = (t, f, o = {}) => { body.visible = true; body.rotation.y = o.ry || 0; body.up(f, squeeze(phase(t)[1]).v); };
const F0 = [0, .10, 7.0, 0, .12, 0];
// 0 hook: the runner, the fist-sized muscle
const t0b = Wt(0, 'muscle') - .15, t0c = Wt(0, 'hundred') - .5;
shot(0, 36, F0, F0, (t, u) => bg('he_run', 1, { sat: 1.05, z: .8 + u * 2.4, y: .55 + u * .5 }));
shot(t0b, 36, [-.6, .3, 7.2, 0, .25, 0], [.5, .25, 6.6, 0, .25, 0], t => { bg('he_run', .38, { z: 1 }); wh(t, { ry: -.35 + .12 * (t - t0b) }); });
shot(t0c, 34, [.9, .1, 5.6, 0, -.1, 0], [.2, 0, 5.0, 0, -.1, 0], t => { bg('he_run', .32, { x: .5 }); wh(t, { ry: .4 - .1 * (t - t0c) }); });
shot(mid(1), 38, [0, .3, 7.6, 0, .3, 0], [0, .1, 5.6, 0, 0, 0], (t, u) => { bg('he_run', .34); const k = ramp(u, .7, 1.25); if (k < .5) wh(t, { ry: lerp(.1, 1.4, k * 2) }); else cu(t, { ry: lerp(-1.4, 0, k * 2 - 1) }); });
// 2 two pumps
const t2b = Wt(2, 'The') - .1, t2c = Wt(2, 'The', 1) - .1;
shot(mid(2), 38, [.2, .1, 6.4, 0, .05, 0], [-.1, .1, 5.7, 0, .05, 0], t => { bg('he_run', .32); cu(t); });
shot(t2b, 34, [0, 1.36, 1.55, 0, 1.33, 0], [0, 1.36, 1.3, 0, 1.33, 0], t => { bg('he_rest', .30); bd(t, t * .10); });
shot(t2c, 34, [.6, 1.0, 3.9, 0, .93, 0], [-.4, 1.0, 3.7, 0, .93, 0], t => { bg('he_rest', .30); bd(t, t * .10); });
// 3 follow one drop
const t3b = Wt(3, 'through') - .15;
shot(mid(3), 34, [-.5, .5, 1.9, 0, .45, 0], [-.3, 1.15, 1.5, 0, 1.15, 0], t => { bg('he_rest', .28); bd(t, t * .12); });
shot(t3b, 38, [-1.1, .5, 6.0, -.35, .3, 0], [-.7, .4, 5.0, -.4, .3, 0], t => { bg('he_run', .30); const u = clamp((t - t3b) / (mid(4) - t3b)); cu(t, { sides: 'R' }); cells.mark.at('R', 0, u * .95); });
// 4 right atrium, valve, right ventricle
const q4 = Wt(4, 'squeezes'), q4v = Wt(4, 'valve') - .1, q4d = Wt(4, 'drops') - .1, bA = Wt(4, 'squeezes') - .37 * 2.6;
shot(mid(4), 36, [-.9, .7, 3.6, -.62, .35, -.1], [-.7, .5, 3.2, -.6, .25, -.1], t => { bg('he_run', .28); cu(t, { sides: 'R' }); cells.mark.at('R', 0, .95 + .05 * ramp(t, mid(4), mid(4) + .6)); });
shot(q4v, 34, [-.35, .15, 2.7, -.5, -.05, -.1], [-.4, -.1, 3.0, -.45, -.18, -.1], t => { bg('he_run', .28); cu(t, { sides: 'R', ph: [2, lerp(.05, .43, ramp(t, q4v - .4, E(4)))], over: { a: ramp(t, q4v - .5, q4v) * (1 - ramp(t, E(4) - .4, E(4))) } }); cells.mark.at('R', 1, ramp(t, q4v + .1, q4d + .9)); });
// 5 right ventricle squeezes: valve shut, out to the lungs
const q5 = Wt(5, 'squeezes') - .15, q5s = Wt(5, 'snaps') - .1, q5o = Wt(5, 'one') - .15, P5 = t => t < q5 ? .43 : lerp(.44, .80, clamp((t - q5) / (E(5) + .1 - q5)));
shot(mid(5), 36, [-.1, 0, 4.2, -.35, -.2, 0], [-.3, -.05, 3.8, -.38, -.15, 0], t => { bg('he_run', .28); cu(t, { sides: 'R', ph: [2, P5(t)], over: { a: 0, v: ramp(t, q5, q5 + 1.2) } }); cells.mark.at('R', 1, 1); });
shot(q5s - .25, 32, [-.75, .4, 2.3, -.54, .02, -.1], [-.6, .3, 2.0, -.54, .02, -.1], t => { bg('he_run', .26); cu(t, { sides: 'R', ph: [2, P5(t)], over: { a: 0, v: 1, in: 1 - ramp(t, q5s, q5s + .18) } }); cells.mark.at('R', 2, .12); });
shot(q5o, 38, [-.3, .4, 4.6, .0, .35, 0], [.3, .7, 4.8, .25, .6, 0], t => { bg('he_run', .28); const k = clamp((t - q5o) / (E(5) - q5o)); cu(t, { sides: 'R', ph: [2, lerp(.52, .80, k)], over: { a: 0, v: 1, out: 1 } }); if (k < .6) cells.mark.at('R', 2, .12 + .88 * k / .6); else cells.mark.at('R', 3, (k - .6) / .4); });
// 6 the lungs
const t6b = Wt(6, 'They') - .1, t6c = Wt(6, 'and') - .1;
shot(mid(6), 40, [-1.2, .8, 9.4, 0, 0, 0], [-.6, .3, 7.4, 0, 0, 0], t => { bg('he_run', .22); lung.visible = true; lung.up(t, 0, 0); });
shot(t6b, 36, [-.9, .5, 6.2, .0, .1, .8], [0, .3, 5.4, .2, .1, .8], t => { bg('he_run', .22); lung.visible = true; lung.up(t, 1, ramp(t, Wt(6, 'pick') - .2, Wt(6, 'pick') + .2)); });
shot(t6c, 36, [1.6, .6, 5.4, 1.2, .3, .8], [2.3, .7, 4.6, 1.5, .45, .8], t => { bg('he_run', .22); lung.visible = true; lung.up(t, .5, 1); });
// 7 back to the left side
const t7b = Wt(7, 'And') - .12, t7v = Wt(7, 'valve');
shot(mid(7), 36, [1.3, .8, 4.6, .55, .45, 0], [.9, .4, 3.4, .45, .2, 0], t => { bg('he_run', .28); const a = Wt(7, 'Left') - .2; cu(t, { sides: 'L', ph: [3, t < a ? lerp(.5, .97, ramp(t, mid(7), a)) : lerp(1.02, 1.43, ramp(t, a, t7b)) % 1] }); if (t < t7v - .3) cells.mark.at('L', 0, ramp(t, mid(7), t7v - .4)); else cells.mark.at('L', 1, ramp(t, t7v - .3, t7b + .2)); });
shot(t7b, 36, [.8, -.2, 4.4, .3, -.3, 0], [.5, -.3, 3.6, .35, -.4, 0], t => { bg('he_run', .28); cu(t, { sides: 'L', ph: [3, .44], over: { a: 0, v: .15 * sin(t * 3) ** 2, in: .2 } }); cells.mark.at('L', 1, 1); });
// 8 the thick wall
const t8b = Wt(8, 'push') - .5;
shot(mid(8), 34, [.2, -.45, 3.9, .15, -.5, 0], [.05, -.5, 3.5, .1, -.52, 0], t => { bg('he_run', .28); cu(t, { ph: [3, .44], over: { a: 0, v: 0 } }); });
shot(t8b, 34, [.5, 1.3, 2.2, 0, 1.15, 0], [.35, .45, 2.0, 0, .35, 0], t => { bg('he_rest', .28); bd(t, t * .22); });
// 9 into the aorta
const q9 = Wt(9, 'squeezes') - .1, q9b = Wt(9, 'aorta') - .35;
shot(mid(9), 36, [.5, -.2, 4.4, .2, -.05, 0], [.1, .5, 4.4, .1, .45, 0], t => { bg('he_run', .28); const k = clamp((t - q9) / (q9b - q9)); cu(t, { sides: 'L', ph: [3, t < q9 ? .455 : lerp(.47, .76, k)], over: { a: 0 } }); cells.mark.at('L', 2, k); });
shot(q9b, 40, [-.6, 1.3, 5.6, .15, .95, 0], [.5, 1.2, 5.4, .2, .9, 0], t => { bg('he_run', .28); cu(t, { sides: 'L' }); cells.mark.at('L', 3, clamp((t - q9b) / (E(9) - q9b))); });
// 10-11 lub dub
const lub1 = Wt(10, 'Lub'), dub1 = Wt(10, 'dub'), t10b = Wt(10, 'That') - .1, lub2 = Wt(11, 'Lub'), dub2 = Wt(11, 'Dub'), P10 = t => { const a = t < lub1 - .4 ? .35 : t < lub1 ? lerp(.35, LUB, (t - lub1 + .4) / .4) : t < dub1 ? lerp(LUB, DUB, (t - lub1) / (dub1 - lub1)) : Math.min(.99, DUB + (t - dub1) * .3); return a; }, P11 = t => t < lub2 ? lerp(.3, LUB, ramp(t, lub2 - .5, lub2)) : t < dub2 ? lerp(LUB + .04, DUB, ramp(t, lub2 + 1.4, dub2)) : Math.min(.98, DUB + .02 + (t - dub2) * .04);
shot(mid(10), 36, [0, .1, 5.6, 0, .05, 0], [0, .15, 5.0, 0, .05, 0], t => { bg('he_run', .28); cu(t, { ph: [4, P10(t)] }); });
shot(t10b, 34, [-.8, .7, 3.4, -.1, .2, -.05], [.6, .6, 3.2, 0, .2, -.05], t => { bg('he_run', .28); cu(t); });
shot(mid(11), 34, [-.2, .3, 3.3, -.07, .12, -.1], [.1, .25, 3.0, -.07, .12, -.1], t => { bg('he_run', .28); cu(t, { ph: [5, P11(t)] }); });
shot(dub2 - .15, 34, [.3, .75, 2.9, -.02, .36, -.1], [-.2, .7, 2.6, -.02, .36, -.1], t => { bg('he_run', .28); cu(t, { ph: [5, P11(t)] }); });
// 12-13 the spark
const t12b = Wt(12, 'A') - .1, qs = Wt(12, 'spark') - .1, s13 = Wt(13, 'spreads') - .15, qA = Wt(13, 'top') - .1, qB = Wt(13, 'bottom') - .1, qW = Wt(13, 'waits');
shot(mid(12), 38, [.8, .2, 6.6, 0, .25, 0], [.2, .2, 6.0, 0, .25, 0], t => { bg('he_sleep', .42); wh(t, { ry: -.2 }); });
shot(t12b, 34, [-1.3, 1.0, 2.9, -.85, .72, 0], [-1.1, .95, 2.3, -.88, .78, 0], t => { bg('he_sleep', .36); cu(t, { ph: [6, .22], g: ramp(t, qs - 1.6, qs) * .8 + .9 * ramp(t, qs, qs + .1), f: .05 + .16 * ramp(t, qs, qs + .3) + .02 * sin(t * 9) }); });
shot(mid(13), 38, [-.3, .1, 5.7, 0, .05, 0], [.1, .05, 5.2, 0, 0, 0], t => { bg('he_sleep', .36); const f = t < qB - .15 ? lerp(.05, 1.9, clamp((t - s13) / (qA + .2 - s13))) : lerp(2.4, 4.6, clamp((t - qB + .15) / .9)); cu(t, { ph: [6, .3], g: .65, f, over: { a: ramp(t, qA, qA + .4) * (1 - ramp(t, qW - .1, qW + .5)), v: ramp(t, qB + .1, qB + .5), in: 1 - ramp(t, qB + .05, qB + .2), out: ramp(t, qB + .2, qB + .4) } }); });
// 14 rest and run
const t14b = Wt(14, 'When', 1) - .12;
shot(mid(14), 36, F0, F0, (t, u) => { bg('he_rest', .8, { sat: 1, z: .3 + u * .3, y: -.6 }); wh(t, { s: .46, y: -1.05, ry: -.2 }); });
shot(t14b, 36, F0, F0, (t, u) => { bg('he_run', .85, { sat: 1.05, z: .3 + u * .4, x: .12 * sin(u * 8), y: -.3 + .06 * Math.abs(sin(u * 8)) }); wh(t, { s: .46, y: -1.05, ry: .2 }); });
// 15 the end
const t15b = Wt(15, 'And') - .12;
shot(mid(15), 38, [-.9, .3, 7.0, 0, .2, 0], [.6, .2, 6.2, 0, .2, 0], t => { bg('he_run', .32); wh(t, { ry: .5 * (t - mid(15)) - .8 }); });
shot(t15b, 36, F0, F0, (t, u) => bg('he_sleep', 1, { sat: 1, z: .3 + u * .7 }));
SH.sort((a, b) => a.t - b.t);

// ---------- labels and badges
const ui = document.getElementById('ui'), LB = [], BG = [], label = (txt, cls, pos, t0, t1, h = 110) => { const e = document.createElement('div'); e.className = 'lab ' + cls; e.innerHTML = `<div class="box">${txt}</div><div class="stem" style="height:${h}px;top:100%"></div><div class="dot" style="top:calc(100% + ${h - 11}px)"></div>`; ui.appendChild(e); LB.push({ e, pos, t0, t1, h }); }, badge = (html, t0, t1, px = 116, y = 210) => { const e = document.createElement('div'); e.className = 'badge'; e.style.top = y + 'px'; e.style.fontSize = px + 'px'; e.innerHTML = html; ui.appendChild(e); BG.push({ e, t0, t1 }); };
const c = (x, y, z = 0) => v => cut.localToWorld(v.set(x, y, z)), bo = (x, y, z = .1) => v => body.localToWorld(v.set(x, y, z)), nx = i => (SH.find(s => s.t > i + .01)?.t ?? END) - .04, mk = v => cells.mark.getWorldPosition(v), RA = c(-.74, .55), RV = c(-.42, -.4), LA = c(.5, .62), LV = c(.37, -.5);
badge('<span class="st">THE SIZE OF</span>YOUR FIST', t0b + .1, t0c - .05, 130); badge('100,000<small>BEATS A DAY</small>', t0c + .3, nx(t0c), 200); badge('<span class="st">HOW DOES YOUR</span>HEART PUMP<br>BLOOD?', mid(1) + .1, nx(mid(1)), 122);
label('PUMP 1', 'blue', RV, Wt(2, 'two') - .1, t2b - .05, 90); label('PUMP 2', 'red', LV, Wt(2, 'side') - .1, t2b - .05, 90); badge('RIGHT SIDE<small>TO YOUR LUNGS</small>', t2b + .1, nx(t2b), 118); badge('LEFT SIDE<small>TO EVERYWHERE ELSE</small>', t2c + .1, nx(t2c), 118);
badge('ONE DROP', mid(3) + .1, Wt(3, 'dark') - .2, 130); badge('DARK RED<small>LOW ON OXYGEN</small>', Wt(3, 'dark') - .1, t3b - .05, 124); label('BIG VEIN', 'blue', c(-.84, 1.35, .1), Wt(3, 'two') - .1, nx(t3b), 90);
label('RIGHT ATRIUM', 'blue', RA, Wt(4, 'right') - .1, q4v - .05, 130); label('VALVE OPENS', '', c(-.55, .05), q4v + .1, nx(q4v), 230); label('RIGHT VENTRICLE', 'blue', RV, Wt(5, 'right') - .1, q5 + .3, 330); badge('SNAP!<small>NO WAY BACK</small>', q5s, nx(q5s), 170); label('TO YOUR LUNGS', 'blue', c(.42, 1.14, .1), q5o + .5, nx(q5o), 130);
label('AIR', 'white', v => v.set(.0, .5, .9), Wt(6, 'bubbles') - .1, t6b - .05, 200); badge('CO<sub style="font-size:.6em">2</sub> OUT', Wt(6, 'carbon') - .1, Wt(6, 'pick') - .15, 170); badge('OXYGEN IN', Wt(6, 'oxygen') - .15, t6c - .05, 140); badge('BRIGHT RED', Wt(6, 'bright') - .15, nx(t6c), 140);
label('LEFT ATRIUM', 'red', LA, Wt(7, 'atrium') - .3, t7v - .1, 130); label('VALVE', '', c(.42, .15), t7v - .05, t7b - .05, 260); label('LEFT VENTRICLE', 'red', LV, Wt(7, 'left', 2) - .1, nx(t7b), 330);
label('3X THICKER', 'red', c(.80, -.5), Wt(8, 'three') - .1, t8b - .05, 150); label('THIN WALL', 'blue', c(-.84, -.45), Wt(8, 'wall') - .1, t8b - .05, 420); badge('ALL THE WAY<br>TO YOUR TOES', Wt(8, 'way') - .1, nx(t8b), 104); label('AORTA', 'red', c(.18, 1.85, -.1), q9b + .1, nx(q9b), 110);
badge('LUB', lub1 - .03, dub1 - .02, 260); badge('DUB', dub1, t10b - .05, 260); badge('VALVES<br>SLAMMING SHUT', Wt(10, 'valves') - .1, nx(t10b), 104); badge('LUB', lub2 - .03, dub2 - .16, 200); label('SHUT', '', c(-.55, .05), lub2 + .5, dub2 - .16, 260); label('SHUT', '', c(.42, .15), lub2 + .6, dub2 - .16, 160); badge('DUB', dub2 - .03, nx(dub2 - .15), 200); label('SHUT', 'blue', c(-.16, .33), dub2 + .5, nx(dub2 - .15), 260); label('SHUT', 'red', c(.10, .35), dub2 + .6, nx(dub2 - .15), 130);
badge('NO ORDERS<br>FROM YOUR BRAIN', Wt(12, 'itself') - .3, t12b - .05, 96); label('THE SPARK', '', c(-.95, .88), Wt(12, 'patch') - .1, nx(t12b), 160); badge('1. TOP', qA, qW - .1, 150); badge('0.1 SECOND', qW, qB - .1, 130); badge('2. BOTTOM', qB, nx(mid(13)), 150);
badge('YOUR WHOLE LIFE<small>2,000,000,000+ BEATS</small>', Wt(15, 'two') - .3, t15b - .05, 92); badge('THANKS,<br>HEART.', Wt(15, 'single') - .2, END + 1, 150);
const fade = document.getElementById('fade'), ecg = document.getElementById('ecg'), ex = ecg.getContext('2d'), gauge = document.getElementById('gauge'), v = V3(), wave = p => .16 * Math.exp(-(((p - .30) / .035) ** 2)) - .14 * Math.exp(-(((p - .435) / .009) ** 2)) + Math.exp(-(((p - .455) / .011) ** 2)) - .26 * Math.exp(-(((p - .478) / .010) ** 2)) + .28 * Math.exp(-(((p - .72) / .05) ** 2));
window.renderAt = t => {
  let i = SH.length - 1; while (i > 0 && SH[i].t > t) i--; const s = SH[i], e = SH[i + 1]?.t ?? END, u = t - s.t, k = clamp(u / (e - s.t)), q = lerp(k, smooth(k), .6);
  OFF.forEach(o => { o.visible = false; }); s.f(t, u, k); for (const n in BP) if (BP[n]) BP[n].u.t.value = t;
  const o = s.a.map((a, j) => lerp(a, s.b[j], q)); cam.fov = s.fov * (1 + (u < .3 && i ? .05 * (1 - smooth(u / .3)) : 0)); cam.position.set(o[0], o[1], o[2]); cam.lookAt(o[3], o[4], o[5]); cam.updateProjectionMatrix(); scene.updateMatrixWorld(); comp.render();
  for (const l of LB) { const on = t > l.t0 && t < l.t1; l.e.style.display = on ? '' : 'none'; if (!on) continue; l.pos(v).project(cam); const x = clamp((v.x + 1) / 2 * W, 60, W - 60), y = (1 - v.y) / 2 * H, w = l.e.offsetWidth, h = l.e.offsetHeight, lx = clamp(x, w / 2 + 40, W - w / 2 - 40), a = pop(clamp((t - l.t0) / .28)) * smooth((l.t1 - t) / .12); l.e.style.left = lx - w / 2 + 'px'; l.e.style.top = Math.max(190, y - l.h - h) + 'px'; for (const p of [l.e.children[1], l.e.children[2]]) p.style.left = w / 2 + x - lx + 'px'; l.e.style.transform = `scale(${a})`; }
  for (const b of BG) { const on = t > b.t0 && t < b.t1; b.e.style.display = on ? '' : 'none'; if (on) b.e.style.transform = `translateX(-50%) scale(${pop(clamp((t - b.t0) / .3)) * smooth((b.t1 - t) / .1)})`; }
  // heart trace and the litres gauge
  const G = t > L(14) + .6 && t < E(14) + .25, hs = i < 3 || G || (t > mid(15) && t < t15b); ecg.style.display = hs ? '' : 'none'; if (hs) { ex.clearRect(0, 0, 1080, 220); ex.lineWidth = 9; ex.lineJoin = 'round'; ex.strokeStyle = '#ff4a3d'; ex.shadowColor = '#ff2a1c'; ex.shadowBlur = 22; ex.beginPath(); for (let x = 0; x <= 900; x += 3) { const tt = t - (900 - x) / 420, y = 150 - 120 * (tt > 0 ? wave(phase(tt)[1]) : 0); x ? ex.lineTo(x, y) : ex.moveTo(x, y); } ex.stroke(); }
  gauge.style.display = G ? '' : 'none'; if (G) { const l = Math.round(lerp(lerp(0, 5, ramp(t, L(14) + .6, Wt(14, 'five') + .1)), 20, ramp(t, t14b + .3, Wt(14, 'twenty') + .1))); gauge.innerHTML = `${l} L<small>EVERY MINUTE</small>`; }
  fade.style.opacity = t > END - .5 ? smooth((t - END + .5) / .5) : 0;
};
const beats = []; for (let t = .01, a = phase(0); t < END; t += .01) { const b = phase(t); if (b[1] >= LUB && a[1] < LUB) beats.push([t, 'lub']); if (b[1] >= DUB && a[1] < DUB) beats.push([t, 'dub']); a = b; }
const quiet = [[mid(3), mid(10)], [mid(10), mid(12)], [mid(13), mid(14)]], EV = [...beats.filter(b => !quiet.some(q => b[0] > q[0] && b[0] < q[1])), [q5s + .1, 'snap'], [q5, 'squeeze'], [q9, 'squeeze'], [q4d, 'flow'], [q5o, 'flow'], [t6b, 'air'], [Wt(6, 'pick'), 'air'], [Wt(6, 'bright'), 'ding'], [lub1, 'lub'], [dub1, 'dub'], [lub2, 'lub'], [dub2, 'dub'], [qs, 'spark'], [s13, 'spark'], [qA, 'lub'], [qB + .1, 'lub']].sort((a, b) => a[0] - b[0]);
window.SHOTS = SH.map(s => [s.t, '']); window.CUTS = window.SHOTS; window.EV = EV; window.END = END; window.ready = true; console.log('end', END.toFixed(2), 'frames', Math.ceil(END * 30), 'shots', SH.length);
