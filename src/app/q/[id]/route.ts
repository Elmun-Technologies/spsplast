/**
 * Bosma katalogdagi QR'lar: `https://spsplast.uz/q/<kod>` → fasad konstruktori, shu mahsulot tanlangan holda.
 * 307 (vaqtinchalik): bosilgan QR o'zgarmaydi, ochadigan sahifasini esa shu yerdan istalgan vaqtda almashtirish mumkin.
 * Bu manzilni O'CHIRMANG — bosib tarqatilgan kataloglar shunga bog'liq (tests/fasadLego.test.js 4).
 */
export async function GET(_req: Request, { params }: { params: Promise<{ id: string }> }) {
  const id = (await params).id.toLowerCase();
  const query = /^[a-z0-9_-]{1,40}$/.test(id) ? `?m=${id}` : '';
  return new Response(null, { status: 307, headers: { Location: `/uz/facade-builder${query}`, 'Cache-Control': 'public, max-age=300', 'X-Robots-Tag': 'noindex' } });
}
