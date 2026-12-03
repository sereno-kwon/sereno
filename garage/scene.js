// Garage, as a white paper model you can turn around.
//
// Everything is built from the same side profiles the flat drawing used: each body is a
// THREE.Shape extruded by its width, so the silhouettes stay the ones that were tuned by
// eye. Materials are matte near-white, lit by one soft key and a wide fill, so the scene
// reads like card and foam board rather than a product shot.
import * as THREE from './vendor/three.module.min.js';
import { OrbitControls } from './vendor/OrbitControls.js';

const U = 0.01;                       // drawing units -> metres (238 units ≈ 2.4 m here)
const el = document.getElementById('garage3d');
const hint = document.querySelector('.garage-hint');
const fallback = document.querySelector('.garage-flat');

if (!el) throw new Error('no mount');

// ---------------------------------------------------------------- palette
function theme() {
  const dark = matchMedia('(prefers-color-scheme: dark)').matches &&
    document.documentElement.dataset.theme !== 'light' ||
    document.documentElement.dataset.theme === 'dark';
  return dark
    ? { bg: 0x16181a, paper: 0xcfccc6, deep: 0x8d8a83, ground: 0x1e2022, key: 2.4, amb: 0.35, edge: 0x6f6d68 }
    : { bg: 0xf4f3f0, paper: 0xfcfbf9, deep: 0xd6d2cb, ground: 0xe4e1db, key: 3.1, amb: 0.5, edge: 0x9b978f };
}
let T = theme();

// ---------------------------------------------------------------- renderer
const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
el.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(32, 1, 0.1, 120);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.enablePan = false;
controls.minDistance = 7;
controls.maxDistance = 26;
controls.minPolarAngle = 0.25;
controls.maxPolarAngle = Math.PI / 2 - 0.05;
controls.target.set(0, 0.62, 0.1);

// ---------------------------------------------------------------- materials
const paper = new THREE.MeshStandardMaterial({ color: T.paper, roughness: 0.92, metalness: 0 });
const deep = new THREE.MeshStandardMaterial({ color: T.deep, roughness: 0.95, metalness: 0 });
const ground = new THREE.MeshStandardMaterial({ color: T.ground, roughness: 1, metalness: 0 });
const tyre = new THREE.MeshStandardMaterial({ color: 0x4e5054, roughness: 0.8, metalness: 0 });
const glass = new THREE.MeshStandardMaterial({
  color: 0x9fb0bd, roughness: 0.25, metalness: 0.1, transparent: true, opacity: 0.55,
});

// ---------------------------------------------------------------- lights
const key = new THREE.DirectionalLight(0xffffff, T.key);
key.position.set(6, 11, 7);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.radius = 3.2;
key.shadow.bias = -0.0008;
const d = 9;
Object.assign(key.shadow.camera, { left: -d, right: d, top: d, bottom: -d, near: 1, far: 36 });
scene.add(key);

const fill = new THREE.DirectionalLight(0xffffff, 0.32);
fill.position.set(-7, 5, -4);
scene.add(fill);
scene.add(new THREE.HemisphereLight(0xffffff, 0x9a9890, T.amb));

const bay = [];
for (const bx of [-1.9, 1.9]) {
  const l = new THREE.PointLight(0xfff4e2, 4.2, 9, 1.3);
  l.position.set(bx, 1.5, -0.1);
  scene.add(l);
  bay.push(l);
}

// ---------------------------------------------------------------- helpers
const edgeMat = new THREE.LineBasicMaterial({ color: 0x8d8a84, transparent: true, opacity: 0.5 });

function edged(mesh) {
  const e = new THREE.LineSegments(new THREE.EdgesGeometry(mesh.geometry, 28), edgeMat);
  mesh.add(e);
  return mesh;
}

function box(w, h, dp, mat = paper) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, dp), mat);
  m.castShadow = true; m.receiveShadow = true;
  return edged(m);
}

/** Extrude a side profile (drawing units, y up is negative) along z. */
function solid(build, width, mat = paper, bevel = 1.6) {
  const s = new THREE.Shape();
  build(s);
  const g = new THREE.ExtrudeGeometry(s, {
    depth: width, bevelEnabled: true, bevelThickness: bevel, bevelSize: bevel,
    bevelSegments: 2, curveSegments: 12,
  });
  g.scale(U, -U, U);                      // flip: profiles are drawn with y down
  g.translate(0, 0, -width * U / 2);
  const m = new THREE.Mesh(g, mat);
  m.castShadow = true; m.receiveShadow = true;
  return mat === glass ? m : edged(m);
}

function wheel(r, width, x, y, z) {
  const g = new THREE.CylinderGeometry(r * U, r * U, width * U, 28);
  g.rotateX(Math.PI / 2);
  const m = new THREE.Mesh(g, tyre);
  m.position.set(x * U, y * U, z * U);
  m.castShadow = true; m.receiveShadow = true;
  const hub = new THREE.Mesh(
    new THREE.CylinderGeometry(r * 0.46 * U, r * 0.46 * U, (width + 1.5) * U, 20), deep);
  hub.rotation.x = Math.PI / 2;
  m.add(hub);
  return m;
}

function tube(ax, ay, bx, by, z, rad = 1.6) {
  const a = new THREE.Vector3(ax * U, -ay * U, z * U);
  const b = new THREE.Vector3(bx * U, -by * U, z * U);
  const len = a.distanceTo(b);
  const g = new THREE.CylinderGeometry(rad * U, rad * U, len, 8);
  const m = new THREE.Mesh(g, deep);
  m.position.copy(a).add(b).multiplyScalar(0.5);
  m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0),
    b.clone().sub(a).normalize());
  m.castShadow = true;
  return m;
}

// ---------------------------------------------------------------- machines
function car() {
  const g = new THREE.Group();
  const body = solid((s) => {
    s.moveTo(5, -18); s.lineTo(4, -38);
    s.bezierCurveTo(10, -47, 34, -52, 76, -55);
    s.bezierCurveTo(90, -71, 108, -82, 132, -83);
    s.lineTo(190, -83);
    s.bezierCurveTo(209, -81, 221, -70, 230, -52);
    s.bezierCurveTo(235, -43, 238, -35, 238, -27);
    s.lineTo(237, -18);
    s.lineTo(222, -18); s.bezierCurveTo(222, -58, 170, -58, 170, -18);
    s.lineTo(78, -18); s.bezierCurveTo(78, -58, 26, -58, 26, -18);
    s.closePath();
  }, 92, paper, 3);
  g.add(body);
  const win = solid((s) => {
    s.moveTo(92, -56);
    s.bezierCurveTo(103, -72, 117, -80, 138, -81);
    s.lineTo(184, -81);
    s.bezierCurveTo(200, -80, 210, -70, 217, -56);
    s.closePath();
  }, 96, glass, 0.4);
  win.position.y = 0;
  g.add(win);
  for (const x of [52, 196]) for (const z of [-46, 46]) g.add(wheel(18, 15, x, 18, z));
  return g;
}

function sportbike() {
  const g = new THREE.Group();
  g.add(solid((s) => {
    s.moveTo(36, -38); s.lineTo(26, -34); s.lineTo(24, -52); s.lineTo(34, -66);
    s.lineTo(48, -68); s.lineTo(52, -58); s.lineTo(72, -56); s.lineTo(78, -54);
    s.lineTo(92, -56); s.lineTo(112, -50); s.lineTo(106, -43); s.lineTo(76, -42);
    s.lineTo(70, -30); s.lineTo(46, -30); s.closePath();
  }, 26, paper, 2.4));
  g.add(tube(38, 50, 20, 20, 0, 2));
  g.add(tube(68, 30, 102, 19, 0, 2));
  for (const x of [20, 102]) g.add(wheel(18, 11, x, 18, 0));
  return g;
}

function maxiscooter() {
  const g = new THREE.Group();
  g.add(solid((s) => {
    s.moveTo(26, -32); s.lineTo(30, -54); s.lineTo(44, -60); s.lineTo(54, -52);
    s.lineTo(54, -32); s.lineTo(78, -32); s.lineTo(82, -50); s.lineTo(98, -58);
    s.lineTo(122, -56); s.lineTo(124, -44); s.lineTo(116, -32); s.closePath();
  }, 30, paper, 2.4));
  const scr = solid((s) => {
    s.moveTo(34, -58); s.lineTo(38, -86); s.lineTo(52, -88); s.lineTo(48, -58);
    s.closePath();
  }, 22, glass, 0.4);
  g.add(scr);
  g.add(tube(44, 52, 22, 18, 0, 2));
  g.add(tube(82, 32, 112, 17, 0, 2));
  for (const x of [22, 112]) g.add(wheel(16, 12, x, 16, 0));
  return g;
}

function minibike() {
  const g = new THREE.Group();
  g.add(solid((s) => {
    s.moveTo(38, -44); s.lineTo(46, -50); s.lineTo(58, -49); s.lineTo(60, -44);
    s.lineTo(70, -52); s.lineTo(86, -49); s.lineTo(86, -42); s.lineTo(58, -40);
    s.lineTo(38, -38); s.closePath();
  }, 24, paper, 2.2));
  g.add(solid((s) => {
    s.moveTo(42, -38); s.lineTo(44, -26); s.lineTo(60, -26); s.lineTo(60, -38);
    s.closePath();
  }, 20, deep, 1.4));
  g.add(tube(34, 47, 21, 19, 0, 2.2));
  g.add(tube(58, 31, 82, 19, 0, 2.2));
  g.add(tube(32, 62, 32, 47, 0, 1.6));
  g.add(tube(22, 64, 42, 66, 0, 1.4));
  for (const x of [20, 82]) g.add(wheel(17, 14, x, 17, 0));
  return g;
}

function roadbike() {
  const g = new THREE.Group();
  const pts = [[58, 23, 40, 46], [58, 23, 82, 62], [36, 58, 82, 62], [36, 58, 40, 46],
    [40, 46, 24, 23], [58, 23, 96, 23], [82, 62, 96, 23], [82, 62, 80, 68],
    [72, 68, 92, 67], [30, 60, 44, 60], [36, 58, 30, 60]];
  for (const [ax, ay, bx, by] of pts) g.add(tube(ax, ay, bx, by, 0, 1.5));
  for (const x of [24, 96]) g.add(wheel(23, 5, x, 23, 0));
  return g;
}

function smallwheeler() {
  const g = new THREE.Group();
  const pts = [[28, 42, 88, 42], [28, 26, 88, 26], [28, 42, 43, 26], [43, 26, 58, 42],
    [58, 42, 73, 26], [73, 26, 88, 42], [28, 48, 28, 38], [28, 38, 18, 14],
    [88, 42, 92, 14], [88, 26, 92, 14], [78, 42, 80, 60], [70, 62, 90, 61],
    [20, 54, 38, 54], [28, 48, 28, 54]];
  for (const [ax, ay, bx, by] of pts) g.add(tube(ax, ay, bx, by, 0, 1.6));
  for (const x of [18, 92]) g.add(wheel(14, 5, x, 14, 0));
  return g;
}

// ---------------------------------------------------------------- the garage
const GW = 7.6, GD = 2.1, GH = 1.9, RIDGE = 0.5, T_ = 0.07;   // metres
const DOOR_W = GW - 0.5, DOOR_H = GH - 0.22;

const building = new THREE.Group();
scene.add(building);

// floor slab
const slab = box(GW + 0.5, 0.12, GD + 0.5, deep);
slab.position.set(0, -0.06, 0);
building.add(slab);

// side and back walls
const back = box(GW, GH, T_);
back.position.set(0, GH / 2, -GD / 2);
building.add(back);
for (const sx of [-1, 1]) {
  const w = box(T_, GH, GD);
  w.position.set(sx * (GW / 2 - T_ / 2), GH / 2, 0);
  building.add(w);
  // gable triangle
  const tri = new THREE.Shape();
  tri.moveTo(-GD / 2, 0); tri.lineTo(GD / 2, 0); tri.lineTo(0, RIDGE); tri.closePath();
  const tg = new THREE.ExtrudeGeometry(tri, { depth: T_, bevelEnabled: false });
  tg.rotateY(Math.PI / 2);
  tg.translate(-T_ / 2, 0, 0);
  const tm = new THREE.Mesh(tg, paper);
  tm.position.set(sx * (GW / 2 - T_ / 2), GH, 0);
  tm.castShadow = true; tm.receiveShadow = true;
  building.add(edged(tm));
}
// front header above the door
const header = box(GW, GH - DOOR_H, T_);
header.position.set(0, DOOR_H + (GH - DOOR_H) / 2, GD / 2);
building.add(header);
for (const sx of [-1, 1]) {                    // narrow piers either side
  const p = box((GW - DOOR_W) / 2, DOOR_H, T_);
  p.position.set(sx * (GW + DOOR_W) / 4, DOOR_H / 2, GD / 2);
  building.add(p);
}

// roof: two slabs meeting at the ridge
const EAVE = GD / 2 + 0.1;
const slope = Math.atan2(RIDGE, EAVE);
const len = Math.hypot(RIDGE, EAVE);
for (const sz of [-1, 1]) {
  const r = box(GW + 0.3, 0.07, len);
  r.position.set(0, GH + RIDGE / 2, sz * EAVE / 2);
  r.rotation.x = sz * slope;
  building.add(r);
}

// shutter
const shutter = new THREE.Group();
const panel = box(DOOR_W, DOOR_H, 0.045);
panel.position.set(0, DOOR_H / 2, GD / 2 + 0.03);
shutter.add(panel);
for (let i = 1; i < 11; i++) {                 // slat lines
  const s = box(DOOR_W, 0.008, 0.012, deep);
  s.position.set(0, (DOOR_H * i) / 11, GD / 2 + 0.056);
  shutter.add(s);
}
const handle = box(0.5, 0.035, 0.03, deep);
handle.position.set(0, 0.16, GD / 2 + 0.06);
shutter.add(handle);
building.add(shutter);

// what is inside
const inside = new THREE.Group();
building.add(inside);
const stalls = [
  [car(), -2.52, 0], [sportbike(), -0.3, 0], [maxiscooter(), 0.85, 0], [minibike(), 2.3, 0],
];
for (const [obj, x] of stalls) {
  obj.position.set(x, 0, 0.1);
  inside.add(obj);
}

// bicycles, hung outside on the gable end
const wall = GW / 2 + 0.05;
for (const [bike, y] of [[roadbike(), 1.26], [smallwheeler(), 0.5]]) {
  bike.rotation.y = -Math.PI / 2;
  bike.position.set(wall, y, -0.6);
  building.add(bike);
  const rail = box(0.035, 0.035, 1.5, deep);
  rail.position.set(wall - 0.06, y + 0.52, -0.6 + 0.6);
  building.add(rail);
  for (const dz of [0.24, 0.96]) {
    const hook = box(0.02, 0.5, 0.02, deep);
    hook.position.set(wall - 0.06, y + 0.28, -0.6 + dz);
    building.add(hook);
  }
}

// apron
const apron = new THREE.Mesh(new THREE.CircleGeometry(13, 64), ground);
apron.rotation.x = -Math.PI / 2;
apron.position.y = -0.12;
apron.receiveShadow = true;
scene.add(apron);

// ---------------------------------------------------------------- open / close
let open = false, t = 0;
function toggle() {
  open = !open;
  el.setAttribute('aria-expanded', String(open));
  if (hint) hint.textContent = open ? '닫기 · 끌어서 돌려보기' : '열기 · 끌어서 돌려보기';
}
el.addEventListener('click', (e) => { if (!controls._moved) toggle(); });
el.addEventListener('keydown', (e) => {
  if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggle(); }
});
controls.addEventListener('start', () => { controls._moved = false; });
controls.addEventListener('change', () => { controls._moved = true; });

// ---------------------------------------------------------------- loop
function resize() {
  const w = el.clientWidth, h = Math.round(Math.min(w * 0.62, innerHeight * 0.76));
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  const far = w < 620 ? 13.5 : 11.2;
  camera.position.setFromSphericalCoords(far, 1.14, 0.72).add(controls.target);
  camera.updateProjectionMatrix();
  controls.update();
}
let sized = false;
function render() {
  if (!sized) { resize(); sized = true; }
  // the shutter rolls up: it keeps its head at the lintel and loses height
  t += ((open ? 1 : 0) - t) * 0.085;
  const p = Math.min(Math.max(t, 0), 0.999);
  shutter.scale.y = Math.max(1 - p, 0.001);
  shutter.position.y = DOOR_H * p;
  shutter.visible = p < 0.995;
  controls.update();
  renderer.render(scene, camera);
  requestAnimationFrame(render);
}

function applyTheme() {
  T = theme();
  scene.background = new THREE.Color(T.bg);
  paper.color.setHex(T.paper);
  deep.color.setHex(T.deep);
  ground.color.setHex(T.ground);
  key.intensity = T.key;
  edgeMat.color.setHex(T.edge);
}
applyTheme();
matchMedia('(prefers-color-scheme: dark)').addEventListener('change', applyTheme);

addEventListener('resize', () => { sized = false; });
if (fallback) fallback.hidden = true;
el.hidden = false;
render();
