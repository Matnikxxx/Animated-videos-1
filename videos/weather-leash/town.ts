// The leash town: one street with shops, a square with a fountain, church and town hall, a river with an old bridge,
// and hills around it. `origin` moves any spot of the town to (0,0,0), because actors always stand at y = 0.
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { rng, hash01 } from "@engine/core/rng";
import { sets } from "@engine/sets";

type P = Record<string, any>;
const tex = new Map<string, THREE.CanvasTexture>();
const paint = (key: string, w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, rep?: [number, number]) => {
  const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d")!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); }
  void key; return t;
};
const std = (color: string, o: THREE.MeshStandardMaterialParameters = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.85, ...o });
export const box = (g: THREE.Object3D, w: number, h: number, d: number, m: THREE.Material | THREE.Material[], x = 0, y = 0, z = 0, ry = 0) => {
  const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.rotation.y = ry; b.castShadow = b.receiveShadow = true; g.add(b); return b;
};
export const cyl = (g: THREE.Object3D, r0: number, r1: number, h: number, m: THREE.Material, x = 0, y = 0, z = 0, seg = 16) => {
  const b = new THREE.Mesh(new THREE.CylinderGeometry(r0, r1, h, seg), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; g.add(b); return b;
};
const speck = (g: CanvasRenderingContext2D, w: number, h: number, n: number, a: number, r: () => number) => {
  for (let i = 0; i < n; i++) { g.fillStyle = r() < 0.5 ? `rgba(0,0,0,${a * r()})` : `rgba(255,255,255,${a * r()})`; const s = 1 + r() * 4; g.fillRect(r() * w, r() * h, s, s); }
};
const gableGeo = (() => { const s = new THREE.Shape(); s.moveTo(-0.5, 0); s.lineTo(0.5, 0); s.lineTo(0, 1); s.closePath(); return new THREE.ExtrudeGeometry(s, { depth: 1, bevelEnabled: false }).translate(0, 0, -0.5); })();

const WALLS = ["#f4b9a0", "#f6d98a", "#a9d8d2", "#e99fb0", "#b9d597", "#f3efe2", "#a8c2ee", "#e8a86c", "#cdb2e6", "#f0c7cf"];
const ROOFS = ["#c2553f", "#3f7fa3", "#8a4b8f", "#b9643a", "#4d8f72", "#cf4f55"];
const SIGNS = [["BAKERY", "#ffce4a", "#5b2b1c"], ["KITES", "#4ec3e0", "#16324a"], ["HATS", "#57b26a", "#12341f"], ["TEA", "#f08fae", "#4a1630"], ["LEASHES", "#ff9d4a", "#40200c"], ["MAPS", "#cdb4f2", "#2d1b52"], ["BOOTS", "#f25f5c", "#3f0d12"], ["CLOCKS", "#e8e0c4", "#33301f"], ["PIES", "#b9e07a", "#2b3d12"], ["LAMPS", "#ffd98a", "#4a3210"]];

/** a painted house front: plaster, windows with frames and shutters, a door or a shop window below */
const front = (i: number, lit: number, dead: boolean) => paint("f" + i + lit, 768, 768, (g) => {
  const r = rng(900 + i * 31), W = 768, wall = WALLS[i % WALLS.length], sh = ["#3f6f8f", "#8f3f4a", "#4a7a4f", "#7a4f8f", "#c06a2f"][i % 5];
  g.fillStyle = wall; g.fillRect(0, 0, W, W); speck(g, W, W, 2600, 0.07, r);
  const v = g.createLinearGradient(0, 0, 0, W); v.addColorStop(0, "rgba(255,255,255,.14)"); v.addColorStop(1, "rgba(60,20,30,.2)"); g.fillStyle = v; g.fillRect(0, 0, W, W);
  g.fillStyle = "rgba(255,255,255,.55)"; g.fillRect(0, 470, W, 16); g.fillStyle = "rgba(0,0,0,.18)"; g.fillRect(0, 486, W, 6);
  for (let a = 0; a < 3; a++) for (let b = 0; b < 2; b++) {
    const x = 90 + a * 232, y = 50 + b * 215, on = r() < lit;
    g.fillStyle = "rgba(0,0,0,.25)"; g.fillRect(x - 12, y - 6, 136, 164);
    g.fillStyle = "#fbf6ea"; g.fillRect(x - 8, y - 8, 128, 156);
    const w = g.createLinearGradient(x, y, x + 60, y + 140); if (on) { w.addColorStop(0, "#fff0b0"); w.addColorStop(1, "#ffb648"); } else { w.addColorStop(0, dead ? "#2c3650" : "#bfe2f4"); w.addColorStop(1, dead ? "#141a2c" : "#5d8fb4"); }
    g.fillStyle = w; g.fillRect(x + 4, y + 4, 104, 132);
    if (on) { g.fillStyle = "rgba(120,40,20,.5)"; g.fillRect(x + 4, y + 4, 22, 132); g.fillRect(x + 86, y + 4, 22, 132); }
    g.fillStyle = "#fbf6ea"; g.fillRect(x + 52, y, 8, 140); g.fillRect(x, y + 62, 112, 8);
    g.fillStyle = sh; g.fillRect(x - 46, y - 4, 34, 148); g.fillRect(x + 124, y - 4, 34, 148);
    g.fillStyle = "rgba(0,0,0,.22)"; for (let k = 0; k < 9; k++) { g.fillRect(x - 42, y + 4 + k * 16, 26, 4); g.fillRect(x + 128, y + 4 + k * 16, 26, 4); }
  }
  // ground floor: big shop window and a door
  const on = lit > 0.05; const s = g.createLinearGradient(0, 520, 0, 740);
  s.addColorStop(0, on ? "#ffe9a8" : dead ? "#222b42" : "#9fd0e6"); s.addColorStop(1, on ? "#ff9f45" : dead ? "#0f1424" : "#47748f");
  g.fillStyle = "#4a2f22"; g.fillRect(60, 508, 420, 226); g.fillStyle = s; g.fillRect(76, 524, 388, 194);
  for (let k = 0; k < 9; k++) { g.fillStyle = ["#d9793b", "#e8c25a", "#7ab05a", "#c94f5a", "#5a8fc9"][Math.floor(r() * 5)]; const hh = 30 + r() * 46; g.fillRect(88 + k * 41, 716 - hh, 32, hh); }
  g.fillStyle = "#4a2f22"; g.fillRect(264, 520, 10, 200);
  g.fillStyle = sh; g.fillRect(540, 520, 150, 248); g.fillStyle = "rgba(0,0,0,.25)"; g.fillRect(556, 640, 118, 110); g.fillStyle = on ? "#ffd27a" : "#8fb8cf"; g.fillRect(562, 540, 106, 80); g.fillStyle = "#ffd76a"; g.fillRect(664, 650, 12, 12);
});
const awningTex = (c: string) => paint("a" + c, 128, 32, (g) => { for (let k = 0; k < 8; k++) { g.fillStyle = k % 2 ? "#fff8ec" : c; g.fillRect(k * 16, 0, 16, 32); } });
export const signTex = (t: string, bg: string, fg: string, w = 512, h = 128) => paint("s" + t, w, h, (g) => {
  g.fillStyle = fg; g.fillRect(0, 0, w, h); g.fillStyle = bg; g.fillRect(8, 8, w - 16, h - 16);
  g.fillStyle = fg; let s = h * 0.7; g.font = `900 ${s}px CaptionFont, sans-serif`; while (g.measureText(t).width > w - 60) g.font = `900 ${(s -= 2)}px CaptionFont, sans-serif`;
  g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(t, w / 2, h / 2 + 4);
});
const cobble = (rep: number, a = "#d9b48e", b = "#a97f63", gap = "#6d5040") => paint("c", 1024, 1024, (g) => {
  const r = rng(5), A = new THREE.Color(a), B = new THREE.Color(b), C = new THREE.Color(), h = 64;
  g.fillStyle = gap; g.fillRect(0, 0, 1024, 1024);
  for (let y = 0; y < 16; y++) { let x = -r() * 60; while (x < 1024) { const w = 56 + r() * 50; C.copy(B).lerp(A, r());
    for (const ox of [0, x + w > 1024 ? -1024 : 0]) { g.fillStyle = "#" + C.getHexString(); g.beginPath(); (g as any).roundRect(x + ox + 3, y * h + 3, w - 6, h - 6, 16); g.fill(); g.fillStyle = "rgba(255,255,255,.18)"; g.beginPath(); (g as any).roundRect(x + ox + 8, y * h + 7, w - 18, 12, 6); g.fill(); g.fillStyle = "rgba(40,15,10,.2)"; g.fillRect(x + ox + 10, y * h + h - 14, w - 20, 7); }
    x += w; } }
}, [rep, rep]);

const FOL = () => new THREE.IcosahedronGeometry(1, 1);
/** many trees in two draw calls */
const forest = (g: THREE.Group, spots: [number, number, number, number][], cols: string[], seed: number) => {
  const r = rng(seed), blobs = 4, geo = FOL(), f = new THREE.InstancedMesh(geo, std("#ffffff", { flatShading: true }), spots.length * blobs), t = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.35, 0.55, 1, 6).translate(0, 0.5, 0), std("#6d4630"), spots.length);
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), c = new THREE.Color();
  spots.forEach(([x, y, z, s], i) => {
    t.setMatrixAt(i, M.compose(new THREE.Vector3(x, y, z), q, new THREE.Vector3(s, s * 5, s)));
    const col = cols[Math.floor(r() * cols.length)];
    for (let k = 0; k < blobs; k++) { const a = r() * 6.28, d = k ? s * 1.5 : 0, R = s * (k ? 1.7 + r() * 0.6 : 2.6);
      f.setMatrixAt(i * blobs + k, M.compose(new THREE.Vector3(x + Math.cos(a) * d, y + s * (k ? 5 + r() * 1.6 : 6.6), z + Math.sin(a) * d), q, new THREE.Vector3(R, R * 0.85, R)));
      f.setColorAt(i * blobs + k, c.set(col).multiplyScalar(0.85 + r() * 0.35)); }
  });
  for (const m of [f, t]) { m.castShadow = m.receiveShadow = true; m.frustumCulled = false; g.add(m); }
};

export const CHURCH = [0, -222], HALL = [-52, -165], BRIDGE = [130, -60], DECK = 46;

sets.add("leashTown", (scene, p0, seed) => {
  const p: P = { origin: [0, 0, 0], lit: 0.12, lamps: 0, roofs: true, blow: null, snow: false, bunting: false, dead: false, far: true, stalls: true, autumn: false, ...p0 };
  void seed;
  const g = new THREE.Group(); g.position.set(-p.origin[0], -p.origin[1], -p.origin[2]); scene.add(g);
  const r = rng(77), fx: { update: (f: number) => void }[] = [];
  const night = p.lamps > 0, wood = std("#7a4c30"), dark = std("#2b2a33", { roughness: 0.6 }), white = std("#f5efe2");
  const green = p.snow ? "#e9eff8" : "#7fbf5a";
  // ground
  const grass = new THREE.Mesh(new THREE.CircleGeometry(1500, 48), std(green)); grass.rotation.x = -Math.PI / 2; grass.position.y = -0.12; grass.receiveShadow = true; g.add(grass);
  const cob = p.snow ? ["#eef2f8", "#cfd8e6", "#a8b2c4"] : ["#dcb893", "#b48b6e", "#765746"];
  const st = std("#ffffff", { map: cobble(1, cob[0], cob[1], cob[2]) }), road = new THREE.Mesh(new THREE.PlaneGeometry(22, 190), st);
  st.map!.repeat.set(1.6, 14); road.rotation.x = -Math.PI / 2; road.position.set(0, 0, -40); road.receiveShadow = true; g.add(road);
  const sq = std("#ffffff", { map: cobble(1, cob[0], cob[1], cob[2]) }); sq.map!.repeat.set(8, 6); const plaza = new THREE.Mesh(new THREE.PlaneGeometry(116, 84), sq); plaza.rotation.x = -Math.PI / 2; plaza.position.set(0, 0.01, -172); plaza.receiveShadow = true; g.add(plaza);
  const pav = std(p.snow ? "#f3f6fb" : "#c9b9ae"); for (const s of [-1, 1]) box(g, 5.4, 0.5, 178, pav, s * 13.4, 0.25, -41);

  // houses
  const house = (i: number, x: number, z: number, ry: number, w: number, h: number) => {
    const H = new THREE.Group(); H.position.set(x, 0, z); H.rotation.y = ry; g.add(H);
    const f = front(i, p.lit, p.dead || night), side = std(WALLS[i % WALLS.length]);
    const fm = std("#ffffff", { map: f, emissive: new THREE.Color("#ffffff"), emissiveMap: f, emissiveIntensity: p.lit > 0.2 && night ? 0.32 : 0.02 });
    box(H, w, h, 14, [side, side, side, side, fm, side], 0, h / 2, -7);
    // depth: sills with flowers, cornice, awning, hanging sign
    box(H, w + 0.7, 0.7, 0.9, white, 0, h * 0.385, 0.2); box(H, w + 1, 0.8, 1.2, white, 0, h - 0.3, 0.1);
    for (let a = 0; a < 3; a++) for (let b = 0; b < 2; b++) { const X = (-0.5 + (146 + a * 232) / 768) * w, Y = h * (1 - (200 + b * 215) / 768); box(H, w * 0.17, 0.45, 0.7, wood, X, Y, 0.35); if (!p.dead) for (let k = 0; k < 4; k++) { const fl = new THREE.Mesh(new THREE.IcosahedronGeometry(0.34, 0), std(p.snow ? "#ffffff" : ["#ff5d6c", "#ffd23f", "#ff8fc2", "#ffffff"][(a + k + i) % 4])); fl.position.set(X - w * 0.06 + k * w * 0.04, Y + 0.45, 0.45); H.add(fl); } }
    const sg = SIGNS[i % SIGNS.length], aw = new THREE.Mesh(new THREE.BoxGeometry(w * 0.62, 0.25, 3.4), std("#ffffff", { map: awningTex(sg[1]) })); aw.position.set(-w * 0.13, h * 0.345, 1.7); aw.rotation.x = 0.35; aw.castShadow = true; H.add(aw);
    const sb = std("#ffffff", { map: signTex(sg[0], sg[1], sg[2]) }); box(H, w * 0.55, w * 0.115, 0.35, [dark, dark, dark, dark, sb, dark], -w * 0.13, h * 0.44, 0.45);
    // roof: its own group so that the wind can take it
    const R = new THREE.Group(); R.position.set(0, h, -7); H.add(R);
    const rc = ROOFS[(i * 5 + 1) % ROOFS.length], rm = std(p.snow ? "#f7fafe" : rc); const rf = new THREE.Mesh(gableGeo, rm); rf.scale.set(w + 2, 6.5, 15.6); rf.castShadow = true; rf.receiveShadow = true; R.add(rf);
    if (!p.snow) for (let k = 1; k < 5; k++) for (const s of [-1, 1]) { const b = box(R, Math.hypot(w / 2 + 1, 6.5) * 0.19, 0.24, 15.8, std(new THREE.Color(rc).multiplyScalar(k % 2 ? 0.82 : 1.12).getStyle()), s * (w / 2 + 1) * (1 - k / 5 + 0.02), 6.5 * (k / 5) + 0.05, 0); b.rotation.z = -s * Math.atan2(6.5, w / 2 + 1); }
    box(R, 1.7, 4.6, 1.7, std("#a4584a"), w * 0.26, 5, -2); box(R, 2.1, 0.5, 2.1, white, w * 0.26, 7.4, -2);
    if (!p.roofs) { R.visible = false; box(H, w - 1.6, 0.2, 12.4, std("#5a4238"), 0, h - 2.4, -7); for (let k = 0; k < 4; k++) box(H, 0.6, 0.6, 14, wood, -w / 2 + 2 + k * (w - 4) / 3, h + 0.2, -7); box(H, 3, 2, 2, std("#d9b26a"), -2, h - 1.4, -6); }
    if (p.blow !== null) { const k = hash01(i, 3), y0 = h; box(H, w - 1.6, 0.2, 12.4, std("#5a4238"), 0, h - 0.6, -7);
      fx.push({ update: (t) => { const u = Math.max(0, t - p.blow - k * 14 - Math.abs(z) * 0.06); R.position.set((k - 0.5) * u * 0.8, y0 + u * 0.55 + u * u * 0.012, -7 - u * 0.5); R.rotation.set(u * 0.05 * (k + 0.4), u * 0.04, u * 0.07 * (k - 0.4)); } }); }
  };
  const N = 10; for (let i = 0; i < N; i++) { const z = 34 - i * 17.2; house(i * 2, -16, z, Math.PI / 2, 16.4, 17 + hash01(i, 1) * 5); house(i * 2 + 7, 16, z, -Math.PI / 2, 16.4, 16.5 + hash01(i, 2) * 6); }
  for (const [i, x, z, ry] of [[3, 58, -150, -Math.PI / 2], [5, 58, -168, -Math.PI / 2], [8, 58, -186, -Math.PI / 2], [1, -38, -215, 0], [6, 38, -215, 0], [2, -30, -128.5, Math.PI], [9, 30, -128.5, Math.PI]] as const) house(i, x, z, ry, 17, 18 + (i % 3) * 2);

  // town hall with steps and columns
  { const T = new THREE.Group(); T.position.set(HALL[0] - 4, 0, HALL[1]); T.rotation.y = Math.PI / 2; g.add(T); const cr = std("#f4e6c8"); box(T, 38, 22, 18, cr, 0, 13, -10); for (let k = 0; k < 4; k++) box(T, 40 - k * 2, 1, 10 - k * 2, white, 0, 0.5 + k, 3 - k); for (let k = 0; k < 6; k++) cyl(T, 1, 1.15, 15, white, -15 + k * 6, 11, 1.2, 14); box(T, 40, 2, 5, white, 0, 19.4, 0); const pd = new THREE.Mesh(gableGeo, cr); pd.scale.set(40, 7, 5); pd.position.set(0, 20.4, 0); pd.castShadow = true; T.add(pd); cyl(T, 6, 6.5, 8, cr, 0, 27, -10, 20); const dm = new THREE.Mesh(new THREE.SphereGeometry(6.4, 24, 12, 0, 6.3, 0, 1.57), std("#d8a63a", { metalness: 0.5, roughness: 0.35 })); dm.position.set(0, 31, -10); dm.castShadow = true; T.add(dm); box(T, 14, 2.4, 0.4, [dark, dark, dark, dark, std("#fff", { map: signTex("TOWN HALL", "#6d3fa0", "#ffdf7a", 768, 128) }), dark], 0, 23, 2.7); box(T, 5, 9, 0.5, std("#6d3fa0"), 0, 8.5, -0.8); for (const s of [-1, 1]) box(T, 3.4, 12, 0.2, std("#6d3fa0"), s * 9, 12, -0.7); }
  // church: tower with an open bell deck at y = DECK
  { const C = new THREE.Group(); C.position.set(CHURCH[0], 0, CHURCH[1]); g.add(C); const s0 = std("#d9cfc4"), s1 = std("#b8aca4"), bl = std("#41689a"); box(C, 22, 20, 34, s0, 0, 10, -24); const rf = new THREE.Mesh(gableGeo, bl); rf.scale.set(25, 13, 36); rf.position.set(0, 20, -24); rf.castShadow = true; C.add(rf);
    box(C, 14, DECK - 0.5, 14, s0, 0, (DECK - 0.5) / 2, 0); for (let k = 1; k < 5; k++) box(C, 14.8, 0.8, 14.8, s1, 0, k * 9.4, 0); box(C, 17, 0.5, 17, s1, 0, DECK - 0.25, 0);
    for (const x of [-1, 1]) for (const z of [-1, 1]) box(C, 1.6, 13, 1.6, s0, x * 7, DECK + 6.5, z * 7); for (let a = 0; a < 4; a++) { const q = new THREE.Group(); q.rotation.y = a * Math.PI / 2; q.position.y = DECK; C.add(q); box(q, 13, 0.4, 0.5, s1, 0, 2.5, 7.4); for (let k = 0; k < 9; k++) box(q, 0.35, 2.4, 0.35, s1, -5.6 + k * 1.4, 1.2, 7.4); }
    box(C, 17, 1.4, 17, s1, 0, DECK + 13.6, 0); const sp = new THREE.Mesh(new THREE.ConeGeometry(11.6, 24, 4), bl); sp.rotation.y = Math.PI / 4; sp.position.set(0, DECK + 26, 0); sp.castShadow = true; C.add(sp);
    const bell = cyl(C, 1.3, 3, 3.8, std("#d8a23c", { metalness: 0.6, roughness: 0.35 }), 0, DECK + 10.2, -1); void bell; const clock = paint("clk", 256, 256, (q) => { q.fillStyle = "#3a2a22"; q.beginPath(); q.arc(128, 128, 126, 0, 7); q.fill(); q.fillStyle = "#fff7e0"; q.beginPath(); q.arc(128, 128, 110, 0, 7); q.fill(); q.strokeStyle = "#3a2a22"; q.lineWidth = 10; for (let k = 0; k < 12; k++) { q.beginPath(); q.moveTo(128 + Math.cos(k * 0.5236) * 92, 128 + Math.sin(k * 0.5236) * 92); q.lineTo(128 + Math.cos(k * 0.5236) * 106, 128 + Math.sin(k * 0.5236) * 106); q.stroke(); } q.beginPath(); q.moveTo(128, 60); q.lineTo(128, 128); q.lineTo(172, 150); q.stroke(); });
    const cf = new THREE.Mesh(new THREE.CircleGeometry(4.2, 32), std("#fff", { map: clock, emissive: new THREE.Color("#fff"), emissiveMap: clock, emissiveIntensity: night ? 0.5 : 0 })); cf.position.set(0, 34, 7.5); C.add(cf); box(C, 5, 9, 0.5, wood, 0, 4.5, 7.1); }
  // fountain
  { const F = new THREE.Group(); F.position.set(0, 0, -168); g.add(F); const s = std("#cfc4ba"); cyl(F, 8, 8.6, 2, s, 0, 1, 0, 24); const w = cyl(F, 7.2, 7.2, 0.3, std("#4fc0e0", { roughness: 0.15, emissive: new THREE.Color("#1d6f90"), emissiveIntensity: 0.35 }), 0, 1.95, 0, 24); void w; cyl(F, 1, 1.4, 5, s, 0, 3.5, 0); cyl(F, 3.4, 1.2, 1, s, 0, 6, 0); if (!p.snow) { const dr = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.2, 0), std("#dff6ff", { emissive: new THREE.Color("#7fd6f0"), emissiveIntensity: 0.4 }), 90), M = new THREE.Matrix4(); dr.frustumCulled = false; F.add(dr); fx.push({ update: (t) => { for (let k = 0; k < 90; k++) { const u = ((t / 26 + hash01(k, 8)) % 1 + 1) % 1, a = k * 2.4, d = u * 5; M.makeTranslation(Math.cos(a) * d, 6.8 + u * 5 - u * u * 9.6, Math.sin(a) * d); dr.setMatrixAt(k, M); } dr.instanceMatrix.needsUpdate = true; } }); } }

  // street furniture
  const lampM = std("#fff3c4", { emissive: new THREE.Color("#ffc766"), emissiveIntensity: night ? 2.2 : 0.1 });
  const lamp = (x: number, z: number) => { cyl(g, 0.16, 0.26, 9, dark, x, 4.5, z, 8); box(g, 1.1, 1.4, 1.1, lampM, x, 9.6, z); box(g, 1.5, 0.3, 1.5, dark, x, 10.4, z); };
  for (let i = 0; i < 7; i++) { lamp(-11.4, 26 - i * 25); lamp(11.4, 14 - i * 25); } for (const [x, z] of [[-30, -140], [30, -140], [-30, -200], [30, -200]]) lamp(x, z);
  const lamps: number[] = p.lights ?? (night ? [-4] : []); for (const z of lamps) { const l = new THREE.PointLight("#ffb45e", 60 * p.lamps, 60, 1.6); l.position.set(-9, 9, z); g.add(l); const m = l.clone(); m.position.x = 9; m.position.z = z - 12; g.add(m); }
  const pot = std("#c96f46"); for (let i = 0; i < 9; i++) for (const s of [-1, 1]) { const z = 27 - i * 17 - (s > 0 ? 6 : 0), x = s * 13.6; cyl(g, 1, 0.75, 1.5, pot, x, 1.25, z, 10); const b = new THREE.Mesh(FOL(), std(p.snow ? "#eef3fa" : "#4f9a48", { flatShading: true })); b.position.set(x, 2.8, z); b.scale.set(1.3, 1.2, 1.3); b.castShadow = true; g.add(b); }
  const bin = (x: number, z: number, c: string) => { cyl(g, 1.05, 0.9, 2.9, std(c), x, 1.95, z, 14); cyl(g, 1.2, 1.2, 0.35, dark, x, 3.55, z, 14); cyl(g, 0.3, 0.3, 0.3, dark, x, 3.85, z, 8); };
  for (const [x, z, c] of [[11.9, -24, "#4b7f62"], [11.9, -27, "#6d7c94"], [12, -30.2, "#4b7f62"], [-12, 9, "#6d7c94"], [36, -147, "#4b7f62"], [39, -147, "#b5564c"], [42, -147, "#6d7c94"]] as const) bin(x, z, c);
  const bench = (x: number, z: number, ry: number) => { const B = new THREE.Group(); B.position.set(x, 0.4, z); B.rotation.y = ry; g.add(B); box(B, 5, 0.3, 1.6, wood, 0, 1.4, 0); box(B, 5, 1.3, 0.25, wood, 0, 2.5, -0.8); for (const s of [-2, 2]) box(B, 0.3, 1.4, 1.4, dark, s, 0.7, 0); };
  bench(-12.4, -14, Math.PI / 2); bench(12.4, 2, -Math.PI / 2); bench(-14, -158, 0.6); bench(16, -178, -2);
  const cart = (x: number, z: number, ry: number, c: string, goods: string[]) => { const B = new THREE.Group(); B.position.set(x, 0, z); B.rotation.y = ry; g.add(B); box(B, 7, 2.6, 3.4, wood, 0, 1.8, 0); for (const sx of [-3.2, 3.2]) for (const sz of [-1.5, 1.5]) box(B, 0.25, 5, 0.25, wood, sx, 5, sz); const a = box(B, 8, 0.3, 4.6, std("#fff", { map: awningTex(c) }), 0, 7.6, 0); a.rotation.x = 0.16; for (let k = 0; k < 14; k++) { const s = new THREE.Mesh(new THREE.IcosahedronGeometry(0.5, 1), std(goods[k % goods.length])); s.position.set(-2.8 + (k % 7) * 0.93, 3.5, k < 7 ? -0.6 : 0.6); s.castShadow = true; B.add(s); } };
  if (p.stalls) { cart(-22, -148, 0.5, "#ff6b5e", ["#ff5a4a", "#ffb13b", "#8fce4f"]); cart(24, -156, -0.7, "#3fa7d6", ["#ffd23f", "#ff8c42", "#e84a7f"]); cart(-26, -186, 1.2, "#6fbf5a", ["#e9c46a", "#b5651d", "#f4a261"]); }
  // string lights / bunting across the street
  const bulbs: [number, number, number][] = []; for (let i = 0; i < 8; i++) { const z = 22 - i * 20; for (let k = 0; k <= 16; k++) { const u = k / 16; bulbs.push([-15.5 + u * 31, 15.5 - Math.sin(u * Math.PI) * 2.6, z + (i % 2 ? u * 5 : -u * 5)]); } }
  const bg = p.bunting ? new THREE.ConeGeometry(0.75, 1.5, 3).rotateX(Math.PI) : new THREE.IcosahedronGeometry(0.3, 1), bm = p.bunting ? std("#ffffff") : std("#ffffff", { emissive: new THREE.Color("#ffd47a"), emissiveIntensity: night ? 2 : 0.35 }), bu = new THREE.InstancedMesh(bg, bm, bulbs.length), M4 = new THREE.Matrix4(), cc = new THREE.Color(); bulbs.forEach((b, i) => { bu.setMatrixAt(i, M4.makeTranslation(...b)); bu.setColorAt(i, cc.set(p.bunting ? ["#ff5d6c", "#ffd23f", "#4ec3e0", "#7bd06a", "#ffffff"][i % 5] : "#ffe6a8")); }); bu.frustumCulled = false; g.add(bu);
  if (!p.dead || !p.blow) for (let i = 0; i < 8; i++) { const pts = bulbs.slice(i * 17, i * 17 + 17).map((b) => new THREE.Vector3(b[0], b[1] + 0.4, b[2])); g.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({ color: "#3a3038" }))); }

  // river with the old bridge
  { const wm = std(p.snow ? "#cfe4f2" : night ? "#1d3d6a" : "#3fb0d4", { roughness: 0.18, metalness: 0.1 }); const riv = new THREE.Mesh(new THREE.PlaneGeometry(26, 900), wm); riv.rotation.x = -Math.PI / 2; riv.position.set(BRIDGE[0], -0.04, -100); riv.receiveShadow = true; g.add(riv); for (const s of [-1, 1]) box(g, 3, 1.2, 900, std("#b7a58c"), BRIDGE[0] + s * 14, 0.1, -100);
    const B = new THREE.Group(); B.position.set(BRIDGE[0], 0, BRIDGE[1]); g.add(B); const s0 = std("#a89a90"), s1 = std("#8c7f78"), sh = new THREE.Shape(); sh.moveTo(-26, -0.2); sh.quadraticCurveTo(0, 0.6, 26, -0.2); sh.lineTo(26, -5); sh.lineTo(11, -5); sh.absarc(0, -5, 0.01, 0, Math.PI, false); sh.lineTo(-26, -5); sh.closePath(); const dk = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 10, bevelEnabled: false }), s0); dk.position.z = -5; dk.receiveShadow = true; B.add(dk); for (const z of [-5, 5]) { box(B, 52, 2.4, 0.9, s1, 0, 1.3, z); box(B, 53, 0.5, 1.3, s0, 0, 2.7, z); for (let k = -2; k <= 2; k++) { box(B, 1.8, 3.8, 1.8, s0, k * 12.5, 1.9, z); } } for (const x of [-25, 25]) { cyl(B, 0.16, 0.25, 8, dark, x, 4, 5.4, 8); box(B, 1.1, 1.4, 1.1, lampM, x, 8.6, 5.4); } }

  // trees, far houses, hills
  const near: [number, number, number, number][] = [], av = (x: number, z: number) => Math.abs(x) < 42 && z > -262 && z < 60 || Math.abs(x) < 74 && z > -260 && z < -118 || Math.abs(x - BRIDGE[0]) < 18 || (Math.abs(x - BRIDGE[0]) < 30 && Math.abs(z - BRIDGE[1]) < 12);
  for (let k = 0; k < 150; k++) { const x = (r() - 0.5) * 420, z = 90 - r() * 440; if (!av(x, z)) near.push([x, 0, z, 0.9 + r() * 0.8]); }
  near.push([BRIDGE[0] - 21, 0, BRIDGE[1] - 14, 1.5], [BRIDGE[0] + 22, 0, BRIDGE[1] - 16, 1.7], [BRIDGE[0] - 24, 0, BRIDGE[1] + 17, 1.3], [-24, 0, -140, 1], [44, 0, -140, 1.1], [-20, 0, -206, 1.1], [21, 0, -205, 1.1]);
  const cols = p.snow ? ["#f4f8fd", "#dfe8f4"] : p.autumn ? ["#e8843a", "#d9552f", "#f0b23c", "#a8b04a"] : ["#4fa34a", "#6fc052", "#3d8a55", "#8fcf5a", "#f29ac0"]; forest(g, near, cols, 9);
  if (p.far) {
    const hs: THREE.BufferGeometry[] = [], rs: THREE.BufferGeometry[] = [], wc = [], rcx = []; const tint = (q: THREE.BufferGeometry, c: string) => { const n = q.getAttribute("position").count, a = new Float32Array(n * 3), k = new THREE.Color(c); for (let i = 0; i < n; i++) k.toArray(a, i * 3); q.setAttribute("color", new THREE.BufferAttribute(a, 3)); return q.index ? q.toNonIndexed() : q; }; void wc; void rcx;
    for (let k = 0; k < 130; k++) { const x = (r() - 0.5) * 430, z = 110 - r() * 460; if (av(x, z) || Math.abs(x) < 34) continue; const w = 9 + r() * 6, h = 8 + r() * 7, a = Math.round(r() * 3) * 1.5708 + (r() - 0.5) * 0.2, M = new THREE.Matrix4().makeRotationY(a).setPosition(x, 0, z); hs.push(tint(new THREE.BoxGeometry(w, h, 10).translate(0, h / 2, 0).applyMatrix4(M), WALLS[k % WALLS.length])); if (p.lit > 0.2 && night) for (const s of [-1, 1]) hs.push(tint(new THREE.BoxGeometry(1.6, 2, 0.2).translate(s * w * 0.22, h * 0.6, 5.05).applyMatrix4(M), "#fff0a0")); if (p.roofs) rs.push(tint(gableGeo.clone().scale(w + 1.6, 5, 11.4).translate(0, h, 0).applyMatrix4(M), p.snow ? "#f7fafe" : ROOFS[k % ROOFS.length])); }
    for (const l of [hs, rs]) if (l.length) { const m = new THREE.Mesh(mergeGeometries(l.map((q) => { q.deleteAttribute("uv"); return q; }))!, std("#ffffff", { vertexColors: true })); m.castShadow = m.receiveShadow = true; g.add(m); }
    const ht: [number, number, number, number][] = [], hm = std(p.snow ? "#eaf0f9" : "#69ad55", { flatShading: true }), hm2 = std(p.snow ? "#d5dfee" : "#4f8f63", { flatShading: true }), mt = std(p.snow ? "#c5d3e8" : "#7d8fc0", { flatShading: true });
    for (let k = 0; k < 16; k++) { const a = (k / 16) * 6.283 + 0.2, R = 390 + hash01(k, 5) * 60, w = 120 + hash01(k, 6) * 60, h = 34 + hash01(k, 7) * 30, x = Math.sin(a) * R, z = -110 + Math.cos(a) * R; const m = new THREE.Mesh(new THREE.SphereGeometry(1, 14, 8, 0, 6.3, 0, 1.57), k % 2 ? hm : hm2); m.scale.set(w, h, w * 0.8); m.position.set(x, -2, z); m.receiveShadow = true; g.add(m); for (let j = 0; j < 14; j++) { const b = r() * 6.28, d = 0.25 + r() * 0.6; ht.push([x + Math.cos(b) * d * w, h * Math.sqrt(1 - d * d) - 4, z + Math.sin(b) * d * w * 0.8, 1.5 + r()]); } }
    forest(g, ht, p.snow ? ["#e4ecf7"] : ["#3f8a4e", "#57a14f", "#2f7550"], 12);
    for (let k = 0; k < 18; k++) { const a = (k / 18) * 6.283, R = 900 + hash01(k, 15) * 200, h = 170 + hash01(k, 16) * 170, m = new THREE.Mesh(new THREE.ConeGeometry(150 + hash01(k, 17) * 90, h, 7), mt); m.position.set(Math.sin(a) * R, h / 2 - 10, -110 + Math.cos(a) * R); g.add(m); const s = new THREE.Mesh(new THREE.ConeGeometry(48, h * 0.3, 7), std("#ffffff", { flatShading: true })); s.position.set(m.position.x, h * 0.86 - 6, m.position.z); g.add(s); }
    // windmill on a knoll
    const W = new THREE.Group(); W.position.set(-120, 0, -120); g.add(W); cyl(W, 4, 6.5, 24, white, 0, 12, 0, 10); const cp = new THREE.Mesh(new THREE.ConeGeometry(5, 6, 10), std("#c2553f")); cp.position.y = 27; W.add(cp); const sl = new THREE.Group(); sl.position.set(5, 23, 3); sl.rotation.y = 0.9; W.add(sl); for (let k = 0; k < 4; k++) { const q = new THREE.Group(); q.rotation.z = k * 1.5708; sl.add(q); box(q, 2.6, 15, 0.3, std("#fff4dc"), 0.8, 9, 0); } fx.push({ update: (t) => { sl.rotation.z = t * 0.02; } });
  }
  if (p.snow) { const n = 700, fl = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.13, 0), new THREE.MeshBasicMaterial({ color: "#ffffff" }), n), M = new THREE.Matrix4(); fl.frustumCulled = false; g.add(fl); const o = p.origin; fx.push({ update: (t) => { for (let k = 0; k < n; k++) M.makeTranslation(o[0] + (hash01(k, 1) - 0.5) * 60 + Math.sin(t * 0.03 + k) * 1.2, o[1] + (((hash01(k, 2) * 30 - t * 0.09 * (0.7 + hash01(k, 4))) % 30) + 30) % 30, o[2] + (hash01(k, 3) - 0.5) * 70 ), fl.setMatrixAt(k, M); fl.instanceMatrix.needsUpdate = true; } }); }
  return fx as any;
});

/** a room open to the camera: Grandpa's den (green armchair, fire, hat stand) or the bakery (ovens, bread) */
sets.add("room", (scene, p0) => {
  const p: P = { kind: "den", fire: 1, snow: false, hat: false, ...p0 }, g = new THREE.Group(); scene.add(g); const fx: { update: (f: number) => void }[] = [];
  const den = p.kind === "den", r = rng(4), wood = std("#6f4229"), dk = std("#3a231a"), white = std("#f3ead8");
  const wall = paint("w" + p.kind, 512, 512, (q) => { q.fillStyle = den ? "#35665e" : "#f3cf9a"; q.fillRect(0, 0, 512, 512); for (let k = 0; k < 8; k++) { q.fillStyle = den ? "rgba(255,230,160,.13)" : "rgba(214,110,70,.35)"; q.fillRect(k * 64, 0, den ? 20 : 32, 512); } if (den) for (let a = 0; a < 8; a++) for (let b = 0; b < 8; b++) { q.fillStyle = "rgba(255,214,120,.35)"; q.beginPath(); q.arc(a * 64 + 42, b * 64 + 32, 6, 0, 7); q.fill(); } }, [2.4, 1]);
  const fl = paint("fl", 512, 512, (q) => { for (let k = 0; k < 8; k++) { q.fillStyle = ["#a8693f", "#b87648", "#9a5d38", "#c08252"][k % 4]; q.fillRect(0, k * 64, 512, 64); q.fillStyle = "rgba(40,15,5,.4)"; q.fillRect(0, k * 64, 512, 3); q.fillRect((k * 173) % 512, k * 64, 3, 64); } }, [5, 5]);
  const f = new THREE.Mesh(new THREE.PlaneGeometry(44, 40), std("#fff", { map: fl })); f.rotation.x = -Math.PI / 2; f.receiveShadow = true; g.add(f);
  const wm = std("#fff", { map: wall }); box(g, 44, 20, 0.6, wm, 0, 10, -11); box(g, 0.6, 20, 40, wm, -17, 10, 0); box(g, 0.6, 20, 40, wm, 17, 10, 0); box(g, 34, 3.4, 0.4, wood, 0, 1.7, -10.6); box(g, 34, 0.7, 1, dk, 0, 15.8, -10.4);
  // window
  const wx = den ? 9 : -10, sky = p.sky ?? (p.snow ? "#bcd0ea" : "#9fdcff"); box(g, 7.4, 8.4, 0.3, white, wx, 8.6, -10.65); box(g, 6.6, 7.6, 0.35, new THREE.MeshBasicMaterial({ color: sky }), wx, 8.6, -10.6); box(g, 0.4, 7.6, 0.5, white, wx, 8.6, -10.5); box(g, 6.6, 0.4, 0.5, white, wx, 8.6, -10.5); for (const s of [-1, 1]) box(g, 1.7, 9.6, 0.7, std(den ? "#c9503f" : "#e86f7f"), wx + s * 4.2, 8.4, -10.2);
  const fire = (x: number, y: number, z: number, s: number) => { const cs = ["#ff5a1f", "#ff9a2e", "#ffe07a"], ms = cs.map((c, i) => { const m = new THREE.Mesh(new THREE.ConeGeometry(s * (1 - i * 0.26), s * (2.4 - i * 0.6), 7), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(1.5) })); m.position.set(x, y + s * (1.1 - i * 0.2), z + i * 0.2); g.add(m); return m; }), l = new THREE.PointLight("#ff8a3a", 160 * p.fire, 45, 1.5); l.position.set(x, y + 2, z + 3); g.add(l); fx.push({ update: (t) => { ms.forEach((m, i) => { m.visible = p.fire > 0; m.scale.set(1 + 0.12 * Math.sin(t * 0.5 + i), 1 + 0.2 * Math.sin(t * 0.7 + i * 2), 1); }); l.intensity = p.fire * (150 + 30 * Math.sin(t * 0.6) + 20 * Math.sin(t * 1.3)); } }); };
  if (den) {
    const br = std("#9a5a48"); box(g, 9, 11, 3, br, -7, 5.5, -9.6); box(g, 5, 5, 0.6, std("#17100e"), -7, 3.2, -8.1); box(g, 10.4, 0.8, 4, wood, -7, 8.6, -9.4); fire(-7, 1, -8.3, 1.1);
    for (const [x, c] of [[-10.4, "#d9a441"], [-8.4, "#6fa8c9"], [-5.6, "#c9566b"]] as const) { box(g, 1.5, 1.9, 0.25, wood, x, 10, -9.2); box(g, 1.1, 1.5, 0.3, std(c), x, 10, -9.15); } cyl(g, 0.7, 0.9, 1.6, std("#e8d9b8"), -3.6, 9.8, -9.2);
    // the armchair is at x 1, z -5
    const C = new THREE.Group(); C.position.set(1.5, 0, -5.5); C.rotation.y = -0.3; g.add(C); const cu = std("#b8453c"), c2 = std("#d25c4e"); box(C, 5, 1.8, 4.2, cu, 0, 1.4, 0); box(C, 5, 5.4, 1.2, cu, 0, 4.1, -1.9); for (const s of [-1, 1]) box(C, 1.1, 3.2, 4.4, cu, s * 2.7, 2.1, 0); box(C, 3.9, 0.7, 3.4, c2, 0, 2.5, 0.2);
    const rug = new THREE.Mesh(new THREE.CircleGeometry(7, 40), std("#d98a4a")); rug.rotation.x = -Math.PI / 2; rug.position.set(-1, 0.03, -2); rug.receiveShadow = true; g.add(rug); const r2 = new THREE.Mesh(new THREE.CircleGeometry(5.4, 40), std("#f2d9a0")); r2.rotation.x = -Math.PI / 2; r2.position.set(-1, 0.05, -2); r2.receiveShadow = true; g.add(r2);
    box(g, 7, 13, 2, wood, 14, 6.5, -9.6); for (let a = 0; a < 5; a++) for (let b = 0; b < 9; b++) box(g, 0.55, 1.4 + r() * 0.5, 1.4, std(["#c94f4f", "#e0b64a", "#4a7fb0", "#5a9a5f", "#8f5aa8"][Math.floor(r() * 5)]), 11.4 + b * 0.65, 1.6 + a * 2.5, -8.4); for (let a = 0; a < 5; a++) box(g, 6.6, 0.25, 1.9, dk, 14, 0.7 + a * 2.5, -8.6);
    cyl(g, 0.15, 0.2, 9, dk, 6, 4.5, -8.6); if (p.hat) { const h = new THREE.Group(); h.position.set(6, 9, -8.6); g.add(h); const gm = std("#2f9e57"); cyl(h, 0.72, 0.74, 1.9, gm, 0, 1, 0, 24); cyl(h, 1.25, 1.3, 0.14, gm, 0, 0.1, 0, 24); cyl(h, 0.76, 0.76, 0.35, std("#f2c94c"), 0, 0.42, 0, 24); }
    cyl(g, 1.6, 1.6, 0.25, wood, 6.2, 3.2, -4.5, 20); cyl(g, 0.2, 0.3, 3.2, dk, 6.2, 1.6, -4.5); cyl(g, 0.45, 0.35, 0.8, white, 6.2, 3.7, -4.3); for (let k = 0; k < 2; k++) box(g, 1, 0.28, 1, std("#d99a4a"), 6.9, 3.5 + k * 0.3, -4.9, k * 0.4);
  } else {
    for (const x of [1, 9.5]) { box(g, 7.4, 10, 4, std("#b8604a"), x, 5, -9.4); for (let a = 0; a < 4; a++) for (let b = 0; b < 5; b++) box(g, 1.6, 0.85, 0.2, std(["#c86f55", "#a8523f", "#d07f62"][(a + b) % 3]), x - 2.8 + a * 1.85 + (b % 2) * 0.3, 1 + b * 2, -7.35); box(g, 4.4, 3.6, 0.4, std("#1a100c"), x, 4.4, -7.3); fire(x, 2.8, -7.4, 0.85); }
    box(g, 24, 3.2, 2.6, wood, 0, 1.6, 1.8); box(g, 25, 0.35, 3.2, white, 0, 3.35, 1.8); const bread = std("#d98f45"), b2 = std("#e8b060"); for (let k = 0; k < 12; k++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.75, 12, 8), k % 2 ? bread : b2); m.scale.set(1.3, 0.75, 0.85); m.position.set(-11 + k * 2, 3.95, 1.6 + (k % 3) * 0.35); m.castShadow = true; g.add(m); }
    for (let a = 0; a < 3; a++) { box(g, 0.4, 0.3, 14, wood, 15.6, 6 + a * 3, 0); box(g, 2.2, 0.3, 14, wood, 15.6, 6 + a * 3, 0); for (let k = 0; k < 6; k++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.8, 10, 8), k % 2 ? b2 : bread); m.scale.set(0.85, 0.8, 1.2); m.position.set(15.4, 6.8 + a * 3, -5.6 + k * 2.2); g.add(m); } }
    // tins of dough on the table: they rise when `rise` is set
    for (let k = 0; k < 5; k++) { const x = -6 + k * 3, t = cyl(g, 1.15, 0.95, 0.9, std("#8d99a8", { metalness: 0.5, roughness: 0.4 }), x, 3.95, 0.8); void t; const d = new THREE.Mesh(new THREE.SphereGeometry(1.1, 16, 12), std("#f1c27a")); d.position.set(x, 4.3, 0.8); d.castShadow = true; g.add(d); fx.push({ update: (q) => { const u = p.rise ? Math.min(1, Math.max(0, (q - 6 - k * 3) / 16)) : p.sink ? 1 - Math.min(1, Math.max(0, (q - 8 - k * 4) / 18)) : 1; const s = 0.3 + 0.55 * (1 - Math.pow(1 - u, 3)) * (1 + 0.12 * Math.sin(u * 9) * (1 - u)); d.scale.set(0.75 + s * 0.3, s, 0.75 + s * 0.3); } }); }
  }
  return fx as any;
});
