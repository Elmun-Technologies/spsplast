// «Soty» qopqoqlari (2026-12-02): balandlik xaritasidan (qopqoq-2026-12-02/hm.py) qolip, beton quyma va sahna.
// m=mold|cast — studiya (shaffof fon, PNG); m=scene — HDRI bog', g'isht ustunlar + devor.
// k=piramida (ustun qopqog'i) | ikki_qiya (ikki qiyali qopqoq). Qolgan parametrlar: cam*, sun*, exp, env.
import * as THREE from 'three';
import { num, str, col, tex } from '/render/kcommon.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
const W = num('w', 1600), H = num('h', 1500), SS = num('ss', 2), MODE = str('m', 'mold'), K = str('k', 'piramida');
const MM = 0.001;

async function loadHM(k, s) {
  const meta = await (await fetch(`/tex/qq_${k}.json`)).json();
  const h = new Float32Array(await (await fetch(`/tex/qq_${k}_${s}.bin`)).arrayBuffer());
  return { meta, h };
}
// to'r: i0..i1 × j0..j1, y = h*sc (m); uv — plan metrda * uvs
function seq(a, b, st) { const r = []; for (let i = a; i < b; i += st) r.push(i); r.push(b); return r; }
const DEC = num('dec', MODE === 'scene' ? 3 : 1);
function grid(meta, h, i0, i1, j0, j1, uvs = 2) {
  const [nx, ny] = meta.n, px = meta.px, cx = (nx - 1) / 2, cy = (ny - 1) / 2;
  const I = seq(i0, i1, DEC), J = seq(j0, j1, DEC), w = I.length, hh = J.length;
  const pos = new Float32Array(w * hh * 3), uv = new Float32Array(w * hh * 2);
  let p = 0, q = 0;
  for (const j of J) for (const i of I) {
    const x = (i - cx) * px * MM, z = (j - cy) * px * MM;
    pos[p++] = x; pos[p++] = h[j * nx + i] * MM; pos[p++] = z; uv[q++] = x * uvs; uv[q++] = z * uvs;
  }
  const idx = new Uint32Array((w - 1) * (hh - 1) * 6); let t = 0;
  for (let j = 0; j < hh - 1; j++) for (let i = 0; i < w - 1; i++) {
    const a = j * w + i, b = a + 1, c = a + w, d = c + 1;
    idx[t++] = a; idx[t++] = c; idx[t++] = b; idx[t++] = b; idx[t++] = c; idx[t++] = d;
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  g.setIndex(new THREE.BufferAttribute(idx, 1)); g.computeVertexNormals(); return g;
}
// to'r chetidan pastga devor (y0 gacha): yon yuzalar
function skirt(meta, h, i0, i1, j0, j1, y0, uvs = 2) {
  const [nx, ny] = meta.n, px = meta.px, cx = (nx - 1) / 2, cy = (ny - 1) / 2;
  const P = [], U = [], N = [];
  const ring = [];
  for (let i = i0; i <= i1; i++) ring.push([i, j0, 0, -1]);
  for (let j = j0; j <= j1; j++) ring.push([i1, j, 1, 0]);
  for (let i = i1; i >= i0; i--) ring.push([i, j1, 0, 1]);
  for (let j = j1; j >= j0; j--) ring.push([i0, j, -1, 0]);
  for (let s = 0; s < ring.length - 1; s++) {
    const [ia, ja, nxa, nza] = ring[s], [ib, jb] = ring[s + 1];
    if (ring[s + 1][2] !== nxa || ring[s + 1][3] !== nza) continue;
    const xa = (ia - cx) * px * MM, za = (ja - cy) * px * MM, xb = (ib - cx) * px * MM, zb = (jb - cy) * px * MM;
    const ya = h[ja * nx + ia] * MM, yb = h[jb * nx + ib] * MM;
    const tri = [[xa, ya, za], [xa, y0, za], [xb, y0, zb], [xa, ya, za], [xb, y0, zb], [xb, yb, zb]];
    for (const v of tri) { P.push(...v); N.push(nxa, 0, nza); U.push((nxa ? v[2] : v[0]) * uvs, v[1] * uvs); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2));
  // tomon tartibi: tashqariga qarasin
  return g;
}
function bodyIdx(meta) {
  const [nx, ny] = meta.n, px = meta.px;
  const [bw, bl] = meta.body;
  const f = (n, half) => [Math.ceil((n - 1) / 2 - half / px - 1e-6), Math.floor((n - 1) / 2 + half / px + 1e-6)];
  const [i0, i1] = f(nx, bw / 2), [j0, j1] = f(ny, bl / 2);
  return { i0, i1, j0, j1 };
}
async function concreteMat(c = 'c4c1ba') {
  const a = await tex('conc_a', true, [1, 1]), n = await tex('conc_n', false, [1, 1]);
  const m = new THREE.MeshStandardMaterial({ map: a, normalMap: n, roughness: 0.93, metalness: 0, color: col('cc', c), side: THREE.DoubleSide });
  m.normalScale.set(num('cns', 0.55), num('cns', 0.55)); return m;
}
async function product(k, mat) {
  const { meta, h } = await loadHM(k, 'p');
  const b = bodyIdx(meta);
  const grp = new THREE.Group();
  const top = new THREE.Mesh(grid(meta, h, b.i0, b.i1, b.j0, b.j1), mat);
  const sk = new THREE.Mesh(skirt(meta, h, b.i0, b.i1, b.j0, b.j1, 0), mat);
  for (const m of [top, sk]) { m.castShadow = m.receiveShadow = true; grp.add(m); }
  grp.userData = { meta }; return grp;
}
async function mold(k) {
  const { meta, h } = await loadHM(k, 'm');
  const [nx, ny] = meta.n;
  const mat = new THREE.MeshPhysicalMaterial({ color: col('mc', 'f2f1ec'), roughness: num('mr', 0.3), metalness: 0, clearcoat: num('mcc', 0.55), clearcoatRoughness: 0.18, side: THREE.DoubleSide });
  const grp = new THREE.Group();
  const top = new THREE.Mesh(grid(meta, h, 0, nx - 1, 0, ny - 1), mat);
  const lip = new THREE.Mesh(skirt(meta, h, 0, nx - 1, 0, ny - 1, -num('lip', 12) * MM), mat);
  for (const m of [top, lip]) { m.castShadow = m.receiveShadow = true; grp.add(m); }
  grp.userData = { meta }; return grp;
}
// g'isht quti: uv metrda (tayl 1.0 × 0.975 m)
function brickBox(w, h, d, mat, x, y, z, scene) {
  const g = new THREE.BoxGeometry(w, h, d);
  const p = g.attributes.position, n = g.attributes.normal, uv = g.attributes.uv;
  const ox = num('bx', 0.37), oy = num('by', 0.0);
  for (let i = 0; i < p.count; i++) {
    const X = p.getX(i) + x, Y = p.getY(i) + y, Z = p.getZ(i) + z, nx = Math.abs(n.getX(i)), ny = Math.abs(n.getY(i));
    if (ny > 0.5) uv.setXY(i, X / 1.0, Z / 0.975); else uv.setXY(i, ((nx > 0.5 ? Z : X) + ox) / 1.0, (Y + oy) / 0.975);
  }
  const me = new THREE.Mesh(g, mat); me.position.set(x, y, z); me.castShadow = me.receiveShadow = true; scene.add(me); return me;
}

async function main() {
  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: MODE !== 'scene' });
  renderer.setPixelRatio(1); renderer.setSize(W * SS, H * SS, false);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = num('exp', 1.0);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  document.body.appendChild(renderer.domElement);
  const scene = new THREE.Scene();
  const pm = new THREE.PMREMGenerator(renderer);
  let cam;
  if (MODE !== 'scene') {
    renderer.setClearColor(0x000000, 0);
    scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = num('env', 0.55);
    const obj = MODE === 'mold' ? await mold(K) : await product(K, await concreteMat());
    obj.rotation.y = num('rot', 0) * Math.PI / 180; scene.add(obj);
    const box = new THREE.Box3().setFromObject(obj), c = box.getCenter(new THREE.Vector3()), r = box.getSize(new THREE.Vector3()).length() / 2;
    cam = new THREE.PerspectiveCamera(num('fov', 24), W / H, 0.01, 50);
    const el = num('el', 58) * Math.PI / 180, az = num('az', 0) * Math.PI / 180, dist = r / Math.sin(cam.fov * Math.PI / 360) * num('cs', 1.0);
    cam.position.set(c.x + dist * Math.cos(el) * Math.sin(az), c.y + dist * Math.sin(el), c.z + dist * Math.cos(el) * Math.cos(az));
    cam.lookAt(c.x, c.y + num('ty', 0), c.z);
    const sa = num('sunaz', 225) * Math.PI / 180, se = num('sunel', 48) * Math.PI / 180;
    const sun = new THREE.DirectionalLight(col('sunc', 'fffaf2'), num('sun', 2.2));
    sun.position.set(Math.cos(sa) * Math.cos(se) * 3, Math.sin(se) * 3, Math.sin(sa) * Math.cos(se) * 3); sun.target.position.copy(c);
    sun.castShadow = num('shadow', 1) > 0; Object.assign(sun.shadow.camera, { left: -0.6, right: 0.6, top: 0.6, bottom: -0.6, near: 0.5, far: 8 });
    sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.00015; sun.shadow.normalBias = 0.0008; sun.shadow.radius = num('sr', 3);
    scene.add(sun, sun.target, new THREE.HemisphereLight(0xffffff, 0x9a9590, num('hemi', 0.5)));
    const fill = new THREE.DirectionalLight(0xffffff, num('fill', 0.5)); fill.position.set(-Math.cos(sa) * 2, 1.2, -Math.sin(sa) * 2); scene.add(fill);
  } else {
    const hdrName = str('hdr', 'garden_nook');
    const bgT = await new Promise((res) => new THREE.TextureLoader().load(`/hdr/${hdrName}.jpg`, res));
    bgT.mapping = THREE.EquirectangularReflectionMapping; bgT.colorSpace = THREE.SRGBColorSpace;
    scene.background = bgT; scene.backgroundRotation.y = num('bgrot', 0) * Math.PI / 180;
    scene.environment = pm.fromEquirectangular(bgT).texture; scene.environmentIntensity = num('env', 0.6);
    scene.environmentRotation.y = scene.backgroundRotation.y;
    scene.backgroundBlurriness = num('blur', 0.0);
    const cmat = await concreteMat(str('cc', 'c9c6c0'));
    const brick = new THREE.MeshStandardMaterial({ map: await tex('brick_a', true), normalMap: await tex('brick_n', false), roughness: 0.92, color: col('bc', 'ffffff') });
    brick.map.wrapS = brick.map.wrapT = brick.normalMap.wrapS = brick.normalMap.wrapT = THREE.RepeatWrapping;
    // ustunlar (380 mm, 1.5 g'isht) va devor (250 mm) — devor ustida ikki qiyali qopqoqlar, ustun ustida piramida
    const PW = 0.38, PH = num('ph', 1.82), WH = num('wh', 1.42), WT = 0.25;
    const pr = await product('piramida', cmat), gb = await product('ikki_qiya', cmat);
    const gl = gb.userData.meta.body[1] * MM + 0.004, NG = num('ng', 3);
    const SP = NG * gl + PW; const NP = num('np', 3);
    for (let s = 0; s < NP; s++) {
      const x = s * SP;
      brickBox(PW, PH, PW, brick, x, PH / 2, 0, scene);
      const c = pr.clone(); c.position.set(x, PH + 0.004, 0); scene.add(c);
      // qorishma qatlam
      const mb = new THREE.Mesh(new THREE.BoxGeometry(PW - 0.01, 0.008, PW - 0.01), new THREE.MeshStandardMaterial({ color: 0x9d988f, roughness: 1 })); mb.position.set(x, PH + 0.002, 0); scene.add(mb);
      if (s < NP - 1) {
        brickBox(SP - PW, WH, WT, brick, x + SP / 2, WH / 2, 0, scene);
        for (let i = 0; i < NG; i++) {
          const g = gb.clone(); g.rotation.y = Math.PI / 2; g.position.set(x + PW / 2 + 0.002 + gl * (i + 0.5), WH + 0.004, 0); scene.add(g);
        }
      }
    }
    // yer: brusçatka + maysa (fence.js bilan bir xil)
    const pav = new THREE.MeshStandardMaterial({ map: await tex('pave_a', true, [36, 28]), normalMap: await tex('pave_n', false, [36, 28]), roughness: 0.9 });
    const pv = new THREE.Mesh(new THREE.PlaneGeometry(36, 28), pav); pv.rotation.x = -Math.PI / 2; pv.position.set(3, 0.001, 10); pv.receiveShadow = true; scene.add(pv);
    // hovli: orqada oqish-krem suvoqli devor (uy) — maysa/ufq chizig'i ko'rinmasin
    const bt = await tex('conc_a', true, [14, 2]), bn = await tex('conc_n', false, [14, 2]);
    const bm = new THREE.MeshStandardMaterial({ map: bt, normalMap: bn, roughness: 0.95, color: col('bdc', 'efe3cd') }); bm.normalScale.set(0.35, 0.35);
    const bw = new THREE.Mesh(new THREE.PlaneGeometry(80, 14), bm); bw.position.set(3, 7, num('bdz', -4.2)); bw.receiveShadow = true; scene.add(bw);
    const bs = new THREE.Mesh(new THREE.BoxGeometry(80, 0.18, 0.3), new THREE.MeshStandardMaterial({ color: 0xb9ab95, roughness: 1 })); bs.position.set(3, 0.09, num('bdz', -4.2) + 0.15); bs.receiveShadow = true; scene.add(bs);
    const props = str('props', '');
    if (props) { const gl = new GLTFLoader();
      for (const it of props.split(';')) { const [nm, px, pz, sc = '1', ry = '0'] = it.split(':'); const g = (await gl.loadAsync(`/props/${nm}/${nm}.gltf`)).scene;
        g.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; if (o.material.alphaMap || o.material.transparent) { o.material.alphaTest = 0.4; o.material.transparent = false; } o.material.side = THREE.DoubleSide; } });
        g.scale.setScalar(+sc); g.rotation.y = +ry * Math.PI / 180; g.position.set(+px, 0, +pz); scene.add(g); } }
    cam = new THREE.PerspectiveCamera(num('fov', 30), W / H, 0.05, 200);
    cam.position.set(num('cx', -0.9), num('cy', 2.3), num('cz', 1.6));
    cam.lookAt(new THREE.Vector3(num('tx', 0), num('ty', 1.8), num('tz', 0)));
    const sa = num('sunaz', 120) * Math.PI / 180, se = num('sunel', 40) * Math.PI / 180;
    const sun = new THREE.DirectionalLight(col('sunc', 'fff1dc'), num('sun', 2.6));
    const tg = new THREE.Vector3(num('tx', 0), 1, 0);
    sun.position.copy(tg).add(new THREE.Vector3(Math.cos(sa) * Math.cos(se), Math.sin(se), Math.sin(sa) * Math.cos(se)).multiplyScalar(20));
    sun.target.position.copy(tg); sun.castShadow = true;
    Object.assign(sun.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5, near: 1, far: 60 });
    sun.shadow.mapSize.set(num("sm", 4096), num("sm", 4096)); sun.shadow.bias = -0.0001; sun.shadow.normalBias = 0.0015; sun.shadow.radius = 2;
    scene.add(sun, sun.target, new THREE.HemisphereLight(0xdbe8ff, 0x8a947a, num('hemi', 0.45)));
  }
  renderer.render(scene, cam);
  window.__png = () => renderer.domElement.toDataURL('image/png'); window.__done = true;
}
main().catch((e) => { window.__err = String(e && e.stack || e); window.__done = true; });
