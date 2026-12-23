// 3D sahifalar: tor (telefon) ekranda model kadrdan chiqib ketmasin — `npm run 3d:fit`
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { patch, unpatch, FIT_VERSION } from '../scripts/3d/fit-viewer.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PUB3D = path.join(ROOT, 'public/3d');

test('3D sahifalar: har bir model-viewer sahifasiga mv-fit.js ulangan (`npm run 3d:fit`)', () => {
  let n = 0;
  for (const d of fs.readdirSync(PUB3D)) {
    const f = path.join(PUB3D, d, 'index.html');
    if (!fs.existsSync(f)) continue;
    const html = fs.readFileSync(f, 'utf8');
    if (!html.includes('<model-viewer')) continue;
    n++;
    assert.equal(patch(html), html, `${d}: eskirgan — npm run 3d:fit`);
    assert.ok(html.includes(`/3d/assets/mv-fit.js?v=${FIT_VERSION}`), `${d}: mv-fit.js ulanmagan`);
    assert.equal(html.split('mv-fit.js').length - 1, 1, `${d}: mv-fit.js ikki marta ulangan`);
    assert.equal(patch(unpatch(html)), html, `${d}: patch idempotent emas`);
  }
  assert.ok(n > 150, `kutilgandan kam 3D sahifa: ${n}`);
});

test('mv-fit.js: masofa faqat oshadi (sig‘ib turgan model o‘zgarmaydi); sayt komponenti ham shu faylni ishlatadi', () => {
  const js = fs.readFileSync(path.join(PUB3D, 'assets/mv-fit.js'), 'utf8');
  assert.doesNotMatch(js, /a >= 1\.25\) return/, 'fit keng ekranda ham ishlashi kerak (baland «terilgan» modellar kesilardi)');
  assert.match(js, /R > R0 \* 1\.01/, 'masofa faqat oshirilishi kerak — sig‘ib turgan model o‘zgarmaydi');
  assert.match(js, /25deg 62deg 72%/, 'asosiy kamera burchagi sahifalardagi bilan bir xil bo‘lishi kerak');
  const m3d = fs.readFileSync(path.join(ROOT, 'src/components/model2027/Model3D.tsx'), 'utf8');
  assert.ok(m3d.includes(`/3d/assets/mv-fit.js?v=${FIT_VERSION}`), 'Model3D.tsx mv-fit.js ni yuklamaydi yoki versiyasi boshqa');
  assert.ok(m3d.includes('spsFit'), 'Model3D.tsx yangi model-viewer elementini spsFit ga bermaydi');
});
