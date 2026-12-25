#!/usr/bin/env node
/**
 * Eski bosma kataloglardagi QR'lar `/3d/<id>` sahifasini ochadi — fasad mahsulotlarida o'sha yerdan konstruktorga tugma (idempotent).
 *   npm run 3d:lego-link            # sahifalarni yangilaydi
 *   npm run 3d:lego-link -- --check # yozmaydi; eskirgan sahifa bo'lsa exit 1
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const PUB3D = path.resolve(HERE, '../../../public/3d');
const IDS = JSON.parse(fs.readFileSync(path.join(HERE, 'pieces.json'), 'utf8')).map((p) => p.id);
const RE = /\n?<!--lego-->.*?<!--\/lego-->/gs;
const block = (id) =>
  `\n<!--lego--><a href="/ru/facade-builder?m=${id}" style="display:block;margin:12px 0;padding:15px;border-radius:10px;background:var(--red);color:#fff;text-align:center;text-decoration:none;font:700 16px/1.2 system-ui">Собрать на фасаде дома</a><!--/lego-->`;
export const unpatch = (html) => html.replace(RE, '');
export const patch = (html, id) => unpatch(html).replace(/\n<footer>/, () => `${block(id)}\n<footer>`);

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const check = process.argv.includes('--check');
  let stale = 0;
  for (const id of IDS) {
    const f = path.join(PUB3D, id, 'index.html');
    if (!fs.existsSync(f)) continue;
    const html = fs.readFileSync(f, 'utf8');
    const out = patch(html, id);
    if (out === html) continue;
    stale++;
    if (!check) fs.writeFileSync(f, out);
  }
  console.log(`3d:lego-link — ${stale} ta sahifa ${check ? 'eskirgan' : 'yangilandi'}`);
  if (check && stale) process.exit(1);
}
