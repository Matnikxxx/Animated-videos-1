// Runner for the "what if" videos without narration. shots: { d seconds, p plate, sp space function, a/b camera drift, cap [[from, text]], c counter, fx, sfx }
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { plate, motes } from './plate.js';
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), smooth = x => { x = clamp(x); return x * x * (3 - 2 * x); }, lerp = (a, b, k) => a + (b - a) * k, ramp = (t, a, b) => smooth((t - a) / (b - a)), fmt = n => Math.round(n).toLocaleString('en-US');
export const W = 1080, H = 1920, renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true }); renderer.setSize(W, H);
export const space = new THREE.Scene(), cam = new THREE.PerspectiveCamera(36, W / H, .01, 900), sunL = new THREE.DirectionalLight('#fff4e2', 3.4); space.add(sunL, new THREE.AmbientLight('#4a5a80', .12));
export async function run({ title, end, shots, music }) {
  document.body.insertAdjacentHTML('beforeend', `<div id="ui"><div id="vig"></div><div id="title" class="sh"></div><div id="counter" class="sh"><div class="lab"></div><div class="num"></div><div class="sub"></div></div><div id="cap" class="sh"></div><div id="flash"></div><div id="dark"></div><div id="end"><div class="t"></div><div class="f"></div></div></div>`); document.body.prepend(renderer.domElement);
  const $ = q => document.querySelector(q); $('#title').textContent = title; $('#end .t').textContent = end[0]; $('#end .f').innerHTML = end[1]; await document.fonts.load('600 60px G'); await document.fonts.load('italic 600 60px G');
  const ps = new THREE.Scene(), pc = new THREE.PerspectiveCamera(53.13, W / H, .1, 60), PL = {}, MO = {}; for (const s of shots) { if (s.p && !PL[s.p]) { PL[s.p] = await plate(s.p).catch(() => { console.log('missing plate', s.p); return null; }); if (PL[s.p]) ps.add(PL[s.p]); } if (s.m && !MO[s.m[0]]) { MO[s.m[0]] = motes(s.m[0] === 'rain' ? 700 : 420, s.m[0]); ps.add(MO[s.m[0]]); } }
  const comp = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: +(new URLSearchParams(location.search).get('aa') ?? 4) })), rp = new RenderPass(ps, pc), bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), .2, .6, 1); comp.addPass(rp); comp.addPass(bloom); comp.addPass(new OutputPass());
  let T = 0; for (const s of shots) { s.t = T; T += s.d; } const E0 = T, END = T + 4.2, $l = $('#counter .lab'), $n = $('#counter .num'), $s = $('#counter .sub');
  window.renderAt = t => {
    let i = shots.length - 1; while (i > 0 && shots[i].t > t) i--; const s = shots[i], u = t - s.t, k = clamp(u / s.d), sh = typeof s.shake === 'function' ? s.shake(u) : s.shake || 0, jx = sh * (Math.sin(t * 47) + .6 * Math.sin(t * 83 + 1)), jy = sh * (Math.sin(t * 53 + 2) + .6 * Math.sin(t * 71)), e = lerp(k, smooth(k), .5);
    if (s.p) { rp.scene = ps; rp.camera = pc; renderer.toneMapping = THREE.NoToneMapping; for (const n in PL) if (PL[n]) PL[n].visible = n === s.p; for (const n in MO) MO[n].visible = !!s.m && s.m[0] === n; const q = PL[s.p], a = s.a || [-.35, .1, 0], b = s.b || [.35, -.05, 1.5]; if (q) { q.u.t.value = t; q.u.wind.value = s.wind || 0; q.u.water.value = s.water || 0; q.u.amt.value = s.amt ?? .5; q.u.dim.value = (typeof s.dim === 'function' ? s.dim(u) : s.dim ?? 1); q.u.sat.value = s.sat ?? 1.06; } if (s.m) { const m = MO[s.m[0]]; m.u.t.value = t * (s.m[2] || 1); m.u.k.value = s.m[1]; }
      pc.position.set(lerp(a[0], b[0], e) + jx * .05, lerp(a[1], b[1], e) + jy * .05, -lerp(a[2], b[2], e)); pc.rotation.set(0, 0, jx * .004); bloom.strength = s.bloom ?? .12; bloom.threshold = .9; }
    else { rp.scene = space; rp.camera = cam; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.1; bloom.strength = s.bloom ?? .45; bloom.threshold = 1; s.sp(u, k, e, t); cam.position.x += jx * .012; cam.position.y += jy * .012; }
    comp.render();
    $('#title').style.opacity = ramp(t, .1, .5) * (1 - ramp(t, 3.7, 4.2)); const c = s.c && s.c(u, k); $('#counter').style.opacity = c && t > 4.2 ? ramp(u, 0, .25) : 0; if (c) { $l.innerHTML = c[0]; $n.innerHTML = c[1]; $s.innerHTML = c[2] || ''; }
    let cp = null; (s.cap || []).forEach(([a, x], j) => { const b = s.cap[j + 1]?.[0] ?? s.d; if (u >= a && u < b) cp = [x, ramp(u, a, a + .25) * (1 - ramp(u, b - .18, b))]; }); $('#cap').style.opacity = cp ? cp[1] : 0; if (cp) $('#cap').innerHTML = cp[0];
    $('#flash').style.opacity = s.flash !== undefined && u >= s.flash ? .9 * (1 - clamp((u - s.flash) / .5)) : 0; const nd = s.d - u; $('#dark').style.opacity = Math.max(i ? 1 - clamp(u / .16) : 1 - clamp(t / .3), 1 - clamp(nd / .12)) * .75; $('#end').style.opacity = ramp(t, E0 - .1, E0 + .5) * (1 - ramp(t, END - .4, END));
  };
  window.CUTS = shots.map(s => [s.t, s.p || 'space', s.d]); window.EV = shots.flatMap(s => (s.sfx || []).map(([a, n, g = 1, d = s.d - a]) => [s.t + a, n, g, d])); window.MUSIC = music.map(([i, m]) => [shots[i].t, m]); window.END = END; window.ready = true; console.log('frames', Math.ceil(END * 30), 'end', END.toFixed(2));
}
