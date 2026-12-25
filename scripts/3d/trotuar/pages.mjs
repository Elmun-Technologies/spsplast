#!/usr/bin/env node
/**
 * Trotuar QR sahifalari (public/3d/t<NN>/index.html):
 *  1) GLB'si bor, lekin sahifasi yo'q yoki faqat suratli bo'lgan paketga t12 shablonidan to'liq 3D sahifa;
 *  2) nom, o'lchamlar, qalinlik, 1 m² soni — data/models-2027.json dan (bosma katalog bilan bir xil);
 *  3) «Оставить заявку» — model sahifasiga (sayt) havola;
 *  4) public/3d/index.html dagi trotuar ro'yxati.
 * Idempotent. Tartib: gen.py → models:build → pages.mjs → 3d:dark → 3d:tering → 3d:fit → gen-3d-photos.
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { unpatch } from '../build-tering.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
const PUB = path.join(ROOT, 'public/3d');
const raw = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/models-2027.json'), 'utf8'));
const models = new Map((raw.models ?? raw).filter((m) => m.section === 'trotuar').map((m) => [m.slug, m]));
const gen = fs.readFileSync(path.join(ROOT, 'src/components/model2027/model3d.generated.ts'), 'utf8');
const map = JSON.parse(gen.slice(gen.indexOf('= {') + 2, gen.lastIndexOf('}') + 1));
const byId = new Map([['t95', 'dubay-aylana-okrujnost']]);
for (const [slug, e] of Object.entries(map)) if (/^t\d+$/.test(e.id) && models.has(slug) && !byId.has(e.id)) byId.set(e.id, slug);

const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');
const LET = ['А', 'Б', 'В', 'Г', 'Д', 'Е'];
const uniq = (a) => [...new Set(a)];
const title = (m) => m.name.ru.toUpperCase();
/** "300×300×30" → {xy, h} */
const split = (s) => {
  const p = String(s ?? '').split('×');
  return { xy: p.slice(0, 2).join('×'), h: p[2] ?? null };
};

export function specs(m) {
  const t = m.tiles.filter((x) => x.size);
  const out = [];
  const lab = (i) => (t.length > 1 ? `${LET[i]} ` : '');
  if (t.length) out.push(['Размер', `${t.map((x, i) => lab(i) + split(x.size).xy).join(' · ')} мм`]);
  const h = m.molds.map((x) => x.depth ?? split(x.size).h).filter(Boolean);
  if (h.length) out.push(['Глубина формы', `${uniq(h).join(' / ')} мм`]);
  if (t.length && t.every((x) => x.per)) out.push(['На 1 м²', `${t.map((x, i) => lab(i) + x.per).join(' · ')} шт`]);
  return `<div class="sp">${out.map(([k, v]) => `<span>${k} <b>${v}</b></span>`).join('')}</div>`;
}
const CTA_CSS = '/*zayafka*/.cta{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0 0}.cta a{flex:1 1 200px;text-align:center;padding:14px 16px;border-radius:10px;font:700 15px/1.2 system-ui;text-decoration:none;border:1px solid var(--line);color:var(--ink);background:var(--card)}.cta .p{background:#b51e25;border-color:#b51e25;color:#fff}/*/zayafka*/';
const cta = (slug, name) =>
  `<!--zayafka--><div class="cta"><a class="p" href="/ru/catalog/paving/${slug}">Оставить заявку</a><a href="https://wa.me/998983007772?text=${encodeURIComponent(`Здравствуйте! Интересует форма «${name}»`)}">WhatsApp</a></div><!--/zayafka-->`;

export function sync(html, m) {
  const name = esc(title(m));
  const old = html.match(/<h1>([^<]*)<\/h1>/)[1];
  return html
    .replace(/\/\*zayafka\*\/[\s\S]*?\/\*\/zayafka\*\//, '')
    .replace(/<!--zayafka-->[\s\S]*?<!--\/zayafka-->\n?/, '')
    .split(`alt="${old}"`).join(`alt="${name}"`)
    .replace(/<title>[^<]*<\/title>/, `<title>${name} — 3D · SPS</title>`)
    .replace(/<h1>[^<]*<\/h1>/, `<h1>${name}</h1>`)
    .replace(/<div class="sp">[\s\S]*?<\/div>/, specs(m))
    .replace('</style>', `${CTA_CSS}</style>`)
    .replace('<footer>', `${cta(m.slug, m.name.ru)}\n<footer>`);
}

const tpl = unpatch(fs.readFileSync(path.join(PUB, 't12/index.html'), 'utf8'));
function fresh(id) {
  const dir = path.join(PUB, id);
  const has = (f) => fs.existsSync(path.join(dir, f));
  const n = Number(id.slice(1));
  const pics = fs.readdirSync(dir).filter((f) => /^r_.*\.jpg$/.test(f)).sort();
  let s = tpl.replaceAll('/3d/t12/', `/3d/${id}/`).replace('Тротуарная плитка · 12', `Тротуарная плитка · ${String(n).padStart(2, '0')}`).replace(/const P="[^"]*"/, 'const P=""');
  s = s.replace(/(<div id="gal" class="gal" hidden>)[\s\S]*?(<\/div>)/, (_, a, b) => a + pics.map((f) => `<img loading="lazy" src="/3d/${id}/${f}" alt="РИО">`).join('') + b);
  if (!has('terilgan.glb')) s = s.replace('<button role="tab" data-k="terilgan" aria-selected="false">Укладка</button>', '').replace(/, "terilgan": "[^"]*"/, '').replace("terilgan:'Укладка: одно изделие приподнято — видна толщина',", '').replace('repeat(4,1fr)', 'repeat(3,1fr)');
  return s;
}

let made = 0;
let changed = 0;
for (const [id, slug] of [...byId].sort((a, b) => Number(a[0].slice(1)) - Number(b[0].slice(1)))) {
  const file = path.join(PUB, id, 'index.html');
  const cur = fs.existsSync(file) ? fs.readFileSync(file, 'utf8') : '';
  let html = cur;
  if (!cur.includes('<model-viewer') && fs.existsSync(path.join(PUB, id, 'qolip.glb'))) {
    html = fresh(id);
    made += 1;
  }
  html = sync(html, models.get(slug));
  if (html !== cur) {
    fs.writeFileSync(file, html);
    changed += 1;
  }
}

// /3d/ ro'yxati: trotuar bloki
const idx = path.join(PUB, 'index.html');
const s = fs.readFileSync(idx, 'utf8');
const cards = fs.readdirSync(PUB).filter((d) => /^t\d+$/.test(d) && fs.existsSync(path.join(PUB, d, 'index.html'))).sort((a, b) => Number(a.slice(1)) - Number(b.slice(1)));
const a0 = s.indexOf('<a href="/3d/t01/"');
const a1 = s.indexOf('</div>', a0);
const list = cards.map((id) => {
  const h = fs.readFileSync(path.join(PUB, id, 'index.html'), 'utf8');
  const name = h.match(/<h1>([^<]*)<\/h1>/)[1];
  const size = h.match(/Размер <b>([^<]*)<\/b>/)?.[1] ?? '';
  return `<a href="/3d/${id}/" data-s="${name.toLowerCase()} ${id.slice(1)}"><img loading="lazy" src="/3d/${id}/thumb.jpg" alt=""><span>${name}<small>${size}</small></span></a>`;
}).join('');
fs.writeFileSync(idx, s.slice(0, a0) + list + s.slice(a1));
console.log(`trotuar sahifalari: ${byId.size} ta, yangi ${made}, yangilandi ${changed}, ro'yxat ${cards.length}`);
