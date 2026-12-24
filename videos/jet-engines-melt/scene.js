// Why don't jet engines melt? window.renderAt(seconds). Shots are cued off the spoken words in timing.json.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import * as J from './engine.js';
import * as WD from './world.js';
const { clamp, smooth, lerp, mesh, V3, PI } = J, { FZ, SZ } = WD, W = 1080, H = 1920, TM = await (await fetch('timing.json')).json(), norm = w => w.toLowerCase().replace(/[^a-z0-9]/g, ''), sin = Math.sin, cos = Math.cos;
const L = i => TM.lines[i].s, E = i => TM.lines[i].e, mid = i => i ? (E(i - 1) + L(i)) / 2 : 0, Wt = (l, w, n = 0) => { const a = TM.words.filter(x => x.line === l && norm(x.w) === norm(w)); if (!a[n]) throw new Error(`cue word not found: ${l} ${w}`); return a[n].s; };
const END = TM.duration + 1.2, ramp = (t, a, b) => smooth((t - a) / (b - a)), pop = u => u >= 1 ? 1 : u <= 0 ? 0 : 1 + 2.4 * (u - 1) ** 3 + 1.4 * (u - 1) ** 2;
await document.fonts.load('900 40px M');
const r = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true }); r.setSize(W, H); document.body.prepend(r.domElement); r.toneMapping = THREE.ACESFilmicToneMapping; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(40, W / H, .1, 4000), T = WD.build(scene, r), eng = J.engine(scene), B = J.blade(scene), B2 = J.blade(scene), GR = J.grains(scene), LA = J.lattice(scene);
const key = new THREE.DirectionalLight('#cfe2ff', 0); scene.add(key, key.target); const rim = new THREE.PointLight('#ff7a20', 0, 30, 1.4); scene.add(rim);
// the crystal climbs up through a glowing blade as it is pulled out of the furnace
const cy = { y: { value: 9 } }; { const m = mesh(J.foilGeo(.012), new THREE.ShaderMaterial({ uniforms: { y: cy.y, t: T.sky.t }, transparent: true, side: 2, vertexShader: 'varying vec3 p; void main(){ p=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: `varying vec3 p; uniform float y,t; ${J.NS} void main(){ float d=p.y-y; if(d<0.) discard; float f=fb(p.xy*4.+t*.5); vec3 c=mix(vec3(2.2,.55,.05),vec3(3.,1.8,.6),f); c+=vec3(1.5,2.2,3.)*smoothstep(.09,0.,d); gl_FragColor=vec4(c,1.); }` }), 0, 0, 0, B2.g, false); cy.m = m; }
const drops = Array.from({ length: 14 }, (_, i) => mesh(new THREE.SphereGeometry(.07, 14, 10), new THREE.MeshStandardMaterial({ color: '#220800', emissive: '#ff6a14', emissiveIntensity: 3.4 }), 0, 0, 0, scene, false));
const SH = [], shot = (t, set, fov, a, b, f, o = {}) => SH.push({ t, set, fov, a, b, f, ...o });
const air = (t, dy = 0) => { T.fly(t); T.plane.position.set(0, dy + .5 * sin(t * .8), 0); T.plane.rotation.set(.03 * sin(t * .6), 0, .035); T.lit(0, 0, SZ, 26, undefined, 3.4); };
const engAt = (t, o) => { eng.g.visible = true; eng.up(t, o); T.stand.visible = true; T.lit(0, 2, 0, 22, V3(-.5, .75, .8), 2.6, '#fff0dc'); key.position.set(-6, 2, 8); key.target.position.set(0, 3, 0); key.intensity = 1.1; };
const blade = (b, x = 0, y = 0, z = 0, ry = 0, s = 1) => { b.g.visible = true; b.g.position.set(x, y, z); b.g.rotation.set(0, ry, 0); b.g.scale.setScalar(s); return b; };
const fire = (t, cool = 0) => { key.position.set(3, 6, 9); key.target.position.set(0, 2, 0); key.intensity = lerp(.7, 1.8, cool); T.fl.forEach((l, i) => { l.intensity = l.i * (.85 + .2 * sin(t * (17 + i * 5)) + .1 * sin(t * 41 + i)) * (1 - .4 * cool); }); T.fu.k.value = 1; };
const pair = () => { const a = blade(B, 0, 0, 0, -.25); return a; };

// 0 hook: an airliner above sunset clouds, then straight into the glowing blade
shot(0, 'sky', 48, [-34, 5, 26, -3, -.4, 2], [-25, 2.6, 21, -3, -.8, 4], (t) => air(t));
shot(Wt(0, 'piece') - .1, 'sky', 38, [-15, -1.2, 15, -3, -2.6, 6], [-8.6, -2.2, 10.6, -3.4, -2.8, 6], t => air(t));
shot(Wt(0, 'hotter') - .12, 'fire', 44, [1.6, 1.2, 7.4, 0, 1.6, 0], [.9, 1.5, 6.0, 0, 1.7, 0], t => { fire(t); pair(t).u.heat.value = .72; });
shot(Wt(0, 'And') - .1, 'fire', 34, [-2.8, 2.6, 4.6, 0, 1.9, 0], [-2.0, 2.3, 4.2, 0, 1.9, 0], t => { fire(t); pair(t).u.heat.value = .62; });
// 1 the engine in the hangar
shot(mid(1), 'hangar', 50, [-8.6, 4.6, 10.6, -.2, 2.9, 0], [-6.8, 4.0, 9.2, -.2, 3, 0], t => engAt(t, { dmax: -4.1 }));
shot(Wt(1, 'Air') - .1, 'hangar', 44, [-7.4, 3.7, 5.2, -1.7, 3.0, .2], [-4.6, 3.8, 5.4, -.8, 3.0, .2], (t, u) => engAt(t, { rpm: 9, dmax: lerp(-4, .4, smooth(u / 1.3)) }));
shot(Wt(1, 'fuel') - .1, 'hangar', 34, [-1.6, 4.2, 4.2, .5, 3.1, .4], [.0, 4.1, 3.8, .8, 3.1, .4], (t) => engAt(t, { rpm: 9, fire: ramp(t, Wt(1, 'burns') - .25, Wt(1, 'burns') + .25), dmax: t < Wt(1, 'burns') ? .5 : 9 }));
// 2 the turbine
shot(mid(2), 'hangar', 32, [4.6, 4.0, 4.4, 1.2, 3.0, .4], [3.5, 3.9, 3.9, 1.2, 3.0, .4], t => engAt(t, { rpm: 7, fire: 1 }));
shot(mid(2) + 1.75, 'fire', 46, [-3.4, .9, 7.4, 0, 1.4, 0], [-1.6, 1.1, 6.6, 0, 1.5, 0], t => { fire(t); pair(t).u.heat.value = .35; });
shot(Wt(2, 'nickel') - .3, 'foundry', 40, [2.6, 2.8, FZ + 8.6, 0, 2.3, FZ + 2.9], [1.4, 2.9, FZ + 7.8, 0, 2.35, FZ + 2.9], t => { foundry(t); blade(B, 0, 1.35, FZ + 2.9, .4 + t * .35, .62); T.coil.visible = true; });
const foundry = (t, o = {}) => { T.cl[0].intensity = (o.fl ?? 26) * (.9 + .15 * sin(t * 13)); T.cl[0].position.set(-2.6, 5.4, 1.4); key.position.set(4, 9, FZ + 12); key.target.position.set(0, 3, FZ); key.intensity = 1.7; T.lit(0, 3, FZ, 14, V3(.5, .9, .8), 1.4, '#bcd4ff'); T.coil.position.y = o.coil ?? 5.4; };
// 3 it should melt
const melt = (t, m) => { fire(t); const b = blade(B, 0, .1, 0, -.25); b.u.heat.value = .9; b.u.melt.value = m; b.holes.visible = b.tip.visible = m < .02; drops.forEach((d, i) => { const k = (t * .75 + i / 14) % 1; d.visible = m > .25; d.position.set(-.8 + (i * .37 % 1) * 1.7 + m * .3, .5 - k * k * 4.6, .35 * sin(i * 3)); d.scale.set(1, 1 + 1.5 * k, 1); d.scale.multiplyScalar(.8 + .5 * (i % 3) / 2); }); };
shot(mid(3), 'fire', 44, [-2.4, 1.9, 7.6, .1, 1.3, 0], [-1.2, 1.1, 6.4, .1, .9, 0], (t, u) => melt(t, .92 * ramp(u, .25, 2.4)));
shot(Wt(3, 'Heres') - .15, 'fire', 36, [2.4, 1.5, 6.4, 0, 1.6, 0], [1.4, 1.7, 5.6, 0, 1.75, 0], (t, u) => melt(t, .92 * (1 - ramp(u, 0, .9))));
// 4 trick one: hollow
const cut = (t, k, f = 1) => { const b = pair(t); b.u.cut.value = k; b.inn.visible = k > .3; b.tip.visible = k < .3; b.holes.visible = false; b.inn.k.value = f; b.u.heat.value = .12; return b; };
shot(mid(4), 'fire', 40, [1.9, 2.3, 7.0, 0, 1.6, 0], [.9, 2.0, 5.6, 0, 1.65, 0], (t, u) => { fire(t, .7); cut(t, ramp(u, .55, 1.5), 0); });
shot(Wt(4, 'Cooler') - .12, 'hangar', 40, [-4.2, 4.2, 5.4, .3, 2.9, .2], [-.2, 4.0, 4.6, .9, 2.9, .2], (t, u) => engAt(t, { rpm: 7, fire: .8, bleed: clamp(u / 2.2) }));
shot(Wt(4, 'rushes') - .15, 'fire', 34, [-1.5, 1.2, 5.6, 0, 1.5, 0], [-.8, 1.9, 4.6, 0, 1.8, 0], (t, u) => { fire(t, .7); cut(t, 1, clamp(u / 1.7)); });
// 5 cold shower
shot(mid(5), 'fire', 24, [-1.0, 2.4, 5.4, -.05, 2.2, 0], [.2, 2.3, 4.8, 0, 2.2, 0], t => { fire(t, .7); cut(t, 1); });
shot(Wt(5, 'But') - .12, 'fire', 46, [3.4, 1.0, 7.8, 0, 1.6, 0], [1.6, 1.3, 6.4, 0, 1.7, 0], t => { fire(t, .3); cut(t, 1).u.heat.value = .05; });
// 6 trick two: holes and film
const film = (t, j, k) => { const b = blade(B, 0, 0, 0, -.75); b.jets.visible = j > 0; b.jets.k = j; b.film.visible = k > 0; b.film.material.uniforms.k.value = k; b.u.heat.value = .4 * (1 - k); return b; };
shot(mid(6), 'fire', 42, [-3.6, 2.2, 5.8, 0, 1.7, 0], [-2.6, 2.0, 4.6, -.1, 1.7, 0], (t, u) => { fire(t, .5); film(t, 0, 0); });
shot(Wt(6, 'escapes') - .12, 'fire', 26, [1.3, 1.3, 4.3, .3, 1.5, .4], [1.0, 2.2, 4.0, .3, 1.9, .4], (t, u) => { fire(t, .5); film(t, ramp(u, .1, .8), 0); });
shot(Wt(6, 'wraps') - .2, 'fire', 42, [-3.2, 2.0, 6.4, 0, 1.7, 0], [-1.6, 1.8, 5.8, 0, 1.7, 0], (t, u) => { fire(t, .4); film(t, 1, clamp(u / 1.5)); });
shot(Wt(6, 'The', 2) - .15, 'fire', 34, [.6, .9, 6.0, 0, 1.7, 0], [-1.0, 1.4, 5.0, 0, 1.7, 0], (t) => { fire(t, .2); film(t, 1, 1); });
// 7 trick three: the ceramic coat
shot(mid(7), 'foundry', 36, [-2.6, 3.2, FZ + 7.6, 0, 2.75, FZ + 2.9], [-1.4, 3.0, FZ + 6.8, 0, 2.75, FZ + 2.9], (t, u) => { foundry(t); const b = blade(B, 0, 1.45, FZ + 2.9, -.3 + u * .22, .78); b.u.coat.value = lerp(-.1, 3.2, ramp(t, Wt(7, 'coat') - .1, Wt(7, 'thinner'))); b.holes.visible = b.u.coat.value < -.05 || b.u.coat.value > 3; });
shot(Wt(7, 'thinner') - .1, 'foundry', 26, [2.2, 3.9, FZ + 6.4, .1, 3.0, FZ + 2.9], [1.0, 3.5, FZ + 6.0, .1, 3.0, FZ + 2.9], (t, u) => { foundry(t); const b = blade(B, -.1, 1.45, FZ + 2.9, -.1, .78); b.u.coat.value = 9; coin.visible = true; coin.scale.setScalar(.5); coin.position.set(.42, 2.98, FZ + 3.9); coin.rotation.set(PI / 2, 0, 1.2 - u * .5, 'YXZ'); });
shot(Wt(7, 'It') - .15, 'fire', 42, [2.8, 1.3, 7.2, 0, 1.7, 0], [1.4, 1.6, 6.0, 0, 1.7, 0], t => { fire(t, .3); const b = pair(t); b.u.coat.value = 9; b.u.heat.value = 0; });
// 8 trick four: grains
const micro = (t, h, p) => { GR.g.visible = true; GR.g.position.set(0, 2, 0); GR.up(t, h, p); fire(t, .8); key.intensity = 2.6; };
shot(mid(8), 'fire', 40, [-2.0, 2.2, 7.0, 0, 1.7, 0], [-1.2, 2.0, 6.0, 0, 1.7, 0], (t, u) => { fire(t, .6); const b = pair(t); b.u.heat.value = .15; });
shot(Wt(8, 'Normal') - .15, 'fire', 40, [1.6, 2.6, 6.8, 0, 2, 0], [.4, 2.2, 5.6, 0, 2, 0], t => micro(t, 0, 0));
shot(Wt(8, 'When') - .15, 'fire', 42, [-1.8, 1.4, 6.8, 0, 2, 0], [-.6, 1.8, 6.0, 0, 2, 0], (t) => micro(t, ramp(t, Wt(8, 'hot') - .2, Wt(8, 'hot') + .5), ramp(t, Wt(8, 'pulled'), Wt(8, 'slowly')) * .4));
shot(Wt(8, 'slowly') - .1, 'fire', 26, [.7, 2.6, 5.6, .2, 2.1, 0], [.3, 2.3, 4.8, .1, 2.0, 0], (t, u) => micro(t, 1, .4 + .75 * ramp(u, 0, 1.5)));
// 9 one crystal, grown
const grow = (t, k) => { foundry(t, { coil: 1.5 + k * 3.4 }); T.ped.visible = false; T.crys.vis(1); const b = blade(B2, 0, 1.75, FZ, .25, 1); cy.m.visible = true; cy.y.value = .3 + k * 2.8; b.holes.visible = false; b.u.cut.value = 0; T.crys.spiral.emissiveIntensity = .25 + .5 * (1 - k); };
shot(mid(9), 'foundry', 46, [-4.8, 2.4, FZ + 9.4, 0, 3.5, FZ], [-3.0, 2.8, FZ + 8.0, 0, 3.5, FZ], (t, u) => grow(t, .75 * clamp(u / 2.6)));
shot(Wt(9, 'single') - .5, 'foundry', 32, [2.8, 3.6, FZ + 7.2, 0, 3.5, FZ], [1.6, 3.7, FZ + 6.4, 0, 3.6, FZ], (t, u) => grow(t, clamp(.45 + u * .55)));
shot(Wt(9, 'No') - .15, 'foundry', 40, [2.6, 4.2, FZ + 9.4, 0, 3.4, FZ + 3], [1.0, 3.5, FZ + 8.2, 0, 3.4, FZ + 3], (t, u) => { foundry(t, { coil: 30, fl: 0 }); T.crys.vis(0); T.ped.visible = false; LA.g.visible = true; LA.g.position.set(0, 3.4, FZ + 3); LA.g.rotation.set(.12, .5 - u * .22, 0); LA.g.scale.setScalar(.72); });
// 10 spinning in the fire
shot(mid(10), 'hangar', 28, [3.6, 3.6, 3.6, 1.35, 3.1, .4], [2.6, 3.7, 3.4, 1.35, 3.1, .4], t => engAt(t, { rpm: 13, fire: 1 }));
shot(Wt(10, 'right') - .15, 'fire', 44, [-2.6, 1.2, 6.8, 0, 1.6, 0], [-1.4, 1.5, 5.6, 0, 1.7, 0], t => { fire(t, .1); const b = film(t, 1, 1); b.u.coat.value = 9; });
// 11 payoff
shot(mid(11), 'fire', 38, [2.6, 1.9, 6.4, 0, 1.7, 0], [1.6, 1.8, 5.6, 0, 1.7, 0], t => { fire(t, .2); const b = blade(B, 0, 0, 0, -.4); b.film.visible = true; b.film.material.uniforms.k.value = 1; b.u.coat.value = 9; });
shot(Wt(11, 'It') - .15, 'sky', 40, [-13, -1.6, 15, -2.6, -2.0, 4], [-32, 5.5, 27, -2, -.4, 1], t => air(t));
SH.sort((a, b) => a.t - b.t);
const coin = mesh(new THREE.CylinderGeometry(.42, .42, .062, 60), new THREE.MeshPhysicalMaterial({ color: '#e0b04a', roughness: .25, metalness: 1 }), 0, 0, 0, scene); mesh(new THREE.TorusGeometry(.38, .018, 8, 50).rotateX(PI / 2), coin.material, 0, .031, 0, coin); mesh(new THREE.CylinderGeometry(.2, .2, .012, 5), coin.material, 0, .034, 0, coin);

const comp = new EffectComposer(r, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: +(new URLSearchParams(location.search).get('aa') ?? 4) })), bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), .3, .45, 1.4), grade = new ShaderPass({ uniforms: { tDiffuse: { value: null } }, vertexShader: 'varying vec2 v; void main(){ v=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'varying vec2 v; uniform sampler2D tDiffuse; void main(){ vec3 c=texture2D(tDiffuse,v).rgb; float l=dot(c,vec3(.3,.59,.11)); c=mix(vec3(l),c,1.14); c=(c-.5)*1.06+.51; vec2 q=v-.5; c*=1.-dot(q,q)*.45; gl_FragColor=vec4(c,1.); }' }); for (const p of [new RenderPass(scene, cam), bloom, new OutputPass(), grade]) comp.addPass(p);

// ---------- labels, badges and the temperature gauge
const ui = document.getElementById('ui'), LB = [], BG = [], label = (txt, cls, pos, t0, t1, h = 110) => { const e = document.createElement('div'); e.className = 'lab ' + cls; e.innerHTML = `<div class="box">${txt}</div><div class="stem" style="height:${h}px;top:100%"></div><div class="dot" style="top:calc(100% + ${h - 11}px)"></div>`; ui.appendChild(e); LB.push({ e, pos, t0, t1, h }); }, badge = (html, t0, t1, px = 116, y = 230) => { const e = document.createElement('div'); e.className = 'badge'; e.style.top = y + 'px'; e.style.fontSize = px + 'px'; e.innerHTML = html; ui.appendChild(e); BG.push({ e, t0, t1 }); };
const at = (x, y, z) => v => v.set(x, y, z), onB = (x, y, z) => v => B.g.localToWorld(v.set(x, y, z)), onE = (x, y, z) => v => v.set(x, y + 3, z), nx = i => (SH.find(s => s.t > i + .01)?.t ?? END) - .04;
badge('RIGHT NOW,<br>ABOVE YOU', .1, Wt(0, 'piece') - .15, 112); label('IN HERE', 'red', v => v.set(-3.6, -2.4, SZ + 7.2), Wt(0, 'metal') - .1, Wt(0, 'hotter') - .16, 170); badge('HOTTER THAN ITS<br>MELTING POINT', Wt(0, 'hotter'), Wt(0, 'And') - .15, 92); badge('NOT MELTING', Wt(0, 'isnt') - .1, mid(1) - .05, 124);
badge('JET ENGINE<small>CUT OPEN</small>', Wt(1, 'jet') - .1, Wt(1, 'Air') - .15, 128); label('AIR, CRUSHED', 'blue', onE(-.9, 1.0, .4), Wt(1, 'crushed') - .3, Wt(1, 'fuel') - .15, 110); label('FUEL', '', onE(.36, .7, .55), Wt(1, 'fuel'), Wt(1, 'burns') - .1, 130);
label('TURBINE', 'red', onE(1.42, .75, .65), Wt(2, 'turbine') - .2, mid(2) + 1.7, 150); label('TURBINE BLADE', 'white', onB(0, 2.6, .2), mid(2) + 1.9, Wt(2, 'nickel') - .35, 90); badge('NICKEL ALLOY', Wt(2, 'nickel') - .1, Wt(2, 'melts') - .1, 110);
badge('IT SHOULD<br>DRIP LIKE WAX', Wt(3, 'drip') - .2, Wt(3, 'Heres') - .2, 100); badge('FOUR TRICKS', Wt(3, 'why') - .15, nx(Wt(3, 'Heres')), 130);
badge('<span class="st">TRICK 1</span>HOLLOW<br>INSIDE', Wt(4, 'Trick'), nx(mid(4)), 130); label('COOLER AIR, STOLEN HERE', 'blue', onE(-.35, .8, .4), Wt(4, 'stolen') - .1, nx(Wt(4, 'Cooler')), 130); badge('TINY<br>TUNNELS', Wt(4, 'tiny') - .1, nx(Wt(4, 'rushes')), 124);
badge('STILL HUNDREDS<br>OF DEGREES', Wt(5, 'still') - .1, nx(mid(5)), 96); badge('A COLD<br>SHOWER', Wt(5, 'cold') - .15, nx(Wt(5, 'But')), 130);
badge('<span class="st">TRICK 2</span>TINY HOLES', Wt(6, 'Trick'), nx(mid(6)), 124); badge('ROWS OF<br>HOLES', Wt(6, 'rows') - .1, nx(Wt(6, 'escapes')), 116); label('BLANKET OF COOL AIR', 'blue', onB(-.45, 2.5, .3), Wt(6, 'thin') - .1, nx(Wt(6, 'The', 2)), 120);
badge('<span class="st">TRICK 3</span>CERAMIC COAT', Wt(7, 'Trick'), nx(mid(7)), 112); label('THINNER THAN A COIN', '', v => v.copy(coin.position).setY(3.19), Wt(7, 'thinner') + .1, nx(Wt(7, 'thinner')), 120); badge('<b>150 °C+</b><small>KEPT OUT BY THE COAT</small>', Wt(7, 'hundred') - .1, nx(Wt(7, 'It')), 150);
badge('<span class="st">TRICK 4</span>THE STRANGEST', Wt(8, 'Trick'), nx(mid(8)), 108); label('METAL GRAINS', 'white', at(.1, 2.9, .55), Wt(8, 'grains') - .4, nx(Wt(8, 'Normal')), 160); badge('IT TEARS<br>BETWEEN THEM', Wt(8, 'tears') - .15, nx(Wt(8, 'slowly')), 100);
badge('GROWN AS ONE<br>CRYSTAL', Wt(9, 'one') - .15, Wt(9, 'No') - .2, 112); badge('NO GRAINS', Wt(9, 'No') - .05, Wt(9, 'No', 1) - .05, 124); badge('NO GAPS', Wt(9, 'No', 1) - .02, Wt(9, 'Nowhere') - .08, 136); badge('NOWHERE<br>TO TEAR', Wt(9, 'Nowhere') - .05, nx(Wt(9, 'No')), 124);
badge('THOUSANDS OF<br>TURNS A MINUTE', Wt(10, 'thousands') - .1, nx(mid(10)), 96); badge('THE METAL NEVER<br>BEATS THE HEAT', Wt(11, 'metal') - .1, nx(mid(11)), 92); badge('IT NEVER LETS<br>THE HEAT IN', Wt(11, 'never', 1) - .1, END + 1, 104);
// gauge: [from, to, value function, title, mark]
const gEl = document.createElement('div'); gEl.style.cssText = 'position:absolute;right:54px;top:520px;width:250px;height:560px;display:none'; gEl.innerHTML = '<canvas width="250" height="560"></canvas>'; ui.appendChild(gEl); const gx = gEl.firstChild.getContext('2d'), GA = [[Wt(1, 'over') - .5, mid(2) - .05, t => lerp(300, 1600, ramp(t, Wt(1, 'over') - .3, Wt(1, 'hundred') + .1)), 'FIRE', 0], [Wt(2, 'melts') - .3, mid(3) - .05, t => lerp(300, 1300, ramp(t, Wt(2, 'melts') - .2, Wt(2, 'thirteen') + .4)), 'MELTS AT', 1], [mid(3) + .1, Wt(3, 'Heres') - .2, () => 1600, 'FIRE', 1]];
const gauge = t => { const g = GA.find(q => t > q[0] && t < q[1]); gEl.style.display = g ? 'block' : 'none'; if (!g) return; const v = g[2](t), h = v / 2000 * 380, c = gx; c.clearRect(0, 0, 250, 560); c.fillStyle = 'rgba(10,12,18,.78)'; c.beginPath(); c.roundRect(0, 0, 250, 560, 34); c.fill(); c.fillStyle = '#2a303c'; c.beginPath(); c.roundRect(34, 34, 62, 400, 31); c.fill(); const q = c.createLinearGradient(0, 434, 0, 34); q.addColorStop(0, '#2f9bff'); q.addColorStop(.45, '#ffd23f'); q.addColorStop(1, '#ff2a12'); c.save(); c.beginPath(); c.roundRect(34, 34, 62, 400, 31); c.clip(); c.fillStyle = q; c.fillRect(34, 434 - h - 20, 62, h + 20); c.restore(); c.fillStyle = '#fff'; c.font = '900 26px M'; for (const k of [500, 1000, 1500]) { const y = 414 - k / 2000 * 380; c.fillRect(106, y - 2, 18, 4); c.fillText(k.toLocaleString('en'), 132, y + 9); } if (g[4]) { const y = 414 - 1300 / 2000 * 380; c.fillStyle = '#ffd23f'; c.fillRect(24, y - 3, 86, 6); c.font = '900 24px M'; c.fillText('METAL', 116, y + 2); c.fillText('MELTS', 116, y + 27); } c.textAlign = 'center'; c.fillStyle = '#cfd6e2'; c.font = '900 26px M'; c.fillText(g[3], 125, 478); c.fillStyle = '#fff'; c.font = '900 46px M'; c.fillText(`${(Math.round(v / 10) * 10).toLocaleString('en')} °C`, 125, 530); c.textAlign = 'left'; gEl.style.transform = `scale(${pop(clamp((t - g[0]) / .3))})`; };
const fade = document.getElementById('fade'), v = V3();
window.renderAt = t => {
  let i = SH.length - 1; while (i > 0 && SH[i].t > t) i--; const s = SH[i], e = SH[i + 1]?.t ?? END, u = t - s.t, k = clamp(u / (e - s.t)), q = lerp(k, smooth(k), .55);
  T.set(s.set); eng.g.visible = GR.g.visible = LA.g.visible = T.stand.visible = coin.visible = cy.m.visible = false; eng.g.position.set(0, 3, 0); B.reset(); B2.reset(); drops.forEach(d => { d.visible = false; }); key.intensity = 0; T.sun.intensity = 0; T.sky.t.value = t; T.coil.visible = true; T.ped.visible = true; T.crys.vis(0); 
  s.f(t, u, k); B.up(t); B2.up(t); T.up.forEach(f => f(t)); const o = s.a.map((a, j) => lerp(a, s.b[j], q)); if (s.set === 'sky') { o[2] += SZ; o[5] += SZ; }
  const d = Math.hypot(o[0] - o[3], o[1] - o[4], o[2] - o[5]); cam.fov = s.fov * (1 + (u < .3 && i ? .05 * (1 - smooth(u / .3)) : 0)); cam.position.set(o[0] + sin(t * .9) * .003 * d, o[1] + sin(t * 1.3) * .003 * d, o[2]); cam.lookAt(o[3], o[4], o[5]); cam.updateProjectionMatrix(); T.dome.position.copy(cam.position); scene.updateMatrixWorld();
  r.toneMappingExposure = { sky: .95, hangar: .8, fire: .82, foundry: 1.05 }[s.set]; bloom.strength = { sky: .28, hangar: .2, fire: .3, foundry: .3 }[s.set]; comp.render();
  for (const l of LB) { const o = t > l.t0 && t < l.t1; l.e.style.display = o ? '' : 'none'; if (!o) continue; l.pos(v).project(cam); const x = clamp((v.x + 1) / 2 * W, 60, W - 60), y = (1 - v.y) / 2 * H, w = l.e.offsetWidth, h = l.e.offsetHeight, lx = clamp(x, w / 2 + 40, W - w / 2 - 40), a = pop(clamp((t - l.t0) / .28)) * smooth((l.t1 - t) / .12); l.e.style.left = lx - w / 2 + 'px'; l.e.style.top = Math.max(BG.some(b => t > b.t0 && t < b.t1) ? 520 : 190, y - l.h - h) + 'px'; for (const p of [l.e.children[1], l.e.children[2]]) p.style.left = w / 2 + x - lx + 'px'; l.e.style.transform = `scale(${a})`; }
  for (const b of BG) { const o = t > b.t0 && t < b.t1; b.e.style.display = o ? '' : 'none'; if (o) b.e.style.transform = `translateX(-50%) scale(${pop(clamp((t - b.t0) / .3)) * smooth((b.t1 - t) / .1)})`; }
  gauge(t); fade.style.opacity = t > END - .5 ? smooth((t - END + .5) / .5) : 0;
};
window.SHOTS = SH.map(s => [s.t, s.set]); window.CUTS = window.SHOTS; window.EV = Object.entries({ hiss: Wt(4, 'rushes'), ignite: Wt(1, 'burns'), drip: Wt(3, 'drip'), rewind: Wt(3, 'Heres'), t1: Wt(4, 'Trick'), t2: Wt(6, 'Trick'), t3: Wt(7, 'Trick'), t4: Wt(8, 'Trick'), jets: Wt(6, 'escapes'), coin: Wt(7, 'coin'), tear: Wt(8, 'tears'), chime: Wt(9, 'crystal'), spin: L(10), end: Wt(11, 'heat', 1) }).map(([k, a]) => [a, k]); window.END = END; window.ready = true; console.log('end', END.toFixed(2), 'frames', Math.ceil(END * 30));
