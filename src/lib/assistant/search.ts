import {
  type Model,
  isReadySection,
  modelImage,
  modelName,
  modelPath,
  modelPerM2,
  modelMoldSize,
  modelTileSize,
  sectionLabel,
  localizedText,
} from '../catalogCore.ts';
import type { Locale } from '../i18n.ts';

/**
 * Yordamchining katalog qidiruvi (`mahsulot_qidir` vositasi). Ovozdan kelgan so'z ko'pincha biroz boshqacha yoziladi
 * («Manako», «karnis»), shuning uchun kirill/lotin bitta yozuvga keltiriladi va bitta harf farqi kechiriladi.
 * O'lchamlar faqat katalogdan: agentga boshqa raqam manbasi yo'q.
 */
const CYR: Record<string, string> = {
  а: 'a', б: 'b', в: 'v', г: 'g', д: 'd', е: 'e', ё: 'e', ж: 'j', з: 'z', и: 'i', й: 'i', к: 'k', л: 'l', м: 'm', н: 'n', о: 'o', п: 'p',
  р: 'r', с: 's', т: 't', у: 'u', ф: 'f', х: 'h', ц: 's', ч: 'ch', ш: 'sh', щ: 'sh', ъ: '', ы: 'i', ь: '', э: 'e', ю: 'yu', я: 'ya', ў: 'o', қ: 'k', ғ: 'g', ҳ: 'h',
};

export function fold(v: string): string {
  return v
    .toLowerCase()
    .replace(/[а-яёўқғҳ]/g, (c) => CYR[c] ?? c)
    .replace(/[‘’ʻʼ`´']/g, '')
    .replace(/q/g, 'k')
    .replace(/x(?=[a-z]|$)/g, 'h')
    .replace(/y(?![aou])/g, 'i')
    .replace(/[^a-z0-9]+/g, ' ')
    .trim();
}

/** Bitta harf qo'shilgan, tushgan yoki almashgan (5+ harfli so'zlar uchun). */
function near(a: string, b: string): boolean {
  if (Math.abs(a.length - b.length) > 1) return false;
  let i = 0;
  while (i < a.length && a[i] === b[i]) i++;
  const [x, y] = [a.slice(i), b.slice(i)];
  return x.slice(1) === y.slice(1) || x === y.slice(1) || x.slice(1) === y;
}

/** So'rovda ma'nosi yo'q so'zlar: bo'lim allaqachon alohida beriladi. */
const STOP = new Set('qolip qoliplar qolipi forma formi formu mold molds uchun dlya for bor kerak nujna est model modeli va i'.split(' ').map(fold));

/** Katalogda bitta nom, mijozda boshqa so'z: «g'isht» — «Kirpich». */
const SAME: Record<string, string> = Object.fromEntries(
  [['gisht', 'kirpich'], ['tosh', 'kamen'], ['daraht', 'derevo'], ['ustun', 'pilyastra'], ['pilaster', 'pilyastra'], ['cornice', 'karniz']].map(([a, b]) => [fold(a), fold(b)]),
);

const dims = (v: string | null | undefined): number[] =>
  (String(v || '').match(/\d+(?:[.,]\d+)?/g) || []).slice(0, 2).map((n) => Number(n.replace(',', '.')));

function sizeMatches(m: Model, want: number[]): boolean {
  const key = [...want].sort((a, b) => a - b).join('x');
  return [...m.tiles, ...m.molds].some((x) => {
    const d = dims(x.size);
    return want.length === 1 ? d.includes(want[0]) : d.sort((a, b) => a - b).join('x') === key;
  });
}

const cache = new WeakMap<Model, [string, number][]>();
function haystack(m: Model): [string, number][] {
  let h = cache.get(m);
  if (!h) {
    const all = (v: Model['name'] | null | undefined) => (v ? [v.uz, v.ru, v.en].filter(Boolean).join(' ') : '');
    h = [
      [`${all(m.name)} ${modelName(m, 'ru')} ${m.code || ''} ${(m.code || '').replace(/\W/g, '')} ${m.slug.replace(/-/g, ' ')}`, 4],
      [`${all(m.subtitle)} ${sectionLabel(m.section, 'uz')} ${sectionLabel(m.section, 'ru')} ${sectionLabel(m.section, 'en')}`, 2],
      [all(m.note), 1],
    ].map(([t, w]) => [` ${fold(t as string)} `, w as number]);
    cache.set(m, h);
  }
  return h;
}

export type SearchArgs = { bolim?: string; soz?: string; olcham?: string };

export function searchModels(models: Model[], args: SearchArgs): Model[] {
  const section = args.bolim && args.bolim !== 'hammasi' ? args.bolim : null;
  const words = fold(args.soz || '').split(' ').filter((w) => w && !STOP.has(w));
  let want = dims(args.olcham);
  // «30×30» — santimetr: katalogda millimetr.
  if (want.length && want.every((n) => n < 100)) want = want.map((n) => n * 10);

  const scored: { m: Model; s: number; i: number }[] = [];
  models.forEach((m, i) => {
    if (section && m.section !== section) return;
    if (!modelImage(m)) return;
    if (want.length && !sizeMatches(m, want)) return;
    let s = 0;
    for (const w of words) {
      let best = 0;
      const alt = SAME[w];
      for (const [t, weight] of haystack(m)) {
        if (alt && t.includes(alt)) best = Math.max(best, weight);
        if (t.includes(` ${w} `)) best = Math.max(best, weight + 1);
        else if (w.length >= 3 && t.includes(w)) best = Math.max(best, weight);
        else if (w.length >= 5 && t.split(' ').some((x) => x.length >= 4 && near(x, w))) best = Math.max(best, weight * 0.75);
      }
      if (!best) s -= 1.5;
      s += best;
    }
    if (words.length && s <= 0) return;
    scored.push({ m, s, i });
  });
  const top = Math.max(0, ...scored.map((x) => x.s));
  return scored
    .filter((x) => !words.length || x.s >= top * 0.6)
    .sort((a, b) => b.s - a.s || a.i - b.i)
    .map((x) => x.m);
}

/** Agent o'qiydigan qisqa ma'lumot: faqat katalogda bor maydonlar. */
export function modelFacts(m: Model, lang: Locale) {
  const ready = isReadySection(m.section);
  const size = modelTileSize(m) || modelMoldSize(m);
  const thickness = m.molds[0]?.depth;
  const facts: Record<string, string> = {
    slug: m.slug,
    name: modelName(m, lang),
    kind: ready ? 'ready product' : 'mold',
    section: sectionLabel(m.section, lang),
  };
  if (m.code) facts.code = m.code;
  if (size) facts.size_mm = size;
  if (!size) facts.size_mm = 'not published, the manager will confirm';
  if (thickness && !ready) facts.mold_depth_mm = thickness;
  const per = modelPerM2(m);
  if (per) facts[ready ? 'pieces_per_m2' : 'molds_per_m2'] = per;
  if (m.kg) facts[ready ? 'weight_kg' : 'mold_set_weight_kg_per_m2'] = m.kg;
  if (m.molds.length > 1) facts.set = `${m.molds.length} different molds: ${m.molds.map((x) => `${x.l} ${x.size || ''}`.trim()).join(', ')}`;
  const note = localizedText(m.note, lang);
  if (note) facts.about = note.slice(0, 260);
  return facts;
}

export type ProductCard = { slug: string; name: string; sub: string; img: string | null; href: string; code: string | null };

export function toCard(m: Model, lang: Locale): ProductCard {
  const size = modelTileSize(m) || modelMoldSize(m);
  return {
    slug: m.slug,
    name: modelName(m, lang),
    // «35×120 Karniz» bir nechta — kod bilan ajraladi
    sub: [m.code, sectionLabel(m.section, lang), size].filter(Boolean).join(' · '),
    img: modelImage(m),
    href: `/${lang}${modelPath(m)}`,
    code: m.code,
  };
}
