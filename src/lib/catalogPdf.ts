import type { Locale } from '@/lib/i18n';

/**
 * Saytdagi PDF kataloglar: jami 4 ta (egasi, 2026-12-26), har biri o'zbek, rus va ingliz tilida.
 * Fayllar `public/catalog/pdf/`, varaqlagich — `/{lang}/catalog/flip[/{slug}]` (pdf.js + page-flip).
 */
/** Fayl versiyasi: PDF almashtirilsa oshiring (`/catalog/*` 1 soat + SWR 7 kun keshlanadi). */
const V = '20261226d';

/**
 * Har katalog 3 tilda (2026-12-26, egasi). Manba til — eng yuqori sifatli nusxa (nomida til yo'q), qolgan ikki til — shu katalogning
 * tarjimasi (telefon nusxasi, 13–44 MB): `scripts/pdf/tarjima-2026-12-26/README.md`.
 * - trotuar, fasad-mahsulot, yevrozabor — manba ruscha; fasad («Fasad dekori uchun qoliplar») — manba o'zbekcha.
 * - `slug` — mijozga beriladigan havola: `/{lang}/catalog/flip/{slug}`, qisqasi `spsplast.uz/k/{slug}-{lang}`. O'ZGARTIRMANG.
 */
export const CATALOG_PDFS = [
  { key: 'trotuar', slug: 'bruschatka', models: '/catalog/paving', files: { uz: 'sps-qoliplar-katalogi-uz.pdf', ru: 'sps-qoliplar-katalogi.pdf', en: 'sps-qoliplar-katalogi-en.pdf' } },
  { key: 'fasad', slug: 'fasad', models: '/catalog/facade-decor', files: { uz: 'sps-fasad-dekori-qoliplari.pdf', ru: 'sps-fasad-dekori-qoliplari-ru.pdf', en: 'sps-fasad-dekori-qoliplari-en.pdf' } },
  { key: 'fasad-mahsulot', slug: 'tayyor-fasad', models: '/ready', files: { uz: 'sps-katalog-fasad-mahsulot-uz.pdf', ru: 'sps-katalog-fasad-mahsulot.pdf', en: 'sps-katalog-fasad-mahsulot-en.pdf' } },
  // Yevrozabor + skameyka: alohida skameyka katalogi yo'q (2026-12-02).
  { key: 'yevrozabor', slug: 'zabor-skameyka', models: '/catalog/fence', files: { uz: 'sps-yevrozabor-qoliplari-uz.pdf', ru: 'sps-yevrozabor-qoliplari.pdf', en: 'sps-yevrozabor-qoliplari-en.pdf' } },
] as const satisfies readonly { key: string; slug: string; models: string; files: Record<Locale, string> }[];

export type CatalogKey = (typeof CATALOG_PDFS)[number]['key'];

/** Eski havolalar (`?c=sutrang`) ham ochilaversin. */
export const CATALOG_ALIASES: Record<string, CatalogKey> = { sutrang: 'fasad' };

export const isCatalogKey = (v: string | undefined | null): v is CatalogKey => CATALOG_PDFS.some((c) => c.key === v);

/** Bo'lim (data nomi) → qaysi katalog PDF'i unga mos. */
export function catalogKeyForSection(section: string): CatalogKey {
  if (section === 'trotuar') return 'trotuar';
  if (section === 'zabor' || section === 'skameyka') return 'yevrozabor';
  return 'fasad';
}

/** Tayyor mahsulot bo'limi → katalog: fasad elementlari — "FASAD MAHSULOT", skameyka/zabor — shu elementlar quyiladigan
 *  qoliplar katalogi (yevrozabor + skameyka; alohida tayyor-skameyka katalogi yo'q). */
export function readyCatalogKey(section?: string): CatalogKey {
  return section === 'tayyor_skameyka' || section === 'tayyor_zabor' ? 'yevrozabor' : 'fasad-mahsulot';
}

type CatalogPdf = (typeof CATALOG_PDFS)[number];

export const catalogFile = (c: CatalogPdf, lang: Locale) => `/catalog/pdf/${c.files[lang]}?v=${V}`;
/** Havola yuborilganda (Telegram, Instagram, WhatsApp) chiqadigan muqova rasmi, 1200×630. */
export const catalogCover = (c: CatalogPdf, lang: Locale) => `/images/site/katalog/${c.slug}-${lang}.jpg?v=${V}`;
export const catalogBySlug = (slug: string) => CATALOG_PDFS.find((c) => c.slug === slug);

/** Varaqlagich havolasi: katalog aniq bo'lsa — o'z sahifasi (mijozga shu beriladi), aks holda hammasi. */
export const flipHref = (lang: Locale, key?: CatalogKey) => {
  const c = CATALOG_PDFS.find((x) => x.key === key);
  return `/${lang}/catalog/flip${c ? `/${c.slug}` : ''}`;
};
