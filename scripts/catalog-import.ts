/**
 * Statik katalogni bazaga import qilish (bir marta, admin panel ishga tushirilganda):
 *
 *   DATABASE_URL=postgres://... npm run catalog:import
 *
 * - data/models-2027.json → hozirgi saytdagi 216 model (nashr holatida, tartib saqlanadi);
 * - data/termopanel-2027.json → 76 ta fasad termopanel/dekor mahsuloti. 2026-11-12 dan ular
 *   statik katalogda (3D katalogdan, o'sha slug'lar bilan) bor, shuning uchun bu yerda slug
 *   bo'yicha o'tkazib yuboriladi — ikki nusxa paydo bo'lmaydi.
 * Takror ishga tushirish xavfsiz: mavjud slug'lar o'zgartirilmaydi.
 */
import fs from 'node:fs';
import path from 'node:path';
import { importCatalog } from '../src/server/catalog.ts';
import { getDb } from '../src/server/db/client.ts';

const ROOT = path.resolve(import.meta.dirname, '..');
const db = getDb();
if (!db) {
  console.error('DATABASE_URL berilmagan.');
  process.exit(1);
}
const models = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/models-2027.json'), 'utf8')).models;
// Katalogdan olingan (arxivlangan, 301 bilan ko'chirilgan) modellar qoralama sifatida qayta tug'ilmasin.
const movedSlugs = new Set(
  (JSON.parse(fs.readFileSync(path.join(ROOT, 'data/moved-2027.json'), 'utf8')).moved as { from: [string, string] }[]).map((m) => m.from[1]),
);
const termo = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/termopanel-2027.json'), 'utf8')).items.filter(
  (t: { slug: string }) => !movedSlugs.has(t.slug),
);
const res = await importCatalog(db, models, termo);
console.log(`Bo'limlar: +${res.sections}; mahsulotlar: +${res.added} (o'tkazib yuborildi: ${res.skipped}).`);
process.exit(0);
