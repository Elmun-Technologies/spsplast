import type { Locale } from '@/lib/i18n';

/**
 * Saytdagi PDF kataloglar (2026-11-16): jami 4 ta (egasi, 2026-12-26). Trotuar — 2026-11-23
 * bosma katalog (A5, 129 bet — 2026-11-25: 15 ta "natija" rasmi qolipning 3D modelidan qayta render qilindi, takror Kaliforniya beti olib tashlandi, Томир/Бодом/Шерша raqamlandi; rasmlar 1100 px gacha siqilgan veb nusxa; asl nusxa repoga kirmaydi).
 * Fayllar `public/catalog/pdf/`, varaqlagich — `/{lang}/catalog/flip` (pdf.js + page-flip).
 * Trotuar fayli eski nom bilan qoldi — tashqi havolalar uzilmasin.
 */
export const CATALOG_PDFS = [
  { key: 'trotuar', file: '/catalog/pdf/sps-qoliplar-katalogi.pdf?v=20261225a' },
  // «Fasad dekori uchun qoliplar» (o'zbekcha, 85 bet — 82–84: devor g'ishti; har qolip betida QR → `/q/<kod>` → fasad konstruktori). 2026-12-26, egasi:
  // jami 4 ta katalog — eski ruscha 89 betlik `sps-katalog-fasad.pdf` olib tashlandi (301 → shu fayl), hamma tilda shu ochiladi.
  { key: 'fasad', file: '/catalog/pdf/sps-fasad-dekori-qoliplari.pdf?v=20261226b' },
  // Tayyor fasad mahsulotlari (bosma "FASAD MAHSULOT" 2027, 104 bet) — faqat /ready sahifalarida
  { key: 'fasad-mahsulot', file: '/catalog/pdf/sps-katalog-fasad-mahsulot.pdf?v=20261226a' },
  // 2026-12-01: yevrozabor qoliplari (A4 yotiq, zavoddagi asl qolip suratlari + qolip relyefidan qurilgan seksiya).
  // 2026-12-02, egasi: alohida skameyka katalogi yo'q — skameyka qoliplari ham shu katalogda (eski
  // sps-katalog-skameyka.pdf o'chirildi, 301 -> shu fayl: scripts/extract/build_redirects_2027.py).
  { key: 'yevrozabor', file: '/catalog/pdf/sps-yevrozabor-qoliplari.pdf?v=20261225a' },
] as const;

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

export const flipHref = (lang: Locale, key?: CatalogKey) => `/${lang}/catalog/flip${key ? `?c=${key}` : ''}`;
