import { catalogBySlug } from '../../../lib/catalogPdf.ts';

/**
 * Mijozga yuboriladigan qisqa katalog havolasi: `spsplast.uz/k/bruschatka-uz` → o'sha tildagi varaqlagich sahifasi (2026-12-26).
 * 307: havola o'zgarmaydi, ochadigan sahifasini istalgan vaqtda almashtirish mumkin. `utm_*` — tashriflar hisobotda «katalog havolasi»
 * bo'lib ajralib turadi. Bu manzillarni O'CHIRMANG — mijozlarga tarqatilgan (tests/catalogLinks.test.js).
 */
export async function GET(_req: Request, { params }: { params: Promise<{ link: string }> }) {
  const m = /^([a-z-]{1,30})-(uz|ru|en)$/.exec((await params).link.toLowerCase());
  const c = m ? catalogBySlug(m[1]) : undefined;
  const to = m && c ? `/${m[2]}/catalog/flip/${c.slug}?utm_source=mijoz&utm_medium=havola&utm_campaign=katalog-${c.slug}` : '/uz/catalog/flip';
  return new Response(null, { status: 307, headers: { Location: to, 'Cache-Control': 'public, max-age=300', 'X-Robots-Tag': 'noindex' } });
}
