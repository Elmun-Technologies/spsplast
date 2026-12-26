/**
 * `next/image` HTML'idan haqiqiy ekranlar so'raydigan rasm manzillarini ajratadi (server/imageWarmup.ts uchun).
 * Brauzerning `srcset` + `sizes` tanlovi bilan bir xil: kenglik × DPR dan kichik bo'lmagan birinchi nomzod.
 */

/** Ko'p uchraydigan ekranlar: iPhone, Android, oddiy va retina kompyuter. */
export const WARM_SCREENS = [
  { width: 390, dpr: 3 },
  { width: 412, dpr: 2.625 },
  { width: 1440, dpr: 1 },
  { width: 1440, dpr: 2 },
] as const;

/** `sizes` atributi → shu ekrandagi eni (px). Bizda faqat `(max-width: Npx) Xvw|Ypx, …` ko'rinishi bor. */
export function sizesToPx(sizes: string, viewport: number): number {
  for (const part of sizes.split(',')) {
    const m = part.trim().match(/^(?:\(max-width:\s*(\d+)px\)\s*)?([\d.]+)(vw|px)$/);
    if (!m) continue;
    if (m[1] && viewport > Number(m[1])) continue;
    return m[3] === 'vw' ? (Number(m[2]) * viewport) / 100 : Number(m[2]);
  }
  return viewport;
}

/**
 * HTML'dagi `/_next/image` rasmlaridan yuqoridagi ekranlarga kerakli manzillar (takrorsiz, tartib saqlanadi).
 * `eagerOnly` — faqat birinchi ekrandagilar (`loading="lazy"` siz).
 */
export function warmUrls(html: string, eagerOnly = false): string[] {
  const out = new Set<string>();
  for (const [tag] of html.matchAll(/<img\b[^>]*>/g)) {
    if (eagerOnly && /\bloading="lazy"/.test(tag)) continue;
    const srcset = tag.match(/\bsrcset="([^"]+)"/i)?.[1];
    if (!srcset) continue;
    const list = srcset
      .replace(/&amp;/g, '&')
      .split(', ')
      .map((x) => x.trim().split(' '))
      .filter(([url]) => url.startsWith('/_next/image?'));
    const sizes = tag.match(/\bsizes="([^"]+)"/i)?.[1];
    if (!sizes || !list.every(([, d]) => d?.endsWith('w'))) {
      list.forEach(([url]) => out.add(url));
      continue;
    }
    for (const s of WARM_SCREENS) {
      const need = sizesToPx(sizes, s.width) * s.dpr;
      const hit = list.find(([, d]) => parseInt(d, 10) >= need) ?? list[list.length - 1];
      if (hit) out.add(hit[0]);
    }
  }
  return [...out];
}
