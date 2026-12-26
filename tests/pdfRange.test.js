// PDF kataloglar: varaqlagich birinchi betni tez ko'rsatishi uchun ikki shart (2026-12-23)
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

test('PDF kataloglar siqilmasdan beriladi (Content-Encoding: identity) — aks holda pdf.js Range bilan yuklay olmaydi', () => {
  const cfg = fs.readFileSync(path.join(ROOT, 'next.config.js'), 'utf8');
  const m = cfg.match(/source:\s*'\/catalog\/pdf\/\(\.\*\)',\s*headers:\s*\[([^\]]*)\]/);
  assert.ok(m, "next.config.js da '/catalog/pdf/(.*)' sarlavha qoidasi yo'q");
  assert.match(m[1], /key:\s*'Content-Encoding',\s*value:\s*'identity'/);
});

test('saytdagi PDF kataloglar linearizatsiyalanmagan (obyekt oqimlari) va 100 MiB dan kichik', () => {
  const ts = fs.readFileSync(path.join(ROOT, 'src/lib/catalogPdf.ts'), 'utf8');
  const blocks = [...ts.matchAll(/\{ key: '([a-z-]+)', slug: '([a-z-]+)'.*files: \{ uz: '([^']+)', ru: '([^']+)', en: '([^']+)' \}/g)];
  assert.equal(blocks.length, 4, `saytda jami 4 ta katalog bo'lishi kerak (egasi, 2026-12-26): ${blocks.length}`);
  const files = blocks.flatMap((b) => b.slice(3));
  assert.equal(new Set(files).size, 12, 'har katalog 3 tilda alohida fayl');
  for (const f of files) {
    const p = path.join(ROOT, 'public/catalog/pdf', f);
    const size = fs.statSync(p).size;
    assert.ok(size < 100 * 1024 * 1024, `${f}: ${size} bayt — GitHub chegarasi 100 MiB`);
    const fd = fs.openSync(p, 'r');
    const head = Buffer.alloc(2048);
    fs.readSync(fd, head, 0, 2048, 0);
    fs.closeSync(fd);
    assert.ok(!head.toString('latin1').includes('/Linearized'), `${f}: linearizatsiyalangan — scripts/pdf/compress_catalog.py bilan qayta saqlang (qpdf --object-streams=generate)`);
  }
});

test("eski katalog havolalari ochilaveradi: ?c=sutrang va sps-katalog-fasad.pdf", () => {
  const ts = fs.readFileSync(path.join(ROOT, 'src/lib/catalogPdf.ts'), 'utf8');
  assert.match(ts, /sutrang: 'fasad'/);
  const r = JSON.parse(fs.readFileSync(path.join(ROOT, 'scripts/redirects-2027.json'), 'utf8'));
  const list = Array.isArray(r) ? r : r.redirects;
  const hit = list.find((x) => x.source === '/catalog/pdf/sps-katalog-fasad.pdf');
  assert.equal(hit?.destination, '/catalog/pdf/sps-fasad-dekori-qoliplari.pdf');
});
