// Shared plumbing for the drawn long-form films: word cues, shot list, captions tags, photos, transitions, render loop. Each film brings its own world, props and colours.
import * as K from '../raphinha-season/ink.js';
const { W, H, g, INK, RED, clamp, lerp, out, io, pop, at, al, clip, box, T, tw } = K;
export const TM = await (await fetch('timing.json')).json();
const nz = s => s.toLowerCase().normalize('NFD').replace(/[^a-z0-9]/g, '');
export const Wt = (l, w) => { const [a, k] = String(w).split('#'), L = TM.words.filter(x => x.line === l), e = L.filter(x => nz(x.w) === nz(a)), h = e.length ? e : L.filter(x => nz(x.w).startsWith(nz(a))); if (!h[+(k || 0)]) throw new Error(`no word ${w} in line ${l}`); return h[+(k || 0)].s; };
const SH = [], EV = [];
export const sh = (l, w, f, o = {}) => SH.push({ l, t: w ? Wt(l, w) - .12 : l ? TM.lines[l].s - .14 : 0, f, ...o });
export const ev = (l, ...a) => { for (let i = 0; i < a.length; i += 2) { const [w, d] = Array.isArray(a[i]) ? a[i] : [a[i], 0]; EV.push([(w ? Wt(l, w) : TM.lines[l].s) + d, a[i + 1]]); } };
export const evs = (l, w, k, n, gap, d = 0) => { for (let i = 0; i < n; i++) EV.push([(w ? Wt(l, w) : TM.lines[l].s) + d + i * gap, k]); };
export const flag = (s, x, y, px, u, { bg = INK, col = '#fff', r = -.02, a = 'center' } = {}) => { if (u <= 0) return; const w = tw(s, px) + px * .8, X = a === 'center' ? x - w / 2 : a === 'right' ? x - w : x; at(X + w / 2, y, 1, r, () => clip(() => g.rect(-w / 2 - 20, -px, (w + 40) * out(u / .3), px * 2.2), () => { box(-w / 2, -px * .72, w, px * 1.4, px * .16, bg, { lw: 6 }); T(s, 0, px * .36, px, col, { a: 'center' }); })); };
export const stamp = (s, x, y, px, u, { col = RED, r = -.12, bg = 'rgba(255,250,238,.94)' } = {}) => { if (u <= 0) return; at(x, y, lerp(2.3, 1, out(u / .18)), r, () => al(u / .08, () => { const w = tw(s, px) + px * .7; box(-w / 2, -px * .78, w, px * 1.5, px * .16, bg, { col, lw: px * .1 }); T(s, 0, px * .36, px, col, { a: 'center' }); })); };
export const photo = (k, u, d, { x = 0, y = 0, z0 = 1.03, z1 = 1.12, dim = 0, tint = '10,10,28' } = {}) => { const i = K.IM[k], z = lerp(z0, z1, u / d) * Math.max(W / i.width, H / i.height), w = i.width * z, h = i.height * z, f = u / d - .5; g.drawImage(i, (W - w) / 2 + x * f * 90, (H - h) / 2 + y * f * 90, w, h); if (dim) { g.fillStyle = `rgba(${tint},${dim})`; g.fillRect(-W, -H, W * 3, H * 3); } };
export const glow = (x, y, r, c, a = 1) => { g.save(); g.globalAlpha *= a; const G = g.createRadialGradient(x, y, 0, x, y, r); G.addColorStop(0, c); G.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = G; g.fillRect(x - r, y - r, r * 2, r * 2); g.restore(); };
const buf = {}; export const once = (k, f, w = W, h = H) => { if (!buf[k]) { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); buf[k] = c; } return buf[k]; }; // paint a texture once, reuse it every frame
export async function start({ pics, big, door }) { // pics {id: url}, big = lines that open a chapter, door(p, w) draws the chapter wipe (p 0..1, covers everything at .5)
  await Promise.all([...Object.entries(pics).map(a => K.load(...a).catch(e => { console.log(e.message); K.IM[a[0]] = once('blank', q => { q.fillStyle = '#556'; q.fillRect(0, 0, W, H); }); })), ...['900 90px Jost', '700 90px Jost', '500 90px Jost', '90px Hand', '90px Marker'].map(f => document.fonts.load(f, 'Aéàøñß’–£€'))]);
  SH.sort((a, b) => a.t - b.t); EV.sort((a, b) => a[0] - b[0]); window.EV = EV; window.END = TM.duration + 1.8;
  SH.forEach((s, i) => { s.e = i + 1 < SH.length ? SH[i + 1].t : window.END; if (s.e - s.t < 1.2 || s.e - s.t > 8) console.log('shot length', i, s.l, (s.e - s.t).toFixed(1)); });
  const BIG = new Set(big.map(l => SH.find(s => s.l === l))); window.CUTS = SH.map(s => [s.t, s.wipe ? 'wipe' : s.cut || 'cut', s.l]);
  window.renderAt = t => { let i = SH.findIndex(s => t < s.e); if (i < 0) i = SH.length - 1; const s = SH[i], u = t - s.t, d = s.e - s.t, q = w => t - Wt(s.l, w); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.filter = 'none';
    const z = 1 + .02 * u / d + (s.wipe ? 0 : .02 * (1 - out(u / .5))); g.save(); g.translate(W / 2, H / 2); g.scale(z, z); g.translate(-W / 2, -H / 2); s.f(u, d, q); g.restore();
    const n = SH[i + 1], late = n && n.wipe && s.e - t < .45, w = late ? n : s.wipe && u < .45 ? s : null; if (!w) return;
    if (BIG.has(w)) { g.save(); door(late ? .5 - (s.e - t) / .9 : .5 + u / .9, w); g.restore(); }
    else if (late) { const k = 1 - io((s.e - t) / .45), side = SH.indexOf(w) % 4, x = [1, 0, -1, 0][side] * (1 - k) * W, y = [0, 1, 0, -1][side] * (1 - k) * H; g.save(); g.fillStyle = `rgba(0,0,0,${.45 * k})`; g.fillRect(0, 0, W, H); g.translate(x, y); g.beginPath(); g.rect(0, 0, W, H); g.clip(); w.f(0, w.e - w.t, v => w.t - Wt(w.l, v)); g.restore(); } };
  window.ready = true; }
