// Realistic people made with tools/human.py: load, pose (two-bone arms, finger curls), faces, and skin that can wrinkle like a wet fingertip.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion();
// rotation that takes the frame (a up, b side hint) to the frame (c up, d side hint)
const frame = (u, s) => { const x = u.clone().normalize(), z = s.clone().addScaledVector(x, -s.dot(x)).normalize(), y = z.clone().cross(x); return new THREE.Matrix4().makeBasis(x, y, z); };
export const turn = (a, b, c, d) => Q().setFromRotationMatrix(frame(c, d).multiply(frame(a, b).transpose()));

export const NOISE = `
float h31(vec3 p){ p=fract(p*.3183099+.1); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
float vn(vec3 x){ vec3 i=floor(x), f=fract(x); f=f*f*(3.-2.*f); return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z); }
float fbm(vec3 p){ return .5*vn(p)+.25*vn(p*2.03)+.125*vn(p*4.1)+.0625*vn(p*8.3); }`;

// Skin: wrinkles run along the pads of the fingertips. u.wr holds the amount for thumb..little finger.
export function skinMaterial(map, { tint = '#ffffff', detail = 1, fingers = false } = {}) {
  const m = new THREE.MeshPhysicalMaterial({ map, color: tint, roughness: .52, sheen: .35, sheenRoughness: .5, sheenColor: new THREE.Color('#ff8a66'), clearcoat: 0, clearcoatRoughness: .25 });
  const u = m.userData.u = { wr: { value: [0, 0, 0, 0, 0] }, wet: { value: 0 }, glow: { value: [0, 0, 0, 0, 0] }, det: { value: detail }, cp: { value: V(0, 0, 0) }, cd: { value: V(0, 0, 0) }, sP: { value: V(9, 9, 9) }, sD: { value: V(0, 1, 0) }, sS: { value: V(1, 0, 0) }, sK: { value: 0 } };
  m.defines = { ...m.defines, ...(fingers ? { FING: '' } : {}) };
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, u);
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
varying vec3 vRest; varying float vWr;
uniform float wr[5];
#ifdef FING
attribute vec4 _finger; varying vec4 vF;
#endif
${NOISE}
float folds(vec4 f){ float a=f.z, y=f.y; vec2 w=vec2(vn(vec3(y*2.6,a*6.,f.x*9.)),vn(vec3(y*6.,a*13.,f.x*9.+4.))); float c=a*23.*(1.+.25*(y-.5))+w.x*2.4+w.y*1.2; float r=.5+.5*sin(c*2.1+f.x*4.); float br=.65+.7*vn(vec3(y*4.5,a*12.,f.x*5.+2.)); float k=smoothstep(-.02,.22,y)*smoothstep(1.15,.9,y)*smoothstep(.45,.72,f.w); return clamp(pow(r,1.25)*br,0.,1.)*k; }`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>
vRest=position; vWr=0.;
#ifdef FING
vF=_finger; if(_finger.x>.5){ int i=int(_finger.x+.5)-1; float w=i==0?wr[0]:i==1?wr[1]:i==2?wr[2]:i==3?wr[3]:wr[4]; vWr=w; float pad=smoothstep(.0,.3,_finger.y)*smoothstep(1.2,.8,_finger.y)*smoothstep(.4,.9,_finger.w); transformed+=objectNormal*w*(folds(_finger)*.0008-pad*.0010); }
#endif`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vRest; varying float vWr; uniform float wet, det; uniform float glow[5]; uniform vec3 cp, cd, sP, sD, sS; uniform float sK;
float vn(vec3 x);
float scarF(){ vec3 q=vRest-sP; float a=dot(q,sS), y=dot(q,sD)-a*.28+(vn(vRest*900.)-.5)*.0007; return sK*smoothstep(.00085,.00025,abs(y))*smoothstep(.0068,.0054,abs(a))*step(length(q),.011); }
#ifdef FING
varying vec4 vF;
#endif
${NOISE}
float folds(vec4 f){ float a=f.z, y=f.y; vec2 w=vec2(vn(vec3(y*2.6,a*6.,f.x*9.)),vn(vec3(y*6.,a*13.,f.x*9.+4.))); float c=a*23.*(1.+.25*(y-.5))+w.x*2.4+w.y*1.2; float r=.5+.5*sin(c*2.1+f.x*4.); float br=.65+.7*vn(vec3(y*4.5,a*12.,f.x*5.+2.)); float k=smoothstep(-.02,.22,y)*smoothstep(1.15,.9,y)*smoothstep(.45,.72,f.w); return clamp(pow(r,1.25)*br,0.,1.)*k; }
float skinH(){ float px=length(fwidth(vRest)); float h=0.;
 h+=(vn(vRest*1500.)-.5)*.00006*smoothstep(.0007,.0002,px); h+=(fbm(vRest*420.)-.5)*.00016*smoothstep(.002,.0006,px);
#ifdef FING
 if(vF.x>.5&&vF.x<5.5){ float a=vF.z; vec2 q=vec2(a*1.9,(vF.y-.55)*1.7); float rr=length(q*vec2(1.,.8)+.12*vec2(vn(vec3(q*4.,vF.x)),vn(vec3(q*4.,vF.x+7.)))); h+=sin(rr*78.)*.000035*smoothstep(.45,.85,vF.w)*smoothstep(-.1,.2,vF.y)*smoothstep(.00016,.00006,px); h+=vWr*folds(vF)*.00055; }
#endif
 h+=scarF()*.00022; return h*det; }
vec3 bumped(vec3 n, vec3 p, float h){ vec3 dx=dFdx(p), dy=dFdy(p); float dhx=dFdx(h), dhy=dFdy(h); vec3 r1=cross(dy,n), r2=cross(n,dx); float d=dot(dx,r1); vec3 g=sign(d)*(dhx*r1+dhy*r2); return normalize(abs(d)*n-g); }`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
normal=bumped(normal,-vViewPosition,skinH());`)
      .replace('#include <color_fragment>', `if(dot(cd,cd)>.5&&dot(vRest-cp,cd)>0.) discard;
#include <color_fragment>
{ float b=fbm(vRest*70.); diffuseColor.rgb*=.93+.16*b; diffuseColor.r*=1.+.05*(vn(vRest*160.)-.5); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.95,.62,.54),scarF()*.85);
#ifdef FING
 if(vF.x>.5&&vF.x<5.5){ int i=int(vF.x+.5)-1; float tip=smoothstep(.15,.9,vF.y)*smoothstep(.35,.8,vF.w); diffuseColor.rgb*=mix(vec3(1.),vec3(1.08,.86,.8),tip*(1.-.75*vWr)); float f=folds(vF); diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*mix(vec3(.84,.7,.65),vec3(1.12,1.1,1.09),smoothstep(.05,.6,f)),vWr*smoothstep(.5,.85,vF.w)*smoothstep(.05,.25,vF.y)*smoothstep(1.12,.9,vF.y)); }
#endif
}`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
roughnessFactor=mix(roughnessFactor+.1*(vn(vRest*300.)-.5),.16+.25*smoothstep(.35,.6,fbm(vRest*45.)),wet);`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
{ vec3 vd=normalize(vViewPosition); float fr=pow(1.-abs(dot(normal,vd)),2.5); totalEmissiveRadiance+=diffuseColor.rgb*vec3(.16,.035,.02)*fr;
#ifdef FING
 if(vF.x>.5&&vF.x<5.5){ int i=int(vF.x+.5)-1; float g=i==0?glow[0]:i==1?glow[1]:i==2?glow[2]:i==3?glow[3]:glow[4]; totalEmissiveRadiance+=vec3(1.,.62,.12)*g*(.12+1.6*fr); }
#endif
}`);
  };
  m.customProgramCacheKey = () => 'skin' + fingers;
  return m;
}

export async function loadPerson(url, { tint, detail = 1, cloth } = {}) {
  const g = (await new GLTFLoader().loadAsync(url)).scene, J = {}, parts = {}, fingers = [];
  g.traverse(o => { if (o.isBone) J[o.name] = o; if (o.isMesh) { o.frustumCulled = false; o.castShadow = o.receiveShadow = true; parts[o.name.replace('_mesh', '')] = o; } });
  g.updateMatrixWorld(true);
  const bone = n => J[n.replace(/[.]/g, '')] || J[n], rest = {}; for (const n in J) rest[n] = J[n].getWorldPosition(V());
  const at = n => rest[n.replace(/[.]/g, '')];
  const sk = parts.skin, hasF = !!sk.geometry.attributes._finger; sk.material = skinMaterial(sk.material.map, { tint, detail, fingers: hasF });
  if (sk.material.map) sk.material.map.anisotropy = 8;
  if (parts.eyes) { const e = parts.eyes.material; parts.eyes.material = new THREE.MeshPhysicalMaterial({ map: e.map, alphaTest: .3, roughness: .06, clearcoat: 1, clearcoatRoughness: .03, envMapIntensity: 1.4 }); }
  for (const k of ['hair', 'eyebrows', 'eyelashes']) if (parts[k]) { const m = parts[k].material; m.alphaTest = k === 'hair' ? .42 : k === 'eyebrows' ? .4 : .3; m.side = THREE.DoubleSide; m.roughness = .55; if (k !== 'hair') m.color.set('#6b4a38'); }
  if (cloth) cloth(parts.outfit?.material);
  const H = {}; // resting hand frames
  for (const s of ['L', 'R']) { const up = at('finger3-1.' + s).clone().sub(at('wrist.' + s)).normalize(), sd = at('finger5-1.' + s).clone().sub(at('finger2-1.' + s)), palm = up.clone().cross(sd).normalize().multiplyScalar(s === 'R' ? 1 : -1); H[s] = { up, palm }; }
  const reset = () => { for (const n in J) J[n].quaternion.identity(); };
  // hand: curls per finger [thumb..little], each [base, middle, tip] radians, spread in radians
  const fingersPose = (s, c, spread = 0) => { const { up, palm } = H[s]; for (let f = 1; f <= 5; f++) for (let k = 1; k <= 3; k++) { const n = `finger${f}-${k}.${s}`, b = bone(n), next = k < 3 ? at(`finger${f}-${k + 1}.${s}`) : at(n).clone().add(V(...b.userData.tail)), d = next.clone().sub(at(n)).normalize();
    const ax = f === 1 ? d.clone().cross(palm.clone().add(at('finger3-1.' + s).clone().sub(at('finger1-1.' + s)).normalize().multiplyScalar(1.4)).normalize()).normalize() : d.clone().cross(palm).normalize(); b.quaternion.setFromAxisAngle(ax, c[f - 1][k - 1]); if (k === 1 && spread) b.quaternion.premultiply(Q().setFromAxisAngle(palm, spread * (f - 3) * (s === 'R' ? 1 : -1) * (f === 1 ? 1.5 : 1))); } };
  // arm: put the wrist at a world point, elbow towards pole, hand with fingers along `up` and palm facing `palm` (world directions)
  const arm = (s, target, pole, up, palm) => { const A = bone('upperarm01.' + s), B = bone('lowerarm01.' + s), T = bone('lowerarm02.' + s), W = bone('wrist.' + s); g.updateMatrixWorld(true);
    const pw = A.parent.getWorldQuaternion(Q()), inv = pw.clone().invert(), a = A.getWorldPosition(V()), sc = g.getWorldScale(V()).x, L1 = at('lowerarm01.' + s).distanceTo(at('upperarm01.' + s)) * sc, L2 = at('wrist.' + s).distanceTo(at('lowerarm01.' + s)) * sc;
    const d = target.clone().sub(a), D = Math.min(d.length(), (L1 + L2) * .999); d.normalize(); const p = pole.clone().addScaledVector(d, -pole.dot(d)).normalize(), c = (L1 * L1 + D * D - L2 * L2) / (2 * L1 * D), e = a.clone().addScaledVector(d, L1 * c).addScaledVector(p, L1 * Math.sqrt(Math.max(0, 1 - c * c))), w = a.clone().addScaledVector(d, D);
    const r1 = at('lowerarm01.' + s).clone().sub(at('upperarm01.' + s)), r2 = at('wrist.' + s).clone().sub(at('lowerarm01.' + s)), u1 = e.clone().sub(a).applyQuaternion(inv), u2 = w.clone().sub(e).applyQuaternion(inv);
    const hn = V(0, 0, 1), q1 = Q().setFromUnitVectors(r1.clone().normalize(), u1.clone().normalize()); A.quaternion.copy(q1); const loc = u2.clone().applyQuaternion(q1.clone().invert()); B.quaternion.setFromUnitVectors(r2.clone().normalize(), loc.normalize());
    if (up) { const want = turn(H[s].up, H[s].palm, up, palm); // world rotation of the hand
      const before = pw.clone().multiply(A.quaternion).multiply(B.quaternion), rel = before.clone().invert().multiply(want), ax = r2.clone().normalize(), tw = Q().set(ax.x * ax.dot(V(rel.x, rel.y, rel.z)), ax.y * ax.dot(V(rel.x, rel.y, rel.z)), ax.z * ax.dot(V(rel.x, rel.y, rel.z)), rel.w).normalize();
      T.quaternion.identity().slerp(tw, .6); W.quaternion.copy(T.quaternion.clone().invert().multiply(rel)); } };
  const face = o => { for (const k in parts) { const m = parts[k], d = m.morphTargetDictionary; if (!d) continue; m.morphTargetInfluences.fill(0); for (const n in o) if (n in d) m.morphTargetInfluences[d[n]] = o[n]; } };
  const rot = (n, x = 0, y = 0, z = 0) => bone(n).quaternion.setFromEuler(new THREE.Euler(x, y, z));
  const look = (yaw, pitch) => { for (const s of ['L', 'R']) rot('eye.' + s, pitch, yaw, 0); };
  const cutHand = (s, k = .3) => { const u = sk.material.userData.u, a = at('lowerarm01.' + s), b = at('wrist.' + s); u.cp.value.copy(a).lerp(b, k); u.cd.value.copy(b).sub(a).normalize(); };
  return { rest: at, cutHand, g, J, bone, at, parts, skin: sk.material.userData.u, H, reset, fingers: fingersPose, arm, face, rot, look };
}
