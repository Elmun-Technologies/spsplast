// Karnizlar (2026-12-07): profil egasining qolip suratidan (karniz-2026-12-07/profil.json).
// m=cast — «изделие» (1200 mm bo'lak, qora fon); m=scene — uy burchagi, karniz devor bo'ylab va burchakda burilib.
// k=KRN-005 … ; cam*, sun*, exp, env, hdr, bgrot.
import * as THREE from 'three';
import { num, str, col, tex } from '/render/kcommon.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
const W = num('w', 1400), H = num('h', 1400), SS = num('ss', 2), MODE = str('m', 'cast'), K = str('k', 'KRN-005');
const MM = 0.001;

function shapeOf(p) {
  // profil: t (tepadan, mm), z (devordan, mm) → Shape: x = z (devordan chiqish), y = W - t (balandlik)
  const s = new THREE.Shape(); s.moveTo(0, p.W * MM);
  for (const [t, z] of p.pts) s.lineTo(z * MM, (p.W - t) * MM);
  s.lineTo(0, 0); s.lineTo(0, p.W * MM); return s;
}
// x0..x1 bo'ylab (dunyo X), profil Z (+) tomonga chiqadi
function run(p, x0, x1, mat) {
  const g = new THREE.ExtrudeGeometry(shapeOf(p), { depth: x1 - x0, bevelEnabled: false, curveSegments: 1 });
  g.rotateY(-Math.PI / 2); g.translate(x1, 0, 0);   // extrude +Z → -X (x1..x0), shape x (chiqish) → +Z
  const me = new THREE.Mesh(g, mat); me.castShadow = me.receiveShadow = true; return me;
}
async function castMat() {
  const n = await tex('conc_n', false, [6, 6]);
  const m = new THREE.MeshStandardMaterial({ normalMap: n, roughness: 0.88, metalness: 0, color: col('cc', 'efe6d4'), side: THREE.DoubleSide });
  m.normalScale.set(num('cns', 0.18), num('cns', 0.18)); return m;
}
// suvoq devor: rangli tekstura + chok (bump) — bloklar bw×bh m, chok kengligi jw
function wallTex(bw, bh, jw, rep, plain) {
  const c = document.createElement('canvas'); c.width = c.height = 2048; const x = c.getContext('2d');
  x.fillStyle = '#fff'; x.fillRect(0, 0, 2048, 2048);
  if (!plain) {
    x.fillStyle = '#000'; const sx = 2048 / rep[0], sy = 2048 / rep[1];
    for (let r = 0; r * bh < rep[1]; r++) {
      const y = r * bh * sy; x.fillRect(0, y - jw * sy / 2, 2048, jw * sy);
      for (let cc = -1; cc * bw < rep[0] + bw; cc++) { const xx = (cc * bw + (r % 2 ? bw / 2 : 0)) * sx; x.fillRect(xx - jw * sx / 2, y, jw * sx, bh * sy); }
    }
  }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 16; return t;
}
async function wallMat(bw, bh, plain, w, h) {
  const a = await tex('conc_a', true, [w / 2, h / 2]), n = await tex('conc_n', false, [w / 2, h / 2]);
  const bump = wallTex(bw, bh, 0.012, [w, h], plain); bump.repeat.set(1, 1);
  const m = new THREE.MeshStandardMaterial({ map: a, normalMap: n, bumpMap: bump, bumpScale: plain ? 0 : num('bs', 6), roughness: 0.95, color: col('wc', 'f6ecd8') });
  m.normalScale.set(0.3, 0.3); return m;
}
function plane(w, h, mat, pos, ry) {
  const me = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat); me.position.copy(pos); me.rotation.y = ry || 0;
  me.receiveShadow = true; me.castShadow = true; return me;
}

async function main() {
  const prof = (await (await fetch('/render/karniz-2026-12-07/profil.json')).json())[K];
  const ALPHA = num('alpha', 0) > 0;
  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: ALPHA });
  renderer.setPixelRatio(1); renderer.setSize(W * SS, H * SS, false); renderer.localClippingEnabled = true;
  renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = MODE === 'scene' ? THREE.ACESFilmicToneMapping : THREE.NeutralToneMapping; renderer.toneMappingExposure = num('exp', MODE === 'scene' ? 1.05 : 1.0);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  document.body.appendChild(renderer.domElement);
  const scene = new THREE.Scene(); const pm = new THREE.PMREMGenerator(renderer);
  const Wm = prof.W * MM, Dm = prof.D * MM;
  let cam;
  if (MODE === 'cast') {
    if (ALPHA) renderer.setClearColor(0x000000, 0); else scene.background = new THREE.Color(0x111111);
    scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = num('env', 0.45);
    const L = 1.2, m = await castMat();
    const obj = run(prof, -L / 2, L / 2, m); scene.add(obj);
    // devor tomoni (orqa) — kulrang, eski rasmdagidek
    const c = new THREE.Vector3(0, Wm / 2, -Dm / 2), r = Math.hypot(L, Wm, Dm) / 2;
    cam = new THREE.PerspectiveCamera(num('fov', 22), W / H, 0.01, 50);
    const el = num('el', -4) * Math.PI / 180, az = num('az', -40) * Math.PI / 180, dist = r / Math.sin(cam.fov * Math.PI / 360) * num('cs', 1.02);
    cam.position.set(c.x + dist * Math.cos(el) * Math.sin(az), c.y + dist * Math.sin(el), c.z + dist * Math.cos(el) * Math.cos(az)); cam.lookAt(c);
    const sun = new THREE.DirectionalLight(0xfff6ea, num('sun', 2.4)); sun.position.set(num('sx', -1.6), num('sy', 2.6), num('sz', 1.4)); sun.target.position.copy(c);
    sun.castShadow = true; Object.assign(sun.shadow.camera, { left: -1, right: 1, top: 1, bottom: -1, near: 0.1, far: 8 }); sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0002;
    const fill = new THREE.DirectionalLight(0xffffff, num('fill', 0.7)); fill.position.set(2.0, -0.3, 1.5);
    scene.add(sun, sun.target, fill, new THREE.HemisphereLight(0xffffff, 0x6a6560, num('hemi', 0.35)));
  } else {
    const hdrName = str('hdr', 'rooitou_park');
    const bgT = await new Promise((res) => new THREE.TextureLoader().load(`/hdr/${hdrName}.jpg`, res));
    bgT.mapping = THREE.EquirectangularReflectionMapping; bgT.colorSpace = THREE.SRGBColorSpace;
    scene.background = bgT; scene.backgroundRotation.y = num('bgrot', 0) * Math.PI / 180;
    scene.environment = pm.fromEquirectangular(bgT).texture; scene.environmentIntensity = num('env', 0.18); scene.environmentRotation.y = scene.backgroundRotation.y;
    // uy: old devor z=0 (x 0..LX), yon devor x=0 (z 0..-LZ); karniz y=CY balandlikda
    const LX = 9, LZ = 7, HT = 8, CY = num('cy0', 3.3);
    const m = await castMat();
    const top = CY + Wm;
    // rustlangan devor: bloklar (bw×bh), chok 12 mm, chok tubi 15 mm ichkarida
    const pn = await tex('conc_n', false, [3, 3]);
    const pa = await tex('conc_a', true, [2, 2]);
    const plaster = new THREE.MeshStandardMaterial({ map: num('pmap', 0) ? pa : null, normalMap: pn, roughness: 0.93, color: col('wc', num('pmap', 0) ? 'fff6e6' : 'f2ebdf') }); plaster.normalScale.set(num('pns', 0.45), num('pns', 0.45));
    const back = new THREE.MeshStandardMaterial({ roughness: 1, color: col('jc', 'cfc6b6') });
    const J = num('jw', 0.009), DEP = 0.03;
    function blocks(x0, x1, y0, y1, bw, bh, face) {   // face: 'f' (z=0, +z) yoki 's' (x=0, -x)
      const grp = new THREE.Group();
      for (let r = 0, y = y0; y < y1 - 1e-3; r++, y += bh) {
        const hh = Math.min(bh, y1 - y), off = r % 2 ? bw / 2 : 0;
        for (let x = x0 - off; x < x1 - 1e-3; x += bw) {
          const a = Math.max(x, x0), b = Math.min(x + bw, x1); if (b - a < 0.02) continue;
          const g = new THREE.BoxGeometry(b - a - J, hh - J, DEP);
          const me = new THREE.Mesh(g, plaster); me.castShadow = me.receiveShadow = true;
          if (face === 'f') me.position.set((a + b) / 2, y + hh / 2, -DEP / 2); else { me.rotation.y = -Math.PI / 2; me.position.set(-DEP / 2, y + hh / 2, -(a + b) / 2); }
          grp.add(me);
        }
      }
      return grp;
    }
    const wx = num('winx', 2.6), ww = 1.5, wh = 2.0, wy = top + num('winy', 0.6);
    // pastki qavat (karniz ostida): katta bloklar; yuqorida: mayda bloklar, deraza o'rni bo'sh
    scene.add(blocks(0, LX, 0, CY, 1.2, 0.45, 'f'), blocks(0, LZ, 0, CY, 1.2, 0.45, 's'));
    scene.add(blocks(0, wx - ww / 2, top, HT, 0.9, 0.3, 'f'), blocks(wx + ww / 2, LX, top, HT, 0.9, 0.3, 'f'));
    scene.add(blocks(wx - ww / 2, wx + ww / 2, top, wy, 0.9, 0.3, 'f'), blocks(wx - ww / 2, wx + ww / 2, wy + wh, HT, 0.9, 0.3, 'f'));
    scene.add(blocks(0, LZ, top, HT, 0.9, 0.3, 's'));
    const bk = new THREE.Mesh(new THREE.BoxGeometry(LX, HT, 0.05), back); bk.position.set(LX / 2, HT / 2, -DEP - 0.025); bk.receiveShadow = true; scene.add(bk);
    const bks = new THREE.Mesh(new THREE.BoxGeometry(0.05, HT, LZ), back); bks.position.set(-DEP - 0.025, HT / 2, -LZ / 2); bks.receiveShadow = true; scene.add(bks);
    // karniz: old (x 0..LX) va yon (z 0..-LZ), burchakda 45° kesilgan
    const clipF = new THREE.Plane(new THREE.Vector3(1, 0, 1).normalize(), 0);    // x + z >= 0 qoladi
    const clipS = new THREE.Plane(new THREE.Vector3(-1, 0, -1).normalize(), 0);  // x + z <= 0
    const mf = m.clone(); mf.clippingPlanes = [clipF]; mf.clipShadows = true;
    const ms = m.clone(); ms.clippingPlanes = [clipS]; ms.clipShadows = true;
    const front = run(prof, -Dm - 0.01, LX, mf); front.position.y = CY; scene.add(front);
    const side = run(prof, -Dm - 0.01, LZ, ms); side.rotation.y = Math.PI / 2; side.position.y = CY; scene.add(side);
    // deraza: chuqur o'yiq, qora oyna, grafit rom, oq qiya yonbag'irlar
    const glass = new THREE.MeshPhysicalMaterial({ color: 0x1b2027, roughness: 0.04, metalness: 0.0, envMapIntensity: 1.3 });
    const frameM = new THREE.MeshStandardMaterial({ color: 0x2c2f33, roughness: 0.5 });
    const g = new THREE.Mesh(new THREE.PlaneGeometry(ww, wh), glass); g.position.set(wx, wy + wh / 2, -0.2); scene.add(g);
    for (const [px, py, sx, sy] of [[wx - ww / 2, wy + wh / 2, 0.02, wh], [wx + ww / 2, wy + wh / 2, 0.02, wh], [wx, wy, ww, 0.02], [wx, wy + wh, ww, 0.02]]) {
      const b = new THREE.Mesh(new THREE.BoxGeometry(sx, sy, 0.2), plaster); b.position.set(px, py, -0.1); b.receiveShadow = true; b.castShadow = true; scene.add(b);
    }
    for (const [px, py, sx, sy] of [[wx - ww / 2 + 0.035, wy + wh / 2, 0.07, wh], [wx + ww / 2 - 0.035, wy + wh / 2, 0.07, wh], [wx, wy + 0.035, ww, 0.07], [wx, wy + wh - 0.035, ww, 0.07], [wx, wy + wh / 2, 0.06, wh], [wx, wy + wh * 0.72, ww, 0.06]]) {
      const b = new THREE.Mesh(new THREE.BoxGeometry(sx, sy, 0.06), frameM); b.position.set(px, py, -0.17); b.castShadow = true; scene.add(b);
    }
    cam = new THREE.PerspectiveCamera(num('fov', 40), W / H, 0.05, 300);
    cam.position.set(num('camx', 1.9), num('camy', CY - 1.3), num('camz', 1.7));
    cam.lookAt(new THREE.Vector3(num('tx', 0.45), num('ty', CY + Wm / 2), num('tz', 0)));
    const sa = num('sunaz', 152) * Math.PI / 180, se = num('sunel', 44) * Math.PI / 180;
    const sun = new THREE.DirectionalLight(col('sunc', 'ffe9cc'), num('sun', 5.2));
    const tg = new THREE.Vector3(1.5, CY, -0.5);
    sun.position.copy(tg).add(new THREE.Vector3(Math.cos(sa) * Math.cos(se), Math.sin(se), Math.sin(sa) * Math.cos(se)).multiplyScalar(20));
    sun.target.position.copy(tg); sun.castShadow = true;
    Object.assign(sun.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6, near: 1, far: 60 });
    sun.shadow.mapSize.set(num('sm', 4096), num('sm', 4096)); sun.shadow.bias = -0.00008; sun.shadow.normalBias = 0.001; sun.shadow.radius = 2;
    scene.add(sun, sun.target, new THREE.HemisphereLight(0xcfe0ff, 0xd6c9b2, num('hemi', 0.7)));
  }
  renderer.render(scene, cam);
  window.__png = () => renderer.domElement.toDataURL('image/png'); window.__done = true;
}
main().catch((e) => { window.__err = String(e && e.stack || e); window.__done = true; });
