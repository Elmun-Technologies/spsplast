import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import sharp from 'sharp';
import { isPhotoImage, isStudioImage } from '../src/lib/catalogCore.ts';

const models = JSON.parse(readFileSync(new URL('../data/models-2027.json', import.meta.url), 'utf8')).models;

test('isStudioImage: tayyor mahsulot va «quyma» rasmlari, qolip kesmasi emas', () => {
  assert.ok(isStudioImage('/catalog/2027/tayyor-tp-001-30x60-kirpich-tayyor-scene.webp'));
  assert.ok(isStudioImage('/catalog/2027/tayyor-z01-tayyor-scene-sm-3d.webp'));
  assert.ok(isStudioImage('/catalog/2027/fasad_dekor-krn-005-mahsulot-3d.webp'));
  assert.ok(!isStudioImage('/catalog/2027/termopanel-tp-001-qolip.webp'));
  assert.ok(!isStudioImage('/media/abc.webp'));
  assert.ok(!isStudioImage(null));
});

test('studiya rasmlari shaffof emas va kvadrat — kartochkada qora hoshiya chiqmaydi', async () => {
  const paths = new Set();
  for (const m of models) {
    const i = m.images ?? {};
    for (const s of [i.scene, i.sceneSm, ...Object.values(i.tiles ?? {})]) if (s && isStudioImage(s)) paths.add(s);
  }
  assert.ok(paths.size > 100, `${paths.size} ta`);
  for (const p of paths) {
    const meta = await sharp(new URL(`../public${p}`, import.meta.url).pathname).metadata();
    assert.ok(!meta.hasAlpha, `${p}: shaffof (scripts/extract/studiya_2026_12_25.py ni ishga tushiring)`);
    assert.equal(meta.width, meta.height, p);
  }
});

test('har tayyor mahsulotning asosiy rasmi — studiya rasmi yoki haqiqiy surat', () => {
  const bad = models.filter((m) => String(m.section).startsWith('tayyor') && m.images?.scene && !isStudioImage(m.images.scene) && !isPhotoImage(m.images.scene));
  assert.deepEqual(bad.map((m) => m.images.scene), []);
});
