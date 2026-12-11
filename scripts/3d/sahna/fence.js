// Yevrozabor seksiyasi (2026-12-01): panel teksturasi = qolip suratidan quyma (scripts/3d/yevrozabor-2026-12-01), fon — HDRI.
// mask=1 — ustun niqobi, mask=2 — panel yuzasi niqobi. p=a,b,c,d — yuqoridan pastga panel teksturalari ($SAHNA_ASSETS/tex/zb_<nom>_a|n.png); '!' = vertikal aks; arka=1 — yuqori panel yoysimon.
import * as THREE from 'three';
import { num, str, col, tex, rng } from '/render/kcommon.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
const W = num('w', 1700), H = num('h', 2400), SS = num('ss', 2);
const R = rng(num('seed', 5));
async function main() {
  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(W * SS, H * SS, false);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = num('exp', 1.0);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  document.body.appendChild(renderer.domElement);
  const scene = new THREE.Scene();
  // mask=1: ustun va uning qalpoqlari oq, qolgan hammasi qora (yorug'liksiz) — tayyor sahnada ustunni qayta bo'yash uchun niqob
  const MASK = num('mask', 0);
  if (MASK) { scene.background = new THREE.Color(0x000000); renderer.toneMapping = THREE.NoToneMapping; }
  else {
  const hdrName = str('hdr', 'garden_nook');
  const bgT = await new Promise((res) => new THREE.TextureLoader().load(`/hdr/${hdrName}.jpg`, res));
  bgT.mapping = THREE.EquirectangularReflectionMapping; bgT.colorSpace = THREE.SRGBColorSpace;
  scene.background = bgT; scene.backgroundRotation.y = num('bgrot', 0) * Math.PI / 180;
  scene.environment = new THREE.PMREMGenerator(renderer).fromEquirectangular(bgT).texture; scene.environmentIntensity = num('env', 0.6);
  scene.environmentRotation.y = scene.backgroundRotation.y;
  }
  const SP = 2.12, PW = 0.12, PH = 2.25, NS = num('ns', 3), TH = 0.05;
  const specs = str('p', '').split(',');
  const BLACK = new THREE.MeshBasicMaterial({ color: 0x000000 }), WHITE = new THREE.MeshBasicMaterial({ color: 0xffffff });
  const loadPanel = async (s) => {
    if (MASK) return MASK === 2 ? WHITE : BLACK;   // mask=2: panel yuzasi oq (panel almashtirish uchun)
    const flip = s.startsWith('!'); const nm = s.replace('!', '');
    const a = await tex(`zb_${nm}_a`, true), n = await tex(`zb_${nm}_n`, false);
    if (flip) for (const t of [a, n]) { t.wrapT = THREE.RepeatWrapping; t.repeat.set(1, -1); t.offset.set(0, 1); }
    const m = new THREE.MeshStandardMaterial({ map: a, normalMap: n, roughness: 0.93, metalness: 0, color: col('pc', 'ffffff') });
    m.normalScale.set(num('nsc', 1.4), flip ? -num('nsc', 1.4) : num('nsc', 1.4));
    if (nm.includes('arka')) { m.alphaTest = 0.5; m.side = THREE.DoubleSide; }
    return m;
  };
  const mats = []; for (const s of specs) mats.push(await loadPanel(s));
  const conc = MASK ? {} : { a: await tex('conc_a', true, [1, 3]), n: await tex('conc_n', false, [1, 3]) };
  const postM = MASK ? (MASK === 2 ? BLACK : WHITE) : new THREE.MeshStandardMaterial({ map: conc.a, normalMap: conc.n, roughness: 0.95, color: col('postc', 'e4e0da') });
  const edgeM = MASK ? BLACK : new THREE.MeshStandardMaterial({ map: conc.a, roughness: 0.95, color: col('edgec', 'cdc8c0') });
  const capM = MASK ? (MASK === 2 ? BLACK : WHITE) : edgeM;   // ustun qalpog'i (ustun bilan bir rangda bo'yaladi)
  const box = (w, h, d, mat, x, y, z) => { const me = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); me.position.set(x, y, z); me.castShadow = me.receiveShadow = true; scene.add(me); return me; };
  const ARKA = num('arka', 0);
  for (let s = 0; s < NS; s++) {
    const xc = s * SP + SP / 2;
    for (let i = 0; i < 4; i++) {
      const h = (i === 0 && ARKA) ? 0.633 : 0.5; const yb = 1.5 - i * 0.5 + 0.004 * i;
      const g = new THREE.BoxGeometry(SP - PW + 0.04, h, TH);
      const faces = [edgeM, edgeM, edgeM, edgeM, mats[i], edgeM];
      if (i === 0 && ARKA) { const pl = new THREE.Mesh(new THREE.PlaneGeometry(SP - PW + 0.04, h), mats[i]); pl.position.set(xc, yb + h / 2 + 0.02, TH / 2 + 0.001); pl.castShadow = pl.receiveShadow = true; scene.add(pl);
        const bk = new THREE.Mesh(new THREE.PlaneGeometry(SP - PW + 0.04, h), mats[i]); bk.position.set(xc, yb + h / 2 + 0.02, -TH / 2); bk.rotation.y = Math.PI; bk.castShadow = true; scene.add(bk); continue; }
      const me = new THREE.Mesh(g, faces); me.position.set(xc, yb + h / 2 + 0.02, 0); me.castShadow = me.receiveShadow = true; scene.add(me);
    }
  }
  for (let k = 0; k <= NS; k++) {
    const x = k * SP; box(PW, PH, PW, postM, x, PH / 2, 0);
    box(PW + 0.05, 0.05, PW + 0.05, capM, x, PH + 0.025, 0);
    const cap = new THREE.Mesh(new THREE.ConeGeometry((PW + 0.05) * 0.72, 0.07, 4), capM); cap.rotation.y = Math.PI / 4; cap.position.set(x, PH + 0.085, 0); cap.castShadow = true; scene.add(cap);
  }
  if (MASK) { const g = new THREE.Mesh(new THREE.PlaneGeometry(60, 40), BLACK); g.rotation.x = -Math.PI / 2; scene.add(g);
    box(NS * SP + 0.6, 0.07, 0.16, BLACK, NS * SP / 2, 0.035, 0); }
  else {
  // yer: brusçatka yo'lak + maysa
  const pav = new THREE.MeshStandardMaterial({ map: await tex('pave_a', true, [18, 12]), normalMap: await tex('pave_n', false, [18, 12]), roughness: 0.9, color: col('pave', 'ffffff') });
  // brusçatka zabor ostigacha (orqada maysa ko'rinmasin), zabor bo'ylab past beton poydevor tasmasi
  const pm = new THREE.Mesh(new THREE.PlaneGeometry(18, 12), pav); pm.rotation.x = -Math.PI / 2; pm.position.set(3, 0.001, 2.0); pm.receiveShadow = true; scene.add(pm);
  box(NS * SP + 0.6, 0.07, 0.16, edgeM, NS * SP / 2, 0.035, 0);
  const lm = new THREE.MeshStandardMaterial({ map: await tex('lawn_a', true, [40, 30]), normalMap: await tex('lawn_n', false, [40, 30]), roughness: 1, color: col('lawnc', 'a3a88f') });
  const lw = new THREE.Mesh(new THREE.PlaneGeometry(60, 40), lm); lw.rotation.x = -Math.PI / 2; lw.position.set(3, -0.002, -5); lw.receiveShadow = true; scene.add(lw);
  }
  const props = MASK ? '' : str('props', '');
  if (props) { const gl = new GLTFLoader();
    for (const it of props.split(';')) { const [nm, px, pz, sc = '1', ry = '0'] = it.split(':'); const g = (await gl.loadAsync(`/props/${nm}/${nm}.gltf`)).scene;
      g.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; if (o.material.alphaMap || o.material.transparent) { o.material.alphaTest = 0.4; o.material.transparent = false; } o.material.side = THREE.DoubleSide; } });
      g.scale.setScalar(+sc); g.rotation.y = +ry * Math.PI / 180; g.position.set(+px, 0, +pz); scene.add(g); } }
  const cam = new THREE.PerspectiveCamera(num('fov', 34), W / H, 0.05, 200);
  cam.position.set(num('cx', -1.2), num('cy', 1.15), num('cz', 3.6));
  cam.lookAt(new THREE.Vector3(num('tx', 1.9), num('ty', 1.1), num('tz', 0)));
  const sa = num('sunaz', 120) * Math.PI / 180, se = num('sunel', 38) * Math.PI / 180;
  const sun = new THREE.DirectionalLight(col('sunc', 'fff1dc'), num('sun', 2.6));
  const tg = new THREE.Vector3(3, 1, 0);
  sun.position.copy(tg).add(new THREE.Vector3(Math.cos(sa) * Math.cos(se), Math.sin(se), Math.sin(sa) * Math.cos(se)).multiplyScalar(25));
  sun.target.position.copy(tg); sun.castShadow = true;
  Object.assign(sun.shadow.camera, { left: -8, right: 8, top: 8, bottom: -8, near: 1, far: 60 });
  sun.shadow.mapSize.set(num('sm', 4096), num('sm', 4096)); sun.shadow.bias = -0.0002; sun.shadow.normalBias = 0.003; sun.shadow.radius = 2.5;
  if (!MASK) scene.add(sun, sun.target, new THREE.HemisphereLight(0xdbe8ff, 0x8a947a, num('hemi', 0.45)));
  renderer.render(scene, cam);
  window.__png = () => renderer.domElement.toDataURL('image/png'); window.__done = true;
}
main().catch((e) => { window.__err = String(e && e.stack || e); window.__done = true; });
