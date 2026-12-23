// How does a rocket produce so much thrust? Deterministic: window.renderAt(seconds). Shots are cued off the word times in timing.json.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import * as WD from './world.js';
import * as RK from './rocket.js';
const { clamp, smooth, lerp, DECK, M, mesh, V3, PI } = WD, W = 1080, H = 1920;
const TM = await (await fetch('timing.json')).json(), norm = w => w.toLowerCase().replace(/[^a-z0-9]/g, '');
const L = i => TM.lines[i].s, E = i => TM.lines[i].e;
const Wt = (l, w, n = 0) => { const a = TM.words.filter(x => x.line === l && norm(x.w) === norm(w)); if (!a[n]) throw new Error(`cue word not found: ${l} ${w}`); return a[n].s; };
const END = TM.duration + 1.6, ramp = (t, a, b) => smooth((t - a) / (b - a)), mid = (a, b) => (E(a) + L(b)) / 2;
await document.fonts.load('900 40px M');
const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(W, H); document.body.prepend(r.domElement); r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.localClippingEnabled = true;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(38, W / H, .05, 4000), Wd = WD.build(scene, r), Rk = RK.rocket(scene, Wd), En = RK.engine(scene, Wd), smk = RK.smoke(scene, Wd), jet = RK.jets(scene), Sp = RK.space(Wd.puffT, Rk), S = {};
Sp.s.environment = scene.environment; Sp.s.environmentIntensity = .35;
// ---------- beach crowd and the balloon
const gy = (x, z) => WD.ground(x, z), ppl = [], P = (x, z, ry, o) => { const q = WD.person(scene, x, gy(x, z) - .02, z, ry, { seed: ppl.length + 1, ...o }); ppl.push(q); return q; };
const kid = P(-3.2, 119, 2.5, { top: '#ffcf33', stripe: '#ff7a2f', legs: '#2d62c9', shorts: 1, hair: '#3a2415', style: 'afro', skin: '#8d5a3a', act: 'hold', s: .74, shoes: '#e8503a' }), sis = P(-2.0, 119.7, 2.9, { top: '#ff5fa2', skirt: '#7a3fd0', hair: '#1c1210', style: 'pony', skin: '#8d5a3a', act: 'cheer', s: .82, shoes: '#fff' });
P(-5.4, 117.4, 2.7, { top: '#2fa8a0', legs: '#e9dfc8', hat: ['#e2c48a', 'straw'], hair: '#5b3a22', act: 'point', bag: '#8a4b2a' }); P(-6.6, 117.8, 2.6, { top: '#f2f0ea', legs: '#8a8f98', hair: '#d8b36a', style: 'long', skin: '#eec09c', act: 'film' }); P(3.6, 116.4, 3.3, { top: '#3a4fd0', legs: '#20242e', hat: ['#e8503a', 'cap'], act: 'film', skin: '#c68a5e' }); P(5.2, 117.6, 3.5, { top: '#8a2f5a', legs: '#4a5a3a', style: 'bun', hair: '#1c1210', act: 'cheer', skin: '#e2ab86' }); P(8.4, 119.4, 3.4, { top: '#ff9a3d', skirt: '#ffffff', style: 'long', hair: '#7a2f1c', act: 'watch', skin: '#f0c8a6' }); P(-10.5, 121, 2.4, { top: '#20242e', legs: '#b08a5a', hat: ['#2d62c9', 'cap'], stripe: '#59616e', act: 'watch', skin: '#6f4630' }); P(10.8, 123, 4.4, { top: '#5fbf6a', legs: '#2c3a55', style: 'afro', act: 'walk', skin: '#5b3826' }); P(-15, 124, 1.9, { top: '#e8e0ff', legs: '#5a3fa0', hair: '#c9ced6', act: 'watch', skin: '#eec09c' });
const { worker } = await import('../nuclear-reactor/world.js'), crew = [worker(scene, 86.2, 12.55, -7.2, -.9, { act: 'point', vest: '#ff7a1a', helm: '#ffffff', seed: 2 }), worker(scene, 69.6, 20.1, -7.4, .8, { act: 'clip', vest: '#d8f03a', helm: '#2d62c9', skin: '#8d5a3a', seed: 3 }), worker(scene, 87.4, 20.1, -8, -1, { act: 'stand', vest: '#d8f03a', helm: '#ffd21f', seed: 5 }), worker(scene, 70, 1.6, 6, .6, { act: 'clip', vest: '#ff7a1a', helm: '#ffd21f', skin: '#6f4630', seed: 7 }), worker(scene, 21, 1.7, 22, -2.4, { act: 'walk', seed: 4 })];
const Bl = new THREE.Group(); scene.add(Bl); { const m = new THREE.MeshPhysicalMaterial({ color: '#ff2f4a', roughness: .16, clearcoat: 1, transmission: 0, emissive: '#a00820', emissiveIntensity: .35, side: THREE.DoubleSide }), p = []; for (let i = 0; i <= 26; i++) { const a = i / 26 * PI; p.push(new THREE.Vector2(.5 * Math.sin(a) * (1 - .12 * Math.cos(a)) + (i === 0 ? .05 : 0), .62 * -Math.cos(a) + (i < 3 ? -.03 * (3 - i) : 0))); } mesh(new THREE.LatheGeometry(p, 40), m, 0, .6, 0, Bl); mesh(new THREE.CylinderGeometry(.06, .1, .12, 14, 1, true), m, 0, -.12, 0, Bl); }
const air = Array.from({ length: 46 }, (_, i) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: Wd.puffT, transparent: true, depthWrite: false, color: '#dff4ff' })); scene.add(s); s.renderOrder = 6; return s; });
const mk3 = c => { const g = new THREE.Group(), m = M(c, .4, 0, { emissive: c, emissiveIntensity: .5 }); mesh(new THREE.CylinderGeometry(.09, .09, 1.1, 18), m, 0, 0, 0, g); mesh(new THREE.ConeGeometry(.25, .5, 22), m, 0, .78, 0, g); scene.add(g); return g; }, arA = mk3('#4fc3ff'), arB = mk3('#2fe67a');

const comp = new EffectComposer(r, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: +(new URLSearchParams(location.search).get('aa') ?? 2) })), rp = new RenderPass(scene, cam), bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), .4, .6, .9);
const grade = new ShaderPass({ uniforms: { tDiffuse: { value: null }, t: { value: 0 } }, vertexShader: 'varying vec2 v; void main(){ v=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'varying vec2 v; uniform sampler2D tDiffuse; uniform float t; void main(){ vec3 c=texture2D(tDiffuse,v).rgb; float l=dot(c,vec3(.3,.59,.11)); c=mix(vec3(l),c,1.16); c=(c-.5)*1.06+.5; vec2 q=v-.5; c*=1.-dot(q,q)*.55; c+=(fract(sin(dot(v+t,vec2(12.9,78.2)))*43758.5)-.5)*.018; gl_FragColor=vec4(c,1.); }' });
comp.addPass(rp); comp.addPass(bloom); comp.addPass(new OutputPass()); comp.addPass(grade);

// ---------- shots: camera paths are [x, y, z, lookx, looky, lookz]; k names the state the shot needs
const [ex, ey, ez] = RK.EN, e3 = (x, y, z, X, Y, Z) => [ex + x, ey + y, ez + z, ex + X, ey + Y, ez + Z];
const T = { jets: Wt(0, 'thirty') - .55, air: mid(0, 0) && Wt(0, 'and') - .12, bal: mid(0, 1), off: Wt(1, 'balloon', 1) - .5, gas: mid(1, 2), fast: Wt(2, 'faster') - .25, tanks: mid(2, 3), lox: Wt(3, 'the', 1) - .1, pump: mid(3, 4), sec: Wt(4, 'saturn') - .15, burn: mid(4, 5), temp: Wt(5, 'three') - .35, cool: mid(5, 6), chan: Wt(6, 'cold') - .1, press: mid(6, 7), thr: mid(7, 8), bell: Wt(8, 'then') - .12, exit: mid(8, 9), lift: mid(9, 10), push: Wt(10, 'the', 0) - .12, climb: mid(10, 11), sp: Wt(11, 'all') - .1, r1: mid(11, 12), r2: Wt(12, 'squeeze') - .1, r3: Wt(12, 'blast') - .1, last: Wt(12, "that's") - .12 };
const SH = [], shot = (t, fov, a, b, k, o = {}) => SH.push({ t, fov, a, b, k, ...o });
shot(0, 44, [44, 4.5, 112, 3, 30, 0], [36, 5, 106, 0, 40, 0], 'launch', { u0: 1.2 });
shot(T.jets, 44, [46, 60, 150, 6, 76, -20], [26, 66, 150, 0, 84, -20], 'jets', { u0: 5.6 });
shot(T.air, 40, [-44, 30, 96, 0, 24, 0], [-34, 52, 92, 0, 34, 0], 'free', { u0: 3.6 });
shot(T.bal, 36, [.4, 3.1, 126, -2.9, 2.95, 118.6], [-1.4, 3.0, 125, -3.1, 2.9, 118.6], 'hold');
shot(T.off, 44, [2.6, 2.9, 126.6, -.4, 5.0, 117], [2.8, 3.2, 127.4, .5, 6.3, 117], 'fly');
shot(T.gas, 42, [20, 15, 34, 0, 14, 0], [13, 16, 33, 0, 17, 0], 'static');
shot(T.fast, 38, [-14, 22, 34, 0, 19, 0], [-8, 26, 37, 0, 25, 0], 'static');
shot(T.tanks, 40, [34, 30, 74, 0, 40, 0], [16, 34, 68, 0, 34, 0], 'cut');
shot(T.lox, 36, [-9, 40, 34, 0, 41, 0], [-5, 47, 31, 0, 46, 0], 'cut');
shot(T.pump, 36, [6, 27, 21, 0, 24, 0], [4.4, 18.6, 15, 0, 17.6, 0], 'cut');
shot(T.sec, 40, [-6.4, 16.4, 13.6, 0, 16.6, 0], [-3.6, 15.4, 16.6, 0, 14.6, 0], 'cut');
shot(T.burn, 38, e3(8, 3.2, 17, 0, -2.6, 0), e3(1.4, .4, 7.4, 0, -1.1, 0), 'eng');
shot(T.temp, 34, e3(-3, -.6, 8.6, 0, -1.5, 0), e3(-1.6, -1.2, 9.6, 0, -1.6, 0), 'eng');
shot(T.cool, 38, e3(-9, -2, 15, 0, -3.8, 0), e3(-6.5, -3, 13, 0, -3.8, 0), 'eng');
shot(T.chan, 30, e3(4.2, -5.8, 8.6, 1.9, -5.2, 0), e3(3.4, -1.2, 7.4, 1.3, -1.8, 0), 'eng', { cool: 1 });
shot(T.press, 34, e3(-2.4, -.4, 8.4, 0, -1.6, 0), e3(1.2, -2.0, 8.4, 0, -2.4, 0), 'eng', { arr: 1 });
shot(T.thr, 30, e3(2.2, -2.2, 8, 0, -3.2, 0), e3(.8, -3, 6.6, 0, -3.3, 0), 'eng');
shot(T.bell, 38, e3(-3.2, -3.6, 9.4, 0, -4.4, 0), e3(3.4, -8, 16.5, 0, -7.4, 0), 'eng');
shot(T.exit, 44, e3(9, -11.5, 17, 0, -10.2, 0), e3(5.6, -9, 21, 0, -10, 0), 'eng');
shot(T.lift, 42, [-28, 9, 58, 0, 20, 0], [-22, 11, 62, 0, 27, 0], 'lift');
shot(T.push, 44, [30, 40, 108, 0, 50, 0], [18, 48, 112, 0, 58, 0], 'arrows', { u0: 4.2 });
shot(T.climb, 46, [26, 30, 62, 0, 38, 0], [-20, 62, 76, 0, 34, 0], 'climb');
shot(T.sp, 44, [22, 6, 58, 0, -4, 0], [8, 10, 66, 4, 0, 0], 'space');
shot(T.r1, 32, e3(-1.6, -.4, 7.6, 0, -1.2, 0), e3(1, -.8, 7, 0, -1.2, 0), 'eng');
shot(T.r2, 30, e3(1.4, -2.6, 7.4, 0, -3.2, 0), e3(.6, -3, 6.6, 0, -3.3, 0), 'eng');
shot(T.r3, 42, e3(6, -7, 17, 0, -8.6, 0), e3(3, -9.6, 18, 0, -9.2, 0), 'eng');
shot(T.last, 42, [7, 5.2, 136, 1, 26, 40], [4, 5.6, 139, 0, 34, 40], 'final', { u0: 2 });

// ---------- labels and badges
const ui = document.getElementById('ui'), LB = [], label = (txt, cls, pos, t0, t1, h = 110) => { const e = document.createElement('div'); e.className = 'lab ' + cls; e.innerHTML = `<div class="box">${txt}</div><div class="stem" style="height:${h}px;top:100%"></div><div class="dot" style="top:calc(100% + ${h - 11}px)"></div>`; ui.appendChild(e); LB.push({ e, pos: V3(...pos), t0, t1, h }); };
const BG = [], badge = (html, y, t0, t1, cls = '') => { const e = document.createElement('div'); e.className = 'badge ' + cls; e.style.top = y + 'px'; e.innerHTML = html; ui.appendChild(e); BG.push({ e, t0, t1 }); return e; }, en = (x, y, z) => [ex + x, ey + y, ez + z];
badge('<span class="st">HOW DOES A ROCKET MAKE</span>SO MUCH<br>THRUST?', 230, .1, T.jets - .05).style.fontSize = '132px'; badge('<small>MORE THAN</small>30 JUMBOS', 230, Wt(0, 'thirty') - .1, T.air - .05); badge('NOT PUSHING<br>THE GROUND', 230, Wt(0, 'ground') - .7, Wt(0, 'air') - .55).style.fontSize = '100px'; badge('NOT EVEN<br>THE AIR', 230, Wt(0, 'air') - .5, T.bal - .05).style.fontSize = '100px';
badge('AIR GOES<small>ONE WAY</small>', 250, Wt(1, 'one') - .1, Wt(1, 'so') - .05); badge('BALLOON GOES<small>THE OTHER WAY</small>', 250, Wt(1, 'other') - .35, T.gas - .05).style.fontSize = '96px';
badge('MORE GAS', 250, Wt(2, 'more') - .1, T.fast - .05); badge('FASTER GAS', 250, T.fast + .1, Wt(2, 'bigger') - .15); badge('<span class="st">MORE + FASTER =</span>BIGGER PUSH', 250, Wt(2, 'bigger') - .1, T.tanks - .05).style.fontSize = '112px';
label('FUEL', '', [1.6, DECK + 21, .2], Wt(3, 'fuel') - .1, T.lox - .05, 120); label('LIQUID OXYGEN', 'blue', [0, DECK + 37, .2], Wt(3, 'liquid') - .1, T.pump - .05, 120); badge('<span class="st">IN SPACE</span>NO AIR', 270, Wt(3, 'air') - .3, T.pump - .05);
label('PUMP', 'white', [1.75, DECK + 9.2, .4], Wt(4, 'pumps') - .1, T.sec - .05, 110); badge('<b>13 TONS</b><small>EVERY SECOND</small>', 250, Wt(4, 'thirteen') - .1, T.burn - .05);
label('COMBUSTION CHAMBER', '', en(0, -1, .1), Wt(5, 'combustion') - .1, T.temp - .05, 150); const deg = badge('<b>0</b>°C', 240, Wt(5, 'three') - .3, T.cool - .05); badge('WOULD MELT<br>THE ENGINE', 240, Wt(6, 'melt') - .1, T.chan - .05).style.fontSize = '104px'; label('COLD FUEL', '', en(1.95, -5.6, .05), Wt(6, 'cold') + .1, Wt(6, 'channels') + .1, 120); badge('HEAT CARRIED<br>AWAY', 240, Wt(6, 'carries') - .1, T.press - .05).style.fontSize = '96px';
badge('HUGE<br>PRESSURE', 240, Wt(7, 'enormous') - .1, Wt(7, 'only') - .15); label('ONE WAY OUT', 'red', en(0, RK.YT, .1), Wt(7, 'only') - .1, T.thr - .05, 130);
label('THROAT', 'red', en(0, RK.YT, .1), Wt(8, 'narrow') - .1, Wt(8, 'reaches') - .05, 150); badge('SPEED OF<br>SOUND', 240, Wt(8, 'speed') - .1, T.bell - .05).style.fontSize = '112px'; label('NOZZLE', '', en(1.4, -6, .1), Wt(8, 'nozzle') - .1, Wt(8, 'gas') - .05, 170); badge('FASTER...', 240, Wt(8, 'faster') - .08, Wt(8, 'faster', 1) - .02); badge('AND FASTER', 240, Wt(8, 'faster', 1), T.exit - .05).style.fontSize = '108px';
badge('<b>3 KM</b><small>EVERY SECOND</small>', 230, Wt(9, 'three') - .1, Wt(9, "that's") - .1); const bars = badge('<div>BULLET<i style="background:#c9ced6"></i></div><div>ROCKET GAS<i style="background:linear-gradient(90deg,#ff7a2f,#ffd21f)"></i></div>', 230, Wt(9, "that's") - .05, T.lift - .05, 'bars');
badge('GAS DOWN', 230, Wt(10, 'down') - .3, Wt(10, 'so') - .02); badge('ROCKET UP', 230, Wt(10, 'pushed') - .1, T.push - .05); badge('PUSH BEATS<br>WEIGHT', 230, Wt(10, 'beats') - .2, Wt(10, 'lifts') - .15).style.fontSize = '104px'; badge('LIFTOFF!', 230, Wt(10, 'lifts') - .1, T.climb - .05);
badge('LIGHTER', 230, Wt(11, 'lighter') - .1, Wt(11, 'so') - .05); badge('FASTER', 230, Wt(11, 'faster') - .1, T.sp - .05); badge('SPACE', 230, Wt(11, 'space') - .2, T.r1 - .05);
badge('BURN', 240, T.r1 + .15, T.r2 - .04); badge('SQUEEZE', 240, T.r2 + .06, T.r3 - .04); badge('BLAST', 240, T.r3 + .06, T.last - .04); badge('<span class="st">THAT\'S HOW A ROCKET</span>MAKES ITS<br>THRUST', 230, T.last + .4, END + 1);
const fade = document.getElementById('fade');

const v = V3(), pop = u => u >= 1 ? 1 : 1 + 2.4 * (u - 1) ** 3 + 1.4 * (u - 1) ** 2, rise = u => u <= 0 ? 0 : u < 12 ? 1.35 * u * u : 194 + 32 * (u - 12);
window.renderAt = t => {
  let i = SH.length - 1; while (i > 0 && SH[i].t > t) i--; const s = SH[i], e = SH[i + 1]?.t ?? END, k = (t - s.t) / (e - s.t), q = lerp(k, smooth(k), .6), u = t - s.t, K = s.k;
  // state: launch clock lu (s since ignition), rocket height y
  const inSp = K === 'space', eng = K === 'eng'; let lu = 0, y = 0; if (['launch', 'jets', 'free', 'arrows', 'final'].includes(K)) { lu = s.u0 + u + 2; y = rise(s.u0 + u - (K === 'launch' ? .9 : 0)); } if (K === 'final') y *= .55; if (K === 'static') { lu = 1.8 + t - T.gas; y = 5 + 1.5 * (t - T.gas); } if (K === 'lift') { const z = Wt(10, 'up') - 1.0; lu = 1.2 + u; y = rise(t - z); } if (K === 'climb') { lu = 0; y = 420 + 90 * u + 14 * u * u; }
  const camY = K === 'climb' ? y : K === 'arrows' || K === 'jets' || K === 'free' ? y - rise(s.u0) : 0, vib = lu > 0 && !inSp ? (y < 60 ? .035 : .012) : eng ? .006 : .002;
  const c = s.a.map((a, j) => lerp(a, s.b[j], q)); const d = Math.hypot(c[0] - c[3], c[1] - c[4], c[2] - c[5]); if (K === 'launch' || K === 'lift' || K === 'final') c[4] = Math.max(c[4], lerp(c[4], 24 + y, .55)); cam.fov = s.fov * (1 + (u < .35 && i ? .05 * (1 - smooth(u / .35)) : 0)); cam.position.set(c[0] + Math.sin(t * .9) * .003 * d + Math.sin(t * 61) * vib, c[1] + camY + Math.sin(t * 1.3) * .003 * d + Math.sin(t * 73 + 1) * vib, c[2]); cam.lookAt(c[3], c[4] + camY, c[5]); cam.near = eng ? .4 : .5; cam.updateProjectionMatrix();
  Object.assign(S, { fire: lu > 0 || K === 'climb' ? 1 : 0, arms: lu > 0 ? 1 : 0, burn: 1, cool: 0, dots: 1, space: 0, level: .94, flow: 1.4 });
  const cutSh = K === 'cut' || K === 'climb'; Rk.g.position.y = DECK + y; Rk.clip.constant = K === 'cut' && s.t === T.tanks ? DECK + lerp(48, 3, ramp(t, T.tanks + .15, T.tanks + 1.5)) : cutSh ? DECK + y + 3 : 9999; if (K === 'cut' && t > T.pump) { S.flow = 3; S.level = .94 - .12 * ramp(t, T.pump, T.burn); } if (K === 'climb') { S.level = lerp(.8, .12, k); S.flow = 3; S.space = ramp(k, 0, .8) * .95; }
  if (eng) { S.cool = s.cool ? 1 : 0; if (s.t === T.burn) S.burn = ramp(t, Wt(5, 'mix') - .15, Wt(5, 'burn') + .1); }
  Wd.up(t, S); Wd.dome.position.set(0, K === 'climb' ? y : 0, 0); scene.fog.color.set('#d98a86').lerp(new THREE.Color('#101c46'), S.space); scene.fog.near = K === 'climb' ? 500 : 160; scene.fog.far = K === 'climb' ? 2600 : 900;
  Rk.fl.visible = S.fire > 0; Rk.fl.face(cam); Rk.fl.material.uniforms.t.value = t; Rk.fl.material.uniforms.wide.value = K === 'climb' ? .25 + .75 * k : 0; Rk.fl.scale.set(K === 'climb' ? 17 + 10 * k : 15, (y > 25 || K === 'climb' ? 40 : 20 + y * .8) * (1 + .04 * Math.sin(t * 47)), 1); Rk.up(t, S); Wd.fireL.intensity = S.fire * (420 + 80 * Math.sin(t * 53) + 50 * Math.sin(t * 31)); Wd.fireL.position.set(0, DECK + y - 8, 6);
  smk(lu, y, y > 24, cam); Rk.fins.forEach(f => { f.visible = !cutSh; }); Rk.aUp.visible = Rk.aDn.visible = false; if (K === 'arrows' || K === 'lift' && t > Wt(10, 'down') - .3) { const a = pop(clamp((t - (K === 'lift' ? Wt(10, 'down') - .3 : s.t)) / .3)), b = K === 'lift' ? pop(clamp((t - Wt(10, 'pushed') + .1) / .3)) : 1.35; Rk.aDn.visible = true; Rk.aDn.scale.setScalar(a); Rk.aDn.position.set(9, 6 - 1.2 * Math.sin(t * 6), 3); Rk.aUp.visible = b > .01; Rk.aUp.scale.setScalar(Math.max(.01, b)); Rk.aUp.position.set(9, 32 + 1.2 * Math.sin(t * 6), 3); if (K === 'lift') { Rk.aUp.position.y = 26; } }
  const j = jet(t, -6 + u * 4, 58 + camY + 44, -34); j.visible = K === 'jets';
  En.g.visible = true; if (eng) { En.up(t, S); crew.forEach(f => f(t)); } const beach = K === 'hold' || K === 'fly' || K === 'final' || K === 'launch'; ppl.forEach(p => { p.g.visible = beach || K === 'static'; if (beach) p.up(t); }); const near = K === 'hold' || K === 'fly'; kid.g.rotation.y = near ? .75 : 2.5; sis.g.rotation.y = near ? -.7 : 2.9;
  // balloon: held, then flying on a looping path with air streaming out behind it
  Bl.visible = K === 'hold' || K === 'fly'; air.forEach(a => { a.visible = false; }); arA.visible = arB.visible = false; if (K === 'hold') { kid.g.updateMatrixWorld(true); kid.hand.getWorldPosition(v); Bl.position.set(v.x + .12, v.y + .12 + Math.sin(t * 2) * .01, v.z + .22); Bl.rotation.set(0, 0, -.5 + Math.sin(t * 2.2) * .05); Bl.scale.setScalar(.55 * ramp(t, T.bal - .6, T.bal + .5) + .02); arA.visible = arB.visible = t > Wt(1, 'air') - .1; const z = pop(clamp((t - Wt(1, 'air') + .1) / .3)) * .42; arA.scale.setScalar(Math.max(.01, z)); arA.position.copy(Bl.position).add(V3(-.62, -.62, .35)); arA.rotation.z = PI - .5; arB.visible = false; air.forEach((a, n) => { const f = (n / 46 + t * 1.6) % 1; a.visible = t > Wt(1, 'rushes') - .15; const dx = -Math.sin(.5), dy = -Math.cos(.5); a.position.copy(Bl.position).add(V3(dx * (.15 + f * 1.7) + Math.sin(n * 7) * f * .22, dy * (.15 + f * 1.7) + Math.cos(n * 5) * f * .22, .05)); a.scale.setScalar(.12 + f * .42); a.material.opacity = .8 * (1 - f); }); }
  if (K === 'fly') { const path = z => { z = Math.max(0, z); const w = z * 2.6; return V3(-2.9 + 1.7 * z + .5 * Math.sin(w), 2.9 + 1.25 * z + .7 * (1 - Math.cos(w * 1.25)), 118.7 - .5 * z); }, z = Math.max(0, (u - .08)) * .95, a = path(z), b = path(z + .03), dir = b.clone().sub(a).normalize(); Bl.position.copy(a); Bl.rotation.set(0, 0, -Math.atan2(dir.x, dir.y)); Bl.scale.set(.62 - .04 * u, .62 - .05 * u, .62 - .04 * u); air.forEach((g, n) => { const f = n / 46 * .9, p = path(z - f); g.visible = z - f > -.05; g.position.copy(p).add(V3(Math.sin(n * 7) * f * .3 - dir.x * .2, Math.cos(n * 5) * f * .3 - dir.y * .2, 0)); g.scale.setScalar(.16 + f * .6); g.material.opacity = .85 * (1 - f / .9); }); arA.visible = arB.visible = true; arB.scale.setScalar(.8); arB.position.copy(a).addScaledVector(dir, 1.75); arB.rotation.z = -Math.atan2(dir.x, dir.y); arA.scale.setScalar(.7); arA.position.copy(a).addScaledVector(dir, -.95).add(V3(0, 0, .3)); arA.rotation.z = arB.rotation.z + PI; }
  if (inSp) { Sp.up(t); Sp.g.position.set(-3 + u * 1.6, -2 + u * 2.4, 0); Sp.fl.face(cam); Sp.fl.rotation.y = 0; Sp.stage.position.set(-20 - u * 1.2, -40 - u * 2, -14); Sp.stage.rotation.set(.1 * u, .3 * u, -.75 - u * .07); }
  rp.scene = inSp ? Sp.s : scene; bloom.strength = eng ? .2 : .32; bloom.threshold = 1; r.toneMappingExposure = eng ? .95 : 1.05;
  grade.uniforms.t.value = t % 7; comp.render();
  for (const l of LB) { const on = t > l.t0 && t < l.t1; l.e.style.display = on ? '' : 'none'; if (!on) continue; v.copy(l.pos).project(cam); const x = clamp((v.x + 1) / 2 * W, 60, W - 60), yy = (1 - v.y) / 2 * H, w = l.e.offsetWidth, h = l.e.offsetHeight, lx = clamp(x, w / 2 + 40, W - w / 2 - 40), a = pop(clamp((t - l.t0) / .28)) * smooth((l.t1 - t) / .12); l.e.style.left = lx - w / 2 + 'px'; l.e.style.top = Math.max(190, yy - l.h - h) + 'px'; for (const p of [l.e.children[1], l.e.children[2]]) p.style.left = w / 2 + x - lx + 'px'; l.e.style.transformOrigin = `${w / 2 + x - lx}px ${h + l.h}px`; l.e.style.transform = `scale(${a})`; }
  for (const b of BG) { const on = t > b.t0 && t < b.t1; b.e.style.display = on ? '' : 'none'; if (on) b.e.style.transform = `translateX(-50%) scale(${pop(clamp((t - b.t0) / .3)) * smooth((b.t1 - t) / .1)})`; }
  deg.querySelector('b').textContent = Math.round(lerp(20, 3000, ramp(t, Wt(5, 'three') - .3, Wt(5, 'degrees')))).toLocaleString('en') + (t > Wt(5, 'degrees') ? '+' : ''); const bi = bars.querySelectorAll('i'), bz = ramp(t, Wt(9, "that's"), Wt(9, 'bullet') + .1); bi[0].style.width = 300 * Math.min(1, bz * 2) + 'px'; bi[1].style.width = 900 * bz + 'px'; fade.style.opacity = t > END - .6 ? smooth((t - END + .6) / .6) : 0;
};
window.SHOTS = SH.map(s => [s.t, s.k]); window.END = END; window.ready = true; console.log('end', END.toFixed(2), 'frames', Math.ceil(END * 30));
