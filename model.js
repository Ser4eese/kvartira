// 3D-модель на сайте: flat.glb собирает render/web.py из сцены Blender.
// В three.js: x — вправо по плану, z — вниз от окон, y — высота.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

// куда смотрит стена внутрь квартиры; 0 — перегородка, мешает с обеих сторон
const WALLS = { N: ['z', 1], S: ['z', -1], S1: ['z', -1], W: ['x', 1], W2: ['x', 1], E: ['x', -1],
  P: ['x', 0], B2: ['x', 0], PD: ['z', 0], B1: ['z', 0], R: ['z', 0] };
// точка, на которую смотрим, и сдвиг камеры от неё
const VIEWS = {
  all: [[2.9, 0, 4.65], [10.5, 14, 2.4]],
  bed: [[1.7, .5, 1.9], [-3.2, 5.4, 5]],
  living: [[4.9, .5, 2.2], [-3.4, 5.6, 5]],
  kitchen: [[5.2, .9, 5.7], [-4.6, 3.8, -1.3]],
  hall: [[2.9, .8, 7.2], [6.4, 5, -1.6]],
  bath: [[5.3, .8, 7.95], [-5, 4.8, -2]],
};

export function mount(el) {
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.shadowMap.autoUpdate = false;
  el.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), .04).texture;
  const sun = new THREE.DirectionalLight(0xfff0dc, 1.5);
  scene.add(new THREE.HemisphereLight(0xffffff, 0xd8c8b4, 1.5));
  sun.position.set(1, 15, 1.5); sun.target.position.set(3.25, 0, 4.65);
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.normalBias = .03; sun.shadow.radius = 5;
  Object.assign(sun.shadow.camera, { left: -7, right: 7, top: 7, bottom: -7, near: 1, far: 25 });
  scene.add(sun, sun.target);

  const camera = new THREE.PerspectiveCamera(32, 1, .1, 80);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  renderer.domElement.style.touchAction = 'pan-y'; // вертикальный свайп листает страницу, а не застревает в модели
  controls.maxPolarAngle = 1.25; controls.minDistance = 2.5; controls.maxDistance = 34;

  let fly = null, view = 'all';
  const place = (name) => {
    view = name;
    const tallScreen = name === 'all' && camera.aspect < 1;
    const [t, d] = tallScreen ? [[3.25, 0, 4.9], [2, 13, 7.5]] : VIEWS[name];
    // узкий экран: отъезжаем, чтобы влезла вся ширина
    const k = Math.max(1, (tallScreen ? 1.08 : name === 'all' ? 1.4 : 1.1) / camera.aspect);
    return { t: new THREE.Vector3(...t), p: new THREE.Vector3(...d).multiplyScalar(k).add(new THREE.Vector3(...t)) };
  };

  const walls = [];
  new GLTFLoader().setDRACOLoader(new DRACOLoader().setDecoderPath('https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/libs/draco/gltf/'))
    .load(new URL('./flat.glb' + new URL(import.meta.url).search, import.meta.url).href, ({ scene: flat }) => {
      flat.traverse((o) => {
        if (!o.isMesh) return;
        o.material.envMapIntensity = .35; o.material.roughness = Math.max(o.material.roughness, .3);
        o.castShadow = !o.material.transparent; o.receiveShadow = true;
      });
      for (const [name, [axis, inside]] of Object.entries(WALLS)) {
        const g = flat.getObjectByName(name);
        if (g) walls.push({ g, axis, inside, up: 1 });
      }
      scene.add(flat);
      renderer.shadowMap.needsUpdate = true;
      el.dataset.ready = '';
    }, undefined, () => { el.dataset.failed = ''; });

  const v = new THREE.Vector3();
  const updateWalls = () => {
    v.copy(camera.position).sub(controls.target).normalize();
    const flatLen = Math.hypot(v.x, v.z), top = flatLen < .22; // почти сверху видно всё и так
    let moved = false;
    for (const w of walls) {
      const side = v[w.axis] / (flatLen || 1);
      const blocks = !top && (w.inside ? side * w.inside < -.12 : Math.abs(side) > .3);
      const to = blocks ? .03 : 1;
      if (w.up === to) continue;
      w.up = Math.abs(w.up - to) < .01 ? to : w.up + (to - w.up) * .18;
      w.g.scale.y = w.up; moved = true;
      // от опущенной стены остаётся только сама стена, без сплющенных вещей
      for (const m of w.g.children) m.visible = w.up > .1 || /_(wall|proj)$/.test(m.name);
    }
    if (moved) renderer.shadowMap.needsUpdate = true;
  };

  const resize = () => {
    const w = el.clientWidth, h = el.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h); camera.aspect = w / h; camera.updateProjectionMatrix();
    if (!resize.done || resize.w !== w) { const s = place(view); camera.position.copy(s.p); controls.target.copy(s.t); resize.done = true; resize.w = w; }
  };
  new ResizeObserver(resize).observe(el);
  resize();
  controls.addEventListener('start', () => { fly = null; });

  const frame = () => {
    if (fly) {
      camera.position.lerp(fly.p, .09); controls.target.lerp(fly.t, .09);
      if (camera.position.distanceTo(fly.p) < .01) fly = null;
    }
    controls.update(); updateWalls(); renderer.render(scene, camera);
  };
  // рисуем, только пока модель на экране
  new IntersectionObserver(([e]) => renderer.setAnimationLoop(e.isIntersecting ? frame : null)).observe(el);

  return { go(name) { fly = place(name); } };
}
