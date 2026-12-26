#!/usr/bin/env node
/**
 * QR 3D sahifalari o'zbekcha / inglizcha ham ochilsin: `?l=uz`, `?l=en` (katalogning shu tildagi nusxasidagi QR).
 * Har bir public/3d/<id>/index.html va public/3d/index.html ga `/3d/assets/i18n.js` ulanadi (idempotent).
 *
 *   npm run 3d:i18n            # sahifalarni yangilaydi
 *   npm run 3d:i18n -- --check # yozmaydi; eskirgan sahifa bo'lsa exit 1
 * Tashqi pipeline sahifalarni qayta eksport qilsa — shu skriptni qayta ishga tushiring.
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const PUB3D = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../public/3d');
const CHECK = process.argv.includes('--check');
export const I18N_VERSION = '1';
const TAG_RE = /\n?<script src="\/3d\/assets\/i18n\.js\?v=[^"]*" defer><\/script>/g;
export const tag = () => `\n<script src="/3d/assets/i18n.js?v=${I18N_VERSION}" defer></script>`;

export function unpatch(html) {
  return html.replace(TAG_RE, '');
}
export function patch(html) {
  const clean = unpatch(html);
  return clean.replace('</body>', () => `${tag()}</body>`);
}

const isMain = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (isMain) {
  let stale = 0;
  let changed = 0;
  for (const d of ['.', ...fs.readdirSync(PUB3D)]) {
    const f = path.join(PUB3D, d, 'index.html');
    if (!fs.existsSync(f)) continue;
    const html = fs.readFileSync(f, 'utf8');
    const out = patch(html);
    if (out === html) continue;
    stale++;
    if (!CHECK) {
      fs.writeFileSync(f, out);
      changed++;
    }
  }
  if (CHECK) {
    if (stale) {
      console.error(`3d:i18n — ${stale} ta sahifa eskirgan. \`npm run 3d:i18n\` ni ishga tushiring.`);
      process.exit(1);
    }
    console.log('3d:i18n — barcha sahifalar yangi.');
  } else {
    console.log(`3d:i18n — ${changed} ta sahifa yangilandi.`);
  }
}
