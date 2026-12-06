// Decor mold catalog render: black PP mold, white ABS mold, cast product, from measured heightmaps (no photos, no AI).
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
const Q = new URLSearchParams(location.search);
const W = +Q.get('w'), H = +Q.get('h');
window.__done = false;
(async () => {
 try {
  const cfg = await (await fetch('/data/' + Q.get('cfg'))).json();
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(W, H); renderer.setClearColor(0x000000, 0);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE[cfg.tone || 'AgXToneMapping']; renderer.toneMappingExposure = cfg.exposure ?? 1.0;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  document.body.appendChild(renderer.domElement);
  const scene = new THREE.Scene();
  const pm = new THREE.PMREMGenerator(renderer);
  scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = cfg.envI ?? 1.0;
  const cam = new THREE.PerspectiveCamera(cfg.fovy, W / H, 50, 100000);
  if (cfg.aspect) cam.aspect = cfg.aspect;
  if (cfg.offset) cam.setViewOffset(cfg.offset[0], cfg.offset[1], cfg.offset[2], cfg.offset[3], cfg.offset[4], cfg.offset[5]);
  const key = new THREE.DirectionalLight(0xffffff, cfg.keyI ?? 2.0);
  const kd = new THREE.Vector3(...cfg.keyDir).normalize();
  key.target.position.set(...cfg.center); key.position.set(...cfg.center).addScaledVector(kd, 4000);
  key.castShadow = true; key.shadow.mapSize.set(8192, 8192); key.shadow.radius = cfg.shR ?? 4; key.shadow.bias = -0.0004; key.shadow.normalBias = 0.6;
  const sc = key.shadow.camera; sc.left = -1700; sc.right = 1700; sc.top = 1700; sc.bottom = -1700; sc.near = 100; sc.far = 9000;
  scene.add(key, key.target);
  if (cfg.fillI) { const f = new THREE.DirectionalLight(0xffffff, cfg.fillI); f.position.set(...cfg.fillDir); scene.add(f); }
  const tl = new THREE.TextureLoader();
  const tex = (u, srgb) => new Promise((res, rej) => tl.load(u, (t) => { t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = 16; t.generateMipmaps = true; res(t); }, undefined, () => rej(new Error(u))));
  const meta = await (await fetch(`/data/${cfg.name}/meta.json`)).json();
  async function surface(tag, s, zBottom) {
    const h = new Float32Array(await (await fetch(`/data/${cfg.name}/${tag}_h.bin`)).arrayBuffer());
    const { nx, ny, Lx, Ly } = s;
    const pos = new Float32Array(nx * ny * 3), uv = new Float32Array(nx * ny * 2);
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
      const k = j * nx + i;
      pos[3 * k] = -Lx / 2 + i * Lx / (nx - 1); pos[3 * k + 1] = Ly / 2 - j * Ly / (ny - 1); pos[3 * k + 2] = h[k];
      uv[2 * k] = i / (nx - 1); uv[2 * k + 1] = 1 - j / (ny - 1);
    }
    const idx = new Uint32Array((nx - 1) * (ny - 1) * 6); let p = 0;
    for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
      const a = j * nx + i, b = a + 1, c = a + nx, d = c + 1;
      idx[p++] = a; idx[p++] = c; idx[p++] = b; idx[p++] = b; idx[p++] = c; idx[p++] = d;
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    g.setIndex(new THREE.BufferAttribute(idx, 1)); g.computeVertexNormals();
    // skirt (4 sides) + bottom
    const sp = [];
    const edge = (list) => { for (let q = 0; q < list.length - 1; q++) { const A = list[q], B = list[q + 1];
      const ax = pos[3 * A], ay = pos[3 * A + 1], az = pos[3 * A + 2], bx = pos[3 * B], by = pos[3 * B + 1], bz = pos[3 * B + 2];
      sp.push(ax, ay, az, ax, ay, zBottom, bx, by, bz, bx, by, bz, ax, ay, zBottom, bx, by, zBottom); } };
    const top = [...Array(nx).keys()], bot = top.map((i) => (ny - 1) * nx + i).reverse();
    const left = [...Array(ny).keys()].map((j) => j * nx).reverse(), right = [...Array(ny).keys()].map((j) => j * nx + nx - 1);
    edge(top.slice().reverse()); edge(bot.slice().reverse()); edge(left.slice().reverse()); edge(right.slice().reverse());
    const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(sp), 3)); sg.computeVertexNormals();
    const [nm, ao] = await Promise.all([tex(`/data/${cfg.name}/${tag}_n.png`, false), tex(`/data/${cfg.name}/${tag}_ao.png`, false)]);
    const rim = tag === 'mold' ? await tex(`/data/${cfg.name}/mold_rim.png`, false) : null;
    return { g, sg, nm, ao, rim };
  }
  const S = {};
  S.mold = await surface('mold', meta.mold, -(cfg.moldT ?? 60));
  S.prod = await surface('prod', meta.prod, -meta.B);
  for (const pc of cfg.pieces) {
    const m = cfg.mats[pc.mat]; const s = S[pc.kind];
    const mk = (withMaps) => { const o = { color: new THREE.Color(m.color), roughness: m.rough, metalness: m.metal ?? 0, envMapIntensity: m.env ?? 1 };
      if (m.clear) { o.clearcoat = m.clear; o.clearcoatRoughness = m.clearR ?? 0.1; }
      if (withMaps) { o.normalMap = s.nm; o.normalMapType = THREE.ObjectSpaceNormalMap; o.aoMap = s.ao; o.aoMapIntensity = m.ao ?? 1; }
      const mt = new THREE.MeshPhysicalMaterial(o);
      if (withMaps && m.rimColor && s.rim) {
        mt.userData.rim = s.rim;
        mt.onBeforeCompile = (sh) => {
          sh.uniforms.rimMap = { value: s.rim }; sh.uniforms.rimCol = { value: new THREE.Color(m.rimColor) };
          sh.uniforms.rimRough = { value: m.rimRough ?? m.rough }; sh.uniforms.rimMetal = { value: m.rimMetal ?? 0 };
          sh.fragmentShader = 'uniform sampler2D rimMap; uniform vec3 rimCol; uniform float rimRough; uniform float rimMetal;\n' + sh.fragmentShader
            .replace('#include <color_fragment>', '#include <color_fragment>\n float rimK = texture2D(rimMap, vNormalMapUv).r; diffuseColor.rgb = mix(diffuseColor.rgb, rimCol, rimK);')
            .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n roughnessFactor = mix(roughnessFactor, rimRough, rimK);')
            .replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\n metalnessFactor = mix(metalnessFactor, rimMetal, rimK);');
        };
      }
      return mt; };
    const mat = mk(true); const smat = mk(false); if (m.sideColor) smat.color = new THREE.Color(m.sideColor);
    const grp = new THREE.Group();
    const a = new THREE.Mesh(s.g, mat), b = new THREE.Mesh(s.sg, smat);
    for (const x of [a, b]) { x.castShadow = true; x.receiveShadow = true; grp.add(x); }
    grp.matrixAutoUpdate = false; grp.matrix.fromArray(pc.M); grp.matrixWorldNeedsUpdate = true;
    scene.add(grp);
  }
  renderer.render(scene, cam);
  window.__png = () => renderer.domElement.toDataURL('image/png');
  window.__done = true;
 } catch (e) { window.__err = String(e && e.stack || e); window.__done = true; }
})();
