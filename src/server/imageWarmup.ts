import { warmUrls } from '../lib/imageSizes.ts';

/**
 * Rasmlarni oldindan tayyorlash. `next/image` har rasmni BIRINCHI so'ralganda AVIF'ga o'giradi, kesh esa
 * konteyner ichida — har deploy'dan keyin bo'sh: birinchi mehmon har rasmni soniyalab kutardi. Endi server
 * ishga tushishi bilan o'zi asosiy sahifalarni aylanib chiqadi. Bittadan va orada dam olib: mehmonlarga ham CPU qolsin.
 * O'chirish: `IMAGE_WARMUP=0`. CI'da ishlamaydi (o'lchovlarni buzmasin).
 */
const PAGES = ['/ru', '/uz', '/ru/catalog', '/ru/ready'];
const SITEMAP_PAGES = /^\/ru\/(?:catalog|ready)\/[^/]+(?:\/[^/]+)?$/;

const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));

async function waitForServer(base: string): Promise<boolean> {
  for (let i = 0; i < 60; i += 1) {
    try {
      const r = await fetch(`${base}/robots.txt`, { cache: 'no-store' });
      await r.arrayBuffer();
      return true;
    } catch {
      await sleep(500);
    }
  }
  return false;
}

export async function warmImages(base: string): Promise<{ images: number; failed: number; ms: number }> {
  const started = Date.now();
  const done = new Set<string>();
  let failed = 0;

  const warmPage = async (path: string, eagerOnly: boolean, rest: boolean) => {
    const page = await fetch(base + path, { cache: 'no-store' });
    const html = await page.text();
    if (!page.ok) return;
    for (const url of warmUrls(html, eagerOnly)) {
      if (done.has(url)) continue;
      done.add(url);
      const t = Date.now();
      try {
        const r = await fetch(base + url, { headers: { accept: 'image/avif,image/webp' }, cache: 'no-store' });
        await r.arrayBuffer();
        if (!r.ok) failed += 1;
      } catch {
        failed += 1;
      }
      // Dam olish: band vaqti ko'pi bilan ~2/3. Tayyor rasm (bir necha ms) uchun deyarli kutilmaydi.
      if (rest) await sleep(Math.min(400, (Date.now() - t) / 2));
    }
  };

  const safe = (path: string, eagerOnly = false, rest = true) => warmPage(path, eagerOnly, rest).catch(() => undefined);
  // Eng ko'p ochiladigan sahifalar — to'xtovsiz.
  for (const path of PAGES) await safe(path, false, false);

  // Bo'limlar to'liq, keyin model sahifalari — faqat birinchi ekran (hammasi ~4000 fayl: har deploy'ga og'irlik qiladi).
  const xml = await fetch(`${base}/sitemap.xml`, { cache: 'no-store' }).then((r) => r.text()).catch(() => '');
  const paths = [...xml.matchAll(/<loc>([^<]+)<\/loc>/g)]
    .map((m) => new URL(m[1]).pathname)
    .filter((p) => SITEMAP_PAGES.test(p))
    .sort((a, b) => a.split('/').length - b.split('/').length);
  for (const path of paths) await safe(path, path.split('/').length > 4);

  return { images: done.size, failed, ms: Date.now() - started };
}

export async function startImageWarmup(): Promise<void> {
  const base = `http://127.0.0.1:${process.env.PORT || 3000}`;
  if (!(await waitForServer(base))) return;
  const r = await warmImages(base);
  console.log(`[rasm-kesh] ${r.images} ta rasm tayyor, ${r.failed} ta xato, ${Math.round(r.ms / 1000)} s`);
}
