/**
 * Fasad konstruktori — three.js qismi (sahifa ochilganda dynamic import). Joylar `layout.ts` da hisoblanadi, bu yerda: uy devori,
 * detallar (InstancedMesh), teginish/sudrash, animatsiya. Kadr faqat kerak bo'lganda chiziladi (bo'sh turganda batareya yemaydi).
 */
import {
  BoxGeometry, BufferAttribute, BufferGeometry, CanvasTexture, Color, DirectionalLight, Group, HemisphereLight, InstancedBufferAttribute,
  InstancedMesh, Matrix4, Mesh, MeshBasicMaterial, MeshStandardMaterial, NeutralToneMapping, PCFShadowMap,
  PerspectiveCamera, PlaneGeometry, PMREMGenerator, Quaternion, Raycaster, RepeatWrapping, Scene, SRGBColorSpace, Texture, TextureLoader, Vector2,
  Vector3, Vector4, WebGLRenderer, type Material, type WebGLProgramParametersWithUniforms,
} from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { BY_ID, type Cat } from './pieces.ts';
import { RELIEF } from './relief.generated.ts';
import { CATS, FRAMED, H, W, layout, pick, type Layout, type Rect, type Sel, type Slot } from './layout.ts';

export type Counts = Record<Cat, { placed: number; total: number }>;
export type Paint = Record<Cat, string>;
type Part = { geo: BufferGeometry; n: Texture | null; c: Texture | null };
type S = Slot & { on: boolean; t0: number; dir: 1 | -1 | 0 };
type Batch = { cat: Cat; top: boolean; mesh: InstancedMesh; mat: MeshStandardMaterial; idx: number[] };

const MM = 0.001;
const V = '?v=1';
const BASE = '/3d/fasad-lego';
const Z: Record<Cat, number> = { wall: 0, decor: 0, pilaster: 0, capital: 2, cornice: 0, trim: 0, wincap: 4, lintel: 0, plinth: 60 };
const GAP = 1.5; // mm — detallar orasidagi ingichka chok
const DROP = 420;
const X90 = new Quaternion().setFromAxisAngle(new Vector3(1, 0, 0), Math.PI / 2);
const HIDE = new Matrix4().makeScale(0, 0, 0).setPosition(0, -50, 0);

export function mount(
  view: HTMLElement,
  o: { sel: Sel; paint: Paint; active: Cat; onChange(c: Counts): void; onPickCat(c: Cat): void; onReady(): void; onFail(kind: 'nogl' | 'load'): void },
) {
  let renderer: WebGLRenderer;
  try {
    renderer = new WebGLRenderer({ antialias: true, alpha: true });
  } catch {
    o.onFail('nogl');
    return null;
  }
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.toneMapping = NeutralToneMapping;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = PCFShadowMap;
  renderer.shadowMap.autoUpdate = false;
  const el = renderer.domElement;
  view.prepend(el);

  const scene = new Scene();
  const pm = new PMREMGenerator(renderer);
  scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.3;
  pm.dispose();
  scene.add(new HemisphereLight(0xdfeaff, 0x9a907c, 0.42));
  const sun = new DirectionalLight(0xfff6ea, 2.5);
  sun.position.set(-6.4, 8.6, 5.6);
  sun.target.position.set(0, 2, 0);
  sun.castShadow = true;
  sun.shadow.mapSize.setScalar(window.innerWidth < 800 ? 2048 : 3072);
  Object.assign(sun.shadow.camera, { left: -4.2, right: 4.2, top: 3.8, bottom: -3.8, near: 2, far: 20 });
  sun.shadow.bias = -0.0003;
  sun.shadow.normalBias = 0.004;
  scene.add(sun, sun.target);

  const camera = new PerspectiveCamera(28, 1, 0.1, 60);
  const controls = new OrbitControls(camera, el);
  controls.enableDamping = !reduced;
  controls.dampingFactor = 0.12;
  controls.minAzimuthAngle = -0.95;
  controls.maxAzimuthAngle = 0.95;
  controls.minPolarAngle = 1.05;
  controls.maxPolarAngle = 1.62;
  controls.screenSpacePanning = true;
  // Telefonda bitta barmoq tik surilsa — sahifa aylanadi, yonga surilsa — uy buriladi, ikki barmoq — yaqinlashtirish
  el.style.touchAction = 'pan-y';

  let dead = false;
  let raf = 0;
  const req = () => {
    if (!raf && !dead) raf = requestAnimationFrame(frame);
  };
  controls.addEventListener('change', () => {
    const t = controls.target;
    t.set(Math.max(-2.6, Math.min(2.6, t.x)), Math.max(0.3, Math.min(4.1, t.y)), Math.max(-0.2, Math.min(0.4, t.z)));
    req();
  });

  // ---------- uy: suvoqli devor, tom, yer, deraza ----------
  const house = new Group();
  scene.add(house);
  const gx = (mm: number) => (mm - W / 2) * MM;
  const box = (w: number, h: number, d: number, m: Material, x: number, y: number, z: number, cast = true) => {
    const b = new Mesh(new BoxGeometry(w * MM, h * MM, d * MM), m);
    b.position.set(gx(x), y * MM, z * MM);
    b.castShadow = cast;
    b.receiveShadow = true;
    house.add(b);
    return b;
  };
  const noise = (draw: (c: CanvasRenderingContext2D, s: number) => void, rx: number, ry: number) => {
    const c = document.createElement('canvas');
    c.width = c.height = 256;
    draw(c.getContext('2d')!, 256);
    const t = new CanvasTexture(c);
    t.colorSpace = SRGBColorSpace;
    t.wrapS = t.wrapT = RepeatWrapping;
    t.repeat.set(rx, ry);
    return t;
  };
  const speck = (c: CanvasRenderingContext2D, s: number, base: string, n: number, a: number) => {
    c.fillStyle = base;
    c.fillRect(0, 0, s, s);
    let r = 7;
    const rnd = () => (r = (r * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < n; i++) {
      c.fillStyle = `rgba(${rnd() > 0.5 ? '255,255,255' : '40,36,30'},${rnd() * a})`;
      c.fillRect(rnd() * s, rnd() * s, 1 + rnd() * 3, 1 + rnd() * 3);
    }
  };
  const plaster = new MeshStandardMaterial({ map: noise((c, s) => speck(c, s, '#a9a59c', 2600, 0.12), 5, 4), roughness: 0.98 });
  const dark = new MeshStandardMaterial({ color: 0x2b2e33, roughness: 0.7 });
  const frameM = new MeshStandardMaterial({ color: 0x24272b, roughness: 0.45 });
  const pave = new MeshStandardMaterial({
    map: noise((c, s) => {
      speck(c, s, '#9b978f', 2200, 0.1);
      c.strokeStyle = 'rgba(40,38,34,.55)';
      c.lineWidth = 2;
      for (let i = 0; i <= 4; i++) {
        c.strokeRect(-2, i * 64, s + 4, 64);
        for (let k = 0; k < 3; k++) {
          c.beginPath();
          c.moveTo(k * 128 + (i % 2) * 64, i * 64);
          c.lineTo(k * 128 + (i % 2) * 64, i * 64 + 64);
          c.stroke();
        }
      }
    }, 14, 5),
    roughness: 0.95,
  });
  const ground = new Mesh(new PlaneGeometry(15, 4.4), pave);
  ground.rotation.x = -Math.PI / 2;
  ground.position.set(0, 0, 2.0);
  ground.receiveShadow = true;
  scene.add(ground);
  const glass = new MeshStandardMaterial({
    map: (() => {
      const c = document.createElement('canvas');
      c.width = 128;
      c.height = 256;
      const x = c.getContext('2d')!;
      const g = x.createLinearGradient(0, 0, 60, 256);
      g.addColorStop(0, '#9fb8cf');
      g.addColorStop(0.45, '#5d7387');
      g.addColorStop(1, '#2c3640');
      x.fillStyle = g;
      x.fillRect(0, 0, 128, 256);
      x.fillStyle = 'rgba(255,255,255,.16)';
      x.beginPath();
      x.moveTo(20, 0);
      x.lineTo(62, 0);
      x.lineTo(6, 256);
      x.lineTo(-40, 256);
      x.fill();
      const t = new CanvasTexture(c);
      t.colorSpace = SRGBColorSpace;
      return t;
    })(),
    roughness: 0.12,
    metalness: 0.35,
  });

  function buildHouse(l: Layout) {
    for (const m of [...house.children] as Mesh[]) {
      m.geometry.dispose();
      house.remove(m);
    }
    const w = l.win;
    const D = 260; // devor qalinligi
    const mid = -D / 2;
    // devor deraza o'rni ochiq qolgan 4 bo'lakdan
    box(w.x, H, D, plaster, w.x / 2, H / 2, mid);
    box(W - w.x - w.w, H, D, plaster, (W + w.x + w.w) / 2, H / 2, mid);
    box(w.w, w.y, D, plaster, w.x + w.w / 2, w.y / 2, mid);
    box(w.w, H - w.y - w.h, D, plaster, w.x + w.w / 2, (H + w.y + w.h) / 2, mid);
    box(W, l.plinth, Z.plinth, plaster, W / 2, l.plinth / 2, Z.plinth / 2);
    // tom
    box(W + 360, 60, 560, dark, W / 2, H + 30, -90);
    box(W + 400, 120, 40, dark, W / 2, H + 80, 200);
    // deraza: rom + oyna, katalog fasadidagidek (tepada tor bo'lim, o'rtada tik tavaqa)
    const cx = w.x + w.w / 2;
    const zf = -95;
    const g = new Mesh(new PlaneGeometry(w.w * MM, w.h * MM), glass);
    g.position.set(gx(cx), (w.y + w.h / 2) * MM, (zf - 12) * MM);
    house.add(g);
    const f = 62;
    box(w.w, f, 60, frameM, cx, w.y + f / 2, zf);
    box(w.w, f, 60, frameM, cx, w.y + w.h - f / 2, zf);
    box(f, w.h, 60, frameM, w.x + f / 2, w.y + w.h / 2, zf);
    box(f, w.h, 60, frameM, w.x + w.w - f / 2, w.y + w.h / 2, zf);
    box(w.w, 54, 56, frameM, cx, w.y + w.h * 0.74, zf);
    for (const k of [0.3, 0.7]) box(50, w.h, 56, frameM, w.x + w.w * k, w.y + w.h / 2, zf);
  }

  // ---------- detallar ----------
  const loader = new GLTFLoader();
  const texL = new TextureLoader();
  const parts = new Map<string, Promise<Part>>();
  const relief = (id: string) => RELIEF.has(id);
  function part(name: string): Promise<Part> {
    let p = parts.get(name);
    if (!p) {
      const tex = async (k: string, srgb: boolean) => {
        const t = await texL.loadAsync(`${BASE}/${name}-${k}.webp${V}`);
        t.anisotropy = 8;
        t.flipY = false;
        if (srgb) t.colorSpace = SRGBColorSpace;
        return t;
      };
      p = Promise.all([loader.loadAsync(`${BASE}/${name}.glb${V}`), relief(name) ? tex('n', false) : null, relief(name) ? tex('c', true) : null]).then(([g, n, c]) => {
        let geo: BufferGeometry | null = null;
        g.scene.traverse((q) => {
          if ((q as Mesh).isMesh) geo = (q as Mesh).geometry;
        });
        const G = geo as unknown as BufferGeometry;
        G.computeBoundingBox();
        const b = G.boundingBox!;
        const pos = G.getAttribute('position');
        const uv = new Float32Array(pos.count * 2);
        for (let i = 0; i < pos.count; i++) {
          uv[i * 2] = (pos.getX(i) - b.min.x) / (b.max.x - b.min.x);
          uv[i * 2 + 1] = (pos.getZ(i) - b.min.z) / (b.max.z - b.min.z);
        }
        G.setAttribute('uv', new BufferAttribute(uv, 2));
        return { geo: G, n, c };
      });
      p.catch(() => parts.delete(name));
      parts.set(name, p);
    }
    return p;
  }

  // Devor va naqshli tasma to'g'ri chetdan "kesiladi" (deraza atrofi, tom osti) — ustalar joyida kesgani kabi
  const clipU: Record<'wall' | 'decor', { r: { value: Vector4 }; h: { value: Vector4[] } }> = {
    wall: { r: { value: new Vector4() }, h: { value: [new Vector4(), new Vector4(), new Vector4()] } },
    decor: { r: { value: new Vector4() }, h: { value: [new Vector4(), new Vector4(), new Vector4()] } },
  };
  const clip = (m: Material, c: 'wall' | 'decor') => {
    m.onBeforeCompile = (s: WebGLProgramParametersWithUniforms) => {
      s.uniforms.uR = clipU[c].r;
      s.uniforms.uH = clipU[c].h;
      s.vertexShader = s.vertexShader
        .replace('#include <common>', '#include <common>\nvarying vec2 vW;')
        .replace('#include <project_vertex>', '#include <project_vertex>\nvW = (modelMatrix * instanceMatrix * vec4(transformed, 1.0)).xy;');
      s.fragmentShader = s.fragmentShader
        .replace('#include <common>', '#include <common>\nvarying vec2 vW;\nuniform vec4 uR;\nuniform vec4 uH[3];')
        .replace('void main() {', 'void main() {\n  if (vW.x < uR.x || vW.y < uR.y || vW.x > uR.z || vW.y > uR.w) discard;\n  for (int i = 0; i < 3; i++) if (vW.x > uH[i].x && vW.y > uH[i].y && vW.x < uH[i].z && vW.y < uH[i].w) discard;');
    };
    m.customProgramCacheKey = () => 'clip';
  };
  const v4 = (v: Vector4, r: Rect | null) => (r ? v.set(gx(r.x), r.y * MM, gx(r.x + r.w), (r.y + r.h) * MM) : v.set(99, 99, 99, 99));

  let L = layout(o.sel);
  let sel: Sel = { ...o.sel };
  let paint: Paint = { ...o.paint };
  let active: Cat = o.active;
  let slots: S[] = [];
  let batches: Batch[] = [];
  let ghost: InstancedMesh | null = null;
  let snap = -1;
  let hint: Cat | null = null;
  const moving = new Set<number>();

  const _m = new Matrix4();
  const _p = new Vector3();
  const _q = new Quaternion();
  const _r = new Quaternion();
  const _s = new Vector3();
  const ZA = new Vector3(0, 0, 1);
  const ease = (t: number) => 1 - (1 - t) ** 3;

  function matrix(s: S, now: number): Matrix4 {
    const pc = BY_ID[sel[s.cat]];
    let k = s.on ? 1 : 0;
    if (s.dir) {
      const t = Math.min(1, Math.max(0, (now - s.t0) / (s.dir > 0 ? DROP : 200)));
      k = s.dir > 0 ? ease(t) : 1 - t * t;
      if (t >= 1) s.dir = 0;
    }
    if (k <= 0.001) return HIDE;
    _r.setFromAxisAngle(ZA, (s.rot * Math.PI) / 2 + (s.flip ? Math.PI : 0));
    _q.multiplyQuaternions(_r, X90);
    _p.set(gx(s.x), s.y * MM, Z[s.cat] * MM + (1 - k) * 0.75);
    const odd = s.rot % 2 === 1;
    const lw = odd ? s.h : s.w;
    const lh = odd ? s.w : s.h;
    const g = s.cat === 'wall' || s.cat === 'decor' || s.cat === 'plinth' ? GAP : 0;
    const e = 0.55 + 0.45 * k;
    _s.set(((lw - g) / pc.gw) * e, 1, ((lh - g) / pc.gh) * e);
    // yuzasi oldinga: model y -> devordan tashqariga; qalinlik asl holicha
    return _m.compose(_p, _q, _s);
  }

  const cAct = new Color(0xffb021);
  const cIdle = new Color(0x7fb2e5);
  const cSnap = new Color(0x3ddc84);
  const cHint = new Color(0xffe08a);
  function drawGhosts() {
    if (!ghost) return;
    _q.identity();
    slots.forEach((s, i) => {
      if (s.on && !s.dir) {
        ghost!.setMatrixAt(i, HIDE);
        return;
      }
      _p.set(gx(s.x), s.y * MM, (Z[s.cat] + 5) * MM);
      _s.set((s.w - 14) * MM, (s.h - 14) * MM, 0.006);
      ghost!.setMatrixAt(i, s.on ? HIDE : _m.compose(_p, _q, _s));
      ghost!.setColorAt(i, i === snap ? cSnap : s.cat === hint ? cHint : s.cat === active ? cAct : cIdle);
    });
    ghost.instanceMatrix.needsUpdate = true;
    if (ghost.instanceColor) ghost.instanceColor.needsUpdate = true;
  }

  function frame(now: number) {
    raf = 0;
    if (dead) return;
    const cam = controls.update();
    if (moving.size) {
      for (const b of batches) {
        let d = false;
        b.idx.forEach((i, k) => {
          if (!moving.has(i)) return;
          b.mesh.setMatrixAt(k, matrix(slots[i], now));
          d = true;
        });
        if (d) b.mesh.instanceMatrix.needsUpdate = true;
      }
      for (const i of [...moving]) if (!slots[i].dir) moving.delete(i);
      renderer.shadowMap.needsUpdate = true;
    }
    drawGhosts();
    renderer.render(scene, camera);
    if (cam || moving.size) req();
  }

  function counts(): Counts {
    const c = Object.fromEntries(CATS.map((k) => [k, { placed: 0, total: 0 }])) as Counts;
    for (const s of slots) {
      c[s.cat].total++;
      if (s.on) c[s.cat].placed++;
    }
    return c;
  }
  const changed = () => {
    o.onChange(counts());
    req();
  };

  function set(i: number, on: boolean, delay = 0) {
    const s = slots[i];
    if (s.on === on) return;
    s.on = on;
    s.dir = reduced ? 0 : on ? 1 : -1;
    s.t0 = performance.now() + delay;
    moving.add(i);
  }

  let job = 0;
  async function rebuild(prev: { l: Layout; slots: S[] } | null) {
    const my = ++job;
    const names = new Set<string>();
    for (const c of CATS) {
      names.add(sel[c]);
      if (FRAMED.has(sel[c])) names.add(sel[c] + '-t');
    }
    let got: Map<string, Part>;
    try {
      got = new Map(await Promise.all([...names].map(async (n) => [n, await part(n)] as const)));
    } catch {
      if (my === job && !dead) o.onFail('load');
      return;
    }
    if (my !== job || dead) return;
    const nl = layout(sel);
    // Mahsulot almashganda devor saqlanadi: yangi katak markazi ostida oldin detal bo'lsa — yangisi ham terilgan
    const same = (c: Cat, x: number, y: number, i: number) => {
      if (!prev) return false;
      const old = prev.slots.filter((s) => s.cat === c);
      if (!old.length) return false;
      if (old.every((s) => s.on)) return true;
      if (c !== 'wall' && c !== 'decor') return old[Math.min(i, old.length - 1)].on;
      return old.some((s) => s.on && Math.abs(s.x - x) <= s.w / 2 && Math.abs(s.y - y) <= s.h / 2);
    };
    const seen: Partial<Record<Cat, number>> = {};
    slots = nl.slots.map((s) => {
      const i = (seen[s.cat] = (seen[s.cat] ?? -1) + 1);
      return { ...s, on: same(s.cat, s.x, s.y, i), t0: 0, dir: 0 };
    });
    L = nl;
    v4(clipU.wall.r.value, L.field);
    L.holes.forEach((h, i) => v4(clipU.wall.h.value[i], h));
    v4(clipU.decor.r.value, L.band);
    clipU.decor.h.value.forEach((h) => v4(h, null));
    buildHouse(L);

    for (const b of batches) {
      scene.remove(b.mesh);
      b.mesh.dispose();
      b.mat.dispose();
    }
    batches = [];
    for (const c of CATS) for (const top of [false, true]) {
      const idx = slots.flatMap((s, i) => (s.cat === c && !!s.top === top ? [i] : []));
      if (!idx.length) continue;
      const pt = got.get(sel[c] + (top ? '-t' : ''))!;
      const mat = new MeshStandardMaterial({ color: paint[c], roughness: 0.86, map: pt.c, normalMap: pt.n });
      if (pt.n) mat.normalScale.set(1, -1);
      if (c === 'wall' || c === 'decor') clip(mat, c);
      const mesh = new InstancedMesh(pt.geo, mat, idx.length);
      mesh.castShadow = mesh.receiveShadow = true;
      mesh.frustumCulled = false;
      idx.forEach((i, k) => mesh.setMatrixAt(k, matrix(slots[i], 0)));
      scene.add(mesh);
      batches.push({ cat: c, top, mesh, mat, idx });
    }

    if (ghost) {
      scene.remove(ghost);
      ghost.dispose();
    }
    const gm = new MeshBasicMaterial({ transparent: true, opacity: 0.5, depthWrite: false });
    ghost = new InstancedMesh(new BoxGeometry(1, 1, 1), gm, slots.length);
    ghost.frustumCulled = false;
    ghost.renderOrder = 1;
    // panel kataklari ham deraza va chetdan kesilsin: har instansiyaga o'z chegarasi
    const lim = new Float32Array(slots.length);
    slots.forEach((s, i) => (lim[i] = s.cat === 'wall' ? 1 : s.cat === 'decor' ? 2 : 0));
    ghost.geometry.setAttribute('aK', new InstancedBufferAttribute(lim, 1));
    gm.onBeforeCompile = (s) => {
      s.uniforms.uR = clipU.wall.r;
      s.uniforms.uD = clipU.decor.r;
      s.uniforms.uH = clipU.wall.h;
      s.vertexShader = s.vertexShader
        .replace('#include <common>', '#include <common>\nattribute float aK;\nvarying float vK;\nvarying vec2 vW;')
        .replace('#include <project_vertex>', '#include <project_vertex>\nvK = aK;\nvW = (modelMatrix * instanceMatrix * vec4(transformed, 1.0)).xy;');
      s.fragmentShader = s.fragmentShader
        .replace('#include <common>', '#include <common>\nvarying float vK;\nvarying vec2 vW;\nuniform vec4 uR;\nuniform vec4 uD;\nuniform vec4 uH[3];')
        .replace('void main() {', 'void main() {\n  if (vK > 0.5) { vec4 b = vK > 1.5 ? uD : uR; if (vW.x < b.x || vW.y < b.y || vW.x > b.z || vW.y > b.w) discard;\n  if (vK < 1.5) for (int i = 0; i < 3; i++) if (vW.x > uH[i].x && vW.y > uH[i].y && vW.x < uH[i].z && vW.y < uH[i].w) discard; }');
    };
    drawGhosts();
    scene.add(ghost);
    renderer.shadowMap.needsUpdate = true;
    changed();
  }

  // ---------- kamera ----------
  function fit() {
    const w = view.clientWidth;
    const h = view.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    req();
  }
  function home() {
    const a = camera.aspect;
    const t = Math.tan((camera.fov * Math.PI) / 360);
    const dist = Math.max(4.75 / 2 / t, (W * MM + 0.75) / 2 / t / a) + 0.45;
    controls.target.set(0, 2.12, 0);
    const az = a < 1 ? 0.06 : 0.16;
    camera.position.set(Math.sin(az) * dist, 2.0, Math.cos(az) * dist);
    controls.minDistance = 1.6;
    controls.maxDistance = dist * 1.35;
    controls.update();
    req();
  }
  const ro = new ResizeObserver(fit);
  ro.observe(view);

  // ---------- teginish ----------
  const ray = new Raycaster();
  const ndc = new Vector2();
  function at(x: number, y: number): number {
    const r = el.getBoundingClientRect();
    if (x < r.left || x > r.right || y < r.top || y > r.bottom) return -1;
    ndc.set(((x - r.left) / r.width) * 2 - 1, -((y - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(ndc, camera);
    const { origin: a, direction: d } = ray.ray;
    const t = (0.035 - a.z) / d.z;
    return t > 0 ? pick(L, (a.x + d.x * t) / MM + W / 2, (a.y + d.y * t) / MM) : -1;
  }
  const downs = new Map<number, { x: number; y: number; t: number }>();
  let multi = false;
  const down = (e: PointerEvent) => {
    downs.set(e.pointerId, { x: e.clientX, y: e.clientY, t: performance.now() });
    if (downs.size > 1) multi = true;
  };
  const up = (e: PointerEvent) => {
    const d = downs.get(e.pointerId);
    downs.delete(e.pointerId);
    const was = multi;
    if (!downs.size) multi = false;
    if (e.type !== 'pointerup' || !d || was || (e.pointerType === 'mouse' && e.button !== 0)) return;
    if (Math.hypot(e.clientX - d.x, e.clientY - d.y) > 8 || performance.now() - d.t > 650) return;
    const i = at(e.clientX, e.clientY);
    if (i < 0) return;
    set(i, !slots[i].on);
    if (slots[i].cat !== active) {
      active = slots[i].cat;
      o.onPickCat(active);
    }
    changed();
  };
  el.addEventListener('pointerdown', down);
  el.addEventListener('pointerup', up);
  el.addEventListener('pointercancel', up);

  const order = (a: number, b: number) => slots[a].y - slots[b].y || slots[a].x - slots[b].x;
  const empty = (c?: Cat) => slots.flatMap((s, i) => (!s.on && (!c || s.cat === c) ? [i] : [])).sort(order);

  fit();
  home();
  rebuild(null).then(() => {
    if (!dead && slots.length) o.onReady();
  });

  return {
    select(next: Sel) {
      sel = { ...next };
      return rebuild({ l: L, slots });
    },
    setActive(c: Cat) {
      active = c;
      req();
    },
    setPaint(p: Paint) {
      paint = { ...p };
      for (const b of batches) b.mat.color.set(paint[b.cat]);
      req();
    },
    /** Sudrash: kursor ostidagi mos bo'sh katak yashil bo'ladi; qo'yib yuborilsa detal tushadi. */
    drag(x: number, y: number, c: Cat): boolean {
      const i = at(x, y);
      snap = i >= 0 && slots[i].cat === c && !slots[i].on ? i : -1;
      hint = c;
      req();
      return snap >= 0;
    },
    drop(commit: boolean): boolean {
      const i = snap;
      snap = -1;
      hint = null;
      const ok = commit && i >= 0;
      if (ok) set(i, true);
      changed();
      return ok;
    },
    placeNext(c: Cat) {
      const i = empty(c)[0];
      if (i != null) set(i, true);
      changed();
    },
    fill(c?: Cat) {
      const e = empty(c);
      // pastdan tepaga to'lqin: sokol, devor, bezaklar, tom osti — haqiqiy terish tartibi
      e.forEach((i, k) => set(i, true, reduced ? 0 : (k / Math.max(1, e.length - 1)) * (c ? 700 : 2200)));
      changed();
    },
    clear(c?: Cat) {
      slots.forEach((s, i) => s.on && (!c || s.cat === c) && set(i, false));
      changed();
    },
    home,
    photo(): Promise<Blob | null> {
      const v = ghost?.visible;
      if (ghost) ghost.visible = false;
      const { clientWidth: w, clientHeight: h } = view;
      const bg = scene.background;
      scene.background = new Color(0xd9e4ee);
      renderer.setSize(1600, Math.round((1600 * h) / w), false);
      renderer.render(scene, camera);
      return new Promise((res) =>
        el.toBlob((b) => {
          scene.background = bg;
          if (ghost) ghost.visible = v ?? true;
          fit();
          res(b);
        }, 'image/jpeg', 0.92),
      );
    },
    dispose() {
      dead = true;
      if (raf) cancelAnimationFrame(raf);
      ro.disconnect();
      controls.dispose();
      renderer.dispose();
      el.remove();
    },
  };
}
export type Engine = NonNullable<ReturnType<typeof mount>>;
