/**
 * Bosma katalogdagi QR'lar: `https://spsplast.uz/q/<kod>` → fasad konstruktori, shu mahsulot tanlangan holda.
 * 307 (vaqtinchalik): bosilgan QR o'zgarmaydi, ochadigan sahifasini esa shu yerdan istalgan vaqtda almashtirish mumkin.
 * Bu manzilni O'CHIRMANG — bosib tarqatilgan kataloglar shunga bog'liq (tests/fasadLego.test.js 4).
 */
export async function GET(req: Request, { params }: { params: Promise<{ id: string }> }) {
  const id = (await params).id.toLowerCase();
  const query = /^[a-z0-9_-]{1,40}$/.test(id) ? `?m=${id}` : '';
  // Ruscha va inglizcha nusxadagi QR: `/q/<kod>?l=ru` (2026-12-26). `l` siz — o'zbekcha.
  const l = new URL(req.url).searchParams.get('l');
  const lang = l === 'ru' || l === 'en' ? l : 'uz';
  return new Response(null, { status: 307, headers: { Location: `/${lang}/facade-builder${query}`, 'Cache-Control': 'public, max-age=300', 'X-Robots-Tag': 'noindex' } });
}
