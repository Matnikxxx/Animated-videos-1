// A painted still with a depth map becomes a relief, so a slow camera move gives real parallax. The camera sits at z = 0 and looks along -z; near things are pushed towards it.
import * as THREE from 'three';
const tex = u => new THREE.TextureLoader().loadAsync(u);
export async function plate(name, dir = '/assets/wi/') {
  const [m, d] = await Promise.all([tex(dir + name + '.jpg'), tex(dir + name + '_d.png')]); m.colorSpace = THREE.SRGBColorSpace; m.anisotropy = 8; m.generateMipmaps = false; m.minFilter = THREE.LinearFilter; d.generateMipmaps = false; d.minFilter = THREE.LinearFilter;
  const u = { m: { value: m }, d: { value: d }, amt: { value: .5 }, t: { value: 0 }, wind: { value: 0 }, water: { value: 0 }, dim: { value: 1 }, tint: { value: new THREE.Color('#fff') }, sat: { value: 1 } };
  const g = new THREE.PlaneGeometry(9, 16, 240, 420), q = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: u, depthWrite: true, vertexShader: `varying vec2 v; varying float z; uniform sampler2D d; uniform float amt; void main(){ v=uv; z=texture2D(d,uv).r; float D=16.*(1.-amt*z); vec3 p=vec3(position.xy*D/16.*1.2,-D); gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.); }`,
    fragmentShader: `varying vec2 v; varying float z; uniform sampler2D m; uniform float t,wind,water,dim,sat; uniform vec3 tint;
      void main(){ vec2 p=v; p.x+=wind*(.0022*sin(v.y*42.+t*9.)+.0014*sin(v.y*90.-t*14.+v.x*20.))*(.3+z); vec3 c0=texture2D(m,p).rgb; float w=min(1.,water*1.6)*smoothstep(water,water-.12,v.y)*smoothstep(-.01,.05,max(c0.b,c0.g)-c0.r); /* only blue-green pixels move, so towers stay straight */ p+=w*vec2(.0045*sin(v.y*150.+t*3.4)+.003*sin(v.y*63.-t*2.1),.0026*sin(v.x*46.+t*2.6)); vec3 c=texture2D(m,p).rgb; float l=dot(c,vec3(.3,.59,.11)); gl_FragColor=vec4(mix(vec3(l),c,sat)*tint*dim,1.); }` }));
  q.frustumCulled = false; q.u = u; return q;
}
// weather and debris in front of a plate: kind rain | dust | ember | snow | ash
export function motes(n, kind) {
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const s = new Float32Array(n * 4); let r = 7; const R = () => (r = r * 16807 % 2147483647) / 2147483647; for (let i = 0; i < n * 4; i++) s[i] = R(); g.setAttribute('s', new THREE.InstancedBufferAttribute(s, 4));
  const K = { rain: ['vec2(-.5,-9.)', '.012', 14, 'vec3(.7,.8,1.)', .4], dust: ['vec2(9.,.5)', '.05', 5, 'vec3(.62,.48,.32)', .8], ember: ['vec2(1.4,2.2)', '.013', 2.6, 'vec3(3.2,1.1,.25)', 1], snow: ['vec2(.7,-1.1)', '.02', 1.2, 'vec3(1.,1.,1.1)', .9], ash: ['vec2(.5,-.7)', '.018', 1.2, 'vec3(.3,.28,.27)', .8] }[kind];
  const u = { t: { value: 0 }, k: { value: 1 } }, m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, depthTest: false, vertexShader: `attribute vec4 s; varying vec2 q; varying float a; uniform float t; void main(){ q=position.xy; vec2 V=${K[0]}; float Z=2.5+s.z*9.; vec2 b=vec2(1.3,2.2)*Z*.62; vec2 p=mod(vec2(s.x,s.y)*2.*b+V*t*(.6+.8*s.w)+vec2(sin(t*2.+s.w*40.),cos(t*1.6+s.z*50.))*.18,2.*b)-b; vec2 dir=normalize(V),nn=vec2(-dir.y,dir.x); float r=${K[1]}*(.5+s.w); vec2 o=dir*position.x*r*${K[2].toFixed(1)}+nn*position.y*r; a=.35+.65*s.w; gl_Position=projectionMatrix*vec4(p+o,-Z,1.); }`,
    fragmentShader: `varying vec2 q; varying float a; uniform float k; void main(){ float e=smoothstep(1.,.35,length(q)); gl_FragColor=vec4(${K[3]},e*a*k*${K[4].toFixed(2)}); }` })); m.frustumCulled = false; m.renderOrder = 9; m.u = u; return m;
}
