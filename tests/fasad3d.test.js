// Fasad / termopanel / fasad dekor 3D modellari: aniq balandlik xaritasidan yasalgan (scripts/3d/fasad/README.md).
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';

const ROOT = process.cwd();
const items = JSON.parse(fs.readFileSync(path.join(ROOT, 'scripts/3d/fasad/items.json'), 'utf8'));
const photos = fs.readFileSync(path.join(ROOT, 'src/components/model2027/model3d-photos.generated.ts'), 'utf8');

function glbJson(file) {
  const b = fs.readFileSync(file);
  assert.equal(b.readUInt32LE(0), 0x46546c67, `${file}: GLB emas`);
  return JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12)).toString('utf8'));
}

test('fasad 3D: har mahsulotda qolip / mahsulot / terilgan — yangi generator, hajmi me’yorda', () => {
  assert.ok(items.length >= 50, 'ro‘yxat to‘liq emas');
  for (const it of items) {
    const id = it.code.toLowerCase();
    assert.ok(fs.existsSync(path.join(ROOT, 'scripts/3d/fasad/hm', `${it.p}.npz`)), `${it.code}: balandlik xaritasi yo‘q`);
    for (const k of ['qolip', 'mahsulot', 'terilgan']) {
      const f = path.join(ROOT, 'public/3d', id, `${k}.glb`);
      const j = glbJson(f);
      assert.equal(j.asset.generator, 'SPS gen3d_fasad', `${id}/${k}.glb eski (taxminiy) model — python3 scripts/3d/fasad/gen3d_fasad.py`);
      assert.ok(fs.statSync(f).size < 1.5 * 1024 * 1024, `${id}/${k}.glb 1,5 MB dan katta`);
      // Rasmlar: soya (AO) — fayl ichida; faktura — umumiy /3d/assets/ dan (har modelga nusxa emas).
      for (const im of j.images ?? []) assert.ok(im.bufferView !== undefined || fs.existsSync(path.join(ROOT, 'public/3d', id, im.uri)), `${id}/${k}.glb: ${im.uri} yo‘q`);
      const names = j.meshes.map((m) => m.name);
      if (k === 'qolip') assert.deepEqual(j.animations?.map((a) => a.name), ['quyish'], `${id}: quyish animatsiyasi yo‘q`);
      if (k === 'mahsulot') {
        assert.equal(names[0], 'Mahsulot', `${id}: 0-mesh quymaning o‘zi bo‘lsin (fasad konstruktori o‘qiydi)`);
        assert.ok(names.includes('Asos') && names.includes('Plankalar'), `${id}: asos / osma plankalar yo‘q`);
        const v = j.extensions?.KHR_materials_variants?.variants.map((x) => x.name);
        if (id.startsWith('tp-')) assert.deepEqual(v, ['penoplast', 'bazalt'], `${id}: asos tanlovi`);
      }
    }
  }
  const gen = fs.readFileSync(path.join(ROOT, 'src/components/model2027/detal3d.generated.ts'), 'utf8');
  for (const it of items) assert.ok(gen.includes(`"${it.code.toLowerCase()}"`), `${it.code}: detal3d.generated.ts eskirgan`);
});

test('fasad 3D: "Obyektda" tabida faqat bosma katalogdagi sahna (r_04), QR sahifada ham', () => {
  const map = JSON.parse(photos.slice(photos.indexOf('= {') + 2).replace(/;\s*$/, ''));
  for (const it of items) {
    const id = it.code.toLowerCase();
    assert.deepEqual(map[id], ['r_04.jpg'], `${id}: node scripts/gen-3d-photos.mjs`);
    const html = fs.readFileSync(path.join(ROOT, 'public/3d', id, 'index.html'), 'utf8');
    const imgs = [...html.matchAll(new RegExp(`src="/3d/${id}/(r_[^"]+)"`, 'g'))].map((m) => m[1]);
    assert.deepEqual(imgs, ['r_04.jpg'], `${id}: QR sahifa galereyasi`);
    assert.ok(!html.includes(`const P="/3d/${id}/qolip_tik.jpg"`), `${id}: eski poster`);
  }
});
