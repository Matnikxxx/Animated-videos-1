// look test for the blocky story kit
import { THREE, setup, makeChar, pose, ground, road, house, tree, lamp, car, cash } from '../kit.js';
const { scene, camera, composer, setNight, follow } = setup();
ground(scene); road(scene, 6);
const h1 = house('mansion'); h1.position.set(-14, 0, -12); scene.add(h1);
const h2 = house('normal'); h2.position.set(6, 0, -10); scene.add(h2);
const h3 = house('shack'); h3.position.set(20, 0, -9); scene.add(h3);
for (const x of [-30, -3, 14, 28]) { const t = tree(); t.position.set(x, 0, -4); scene.add(t); }
for (const x of [-20, 0, 20]) { const l = lamp(1); l.position.set(x, 0, 1.2); scene.add(l); }
const c1 = car('#e23b3b'); c1.position.set(-6, 0.1, 8); scene.add(c1);
const rich = makeChar({ skin: '#f2c9a0', shirt: '#1f1f26', pants: '#1f1f26', hat: 'top', hatColor: '#111', chain: true, face: 'smug', tie: '#c0392b' });
const kid = makeChar({ skin: '#8d5a3b', shirt: '#ff8a1f', pants: '#2b5fbf', hat: 'cap', hatColor: '#2b5fbf', face: 'happy', scale: 0.85 });
const girl = makeChar({ skin: '#ffd9b8', shirt: '#ff5fa8', pants: '#ffffff', hair: 'long', hairColor: '#e0a030', face: 'shocked' });
const sadm = makeChar({ skin: '#c68a5a', shirt: '#7a7a6a', pants: '#4a4036', hair: 'spiky', face: 'sad', beard: true });
rich.root.position.set(-3, 0, 2); kid.root.position.set(0, 0, 3); girl.root.position.set(3, 0, 2); sadm.root.position.set(6, 0, 1);
for (const c of [rich, kid, girl, sadm]) { scene.add(c.root); c.root.rotation.y = 0.15; }
const m = cash(8); m.position.set(-2.2, 0, 3.4); scene.add(m);
window.renderAt = t => {
  const night = window.NIGHT || 0; setNight(night);
  pose(rich, 'point', t); pose(kid, 'wave', t); pose(girl, 'shocked', t); pose(sadm, 'sad', t);
  camera.position.set(1.5, 4.5, 22); camera.lookAt(1.5, 3.5, 0); camera.fov = 48; camera.updateProjectionMatrix();
  follow(new THREE.Vector3(0, 0, 0)); composer.render();
};
window.renderAt(0); window.ready = true;
