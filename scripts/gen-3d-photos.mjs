// public/3d/<id>/r_*.jpg (obyektda terilgan suratlar) -> src/components/model2027/model3d-photos.generated.ts
//
// Fasad / termopanel / fasad dekor (scripts/3d/fasad/items.json dagi mahsulotlar): "Obyektda" tabida FAQAT bosma
// katalogdagi sahna (r_04.jpg) ko'rsatiladi. Qolgan r_03 / r_05 / r_10..12 — 2026-11-14 dagi eski, taxminiy 3D
// modeldan olingan renderlar (ba'zisida naqsh mahsulotga mos emas) — fayllar joyida qoladi (boshqa skriptlar
// ro'yxatga oladi), lekin saytda va QR sahifada chiqmaydi.
import fs from 'node:fs';
import path from 'node:path';

const root = path.join(process.cwd(), 'public/3d');
const catalogOnly = new Set(
  JSON.parse(fs.readFileSync(path.join(process.cwd(), 'scripts/3d/fasad/items.json'), 'utf8')).map((it) => it.code.toLowerCase()),
);
const out = {};
let pages = 0;
for (const id of fs.readdirSync(root).sort()) {
  const dir = path.join(root, id);
  if (!fs.statSync(dir).isDirectory()) continue;
  let files = fs.readdirSync(dir).filter((f) => /^r_.*\.jpg$/.test(f)).sort();
  if (catalogOnly.has(id) && files.includes('r_04.jpg')) {
    files = ['r_04.jpg'];
    // QR sahifa galereyasi ham shu bitta sahna bilan qoladi (idempotent).
    const page = path.join(dir, 'index.html');
    if (fs.existsSync(page)) {
      const html = fs.readFileSync(page, 'utf8');
      const next = html
        .replace(new RegExp(`<img loading="lazy" src="/3d/${id}/r_(?!04\\.jpg)[^"]*"[^>]*>`, 'g'), '')
        // poster (qolip_tik.jpg) — eski modelning renderi: yangi aniq model yuklanguncha boshqa shakl ko'rinmasin
        .replace(`const P="/3d/${id}/qolip_tik.jpg"`, 'const P=""');
      if (next !== html) {
        fs.writeFileSync(page, next);
        pages += 1;
      }
    }
  }
  if (files.length) out[id] = files;
}
fs.writeFileSync(
  path.join(process.cwd(), 'src/components/model2027/model3d-photos.generated.ts'),
  `/** GENERATED: node scripts/gen-3d-photos.mjs. 3D paket id -> obyektdagi suratlar (public/3d/<id>/r_*.jpg). */\nexport const MODEL3D_PHOTOS: Record<string, string[]> = ${JSON.stringify(out, null, 2)};\n`,
);
console.log('3d photos:', Object.keys(out).length, 'paket; faqat katalog sahnasi:', catalogOnly.size, '; QR sahifa yangilandi:', pages);
