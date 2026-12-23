// 3D-модель квартиры: упрощённые блоки по координатам из render/*.py.
// План: x — вправо, y — вниз от окон (метры). В three.js: x = x, z = y, высота — y.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const H = 2.7; // высота стен
const C = {
  wall: 0xe9e2d8, olive: 0x73755f, terra: 0xc3a48c, tile: 0xb9b1a6, oak: 0xcdbda6, walnut: 0x6b4e3b,
  white: 0xf3f2ef, graphite: 0x4a4d50, steel: 0x8a8d90, black: 0x26272a, bed: 0xe4dccf, rust: 0x9c5b40, taupe: 0xa8967f,
  drape: 0x8c7b69, linen: 0xd9cdba, sofa: 0x747c66, rug: 0xcfc5b4, cream: 0xe8e1d3, glass: 0xbfd6dc, green: 0x6c7358, paper: 0xfbf5ea,
};

// стены: центр. линии, толщина 0.2; проёмы: [центр вдоль стены, ширина, низ, верх]
const WALLS = [
  [[-0.1, -0.1], [3.23, -0.1], [[1.43, 1.952, 0, 2.4]]],
  [[3.23, -0.1], [6.6, -0.1], [[4.78, 1.952, 0.5, 2.4]]],
  [[-0.1, -0.1], [-0.1, 4.55], []],
  [[-0.1, 4.55], [2.07, 4.55], []],
  [[2.07, 4.55], [3.23, 4.55], [[2.63, 0.8, 0, 2.1]]],
  [[3.23, -0.1], [3.23, 4.55], []],
  [[2.07, 4.55], [2.07, 9.4], []],
  [[2.07, 9.4], [3.94, 9.4], [[3.28, 0.96, 0, 2.1]]],
  [[3.94, 9.4], [6.6, 9.4], []],
  [[6.6, -0.1], [6.6, 9.4], []],
  [[3.94, 6.51], [6.6, 6.51], []],
  [[3.94, 6.51], [3.94, 9.4], [[7.36, 0.9, 0, 2.1]]],
];
const WINDOWS = [[1.43, 1.952, 0, 2.4], [4.78, 1.952, 0.5, 2.4]];

// мебель: x, y, поворот°, ширина, глубина, высота, низ, цвет
const BOXES = [
  // спальня
  [2.05, 2.35, 90, 1.7, 2.1, 0.3, 0.05, C.walnut], [2.05, 2.35, 90, 1.62, 2.0, 0.22, 0.32, C.bed], [1.4, 2.35, 90, 1.7, 0.6, 0.03, 0.54, C.rust],
  [3.08, 2.36, 90, 2.72, 0.08, 0.88, 0.22, C.taupe], [2.8, 1.96, 90, 0.66, 0.4, 0.14, 0.54, C.cream], [2.8, 2.74, 90, 0.66, 0.4, 0.14, 0.54, C.cream],
  [2.88, 3.45, 90, 0.4, 0.3, 0.38, 0.1, C.walnut], [2.88, 1.25, 90, 0.4, 0.3, 0.38, 0.1, C.walnut],
  [1.05, 4.15, 180, 2.1, 0.6, 2.6, 0, C.olive], [2.4, 0.82, 23, 0.62, 0.62, 0.42, 0, C.cream], [2.63, 0.92, 23, 0.14, 0.6, 0.85, 0, C.cream],
  [1.68, 0.55, 0, 0.38, 0.38, 0.46, 0, C.walnut], [0.42, 0.66, 0, 0.3, 0.3, 0.36, 0, C.walnut], [0.42, 0.66, 0, 0.16, 0.16, 0.2, 0.36, C.white],
  [3.0, 2.35, 90, 0.3, 0.23, 0.02, 1.95, C.walnut], [2.99, 2.35, 90, 0.2, 0.17, 0.13, 1.97, C.white], [3.03, 0.55, 90, 0.8, 0.2, 0.28, 2.27, C.white],
  [3.08, 0.58, 90, 0.73, 0.09, 0.02, 1.3, C.walnut], [3.08, 0.58, 90, 0.73, 0.09, 0.02, 1.68, C.walnut],
  // гостиная
  [3.83, 3.15, 270, 2.2, 0.95, 0.42, 0, C.sofa], [3.43, 3.15, 0, 0.2, 2.2, 0.8, 0, C.sofa],
  [3.71, 1.08, 270, 1.6, 0.75, 0.03, 0.71, C.walnut], [3.71, 0.32, 0, 0.7, 0.04, 0.71, 0, C.black], [3.71, 1.84, 0, 0.7, 0.04, 0.71, 0, C.black],
  [4.2, 1.1, 90, 0.5, 0.5, 0.95, 0, C.cream], [3.52, 0.77, 270, 0.6, 0.04, 0.35, 0.86, C.black], [3.52, 1.39, 270, 0.6, 0.04, 0.35, 0.86, C.black],
  [3.44, 1.13, 270, 1.46, 0.22, 0.03, 1.55, C.walnut], [3.44, 2.0, 270, 0.8, 0.2, 0.28, 2.27, C.white],
  [3.38, 3.15, 270, 1.6, 0.1, 0.02, 1.2, C.walnut], [3.35, 2.68, 270, 0.5, 0.02, 0.7, 1.22, C.cream], [3.35, 3.28, 270, 0.6, 0.02, 0.32, 1.22, C.rust],
  [6.45, 3.1, 90, 1.23, 0.05, 0.71, 0.82, C.black], [6.27, 3.0, 90, 2.1, 0.44, 0.3, 0.24, C.walnut],
  [6.29, 2.62, 90, 0.14, 0.18, 0.22, 0.54, C.black], [6.29, 3.58, 90, 0.14, 0.18, 0.22, 0.54, C.black],
  [5.13, 3.12, 90, 0.6, 0.6, 0.08, 0.32, C.walnut], [5.13, 3.12, 90, 0.46, 0.46, 0.3, 0.01, C.black],
  [5.05, 3.12, 90, 2.3, 1.6, 0.015, 0, C.rug], [6.3, 0.97, 90, 1.3, 0.4, 2.62, 0, C.wall], [5.42, 0.42, 0, 0.26, 0.26, 0.54, 0, C.white],
  [5.13, 3.12, 0, 0.32, 0.32, 0.3, 2.14, C.paper],
  // кухня
  [6.19, 4.9, 90, 0.6, 0.62, 2.62, 0, C.wall], [4.15, 6.11, 180, 0.6, 0.6, 2.62, 0, C.wall],
  [4.15, 5.8, 0, 0.58, 0.02, 0.58, 0.71, C.black], [4.15, 5.8, 0, 0.58, 0.02, 0.45, 1.32, C.black],
  [5.475, 6.11, 0, 2.05, 0.6, 0.86, 0, C.graphite], [6.2, 5.51, 0, 0.6, 0.6, 0.86, 0, C.graphite],
  [5.475, 6.1, 0, 2.05, 0.62, 0.03, 0.86, C.cream], [6.19, 5.51, 0, 0.62, 0.6, 0.03, 0.86, C.cream],
  [5.15, 6.12, 0, 0.58, 0.49, 0.01, 0.89, C.black], [6.19, 5.51, 90, 0.48, 0.43, 0.01, 0.89, C.black],
  [6.325, 5.66, 90, 0.9, 0.35, 1.1, 1.55, C.wall], [5.5, 6.235, 180, 1.3, 0.35, 1.1, 1.55, C.wall], [4.65, 6.27, 180, 0.4, 0.28, 0.66, 1.55, C.walnut],
  // прихожая
  [2.47, 6.65, 270, 1.9, 0.6, 2.62, 0, C.wall], [2.47, 7.85, 270, 0.5, 0.6, 0.92, 0, C.wall], [2.47, 7.85, 270, 0.5, 0.6, 1.0, 1.62, C.wall],
  [2.2, 7.85, 270, 0.5, 0.05, 0.7, 0.92, C.walnut], [2.35, 8.65, 270, 1.02, 0.36, 0.05, 0.4, C.walnut], [2.35, 8.65, 270, 1.0, 0.33, 0.03, 0.2, C.walnut],
  [2.3, 8.65, 270, 1.02, 0.24, 0.02, 1.86, C.walnut], [3.825, 8.5, 90, 0.86, 0.02, 1.98, 0.24, C.glass], [3.79, 6.7, 90, 0.38, 0.06, 0.86, 0.75, C.walnut],
  // санузел
  [6.02, 7.51, 0, 0.94, 0.01, 2.05, 0, C.glass, true], [6.26, 8.1, 90, 0.8, 0.46, 0.42, 0.42, C.walnut],
  [6.24, 8.1, 90, 0.4, 0.38, 0.11, 0.86, C.white], [6.42, 8.1, 90, 0.76, 0.13, 0.8, 1.22, C.glass],
  [6.115, 8.905, 90, 0.37, 0.5, 0.3, 0.14, C.white], [6.43, 8.905, 90, 0.77, 0.13, 1.1, 0, C.tile], [6.315, 8.905, 90, 0.75, 0.35, 1.05, 1.45, C.walnut],
  [4.55, 6.785, 0, 0.6, 0.35, 2.5, 0, C.walnut], [4.93, 9.0, 180, 0.6, 0.6, 0.85, 0, C.white], [4.93, 9.0, 180, 0.62, 0.6, 0.02, 0.96, C.walnut], [4.93, 9.0, 180, 0.62, 0.6, 1.1, 1.4, C.walnut],
  [4.08, 8.1, 270, 0.5, 0.05, 0.9, 0.68, C.black], [4.275, 8.6, 270, 0.42, 0.42, 0.46, 0, C.white],
  [4.315, 9.075, 0, 0.55, 0.45, H, 0, C.tile],
  // трек
  [4.15, 2.5, 90, 3.2, 0.03, 0.03, 2.66, C.black],
];
// рейки: 15 брусков 40×40 с шагом 40, в них полки с книгами
for (let i = 0; i < 15; i++) BOXES.push([5.32 + i * 0.08, 4.33, 0, 0.04, 0.04, H, 0, C.walnut]);
[0.86, 1.16, 1.46, 1.76].forEach((z, k) => {
  BOXES.push([5.89, 4.235, 0, 1.14, 0.15, 0.02, z, C.walnut], [5.85, 4.235, 0, 0.9, 0.13, 0.18, z + 0.02, [C.cream, C.rust, C.graphite, C.terra][k]]);
});
// шторы — по краям окон
for (const x of [0.26, 2.36]) BOXES.push([x, 0.15, 0, 0.46, 0.08, 2.6, 0.02, C.drape]);
for (const x of [3.62, 5.85]) BOXES.push([x, 0.15, 0, 0.48, 0.08, 2.6, 0.02, C.linen]);

// покраска стен (тонкие плоскости поверх)
const PAINT = [
  [3.125, 2.225, 90, 4.45, C.olive], [6.497, 2.15, 90, 4.3, C.olive], [0.003, 2.2, 90, 4.4, 0xf6f4f0], [3.335, 0.95, 90, 1.9, C.terra],
  [2.175, 8.7, 90, 1.2, C.terra],
  [5.27, 6.613, 0, 2.46, C.tile], [5.27, 9.297, 0, 2.46, C.tile], [6.497, 8.4, 90, 1.8, C.tile], [6.495, 7.06, 90, 0.9, C.green],
];
const FLOORS = [ // x0, y0, x1, y1, цвет
  [0, 0, 3.23, 4.45, C.oak], [3.23, 0, 6.5, 6.41, C.oak], [2.17, 4.45, 3.23, 8.2, C.oak],
  [3.23, 6.41, 3.84, 8.2, C.oak], [2.17, 8.2, 3.84, 9.3, C.tile], [3.84, 6.41, 4.04, 6.61, C.oak], [4.04, 6.61, 6.5, 9.3, C.tile],
];

export function mount(el) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0xf7f8f4);
  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  el.appendChild(renderer.domElement);

  const camera = new THREE.PerspectiveCamera(40, 1, 0.1, 100);
  camera.position.set(3.25, 11.5, 4.65 + 8);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.target.set(3.25, 0.6, 4.65);
  controls.enableDamping = true;
  controls.maxPolarAngle = Math.PI / 2.05;
  controls.minDistance = 3; controls.maxDistance = 25;

  scene.add(new THREE.HemisphereLight(0xffffff, 0xb8a990, 1.6));
  const sun = new THREE.DirectionalLight(0xfff4e5, 1.6);
  sun.position.set(-3, 9, -6); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -8, right: 8, top: 8, bottom: -8 });
  sun.target.position.set(3.25, 0, 4.65);
  scene.add(sun, sun.target);

  const mats = new Map();
  const mat = (color, glass) => {
    const k = color + (glass ? 'g' : '');
    if (!mats.has(k)) mats.set(k, new THREE.MeshStandardMaterial({ color, roughness: 0.85,
      transparent: !!glass, opacity: glass ? 0.35 : 1 }));
    return mats.get(k);
  };
  const box = (w, h, d, color, glass) => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat(color, glass));
    m.castShadow = !glass; m.receiveShadow = true;
    return m;
  };

  const walls = new THREE.Group();
  for (const [a, b, ops] of WALLS) {
    const horiz = a[1] === b[1];
    const s0 = horiz ? a[0] : a[1], s1 = horiz ? b[0] : b[1], c = horiz ? a[1] : a[0];
    const piece = (p0, p1, y0, y1) => {
      if (p1 - p0 < 0.001 || y1 - y0 < 0.001) return;
      const len = p1 - p0 + (p0 === s0 ? 0.1 : 0) + (p1 === s1 ? 0.1 : 0);
      const mid = (p0 - (p0 === s0 ? 0.1 : 0) + p1 + (p1 === s1 ? 0.1 : 0)) / 2;
      const m = horiz ? box(len, y1 - y0, 0.2, C.wall) : box(0.2, y1 - y0, len, C.wall);
      m.position.set(horiz ? mid : c, (y0 + y1) / 2, horiz ? c : mid);
      walls.add(m);
    };
    let cur = s0;
    for (const [oc, ow, lo, hi] of [...ops].sort((p, q) => p[0] - q[0])) {
      piece(cur, oc - ow / 2, 0, H);
      piece(oc - ow / 2, oc + ow / 2, 0, lo);
      piece(oc - ow / 2, oc + ow / 2, hi, H);
      cur = oc + ow / 2;
    }
    piece(cur, s1, 0, H);
  }
  for (const [x, z, r, len, color] of PAINT) {
    const p = new THREE.Mesh(new THREE.PlaneGeometry(len, H), mat(color));
    p.position.set(x, H / 2, z); p.rotation.y = r * Math.PI / 180; p.receiveShadow = true;
    p.material.side = THREE.DoubleSide;
    walls.add(p);
  }
  for (const [c, w, lo, hi] of WINDOWS) {
    const g = box(w, hi - lo, 0.02, C.glass, true);
    g.position.set(c, (lo + hi) / 2, -0.1);
    walls.add(g);
  }
  scene.add(walls);

  for (const [x0, y0, x1, y1, color] of FLOORS) {
    const f = box(x1 - x0, 0.02, y1 - y0, color);
    f.position.set((x0 + x1) / 2, -0.01, (y0 + y1) / 2); f.castShadow = false;
    scene.add(f);
  }
  const furniture = new THREE.Group();
  furniture.visible = false;
  const rug = new THREE.Mesh(new THREE.CylinderGeometry(0.75, 0.75, 0.015, 48), mat(C.cream));
  rug.position.set(1.1, 0.008, 0.75); rug.receiveShadow = true;
  furniture.add(rug);
  for (const [x, y, r, w, d, h, z, color, glass] of BOXES) {
    const m = box(w, h, d, color, glass);
    m.position.set(x, z + h / 2, y);
    m.rotation.y = r * Math.PI / 180;
    furniture.add(m);
  }
  scene.add(furniture);

  const resize = () => {
    const w = el.clientWidth, h = el.clientHeight;
    renderer.setSize(w, h); camera.aspect = w / h; camera.updateProjectionMatrix();
  };
  new ResizeObserver(resize).observe(el);
  resize();
  renderer.setAnimationLoop(() => { controls.update(); renderer.render(scene, camera); });

  return {
    // срез на 1,1 м — как кукольный домик, видно всё внутри
    setLowWalls(low) { renderer.clippingPlanes = low ? [new THREE.Plane(new THREE.Vector3(0, -1, 0), 1.1)] : []; },
    setFurniture(on) { furniture.visible = on; },
  };
}
