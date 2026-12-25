/**
 * Fasad konstruktori — three.js qismi (sahifa ochilganda dynamic import). Joylar `layout.ts` da hisoblanadi, bu yerda: uy devori,
 * detallar (InstancedMesh), teginish/sudrash, animatsiya. Kadr faqat kerak bo'lganda chiziladi (bo'sh turganda batareya yemaydi).
 */
import {
  BoxGeometry, BufferAttribute, BufferGeometry, CanvasTexture, Color, DoubleSide, DirectionalLight, Group, HemisphereLight, InstancedBufferAttribute,
  InstancedMesh, Matrix4, Mesh, MeshBasicMaterial, MeshStandardMaterial, NeutralToneMapping, PCFShadowMap,
  PerspectiveCamera, PlaneGeometry, PMREMGenerator, Quaternion, Raycaster, RepeatWrapping, Scene, SRGBColorSpace, Texture, TextureLoader, Vector2,
  Vector3, Vector4, WebGLRenderer, type Material, type WebGLProgramParametersWithUniforms,
} from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { BY_ID, type Cat } from './pieces.ts';
import { RELIEF } from './relief.generated.ts';
import { WALL_BY_ID, type WallId } from './walls.ts';
import { CATS, FRAMED, H, W, inRect, layout, pick, type Layout, type Rect, type Sel, type Slot } from './layout.ts';

export type Counts = Record<Cat, { placed: number; total: number }>;
export type Paint = Record<Cat, string>;
type Part = { geo: BufferGeometry; n: Texture | null; c: Texture | null };
/** `t0` — detal harakati boshlanishi; `g0`/`gd` — uning tagidagi qatlam (gruntovka + yelim) surtilishi. */
type S = Slot & { on: boolean; t0: number; dir: 1 | -1 | 0; g0: number; gd: 1 | -1 | 0; coat: [number, number][]; glue: [number, number][] };
type Batch = { cat: Cat; top: boolean; mesh: InstancedMesh; mat: MeshStandardMaterial; idx: number[] };

const MM = 0.001;
const V = '?v=2';
const BASE = '/3d/fasad-lego';
const Z: Record<Cat, number> = { wall: 0, decor: 0, pilaster: 0, capital: 2, cornice: 0, trim: 0, wincap: 4, lintel: 0, plinth: 60 };
const GAP = 1.5; // mm — detallar orasidagi ingichka chok
const DROP = 420;
// Ish tartibi katalogdagidek: devorga yupqa qatlam, ustidan shpatel bilan yelim, keyin detal yopishadi
const COAT = 300;
const GLUE_AT = 170;
const GLUE = 330;
const LAG = 430;
const MASK = 8; // yelim niqobi: 1 piksel = 8 mm
const X90 = new Quaternion().setFromAxisAngle(new Vector3(1, 0, 0), Math.PI / 2);
const HIDE = new Matrix4().makeScale(0, 0, 0).setPosition(0, -50, 0);

export function mount(
  view: HTMLElement,
  o: { sel: Sel; paint: Paint; wall: WallId; active: Cat; onChange(c: Counts): void; onPickCat(c: Cat): void; onReady(): void; onFail(kind: 'nogl' | 'load'): void },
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
  renderer.shadowMap.needsUpdate = true;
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
  // Devor asosi (g'isht, samon, OSB...): faktura haqiqiy o'lchamida, uv metrda
  const texL = new TextureLoader();
  const tile = async (name: string, mm: number, srgb: boolean) => {
    const t = await texL.loadAsync(`${BASE}/${name}.webp${V}`);
    t.wrapS = t.wrapT = RepeatWrapping;
    t.repeat.setScalar(1000 / mm);
    t.anisotropy = 8;
    if (srgb) t.colorSpace = SRGBColorSpace;
    return t;
  };
  const plaster = new MeshStandardMaterial({ color: 0x9c988f, roughness: 0.96 });
  let wallId: WallId = o.wall;
  async function loadWall(id: WallId) {
    const w = WALL_BY_ID[id];
    const [map, normalMap] = await Promise.all([tile(`devor-${id}`, w.mm, true), tile(`devor-${id}-n`, w.mm, false)]);
    if (dead || wallId !== id) return;
    plaster.map?.dispose();
    plaster.normalMap?.dispose();
    plaster.color.set(0xffffff);
    Object.assign(plaster, { map, normalMap, needsUpdate: true });
    glueU.uGlue.value.set(w.glue === 'foam' ? 0xf3ead6 : 0xffffff);
    glueU.uCoat.value.set(w.glue === 'foam' ? 0xb7afa0 : 0x8d8c89);
    req();
  }

  // Yelim qatlami: har detal tagidagi notekis chetli dog'lar niqobga chiziladi (qizil — birinchi qatlam, yashil — yelim)
  const mask = document.createElement('canvas');
  mask.width = Math.round(W / MASK);
  mask.height = Math.round(H / MASK);
  const mc = mask.getContext('2d')!;
  const maskT = new CanvasTexture(mask);
  const glueU = { uMask: { value: maskT }, uGlue: { value: new Color(0xffffff) }, uCoat: { value: new Color(0x8d8c89) }, uPx: { value: new Vector2(1 / mask.width, 1 / mask.height) } };
  const glueM = new MeshStandardMaterial({ color: 0xffffff, roughness: 0.9 });
  glueM.onBeforeCompile = (m) => {
    Object.assign(m.uniforms, glueU);
    m.vertexShader = m.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec2 vM;')
      .replace('#include <project_vertex>', `#include <project_vertex>\nvM = vec2(modelMatrix * vec4(transformed, 1.0)) / vec2(${(W * MM).toFixed(3)}, ${(H * MM).toFixed(3)}) + vec2(0.5, 0.0);`);
    m.fragmentShader = m.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec2 vM;\nuniform sampler2D uMask;\nuniform vec3 uGlue;\nuniform vec3 uCoat;\nuniform vec2 uPx;')
      .replace('#include <map_fragment>', `vec4 mk = texture2D(uMask, vM);
  if (max(mk.r, mk.g) < 0.5) discard;
  float isGlue = smoothstep(0.42, 0.58, mk.g);
  #include <map_fragment>
  float lum = dot(diffuseColor.rgb, vec3(0.333));
  diffuseColor.rgb = mix(uCoat * (0.82 + lum * 0.7), diffuseColor.rgb * uGlue, isGlue);`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
  normal = normalize(mix(nonPerturbedNormal, normal, 0.25 + 0.75 * isGlue));
  vec2 ex = vec2(uPx.x, 0.0), ey = vec2(0.0, uPx.y);
  vec2 sl = vec2(dot(texture2D(uMask, vM + ex) - texture2D(uMask, vM - ex), vec4(0.6, 1.0, 0.0, 0.0)), dot(texture2D(uMask, vM + ey) - texture2D(uMask, vM - ey), vec4(0.6, 1.0, 0.0, 0.0)));
  normal = normalize(normal - (viewMatrix * vec4(sl * 0.9, 0.0, 0.0)).xyz);`);
  };
  let loadGlue: Promise<void> | null = null;
  const glueTex = () =>
    (loadGlue ??= Promise.all([tile('devor-yelim', 1700, true), tile('devor-yelim-n', 1700, false)]).then(([map, normalMap]) => {
      Object.assign(glueM, { map, normalMap, needsUpdate: true });
      req();
    }));
  /** Cheti qo'lda surtilgandek notekis to'rtburchak (mm, detal markaziga nisbatan). */
  function smear(w: number, h: number, out: number, wave: number, seed: number): [number, number][] {
    let q = (seed * 7919 + 13) % 2147483647;
    const rnd = () => (q = (q * 16807) % 2147483647) / 2147483647;
    const hw = w / 2 + out;
    const hh = h / 2 + out;
    const pts: [number, number][] = [];
    const side = (x0: number, y0: number, x1: number, y1: number, nx: number, ny: number) => {
      const n = Math.max(2, Math.round(Math.hypot(x1 - x0, y1 - y0) / 130));
      for (let i = 0; i < n; i++) {
        const k = i / n;
        const d = (i === 0 ? -0.9 : rnd() * 2 - 1) * wave; // burchaklar yumaloq
        pts.push([x0 + (x1 - x0) * k + nx * d, y0 + (y1 - y0) * k + ny * d]);
      }
    };
    side(-hw, -hh, hw, -hh, 0, -1);
    side(hw, -hh, hw, hh, 1, 0);
    side(hw, hh, -hw, hh, 0, 1);
    side(-hw, hh, -hw, -hh, -1, 0);
    return pts;
  }
  function blob(s: S, pts: [number, number][], k: number) {
    if (k <= 0) return;
    // chapdan o'ngga surtiladi
    const left = Math.min(...pts.map((p) => p[0]));
    const at = (p: [number, number]) => [(s.x + left + (p[0] - left) * k) / MASK, (H - s.y - p[1]) / MASK] as const;
    const mid = (a: readonly [number, number], b: readonly [number, number]) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2] as const;
    const v = pts.map(at);
    const m0 = mid(v[v.length - 1], v[0]);
    mc.beginPath();
    mc.moveTo(m0[0], m0[1]);
    v.forEach((p, i) => {
      const m = mid(p, v[(i + 1) % v.length]);
      mc.quadraticCurveTo(p[0], p[1], m[0], m[1]);
    });
    mc.fill();
  }
  function drawMask(now: number) {
    mc.globalCompositeOperation = 'source-over';
    mc.fillStyle = '#000';
    mc.fillRect(0, 0, mask.width, mask.height);
    mc.globalCompositeOperation = 'lighter';
    for (const s of slots) {
      let a = s.on ? 1 : 0;
      let b = a;
      if (s.gd > 0) {
        a = ease(Math.min(1, Math.max(0, (now - s.g0) / COAT)));
        b = ease(Math.min(1, Math.max(0, (now - s.g0 - GLUE_AT) / GLUE)));
        if (b >= 1) s.gd = 0;
      } else if (s.gd < 0) {
        a = b = 1 - Math.min(1, Math.max(0, (now - s.g0) / 220));
        if (b <= 0) s.gd = 0;
      }
      mc.fillStyle = '#f00';
      blob(s, s.coat, a);
      mc.fillStyle = '#0f0';
      blob(s, s.glue, b);
    }
    maskT.needsUpdate = true;
  }
  const ledge = new MeshStandardMaterial({ color: 0x9a9892, roughness: 0.95 });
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

  /** Faktura haqiqiy o'lchamda yotsin: uv — metrda, qutining har yuzi o'z tekisligi bo'yicha. */
  const metric = (m: Mesh) => {
    const p = m.geometry.getAttribute('position');
    const n = m.geometry.getAttribute('normal');
    const uv = m.geometry.getAttribute('uv') as BufferAttribute;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i) + m.position.x;
      const y = p.getY(i) + m.position.y;
      const z = p.getZ(i) + m.position.z;
      uv.setXY(i, Math.abs(n.getX(i)) > 0.5 ? z : x, Math.abs(n.getY(i)) > 0.5 ? z : y);
    }
    return m;
  };
  function buildHouse(l: Layout) {
    for (const m of [...house.children] as Mesh[]) {
      m.geometry.dispose();
      house.remove(m);
    }
    const w = l.win;
    const D = 260; // devor qalinligi
    // devor deraza o'rni ochiq qolgan 4 bo'lakdan; ustida xuddi shu bo'laklarda yelim qatlami (niqob ko'rsatgan joyi ko'rinadi)
    const wall = (wd: number, h: number, x: number, y: number, z0: number, z1: number) => {
      metric(box(wd, h, z1 - z0, plaster, x, y, (z0 + z1) / 2));
      const g = new Mesh(new PlaneGeometry(wd * MM, h * MM), glueM);
      g.position.set(gx(x), y * MM, (z1 + 2.5) * MM);
      g.receiveShadow = true;
      house.add(metric(g));
    };
    wall(w.x, H - l.plinth, w.x / 2, (H + l.plinth) / 2, -D, 0);
    wall(W - w.x - w.w, H - l.plinth, (W + w.x + w.w) / 2, (H + l.plinth) / 2, -D, 0);
    wall(w.w, w.y - l.plinth, w.x + w.w / 2, (w.y + l.plinth) / 2, -D, 0);
    wall(w.w, H - w.y - w.h, w.x + w.w / 2, (H + w.y + w.h) / 2, -D, 0);
    wall(W, l.plinth, W / 2, l.plinth / 2, -D, Z.plinth);
    box(W, 6, Z.plinth, ledge, W / 2, l.plinth, Z.plinth / 2, false); // sokol tokchasi sement bilan yopiladi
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
  const cIdle = new Color(0xd7ecff);
  const cSnap = new Color(0x3ddc84);
  const cHint = new Color(0xffe08a);
  /** Bo'sh joylar — faqat hoshiya: devor materiali ko'rinib turadi. Tanlangan bo'lim joylari biroz bo'yaladi. */
  function drawGhosts() {
    if (!ghost) return;
    const op = ghost.geometry.getAttribute('aO') as InstancedBufferAttribute;
    _q.identity();
    slots.forEach((s, i) => {
      _p.set(gx(s.x), s.y * MM, (Z[s.cat] + 7) * MM);
      _s.set((s.w - 10) * MM, (s.h - 10) * MM, 1);
      ghost!.setMatrixAt(i, s.on || s.dir ? HIDE : _m.compose(_p, _q, _s));
      const strong = i === snap || s.cat === hint || s.cat === active;
      ghost!.setColorAt(i, i === snap ? cSnap : s.cat === hint ? cHint : s.cat === active ? cAct : cIdle);
      op.setX(i, i === snap ? 0.6 : strong ? 0.07 : 0);
    });
    op.needsUpdate = true;
    ghost.instanceMatrix.needsUpdate = true;
    if (ghost.instanceColor) ghost.instanceColor.needsUpdate = true;
  }

  // Panelni ushlab turadigan teshikli oq tasma: tepasidan chiqib turadi, keyingi qator uni yopadi (katalog 3-bet)
  const tabM = new MeshStandardMaterial({
    map: (() => {
      const c = document.createElement('canvas');
      c.width = 32;
      c.height = 96;
      const x = c.getContext('2d')!;
      x.fillStyle = '#f4f4f2';
      x.fillRect(0, 0, 32, 96);
      x.fillStyle = '#7d7f82';
      for (let i = 0; i < 6; i++) for (const k of [10, 22]) x.fillRect(k - 3, 8 + i * 15, 6, 8);
      const t = new CanvasTexture(c);
      t.colorSpace = SRGBColorSpace;
      return t;
    })(),
    roughness: 0.6,
    side: DoubleSide,
  });
  let tabs: InstancedMesh | null = null;
  let tabIdx: number[] = [];
  const tabAt = (s: S) => {
    const x = s.x - s.w * 0.22;
    const y = s.y + s.h / 2 + 34;
    // deraza va boshqa bezak ostida yoki maydondan tashqarida tasma yo'q
    if (!s.on || s.dir || !inRect(L.field, x, y + 50) || !inRect(L.field, x - 20, y) || L.holes.some((h) => inRect({ x: h.x - 20, y: h.y - 55, w: h.w + 40, h: h.h + 110 }, x, y))) return HIDE;
    _p.set(gx(x), y * MM, (Z.wall + 6) * MM);
    return _m.compose(_p, _q.identity(), _s.set(1, 1, 1));
  };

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
      if (tabs) {
        slots.forEach((s, i) => s.cat === 'wall' && moving.has(i) && tabs!.setMatrixAt(tabIdx.indexOf(i), tabAt(s)));
        tabs.instanceMatrix.needsUpdate = true;
      }
      drawMask(now);
      for (const i of [...moving]) if (!slots[i].dir && !slots[i].gd) moving.delete(i);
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
    s.gd = s.dir;
    s.g0 = performance.now() + delay + (on ? 0 : 120);
    s.t0 = performance.now() + delay + (on ? LAG : 0);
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
      // Kesilgan panel ostiga yelim ham faqat o'z maydonida surtiladi
      const b = s.cat === 'wall' ? nl.field : s.cat === 'decor' ? nl.band : null;
      const [x0, x1] = b ? [Math.max(s.x - s.w / 2, b.x), Math.min(s.x + s.w / 2, b.x + b.w)] : [s.x - s.w / 2, s.x + s.w / 2];
      const [y0, y1] = b ? [Math.max(s.y - s.h / 2, b.y), Math.min(s.y + s.h / 2, b.y + b.h)] : [s.y - s.h / 2, s.y + s.h / 2];
      const cover = (out: number, wave: number, seed: number) => smear(x1 - x0, y1 - y0, out, wave, seed).map(([x, y]) => [x + (x0 + x1) / 2 - s.x, y + (y0 + y1) / 2 - s.y] as [number, number]);
      return { ...s, on: same(s.cat, s.x, s.y, i), t0: 0, dir: 0, g0: 0, gd: 0, coat: cover(150, 62, i * 3 + 1), glue: cover(84, 40, i * 3 + 2) };
    });
    moving.clear();
    L = nl;
    v4(clipU.wall.r.value, L.field);
    L.holes.forEach((h, i) => v4(clipU.wall.h.value[i], h));
    v4(clipU.decor.r.value, L.band);
    clipU.decor.h.value.forEach((h) => v4(h, null));
    buildHouse(L);

    drawMask(0);
    if (tabs) {
      scene.remove(tabs);
      tabs.dispose();
    }
    tabIdx = slots.flatMap((s, i) => (s.cat === 'wall' ? [i] : []));
    tabs = new InstancedMesh(new PlaneGeometry(0.034, 0.1), tabM, tabIdx.length);
    tabs.frustumCulled = false;
    tabs.receiveShadow = true;
    tabIdx.forEach((i, k) => tabs!.setMatrixAt(k, tabAt(slots[i])));
    scene.add(tabs);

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
    const gm = new MeshBasicMaterial({ transparent: true, depthWrite: false });
    ghost = new InstancedMesh(new PlaneGeometry(1, 1), gm, slots.length);
    ghost.frustumCulled = false;
    ghost.renderOrder = 1;
    // panel kataklari ham deraza va chetdan kesilsin: har instansiyaga o'z chegarasi
    const lim = new Float32Array(slots.length);
    slots.forEach((s, i) => (lim[i] = s.cat === 'wall' ? 1 : s.cat === 'decor' ? 2 : 0));
    ghost.geometry.setAttribute('aK', new InstancedBufferAttribute(lim, 1));
    ghost.geometry.setAttribute('aO', new InstancedBufferAttribute(new Float32Array(slots.length), 1));
    ghost.geometry.setAttribute('aS', new InstancedBufferAttribute(new Float32Array(slots.flatMap((s) => [s.w, s.h])), 2));
    gm.onBeforeCompile = (s) => {
      s.uniforms.uR = clipU.wall.r;
      s.uniforms.uD = clipU.decor.r;
      s.uniforms.uH = clipU.wall.h;
      s.vertexShader = s.vertexShader
        .replace('#include <common>', '#include <common>\nattribute float aK;\nattribute float aO;\nattribute vec2 aS;\nvarying float vK;\nvarying float vO;\nvarying vec2 vS;\nvarying vec2 vE;\nvarying vec2 vW;')
        .replace('#include <project_vertex>', '#include <project_vertex>\nvK = aK;\nvO = aO;\nvS = aS;\nvE = position.xy + 0.5;\nvW = (modelMatrix * instanceMatrix * vec4(transformed, 1.0)).xy;');
      s.fragmentShader = s.fragmentShader
        .replace('#include <common>', '#include <common>\nvarying float vK;\nvarying float vO;\nvarying vec2 vS;\nvarying vec2 vE;\nvarying vec2 vW;\nuniform vec4 uR;\nuniform vec4 uD;\nuniform vec4 uH[3];')
        .replace('void main() {', 'void main() {\n  if (vK > 0.5) { vec4 b = vK > 1.5 ? uD : uR; if (vW.x < b.x || vW.y < b.y || vW.x > b.z || vW.y > b.w) discard;\n  if (vK < 1.5) for (int i = 0; i < 3; i++) if (vW.x > uH[i].x && vW.y > uH[i].y && vW.x < uH[i].z && vW.y < uH[i].w) discard; }')
        .replace('#include <opaque_fragment>', 'vec2 e = min(vE, 1.0 - vE) * vS;\n  float edge = 1.0 - smoothstep(vO > 0.0 ? 9.0 : 5.0, vO > 0.0 ? 12.0 : 8.0, min(e.x, e.y));\n  diffuseColor.a = max(edge * (vO > 0.0 ? 1.0 : 0.5), vO);\n  #include <opaque_fragment>');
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
  // Asos fakturasi yuklanmasa ham konstruktor ishlaydi (tekis rangda)
  Promise.all([rebuild(null), loadWall(wallId).catch(() => {}), glueTex().catch(() => {})]).then(() => {
    if (!dead && slots.length) o.onReady();
  });

  return {
    select(next: Sel) {
      sel = { ...next };
      return rebuild({ l: L, slots });
    },
    setWall(id: WallId) {
      wallId = id;
      return loadWall(id).catch(() => {});
    },
    /** Ochilgandagi ko'rinish: sokol va zinapoya bo'lib terilgan panellar — asos, yelim va panel birga ko'rinadi. */
    demo(c: Cat) {
      const f = L.field;
      const first = slots.flatMap((s, i) => (s.cat === 'plinth' || (s.cat === 'wall' && (s.y - f.y) / f.h < 0.06 + 0.5 * ((s.x + s.w / 2 - f.x) / f.w) ** 1.4) ? [i] : [])).sort(order);
      first.forEach((i, k) => set(i, true, reduced ? 0 : 200 + k * 70));
      if (c !== 'wall' && c !== 'plinth') empty(c).slice(0, 1).forEach((i) => set(i, true, reduced ? 0 : 300));
      changed();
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
      e.forEach((i, k) => set(i, true, reduced ? 0 : (k / Math.max(1, e.length - 1)) * (c ? 1100 : 2800)));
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
