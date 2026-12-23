// What actually happens inside an automatic gearbox? window.renderAt(seconds). Shots are cued off the spoken words in timing.json.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import * as WD from './world.js';
import * as GB from './gearbox.js';
const { clamp, smooth, lerp, M, mesh, box, V3, PI } = WD, W = 1080, H = 1920, TM = await (await fetch('timing.json')).json(), norm = w => w.toLowerCase().replace(/[^a-z0-9]/g, '');
const L = i => TM.lines[i].s, E = i => TM.lines[i].e, mid = i => i ? (E(i - 1) + L(i)) / 2 : 0;
const Wt = (l, w, n = 0) => { const a = TM.words.filter(x => x.line === l && norm(x.w) === norm(w)); if (!a[n]) throw new Error(`cue word not found: ${l} ${w}`); return a[n].s; };
const END = TM.duration + 1.2, ramp = (t, a, b) => smooth((t - a) / (b - a)), pop = u => u >= 1 ? 1 : u <= 0 ? 0 : 1 + 2.4 * (u - 1) ** 3 + 1.4 * (u - 1) ** 2;
const turn = (t, k) => { let a = 0; for (let i = 0; i < k.length; i++) { const [t0, w0] = k[i], [t1, w1] = k[i + 1] || [1e9, w0]; if (t <= t0) break; const u = Math.min(t, t1) - t0, w = w0 + (w1 - w0) * u / (t1 - t0); a += u * (w0 + w) / 2; } return a; }; // angle from [time, speed] points
await document.fonts.load('900 40px M');
const r = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true }); r.setSize(W, H); document.body.prepend(r.domElement); r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.localClippingEnabled = true;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(40, W / H, .1, 1800), Wd = WD.build(scene, r), CY = 2.2, stage = new THREE.Group(); stage.position.y = CY; scene.add(stage);
const D = {}, hold = (n, f) => { const g = new THREE.Group(); stage.add(g); D[n] = f(g); D[n].root = g; }; hold('pl', g => GB.planetary(g)); hold('cv', g => GB.converter(g)); hold('wh', g => GB.whole(g)); hold('mn', g => GB.manual(g)); hold('vb', g => GB.valves(g)); hold('sw', g => { const a = GB.clutch(g, { r: .78 }), b = GB.clutch(g, { r: .78 }); a.g.position.x = -1.02; b.g.position.x = 1.02; mesh(new THREE.CylinderGeometry(.12, .12, 5, 24).rotateZ(PI / 2), M('#c9d0d8', .25, .9), 0, 0, 0, g); return { a, b }; }); hold('cl', g => { const c = GB.clutch(g, { r: 1.05, n: 7 }); mesh(new THREE.CylinderGeometry(.16, .16, 4, 24).rotateZ(PI / 2), M('#c9d0d8', .25, .9), 0, 0, 0, g); return c; });
// brake shoes that grip the ring, and the workshop stand
const shoeM = new THREE.MeshPhysicalMaterial({ color: '#c81f1f', roughness: .35, metalness: .3, clearcoat: 1, emissive: '#ff2a1a', emissiveIntensity: 0 }), shoes = [0, 1].map(i => { const s = new THREE.Shape(); s.absarc(0, 0, 2.02, -.62, .62); s.absarc(0, 0, 1.79, .62, -.62, true); const m = mesh(new THREE.ExtrudeGeometry(s, { depth: .3, bevelSize: .02, bevelThickness: .02, curveSegments: 40 }).translate(0, 0, -.15), shoeM, 0, 0, 0, D.pl.root); m.rotation.z = i * PI; return m; });
const stand = new THREE.Group(); scene.add(stand); const sm = M('#a8241c', .8, 0); box(2.2, .14, 1.5, sm, 0, .2, -.2, stand); box(.2, 2.0, .2, sm, 0, 1.1, -.75, stand); for (const x of [-1, 1]) for (const z of [-.85, .45]) mesh(new THREE.CylinderGeometry(.11, .11, .08, 16).rotateZ(PI / 2), M('#1a1b1d', .8), x, .11, z, stand); box(.34, .34, .5, M('#2b2f35', .5, .5), 0, CY, -.62, stand);
const comp = new EffectComposer(r, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: +(new URLSearchParams(location.search).get('aa') ?? 4) })), bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), .28, .4, 1.6), grade = new ShaderPass({ uniforms: { tDiffuse: { value: null } }, vertexShader: 'varying vec2 v; void main(){ v=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'varying vec2 v; uniform sampler2D tDiffuse; void main(){ vec3 c=texture2D(tDiffuse,v).rgb; float l=dot(c,vec3(.3,.59,.11)); c=mix(vec3(l),c,1.16); c=(c-.5)*1.05+.51; vec2 q=v-.5; c*=1.-dot(q,q)*.5; gl_FragColor=vec4(c,1.); }' });
comp.addPass(new RenderPass(scene, cam)); comp.addPass(bloom); comp.addPass(new OutputPass()); comp.addPass(grade); // no depth-of-field pass: everything stays sharp

// ---------- shots: camera from a to b as [x, y, z, lookx, looky, lookz]; f sets the state
const SH = [], shot = (t, fov, a, b, f, o = {}) => SH.push({ t, fov, a, b, f, ...o }), show = (n, ry = 0, rx = 0) => { D[n].root.visible = true; D[n].root.rotation.set(rx, ry, 0); D[n].root.scale.setScalar({ pl: .68, cv: .8, sw: .7, wh: .92, cl: .85, mn: .8 }[n] || 1); GB.cutAt(CY, ry); };
const hero = (x, z = -11.2, v = 0) => { Wd.hero.g.visible = true; Wd.hero.g.position.set(x, 0, z); Wd.hero.drive(x); };
const pl = (t, sun, carr, o = {}) => { show('pl', o.ry ?? .42, o.rx ?? 0); D.pl.set(sun, carr); const c = o.hold || 0; shoes[0].position.x = lerp(.34, 0, c); shoes[1].position.x = -lerp(.34, 0, c); shoeM.emissiveIntensity = .8 * c; shoes.forEach(s => { s.visible = !o.noShoe; }); };
const S13 = 24 / 84; // carrier speed with the ring held
const t2 = Wt(0, 'two') - .15, tF = Wt(0, 'And') - .15;
shot(0, 46, [6.4, 1.0, -17.6, .2, 1.25, -11.2], [5.2, 1.3, -17.4, .2, 1.2, -11.2], (t, u) => hero(-16 + 9 * u, -11.2), { rel: u => -16 + 9 * u });
shot(t2, 40, [-1.6, 3.3, 6.0, 0, 2.15, 0], [1.2, 3.0, 5.4, 0, 2.15, 0], t => { show('sw', .75); const q = ramp(t, Wt(0, 'swap') - .1, Wt(0, 'places') + .1), a = turn(t, [[0, 6]]); D.sw.a.set(1 - q, a, a * (1 - q * .4)); D.sw.b.set(q, a, a * lerp(.6, 1, q)); });
shot(tF, 42, [-4.4, 1.5, -20.4, 0, 1.3, -11.2], [-1.6, 1.3, -20.8, 0, 1.3, -11.2], (t, u) => hero(-4 + 10 * u, -11.2), { rel: u => -4 + 10 * u });
const wh = (t, w, on = [0, 1, 0, 1, 1]) => { D.wh.spin(turn(t, [[0, w]])); D.wh.on(on); D.wh.vb.set([0, 1, 0, 0, 0], t); };
shot(mid(1), 46, [-3.4, 4.2, 6.4, 0, 2.1, 0], [1.4, 3.3, 6.2, 0, 2.05, 0], t => { show('wh', -.95); wh(t, 3); });
const f1 = Wt(2, 'spins') - .15, fO = Wt(2, 'inside') - .1;
shot(mid(2), 40, [-1.2, 3.1, 6.4, -1.5, 2.2, 1.8], [-2.2, 2.7, 5.4, -1.7, 2.2, 2.1], t => { show('wh', -.95); wh(t, 3); });
const cv = (t, o) => { show('cv', o.ry ?? -.62); const s = D.cv.st; Object.assign(s, { gap: 0, lock: 0, amt: 1, sta: 0 }, o); D.cv.up(); };
shot(f1, 42, [-2.4, 3.1, 5.6, 0, 2.2, 0], [-1.0, 2.9, 5.6, 0, 2.2, 0], t => { const g = lerp(1, 0, ramp(t, fO + .3, E(2) - .3)); cv(t, { gap: g, imp: turn(t, [[0, 5]]), tur: 0, flow: turn(t, [[0, 1.5]]), amt: ramp(t, Wt(2, 'full') - .2, E(2)) }); D.cv.bI.emissiveIntensity = .5 * (1 - ramp(t, fO, fO + .6)); });
const h2 = Wt(3, 'hits') - .2;
shot(mid(3), 38, [.4, 3.7, 4.6, .1, 2.45, 0], [-.6, 3.5, 4.4, 0, 2.45, 0], t => { cv(t, { gap: .22, imp: turn(t, [[0, 5]]), tur: turn(t, [[h2, 0], [h2 + 1.6, 4]]), flow: turn(t, [[0, 3.2]]), ry: -.4 }); D.cv.bT.emissiveIntensity = .55 * ramp(t, h2, h2 + .4); });
const tR = Wt(4, 'stop') - .35, tK = Wt(4, 'The', 1) - .12;
shot(mid(4), 42, [-2.6, 2.9, 5.7, 0, 2.2, 0], [-1.6, 3.1, 5.4, 0, 2.2, 0], t => cv(t, { imp: turn(t, [[0, 5]]), tur: turn(t, [[0, 4]]), flow: turn(t, [[0, 2]]), gap: .1 }));
shot(tR, 44, [16.4, 1.4, -18.2, 9.8, 2.2, -10.0], [15.6, 1.3, -17.8, 9.5, 2.2, -10.0], (t, u) => { hero(8.2 - .6 * Math.exp(-u * 4), -11.2); Wd.red = 1; });
shot(tK, 38, [.6, 3.7, 4.6, .1, 2.45, 0], [-.2, 3.4, 4.3, 0, 2.45, 0], t => cv(t, { gap: .22, imp: turn(t, [[0, 5]]), tur: 0, flow: turn(t, [[0, 2.6]]), ry: -.4 }));
const tS = Wt(5, 'small') - .3, tM = Wt(5, 'For') - .1;
shot(mid(5), 44, [15.6, 1.1, -17.0, 9.4, 1.7, -10.6], [17.4, 1.1, -16.8, 11, 1.6, -10.6], (t, u) => { hero(8.2 + 1.7 * u * u, -11.2); Wd.red = 0; });
shot(tS, 36, [-1.6, 3.2, 5.2, 0, 2.2, 0], [-.5, 3.1, 4.3, 0, 2.3, 0], t => { cv(t, { gap: lerp(.75, .4, ramp(t, tS, tM)), imp: turn(t, [[0, 6]]), tur: turn(t, [[0, 2]]), flow: turn(t, [[0, 3.4]]), ry: -.5 }); D.cv.cS.emissiveIntensity = .45 + .2 * Math.sin(t * 7); });
shot(tM, 40, [-.6, 3.6, 5.6, 0, 2.2, 0], [.6, 3.4, 5.2, 0, 2.2, 0], t => { cv(t, { gap: .14, imp: turn(t, [[0, 6]]), tur: turn(t, [[0, 3]]), flow: turn(t, [[0, 3.6]]), ry: -.5 }); D.cv.cS.emissiveIntensity = .4; });
const tC = Wt(6, 'So') - .15, tL = Wt(6, 'locks');
shot(mid(6), 44, [-5.6, .9, -17.2, 0, 1.2, -11.2], [-6.2, 1.5, -18.4, .6, 1.2, -11.2], (t, u) => hero(-18 + 15 * u, -11.2, 1), { rel: u => -18 + 15 * u });
shot(tC, 40, [-3.6, 2.9, 4.6, -.2, 2.2, 0], [-2.8, 3.0, 4.8, 0, 2.2, 0], t => { const q = ramp(t, tL - .1, tL + .35), a = turn(t, [[0, 7]]); cv(t, { gap: lerp(.34, 0, ramp(t, tL - .5, tL + .25)), lock: q, imp: a, tur: a - 1.6 * (1 - q) + .0, flow: turn(t, [[0, 2.5], [tL, 2.5], [tL + .5, 0]]), ry: -.62 }); D.cv.cL.emissiveIntensity = .2 + .6 * q; });
shot(mid(7), 40, [2.6, .9, 4.6, 0, 2.1, 0], [1.4, 2.4, 6.4, 0, 2.2, 0], t => pl(t, turn(t, [[0, 2]]), turn(t, [[0, .9]]), { ry: .2, noShoe: 1 }));
const tH = Wt(8, 'In', 1) - .15;
shot(mid(8), 42, [-1.4, 3.5, 5.8, 0, 2.2, 0], [1.2, 3.1, 5.6, 0, 2.2, 0], t => { show('mn', -.5); const a = Wt(8, 'slide'), b = Wt(8, 'pairs'); D.mn.set(lerp(lerp(-.75, 0, ramp(t, a, a + .5)), .75, ramp(t, b - .1, b + .4)), turn(t, [[0, 2.4]])); });
shot(tH, 32, [.8, 2.75, 3.1, .3, 2.4, 0], [.1, 2.8, 2.9, .22, 2.45, 0], t => pl(t, turn(t, [[0, 1.6]]), turn(t, [[0, 1.6 * S13]]), { ry: .25, noShoe: 1 }));
shot(mid(9), 42, [-1.8, 2.8, 6.2, 0, 2.2, 0], [1.2, 2.6, 5.9, 0, 2.2, 0], t => { pl(t, turn(t, [[0, 1.2]]), turn(t, [[0, 1.2 * S13]]), { ry: .1, noShoe: 1 }); const p = D.pl, a = Wt(9, 'sun') - .1, b = Wt(9, 'Planet') - .1, c = Wt(9, 'ring') - .1; p.sun.scale.setScalar(Math.max(.01, pop((t - a) / .35))); p.carrier.scale.setScalar(Math.max(.01, pop((t - b) / .35))); p.ring.scale.setScalar(Math.max(.01, pop((t - c) / .4))); });
const q10 = Wt(10, 'Hold');
shot(mid(10), 42, [1.6, 3.0, 6.1, 0, 2.2, 0], [-1.0, 2.6, 5.8, 0, 2.2, 0], t => { const a = turn(t, [[q10 + 1, 0], [q10 + 1.5, 3.4]]); pl(t, a, a * S13, { hold: ramp(t, q10, q10 + .45), ry: .15 }); D.pl.hot('sun', .25); D.pl.hot('ring', .35 * ramp(t, q10, q10 + .4), '#ff2a1a'); });
const q11 = Wt(11, 'Lock');
shot(mid(11), 42, [-1.2, 2.4, 6.1, 0, 2.2, 0], [1.6, 3.0, 5.9, 0, 2.2, 0], t => { const b0 = turn(q11 + .6, [[0, 2.6]]), a = t < q11 + .6 ? turn(t, [[0, 2.6]]) : b0 + turn(t, [[q11 + .6, 2.6]]), c = t < q11 + .6 ? a * S13 : b0 * S13 + (a - b0); pl(t, a, c, { ry: .15 }); const k = ramp(t, q11 + .4, q11 + .8); for (const n of ['sun', 'pl', 'car', 'ring']) D.pl.hot(n, .28 * k); });
const q12 = Wt(12, 'Hold'), tB = Wt(12, "That's") - .12;
shot(mid(12), 42, [1.4, 2.4, 6.1, 0, 2.2, 0], [-.6, 2.8, 5.8, 0, 2.2, 0], t => { const a = turn(t, [[q12 + .9, 0], [q12 + 1.4, 3.6]]); pl(t, a, 0, { ry: .15 }); D.pl.hot('car', .55 * ramp(t, q12, q12 + .4), '#ff2a1a'); D.pl.hot('sun', .25); D.pl.hot('ring', .35 * ramp(t, q12 + 1.2, q12 + 1.6)); });
shot(tB, 44, [-6.9, 1.25, -16.6, -.6, 1.2, -11.2], [-7.2, 1.3, -17.0, -1.6, 1.2, -11.2], (t, u) => { hero(1.4 - 2.2 * u, -11.2); Wd.hero.rv.emissiveIntensity = 7; });
const q13 = Wt(13, 'hold') - .1, q14 = Wt(13, 'let') - .1;
shot(mid(13), 42, [-1.4, 2.9, 6.1, 0, 2.2, 0], [1.4, 2.6, 5.9, 0, 2.2, 0], t => { const h = ramp(t, q13, q13 + .3) * (1 - ramp(t, q14, q14 + .3)), a = turn(t, [[0, 2.4]]), c = turn(t, [[0, 1.6], [q13, 1.6], [q13 + .2, 2.4 * S13], [q14, 2.4 * S13], [q14 + .3, 2.0]]); pl(t, a, c, { ry: .15, hold: h }); D.pl.hot('ring', .45 * h, '#ff2a1a'); D.pl.hot('car', 0); });
const q15 = Wt(14, 'squeezes');
shot(mid(14), 38, [-3.0, 3.4, 5.0, 0, 2.2, 0], [1.4, 3.0, 5.2, .1, 2.2, 0], t => { show('cl', .8); const q = ramp(t, q15 - .15, q15 + .45), a = turn(t, [[0, 5]]), b = turn(t, [[q15, 0], [q15 + 1, 5]]); D.cl.set(q, a, b); });
const c5 = Wt(15, 'four'), c6 = Wt(15, 'five'), q8 = Wt(15, 'eight') - .15;
shot(mid(15), 46, [2.4, 3.6, 6.4, .2, 2.05, 0], [-1.6, 3.9, 6.4, .2, 2.05, 0], t => { show('wh', -.95); const b = t > q8 ? [[1, 1, 1, 0, 0], [1, 1, 0, 0, 1], [0, 1, 1, 0, 1], [0, 1, 0, 1, 1], [0, 1, 1, 1, 0], [0, 0, 1, 1, 1], [1, 0, 1, 1, 0], [1, 0, 0, 1, 1]][Math.min(7, (t - q8) * 6 | 0)] : [0, 1, 2, 3, 4].map(i => ramp(t, c6 + i * .13, c6 + i * .13 + .15)); wh(t, 3.2, b); D.wh.sets.forEach((s, i) => { const k = .7 * ramp(t, c5 - .1 + i * .13, c5 + .05 + i * .13) * (1 - ramp(t, c6 - .1, c6 + .2)); for (const n of ['sun', 'pl', 'ring']) s.hot(n, k); }); });
const qV = Wt(16, 'opens') - .1, qO = Wt(16, 'send');
shot(mid(16), 44, [-1.4, 1.6, 6.2, .2, 1.5, 0], [-.3, 1.1, 4.6, .3, 1.3, .6], t => { show('wh', -.55); wh(t, 3.2); }, {});
shot(Wt(16, 'A') - .12, 42, [1.5, 3.4, 5.2, 0, 2.5, 0], [-.4, 2.9, 4.6, 0, 2.3, 0], t => { show('vb', .3, -.3); const o = t > qO + .7 ? 3 : 1, k = ramp(t, qV, qV + .3); D.vb.set([0, 0, 0, 0, 0].map((_, i) => i === o ? k : 0), t); });
const q17 = Wt(17, 'lets') - .05, q18 = Wt(17, 'grabs') - .1, tN = Wt(17, 'The', 1) - .1;
shot(mid(17), 40, [1.6, 3.3, 5.7, 0, 2.15, 0], [-1.0, 3.1, 5.3, 0, 2.15, 0], t => { show('sw', .75); const a = 1 - ramp(t, q17, q17 + .5), b = ramp(t, q17 + .35, q18 + .3), w = turn(t, [[0, 6]]); D.sw.a.set(a, w, w * .7); D.sw.b.set(b, w, w); });
shot(tN, 46, [-6.6, 1.0, -16.8, 0, 1.2, -11.2], [-5.6, 1.9, -18.2, 1.0, 1.2, -11.2], (t, u) => hero(-20 + 13 * u + 1.2 * u * u, -11.2, 1), { rel: u => -20 + 13 * u + 1.2 * u * u });
const tZ = Wt(18, 'Something') - .12;
shot(mid(18), 46, [1.8, 3.6, 6.4, 0, 2.05, 0], [-1.8, 3.9, 6.2, 0, 2.05, 0], t => { show('wh', -.95); wh(t, 3.2); });
shot(tZ, 42, [1.0, 2.8, 6.0, 0, 2.2, 0], [-.8, 2.5, 6.6, 0, 2.2, 0], t => { const a = turn(t, [[0, 3]]); pl(t, a, a * S13 + .4, { ry: .15, hold: ramp(t, tZ + .1, tZ + .5) }); D.pl.hot('ring', .45 * ramp(t, tZ + .1, tZ + .5), '#ff2a1a'); });
SH.sort((a, b) => a.t - b.t);

// ---------- labels and badges
const ui = document.getElementById('ui'), LB = [], BG = [], label = (txt, cls, pos, t0, t1, h = 110) => { const e = document.createElement('div'); e.className = 'lab ' + cls; e.innerHTML = `<div class="box">${txt}</div><div class="stem" style="height:${h}px;top:100%"></div><div class="dot" style="top:calc(100% + ${h - 11}px)"></div>`; ui.appendChild(e); LB.push({ e, pos, t0, t1, h }); }, badge = (html, t0, t1, px = 116, y = 230) => { const e = document.createElement('div'); e.className = 'badge'; e.style.top = y + 'px'; e.style.fontSize = px + 'px'; e.innerHTML = html; ui.appendChild(e); BG.push({ e, t0, t1 }); };
const on = (n, x, y, z) => v => D[n].root.localToWorld(v.set(x, y, z)), cx = (k, y, z = 0) => v => D.cv.root.localToWorld(v.set(D.cv[k].position.x, y, z)), nx = i => (SH.find(s => s.t > i + .01)?.t ?? END) - .04;
badge('CHANGING GEAR', .15, t2 - .05, 104); label('LETS GO', 'blue', on('sw', -1.02, .8, 0), Wt(0, 'clutches') - .1, tF - .05, 90); label('GRABS', '', on('sw', 1.02, .8, 0), Wt(0, 'swap'), tF - .05, 90); badge('<span class="st">ALL IN A</span>FRACTION OF<br>A SECOND', Wt(0, 'fraction') - .1, tF - .05, 92); badge('3 &rarr; 4', tF + .1, nx(tF), 170);
badge('<span class="st">WHAT HAPPENS INSIDE AN</span>AUTOMATIC<br>GEARBOX?', mid(1) + .1, nx(mid(1)), 116);
label('ENGINE BOLTS ON HERE', 'white', on('wh', -3.4, 1.1, 0), Wt(2, 'engine') - .1, f1 - .05, 90); label('FAN 1', 'red', cx('imp', 1.15), Wt(2, 'fan') - .15, fO + .6, 110); badge('SEALED CASE,<br>FULL OF OIL', Wt(2, 'sealed') - .1, nx(f1), 92);
label('FAN 2', 'blue', cx('tur', 1.1), Wt(3, 'second') - .1, nx(mid(3)), 110); badge('OIL DOES<br>THE PUSHING', mid(3) + .2, nx(mid(3)), 100); badge('TORQUE<br>CONVERTER', Wt(4, 'torque') - .1, tR - .05, 124); badge('STOPPED.<small>ENGINE STILL RUNNING</small>', Wt(4, 'red') - .2, tK - .05, 124); label('SPINNING', 'red', cx('imp', 1.15), tK + .3, nx(tK), 90); label('STANDING STILL', 'blue', cx('tur', 1.1), Wt(4, 'oil') - .2, nx(tK), 210);
label('STATOR', '', cx('sta', .5, .1), Wt(5, 'wheel') - .1, tM - .05, 330); badge('<span class="st">PULLING AWAY</span>ABOUT 2X<small>THE TURNING FORCE, FOR A MOMENT</small>', Wt(5, 'about') - .3, nx(tM), 140);
badge('SLIPPING<br>WASTES FUEL', Wt(6, 'slipping') - .1, tC - .05, 100); label('LOCK-UP CLUTCH', '', cx('lock', 1.1), Wt(6, 'clutch') - .1, Wt(6, 'together') + .1, 100); badge('LOCKED<small>THEY SPIN AS ONE</small>', Wt(6, 'together'), nx(tC), 130); badge('THE GEARS', mid(7) + .1, nx(mid(7)), 130);
badge('MANUAL:<br>GEARS SLIDE', Wt(8, 'slide') - .2, tH - .05, 104); badge('ALWAYS<br>MESHED', Wt(8, 'never') - .15, nx(tH), 130);
label('SUN', '', on('pl', 0, .3, .2), Wt(9, 'sun'), nx(mid(9)), 300); label('PLANETS', 'blue', on('pl', 0, -1.05, .2), Wt(9, 'Planet'), nx(mid(9)), 90); label('RING', 'red', on('pl', 0, 1.65, .1), Wt(9, 'ring'), nx(mid(9)), 90);
label('HELD', 'red', on('pl', 1.35, 1.35, .1), q10 + .3, nx(mid(10)), 90); badge('LOW GEAR<small>3.5 TURNS IN, 1 TURN OUT</small>', Wt(10, 'low') - .3, nx(mid(10)), 128); badge('1 TURN IN<br>1 TURN OUT', Wt(11, 'straight') - .2, nx(mid(11)), 112);
label('PLANETS HELD', 'red', on('pl', 0, 1.05, .25), q12 + .3, Wt(12, 'ring') - .05, 200); badge('BACKWARDS', Wt(12, 'backwards') - .15, tB - .05, 124); badge('REVERSE', tB + .1, nx(tB), 150); badge('HOLD', q13, q14 - .03, 170); badge('LET GO', q14, nx(mid(13)), 170);
label('THIN PLATES', 'white', on('cl', .3, 1.05, 0), Wt(14, 'thin') - .1, Wt(14, 'When') - .1, 110); label('OIL PRESSURE', '', on('cl', -.85, 1.05, 0), Wt(14, 'pressure') - .2, q15 + .5, 110); badge('THEY GRIP', Wt(14, 'grip') - .15, nx(mid(14)), 150);
badge('<b>4</b><small>GEAR SETS</small>', c5 - .1, c6 - .2, 190); badge('<b>5</b><small>CLUTCHES AND BRAKES</small>', c6 - .1, q8 - .05, 190); badge('<b>8</b><small>SPEEDS</small>', q8, nx(mid(15)), 220);
label('THE BRAIN', '', on('wh', .75, -.95, .9), Wt(16, 'brain') - .1, nx(mid(16)), 130); label('COMPUTER', 'white', on('vb', 0, 1.1, .1), Wt(16, 'computer') - .1, qV - .1, 100); label('VALVE', 'blue', on('vb', -.1, .25, .1), Wt(16, 'valves') - .2, Wt(16, 'right', 1) - .1, 330); badge('OIL TO THE<br>RIGHT CLUTCH', Wt(16, 'right', 1) - .15, nx(Wt(16, 'A') - .1), 96);
label('LETS GO', 'blue', on('sw', -1.02, .8, 0), q17, tN - .05, 90); label('GRABS', '', on('sw', 1.02, .8, 0), q18, tN - .05, 90); badge('NEVER STOPS<br>PUSHING', Wt(17, 'never') - .1, nx(tN), 104); badge('NOTHING<br>SLID IN', Wt(18, 'Nothing') - .1, tZ - .05, 116); badge('SOMETHING GOT<br>HELD STILL', tZ + .15, END + 1, 96);
const fade = document.getElementById('fade'), v = V3(), cAll = Object.values(D);
window.renderAt = t => {
  let i = SH.length - 1; while (i > 0 && SH[i].t > t) i--; const s = SH[i], e = SH[i + 1]?.t ?? END, u = t - s.t, k = clamp(u / (e - s.t)), q = lerp(k, smooth(k), .6);
  cAll.forEach(d => { d.root.visible = false; }); Wd.hero.g.visible = false; Wd.hero.rv.emissiveIntensity = 0; Wd.S.traffic = s.a[2] >= -8; Wd.red = 0; for (const n of ['cI', 'cT', 'bI', 'bT', 'cS', 'cL']) D.cv[n].emissiveIntensity = 0; for (const [n, c] of [['sun', '#f5b324'], ['pl', '#35b8c4'], ['car', '#c9d0d8'], ['ring', '#e4572e']]) D.pl.hot(n, 0, c); for (const g of [D.pl.sun, D.pl.carrier, D.pl.ring]) g.scale.setScalar(1);
  Wd.up(t); s.f(t, u, k); const out = s.a[2] < -8; stand.visible = !out; Wd.lamps.forEach((m, j) => { m.emissiveIntensity = j === (Wd.red ? 0 : 2) ? 2.6 : 0; });
  const c = s.a.map((a, j) => lerp(a, s.b[j], q)), dx = s.rel ? s.rel(u) : 0; cam.fov = s.fov * (1 + (u < .3 && i ? .05 * (1 - smooth(u / .3)) : 0)); cam.position.set(c[0] + dx + Math.sin(t * .9) * .015, c[1] + Math.sin(t * 1.3) * .012, c[2]); cam.lookAt(c[3] + dx, c[4], c[5]); cam.updateProjectionMatrix(); scene.updateMatrixWorld(); Wd.sunL.intensity = out ? 3.1 : .8; r.toneMappingExposure = out ? .92 : 1.02; bloom.strength = out ? .32 : .16; comp.render();
  for (const l of LB) { const o = t > l.t0 && t < l.t1; l.e.style.display = o ? '' : 'none'; if (!o) continue; l.pos(v).project(cam); const x = clamp((v.x + 1) / 2 * W, 60, W - 60), y = (1 - v.y) / 2 * H, w = l.e.offsetWidth, h = l.e.offsetHeight, lx = clamp(x, w / 2 + 40, W - w / 2 - 40), a = pop(clamp((t - l.t0) / .28)) * smooth((l.t1 - t) / .12); l.e.style.left = lx - w / 2 + 'px'; l.e.style.top = Math.max(BG.some(b => t > b.t0 && t < b.t1) ? 520 : 190, y - l.h - h) + 'px'; for (const p of [l.e.children[1], l.e.children[2]]) p.style.left = w / 2 + x - lx + 'px'; l.e.style.transform = `scale(${a})`; }
  for (const b of BG) { const o = t > b.t0 && t < b.t1; b.e.style.display = o ? '' : 'none'; if (o) b.e.style.transform = `translateX(-50%) scale(${pop(clamp((t - b.t0) / .3)) * smooth((b.t1 - t) / .1)})`; }
  fade.style.opacity = t > END - .5 ? smooth((t - END + .5) / .5) : 0;
};
window.SHOTS = SH.map(s => [s.t, s.a[2] < -8 ? 'street' : 'garage']); window.CUTS = window.SHOTS; window.EV = Object.entries({ grab0: Wt(0, 'places'), hits: h2 + .2, stator: tS + .3, lock: tL + .1, slide1: Wt(8, 'slide') + .3, slide2: Wt(8, 'pairs') + .2, sun: Wt(9, 'sun'), planet: Wt(9, 'Planet'), ring: Wt(9, 'ring'), held: q10 + .35, one: q11 + .6, held2: q12 + .3, back: Wt(12, 'backwards'), hold: q13 + .2, let: q14 + .1, squeeze: q15, four: c5, five: c6, eight: q8, valve: qV, send: qO, lets: q17, grabs: q18, still: tZ + .4 }).map(([k, a]) => [a, k]); window.END = END; window.ready = true; console.log('end', END.toFixed(2), 'frames', Math.ceil(END * 30));
