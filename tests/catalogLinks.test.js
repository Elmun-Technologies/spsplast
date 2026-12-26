// Mijozlarga tarqatilgan katalog havolalari (2026-12-26): spsplast.uz/k/<slug>-<til>, varaqlagich sahifalari va 3D sahifalar tili
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { patch, unpatch } from '../scripts/3d/i18n-viewer.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const SLUGS = ['bruschatka', 'fasad', 'tayyor-fasad', 'zabor-skameyka']; // O'ZGARTIRMANG — mijozlarga yuborilgan
const LANGS = ['uz', 'ru', 'en'];

test('12 ta qisqa havola o‘z katalogi va tiliga olib boradi, noma’lumi — umumiy sahifaga', async () => {
  const { GET } = await import(path.join(ROOT, 'src/app/k/[link]/route.ts'));
  const go = async (link) => { const r = await GET(new Request('https://spsplast.uz/k/x'), { params: Promise.resolve({ link }) }); return [r.status, r.headers.get('location')]; };
  for (const s of SLUGS) for (const l of LANGS) {
    const [st, to] = await go(`${s}-${l}`);
    assert.equal(st, 307);
    assert.ok(to.startsWith(`/${l}/catalog/flip/${s}?utm_source=mijoz`), `${s}-${l} → ${to}`);
  }
  assert.deepEqual(await go('//evil.com'), [307, '/uz/catalog/flip']);
  assert.deepEqual(await go('bruschatka-de'), [307, '/uz/catalog/flip']);
});

test('har katalogning 3 tildagi PDF va muqova rasmi bor', () => {
  const ts = fs.readFileSync(path.join(ROOT, 'src/lib/catalogPdf.ts'), 'utf8');
  for (const m of ts.matchAll(/(?:uz|ru|en): '([a-z0-9-]+\.pdf)'/g)) assert.ok(fs.existsSync(path.join(ROOT, 'public/catalog/pdf', m[1])), m[1]);
  for (const s of SLUGS) for (const l of LANGS) assert.ok(fs.existsSync(path.join(ROOT, `public/images/site/katalog/${s}-${l}.jpg`)), `${s}-${l}.jpg`);
});

test('QR 3D sahifalari ?l=uz|en tarjimasiga ulangan', () => {
  const dir = path.join(ROOT, 'public/3d');
  for (const d of ['.', ...fs.readdirSync(dir)]) {
    const f = path.join(dir, d, 'index.html');
    if (!fs.existsSync(f)) continue;
    const h = fs.readFileSync(f, 'utf8');
    assert.equal(patch(h), h, `${d}: npm run 3d:i18n`);
    assert.ok(!unpatch(h).includes('i18n.js'));
  }
  assert.ok(!/yarat/i.test(fs.readFileSync(path.join(dir, 'assets/i18n.js'), 'utf8')));
});
