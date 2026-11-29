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

test('fasad 3D: har mahsulotda qolip / mahsulot / terilgan — yangi generator, tekstura yo‘q, hajmi me’yorda', () => {
  assert.ok(items.length >= 50, 'ro‘yxat to‘liq emas');
  for (const it of items) {
    const id = it.code.toLowerCase();
    assert.ok(fs.existsSync(path.join(ROOT, 'scripts/3d/fasad/hm', `${it.p}.npz`)), `${it.code}: balandlik xaritasi yo‘q`);
    for (const k of ['qolip', 'mahsulot', 'terilgan']) {
      const f = path.join(ROOT, 'public/3d', id, `${k}.glb`);
      const j = glbJson(f);
      assert.equal(j.asset.generator, 'SPS gen3d_fasad', `${id}/${k}.glb eski (taxminiy) model — python3 scripts/3d/fasad/gen3d_fasad.py`);
      assert.ok(!j.images && !j.textures, `${id}/${k}.glb: eski normal-xarita qolmasin`);
      assert.ok(fs.statSync(f).size < 1.5 * 1024 * 1024, `${id}/${k}.glb 1,5 MB dan katta`);
    }
  }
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
