/**
 * Fasad konstruktori lotogidagi kichik rasmlar: public/3d/fasad-lego/<id>.glb -> public/3d/fasad-lego/<id>.webp
 * (har mahsulot konstruktordagi yorug'lik va rangda, old tomondan). Yangi GLB kelsa: `npm run 3d:lego`.
 * Kerak: Chromium (PW_CHROMIUM_PATH yoki playwright brauzeri).
 */
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import esbuild from 'esbuild';
import sharp from 'sharp';
import { chromium } from 'playwright';

const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), '../../..');
const OUT = process.env.LEGO_THUMBS_OUT || path.join(ROOT, 'public/3d/fasad-lego');
const only = process.argv.slice(2);
const { PIECES } = await import(path.join(ROOT, 'src/components/lego/pieces.ts'));
const { RELIEF } = await import(path.join(ROOT, 'src/components/lego/relief.generated.ts'));
const { FRAMED } = await import(path.join(ROOT, 'src/components/lego/layout.ts'));
const list = PIECES.filter((p) => !only.length || only.includes(p.id));

const js = await esbuild.build({
  stdin: {
    contents: `
import * as T from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
const S = 440;
const r = new T.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
r.setSize(S, S); r.toneMapping = T.NeutralToneMapping; r.shadowMap.enabled = true; r.shadowMap.type = T.PCFShadowMap;
document.body.appendChild(r.domElement);
const pm = new T.PMREMGenerator(r); const env = pm.fromScene(new RoomEnvironment(), 0.04).texture;
window.shot = async (base, tex, w, h, vertical) => {
  const s = new T.Scene(); s.environment = env; s.environmentIntensity = 0.55;
  const g = (await new GLTFLoader().loadAsync(base + '.glb')).scene;
  const box = new T.Box3().setFromObject(g); const sz = box.getSize(new T.Vector3());
  const tl = async (k) => { const t = await new T.TextureLoader().loadAsync(base + '-' + k + '.webp'); t.flipY = false; t.anisotropy = 8; if (k === 'c') t.colorSpace = T.SRGBColorSpace; return t; };
  const [n, c0] = tex ? [await tl('n'), await tl('c')] : [null, null];
  g.traverse((o) => { if (!o.isMesh) return; o.castShadow = o.receiveShadow = true;
    const q = o.geometry.getAttribute('position'), uv = new Float32Array(q.count * 2);
    for (let i = 0; i < q.count; i++) { uv[i * 2] = (q.getX(i) - box.min.x) / sz.x; uv[i * 2 + 1] = (q.getZ(i) - box.min.z) / sz.z; }
    o.geometry.setAttribute('uv', new T.BufferAttribute(uv, 2));
    o.material = new T.MeshStandardMaterial({ color: '#e2d2b3', roughness: 0.86, map: c0, normalMap: n }); if (n) o.material.normalScale.set(1, -1); });
  const piv = new T.Group(); piv.add(g); g.rotation.x = Math.PI / 2; g.scale.set(w / 1000 / sz.x, 1, h / 1000 / sz.z); s.add(piv);
  piv.rotation.set(0.32, vertical ? -0.62 : -0.5, 0);
  const sun = new T.DirectionalLight('#fff', 3.2); sun.position.set(-1.4, 2.2, 2.4); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -0.8, right: 0.8, top: 0.8, bottom: -0.8, near: 0.1, far: 8 }); sun.shadow.normalBias = 0.002; s.add(sun);
  const c = new T.PerspectiveCamera(22, 1, 0.05, 20); s.updateMatrixWorld(true);
  const b = new T.Box3().setFromObject(piv, true); const cc = b.getCenter(new T.Vector3()); const bs = b.getSize(new T.Vector3());
  c.position.set(cc.x, cc.y, cc.z + Math.max(bs.x, bs.y) * 2.95 + bs.z / 2); c.lookAt(cc);
  r.render(s, c);
  return r.domElement.toDataURL('image/png');
};
window.ready = true;`,
    resolveDir: ROOT,
  },
  bundle: true, format: 'iife', write: false, minify: true,
});
const srv = http.createServer((q, a) => {
  const u = decodeURIComponent(q.url.split('?')[0]);
  if (u === '/') return a.end('<!doctype html><body style="margin:0"><script src="/t.js"></script>');
  if (u === '/t.js') return a.end(js.outputFiles[0].text);
  const f = path.join(ROOT, 'public', u);
  return fs.existsSync(f) ? fs.createReadStream(f).pipe(a) : ((a.statusCode = 404), a.end());
}).listen(0);
const br = await chromium.launch({ executablePath: process.env.PW_CHROMIUM_PATH || undefined, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox'] });
const pg = await br.newPage();
pg.on('pageerror', (e) => console.error(e.message));
await pg.goto(`http://127.0.0.1:${srv.address().port}/`);
await pg.waitForFunction('window.ready');
fs.mkdirSync(OUT, { recursive: true });
for (const p of list) {
  const url = await pg.evaluate(([g, x, w, h, v]) => window.shot(g, x, w, h, v), [`/3d/fasad-lego/${p.id}${FRAMED.has(p.id) ? '-t' : ''}`, RELIEF.has(p.id + (FRAMED.has(p.id) ? '-t' : '')), p.gw, p.gh, p.gh > p.gw]);
  const png = Buffer.from(url.split(',')[1], 'base64');
  await sharp(png).resize(220, 220).webp({ quality: 82, alphaQuality: 90 }).toFile(path.join(OUT, `${p.id}.webp`));
}
console.log(`${list.length} ta rasm -> ${path.relative(ROOT, OUT)}`);
await br.close();
srv.close();
