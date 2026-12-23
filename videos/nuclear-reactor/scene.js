// How does a nuclear reactor work? One riverside plant, sliced open. Deterministic: window.renderAt(seconds).
// Shots are cued off the narration word times in timing.json.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import * as WD from './world.js';
import * as PL from './plant.js';
const { clamp, smooth, lerp } = WD, W = 1080, H = 1920;
const TM = await (await fetch('timing.json')).json(), norm = w => w.toLowerCase().replace(/[^a-z0-9]/g, '');
const L = i => TM.lines[i].s, E = i => TM.lines[i].e;
const Wt = (l, w, n = 0) => { const a = TM.words.filter(x => x.line === l && norm(x.w) === norm(w)); if (!a[n]) throw new Error(`cue word not found: ${l} ${w}`); return a[n].s; };
const END = TM.duration + 1.6, ramp = (t, a, b) => smooth((t - a) / (b - a));
const keys = (t, k) => { if (t <= k[0][0]) return k[0][1]; for (let i = 1; i < k.length; i++) if (t <= k[i][0]) return lerp(k[i - 1][1], k[i][1], smooth((t - k[i - 1][0]) / (k[i][0] - k[i - 1][0]))); return k.at(-1)[1]; };

const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(W, H); document.body.prepend(r.domElement); r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = .92; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.localClippingEnabled = true;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(38, W / H, .05, 4000), Wd = WD.build(scene, r), Pt = PL.build(scene, Wd), S = Pt.S, pel = PL.pelletSet(), atom = PL.atomSet(Wd.puffT), coal = PL.coalSet(scene, 49.5, -4.2); r.shadowMap.autoUpdate = true;
pel.s.environment = scene.environment; pel.s.environmentIntensity = .35; atom.s.environment = scene.environment; atom.s.environmentIntensity = .25;
const comp = new EffectComposer(r, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: +(new URLSearchParams(location.search).get('aa') ?? 2) })), rp = new RenderPass(scene, cam), bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), .32, .5, .92);
const grade = new ShaderPass({ uniforms: { tDiffuse: { value: null }, t: { value: 0 } }, vertexShader: 'varying vec2 v; void main(){ v=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'varying vec2 v; uniform sampler2D tDiffuse; uniform float t; void main(){ vec3 c=texture2D(tDiffuse,v).rgb; float l=dot(c,vec3(.3,.59,.11)); c=mix(vec3(l),c,1.14); c=(c-.5)*1.06+.5; vec2 q=v-.5; c*=1.-dot(q,q)*.62; c+=(fract(sin(dot(v+t,vec2(12.9,78.2)))*43758.5)-.5)*.018; gl_FragColor=vec4(c,1.); }' });
comp.addPass(rp); comp.addPass(bloom); comp.addPass(new OutputPass()); comp.addPass(grade);

// ---------- shots: [start, scene, fov, camera path [u, x, y, z, lookx, looky, lookz], ...]
const mid = (a, b) => (E(a) + L(b)) / 2, SH = []; const shot = (t, sc, fov, a, b, o = {}) => SH.push({ t, sc, fov, a, b, ...o });
const T = { open: mid(0, 1) - .1, rods: Wt(1, 'long') - .1, coal: Wt(1, 'one') - .15, fis: mid(1, 2), chain: Wt(3, 'they') - .1, ctl: mid(3, 4), press: Wt(5, 'but') - .1, heat: mid(4, 5), sg: mid(5, 6), boil: Wt(6, 'and', 1) - .1, turb: mid(6, 7), gen: Wt(7, 'the', 1) - .1, elec: Wt(7, 'electricity') - .75, cond: mid(7, 8), pipe3: Wt(8, 'back') - .1, cloud: mid(8, 9), dome: mid(9, 10), shell: Wt(10, 'built') - .15, r1: mid(10, 11), r2: Wt(11, 'boil') - .12, r3: Wt(11, 'spin') - .12, last: Wt(11, "that's") - .15 };
const splitAt = Wt(2, 'splits'), chain0 = Wt(3, 'throws') - .1;
shot(0, 'w', 40, [16, 22, 118, 5, 22, -20], [4, 17, 92, 1, 19, -16]);
shot(T.open, 'w', 40, [-4, 17, 60, -13, 13.5, -4], [-13, 12, 45, -15, 12.5, -3]);
shot(T.rods, 'p', 40, [2.6, 2.4, 8.4, .2, .3, 0], [-1.4, -.3, 6.1, 0, -.3, 0]);
shot(T.coal, 'w', 34, [coal.h[0] - .1, coal.h[1] + .13, coal.h[2] + .34, coal.h[0] + .02, coal.h[1] + .0, coal.h[2]], [coal.h[0] - .2, 1.75, coal.h[2] + 4.9, coal.h[0] + .55, 1.12, coal.h[2] - 2.2], { ease: k => smooth(clamp((k - .2) / .42)) });
shot(T.fis, 'a', 42, [-1.5, 1, 21, 0, -1.2, 0], [1.5, .4, 20, 0, -.6, 0]);
shot(T.chain, 'a', 46, [3, 0, 27, 3.5, -1.4, 0], [11, 1.5, 52, 11.5, -3, 0]);
shot(T.ctl, 'w', 36, [-14.4, 8.6, 14.6, -19.1, 6.2, 0], [-20.6, 7.0, 13.2, -19.3, 6.3, 0]);
shot(T.heat, 'w', 38, [-20.5, 5.6, 9.2, -18.8, 5.4, 0], [-12.5, 9.5, 21, -15.2, 7.4, 0]);
shot(T.press, 'w', 34, [-11, 13.2, 14, -14.5, 9.4, -2], [-14.6, 11.2, 17.5, -14.8, 9.2, -2]);
shot(T.sg, 'w', 38, [-13.6, 5.6, 14.8, -10.4, 5.6, 0], [-8.4, 9.4, 14.6, -9.4, 9.2, 0]);
shot(T.boil, 'w', 34, [-8, 9.4, 8.2, -9.2, 10.4, 0], [-9.6, 16.5, 12.4, -9, 15.4, 0]);
shot(T.turb, 'w', 40, [7.2, 13.5, 12.5, 11, 8.6, -2.6], [20.6, 8.2, 14.2, 19, 6.2, -2.6]);
shot(T.gen, 'w', 38, [24.4, 9.4, 12.6, 27.6, 6.4, -3], [33.4, 9.6, 14.8, 30, 5.8, -3]);
shot(T.elec, 'w', 46, [-22, 30, 12, -84, 7, -70], [-20, 40, 26, -92, 5, -74]);
shot(T.cond, 'w', 40, [14, 3, 21, 19, -1.4, -1], [22.6, -3.2, 18, 21, -3.6, -1]);
shot(T.pipe3, 'w', 44, [35, 1.5, 24, 34, -2.4, 0], [47, 9, 50, 47, 11.5, -8]);
shot(T.cloud, 'w', 52, [36, 3.4, 34, 54, 27, -28], [30, 8, 48, 57, 39, -30]);
shot(T.dome, 'w', 38, [-35, 11.5, 15, -26, 14.5, -1], [-33.4, 18.5, 14, -24, 18.6, -1]);
shot(T.shell, 'w', 42, [-30, 13, 50, -14, 12.5, -4], [-40, 16, 64, -11, 14.5, -8]);
shot(T.r1, 'a', 42, [0, 0, 19, 0, -1, 0], [0, 0, 16.5, 0, -1, 0]);
shot(T.r2, 'w', 34, [-9.4, 11.2, 9.6, -9.3, 11, 0], [-9.2, 11.8, 8.8, -9.3, 11.4, 0]);
shot(T.r3, 'w', 38, [17, 9.6, 12, 18.4, 6.6, -3], [19, 9, 11, 19, 6.4, -3]);
shot(T.last, 'w', 42, [2, 14, 76, 1, 13, -10], [8, 27, 132, 3, 20, -26]);
SH.sort((a, b) => a.t - b.t);

// ---------- labels and badges
const ui = document.getElementById('ui'), LB = []; const label = (txt, cls, pos, t0, t1, h = 110) => { const e = document.createElement('div'); e.className = 'lab ' + cls; e.innerHTML = `<div class="box">${txt}</div><div class="stem" style="height:${h}px;top:100%"></div><div class="dot" style="top:calc(100% + ${h - 11}px)"></div>`; ui.appendChild(e); LB.push({ e, pos: new THREE.Vector3(...pos), t0, t1, h }); };
const BG = []; const badge = (html, y, t0, t1) => { const e = document.createElement('div'); e.className = 'badge'; e.style.top = y + 'px'; e.innerHTML = html; ui.appendChild(e); BG.push({ e, t0, t1 }); return e; };
badge('<span class="st">HOW DOES A</span>NUCLEAR<br>REACTOR<small>WORK?</small>', 250, .15, T.open - .1).style.fontSize = '128px';
label('REACTOR', '', [PL.P.VX, 13.2, 0], T.open + .9, T.rods - .05); label('URANIUM PELLETS', '', [.1, 1.3, .7], Wt(1, 'uranium'), T.coal - .05, 150);
label('1 PELLET', '', [coal.h[0], coal.h[1] + .0, coal.h[2]], T.coal + .35, T.coal + 2.2, 170); const c2 = Wt(1, 'ton') - .2; badge('<span class="st">1 PELLET</span>= 1 TON<small>OF COAL</small>', 300, c2, T.fis - .05);
label('NEUTRON', 'blue', [-6.3, .5, .4], Wt(2, 'neutron'), splitAt - .35, 120); label('URANIUM ATOM', '', [0, 1.9, 0], Wt(2, 'uranium'), splitAt - .05, 150); badge('<small style="font-size:60px">+ HEAT</small>', 690, Wt(2, 'heat') - .1, T.chain - .1).style.fontSize = '10px';
badge('<span class="st">ONE SPLIT STARTS THE NEXT</span>CHAIN<br>REACTION', 270, Wt(3, 'chain') - .1, T.ctl - .05);
label('CONTROL RODS', 'red', [PL.P.VX + .1, 11.1, .2], Wt(4, 'rods') - .1, Wt(4, 'neutrons') + .2, 90); const inT = Wt(4, 'rods', 1), outT = Wt(4, 'rods', 2);
badge('RODS IN<small>SLOWER</small>', 250, inT - .05, outT - .15); badge('RODS OUT<small>FASTER</small>', 250, outT - .05, T.heat - .1);
label('HOT WATER', 'red', [-14.6, 9.9, 0], T.heat + .9, Wt(5, 'hotter') - .15, 120); const deg = badge('<span class="st">WATER INSIDE THE REACTOR</span><b>0</b>°C<small>620°F</small>', 230, Wt(5, 'hotter') - .1, T.press - .05); badge('<span class="st">UNDER HUGE PRESSURE</span>NO BOILING', 260, Wt(5, 'never') - .1, T.sg - .1);
label('LOOP 1', 'red', [-12.6, 9.2, 0], T.sg + .5, T.boil, 110); label('THOUSANDS OF TUBES', '', [-9.4, 8.6, 0], Wt(6, 'thousands') - .1, Wt(6, 'second') - .15, 130); label('LOOP 2', 'blue', [-8.3, 10.6, 0], Wt(6, 'second') - .1, T.boil - .05, 110); badge('STEAM!', 300, Wt(6, 'steam') - .15, T.turb - .05);
label('TURBINE', '', [18, 10.1, -3], Wt(7, 'turbine') - .1, Wt(7, 'thousand') - .4, 130); badge('<b>1,500+</b><small>SPINS PER MINUTE</small>', 260, Wt(7, 'thousand') - .35, T.gen - .05); label('GENERATOR', 'red', [29.6, 9.5, -3], Wt(7, 'generator') - .1, T.elec - .05, 130); badge('ELECTRICITY', 300, Wt(7, 'electricity') - .05, T.cond - .05);
label('LOOP 3: COLD WATER', 'blue', [24.4, -4.2, .2], Wt(8, 'third') - .1, T.pipe3 - .05, 170); label('STEAM', 'white', [17.6, 2.2, 0], Wt(8, 'steam') - .15, T.pipe3 - .05, 110); label('COOLING TOWER', '', [58, 36, -19], T.pipe3 + 1.1, T.cloud - .05, 120);
badge('NOT SMOKE', 280, Wt(9, 'smoke') - .25, Wt(9, 'just') - .1); badge('<span class="st">JUST</span>WATER', 280, Wt(9, 'just') - .05, T.dome - .05);
label('STEEL', 'blue', [-27.05, 13.4, 0], Wt(10, 'steel') - .1, T.shell - .05, 120); label('CONCRETE', 'white', [-28, 9.6, 0], Wt(10, 'concrete') - .1, T.shell - .05, 60); badge('<span class="st">RADIATION</span>STAYS IN', 270, Wt(10, 'radiation') - .15, T.r1 - .05);
badge('SPLIT ATOMS', 280, T.r1 + .1, T.r2 - .04); badge('BOIL WATER', 280, T.r2 + .06, T.r3 - .04); badge('SPIN A TURBINE', 280, T.r3 + .06, T.last - .04).style.fontSize = '108px';
badge('<span class="st">THAT\'S HOW A</span>NUCLEAR<br>REACTOR<small>WORKS</small>', 250, T.last + .5, END + 1);
const gauge = document.getElementById('gauge'), bar = gauge.querySelector('i'), gs = gauge.querySelector('small'), fade = document.getElementById('fade');

const v = new THREE.Vector3(), pop = u => u >= 1 ? 1 : 1 + 2.4 * (u - 1) ** 3 + 1.4 * (u - 1) ** 2;
window.renderAt = t => {
  let i = SH.length - 1; while (i > 0 && SH[i].t > t) i--; const s = SH[i], e = SH[i + 1]?.t ?? END, k = (t - s.t) / (e - s.t), q = s.ease ? s.ease(k) : lerp(k, smooth(k), .6);
  const c = s.a.map((a, j) => lerp(a, s.b[j], q)); const sk = t - s.t < .3 && i ? (1 - (t - s.t) / .3) * .012 : 0, d = Math.hypot(c[0] - c[3], c[1] - c[4], c[2] - c[5]); cam.fov = s.fov * (1 + (t - s.t < .35 && i ? .05 * (1 - smooth((t - s.t) / .35)) : 0)); cam.position.set(c[0] + Math.sin(t * .9) * .003 * d, c[1] + Math.sin(t * 1.3) * .003 * d, c[2]); cam.lookAt(c[3], c[4] + sk * d, c[5]); cam.near = s.sc === 'w' ? .08 : .1; cam.updateProjectionMatrix();
  // plant state
  S.open = t < T.open ? 0 : t < T.shell ? ramp(t, T.open + .1, T.open + 1.5) : t < T.r1 ? 1 - ramp(t, T.shell + .15, T.shell + 1.7) : 1; S.power = keys(t, [[T.ctl, .7], [Wt(4, 'slide') - .1, .7], [Wt(4, 'soak'), .42], [inT - .1, .42], [inT + .9, .06], [outT, .06], [outT + 1.1, 1], [T.heat, 1], [T.heat + .5, .85]]);
  S.ang = t * 7 + 26 * Math.max(0, t - T.turb) ; S.steam = 1; S.cond = 1; S.gen = ramp(t, Wt(7, 'generator') - .1, Wt(7, 'generator') + .5) * (t < T.cond ? 1 : 0); S.grid = t > T.elec && t < T.cond || t > T.last ? 1 : 0; S.town = t < T.elec ? .12 : t < T.cond ? ramp(t, T.elec + .35, T.elec + 1.5) : t > T.shell ? .8 : .5;
  const inside = [T.ctl, T.heat, T.press, T.sg, T.boil, T.turb, T.gen, T.r2, T.r3].includes(s.t); for (const o of Wd.outside) o.visible = !inside;
  coal.g.visible = s.t === T.coal; if (s.sc === 'w') { Wd.up(t); Pt.up(t); coal.up(t); rp.scene = scene; bloom.strength = .2; bloom.threshold = .96; } else if (s.sc === 'p') { pel.up(t, (t - T.rods) / Math.max(1, T.coal - T.rods)); rp.scene = pel.s; bloom.strength = .4; bloom.threshold = .8; } else { const ch = t >= T.chain && t < T.r1; atom.up(s.t === T.r1 ? t - T.r1 - .35 : ch ? (t - T.chain) * 3.1 / (T.ctl - T.chain - .8) : t - splitAt, ch); rp.scene = atom.s; bloom.strength = .75; bloom.threshold = .72; }
  grade.uniforms.t.value = t % 7; comp.render();
  // overlay
  for (const l of LB) { const on = t > l.t0 && t < l.t1; l.e.style.display = on ? '' : 'none'; if (!on) continue; v.copy(l.pos).project(cam); const x = clamp((v.x + 1) / 2 * W, 60, W - 60), y = (1 - v.y) / 2 * H, w = l.e.offsetWidth, h = l.e.offsetHeight, lx = clamp(x, w / 2 + 40, W - w / 2 - 40), a = pop(clamp((t - l.t0) / .28)) * smooth((l.t1 - t) / .12); l.e.style.left = lx - w / 2 + 'px'; l.e.style.top = Math.max(190, y - l.h - h) + 'px'; for (const p of [l.e.children[1], l.e.children[2]]) p.style.left = w / 2 + x - lx + 'px'; l.e.style.transformOrigin = `${w / 2 + x - lx}px ${h + l.h}px`; l.e.style.transform = `scale(${a})`; }
  for (const b of BG) { const on = t > b.t0 && t < b.t1; b.e.style.display = on ? '' : 'none'; if (on) { b.e.style.transform = `translateX(-50%) scale(${pop(clamp((t - b.t0) / .3)) * smooth((b.t1 - t) / .1)})`; } }
  deg.querySelector('b').textContent = Math.round(lerp(20, 325, ramp(t, Wt(5, 'hotter') - .1, Wt(5, 'hundred') + .1))); const go = ramp(t, T.ctl + .2, T.ctl + .6) * (1 - ramp(t, T.heat - .3, T.heat)); gauge.style.opacity = go; bar.style.height = S.power * 96 + 2 + '%'; gs.textContent = S.power < .3 ? 'LOW' : S.power > .85 ? 'HIGH' : 'STEADY'; fade.style.opacity = t > END - .6 ? smooth((t - END + .6) / .6) : 0;
};
window.SHOTS = SH.map(s => [s.t, s.sc]); window.END = END; window.ready = true; console.log('end', END.toFixed(2), 'frames', Math.ceil(END * 30));
