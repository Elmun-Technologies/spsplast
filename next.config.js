/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  compress: true,
  poweredByHeader: false,
  /**
   * Barcha rasmlar repozitoriy ichida (`public/`) — S3/R2 yoki tashqi CDN
   * ishlatilmaydi, shuning uchun `remotePatterns` umuman yo'q: ochiq rasm
   * proksisi bo'lib qolish xavfi ham yo'qoladi.
   */
  images: {
    formats: ['image/avif', 'image/webp'],
    // 1 soat (2026-11-14): katalog rasmlari nomi o'zgarmay almashadi (tirik surat render/studiya
    // o'rniga, yangi bosma katalog sahnasi). 30 kunlik TTL'da yangi surat brauzerda va CDN'da bir
    // oygacha ko'rinmasdi. ETag bor — muddat o'tgach brauzer arzon 304 bilan tekshiradi.
    minimumCacheTTL: 60 * 60,
    // 2560 (2026-11-29): model sahifasi sahnasi kvadrat oynada `cover` — 2x ekranda 2048 dan keng rasm kerak bo'ladi.
    deviceSizes: [640, 750, 828, 1080, 1200, 1920, 2048, 2560],
    // 90 — model sahifasining asosiy rasmi (naqsh tiniq ko'rinsin); qolganlari 75.
    qualities: [75, 90],
  },
  experimental: {
    // Admin: mahsulot rasmlari server action orqali yuklanadi (15 MB gacha, src/server/media.ts).
    serverActions: { bodySizeLimit: '16mb' },
    optimizePackageImports: ['lucide-react'],
  },
  async headers() {
    // Clickjacking himoyasi productionda saqlanadi. `next dev` esa ko'pincha
    // preview iframe ichida ochiladi — u yerda DENY sahifani bloklab qo'yadi.
    const frameHeaders =
      process.env.NODE_ENV === 'development' ? [] : [{ key: 'X-Frame-Options', value: 'DENY' }];

    /**
     * Umumiy sayt CSP (audit 2026-11-02, 3-bosqich: xavfsizlik). Sahifalar statik
     * prerender bo'lgani uchun (dynamicParams=false) so'rov bo'yicha nonce qo'yib
     * bo'lmaydi — shuning uchun `script-src`/`style-src`da `'unsafe-inline'` bor
     * (Next'ning o'zi qo'shadigan gidratatsiya skriptlari + React inline `style={{}}`
     * atributlari uchun). Shunga qaramay bu bo'sh qoida emas: `object-src`, `base-uri`,
     * `form-action` va `frame-ancestors` haqiqiy xavf (plugin orqali kod, `<base>`
     * ilib qo'yish, formani begona manzilga yuborish, clickjacking) ni to'xtatadi, va
     * `script-src`/`connect-src`/`img-src` faqat haqiqatda ishlatiladigan analitika
     * host'lari bilan cheklangan — begona domenlarga so'rov/skript ketolmaydi. Admin
     * (`/admin`) uchun `src/middleware.ts` bu qoidani O'Z (nonce bilan, `'unsafe-inline'`siz)
     * qattiqroq CSP'si bilan ALMASHTIRADI — tekshirildi: `/admin` javobida faqat bitta
     * `Content-Security-Policy` sarlavhasi (middleware'niki) boradi, shu yerdagisi emas;
     * shuning uchun admin xavfsizligi bu yerdagi qoidaga tayanmaydi, o'zi yetarli bo'lishi
     * kerak. `next dev`da butunlay o'chirilgan: HMR websocket va devtools buzilmasin.
     */
    const ANALYTICS_HOSTS = [
      'https://www.googletagmanager.com',
      'https://www.google-analytics.com',
      'https://analytics.google.com',
      'https://region1.google-analytics.com',
      'https://mc.yandex.ru',
      'https://mc.yandex.com', // Metrika tashrif ma'lumotini O'zbekistondan shu manzilga ham yuboradi (2026-12-25 da bloklanayotgan edi)
      'https://connect.facebook.net',
      'https://www.facebook.com',
      'https://analytics.tiktok.com',
    ];
    const cspHeaders =
      process.env.NODE_ENV === 'development'
        ? []
        : [
            {
              key: 'Content-Security-Policy',
              value: [
                "default-src 'self'",
                `script-src 'self' 'unsafe-inline' ${ANALYTICS_HOSTS.join(' ')}`,
                "style-src 'self' 'unsafe-inline'",
                // `blob:` — 3D ko'ruvchi (model-viewer/three.js GLTFLoader) GLB ichidagi
                // teksturalarni blob URL orqali o'qiydi; bo'lmasa relyef teksturasiz chiqadi.
                `img-src 'self' data: blob: ${ANALYTICS_HOSTS.join(' ')}`,
                "font-src 'self'",
                // api.elevenlabs.io — AI yordamchi (matn va ovoz, WebSocket). Boshqa hech narsa u yerdan yuklanmaydi:
                // ovoz worklet'lari public/vendor/elevenlabs da turadi.
                `connect-src 'self' blob: https://api.elevenlabs.io wss://api.elevenlabs.io wss://mc.yandex.ru wss://mc.yandex.com ${ANALYTICS_HOSTS.join(' ')}`,
                // YouTube/Vimeo (audit 2026-11-02, 3-bosqich: zavod videosi) — faqat embed
                // iframe uchun, admin'dagi havoladan ID ajratib olingach (src/lib/video2027.ts).
                // mc.yandex — Metrikaning xizmat iframe'i (WebSocket'i yuqorida, connect-src da).
                "frame-src 'self' https://mc.yandex.ru https://mc.yandex.com https://www.googletagmanager.com https://www.youtube.com https://player.vimeo.com",
                "object-src 'none'",
                "base-uri 'self'",
                "form-action 'self'",
                "frame-ancestors 'none'",
              ].join('; '),
            },
          ];

    return [
      {
        source: '/(.*)',
        headers: [
          { key: 'X-Content-Type-Options', value: 'nosniff' },
          ...frameHeaders,
          ...cspHeaders,
          { key: 'X-XSS-Protection', value: '1; mode=block' },
          { key: 'Referrer-Policy', value: 'strict-origin-when-cross-origin' },
          { key: 'Permissions-Policy', value: 'camera=(), microphone=(self), geolocation=(), payment=()' },
          { key: 'Strict-Transport-Security', value: 'max-age=63072000; includeSubDomains; preload' },
          { key: 'X-DNS-Prefetch-Control', value: 'on' },
        ],
      },
      {
        source: '/icons/(.*)',
        headers: [{ key: 'Cache-Control', value: 'public, max-age=31536000, immutable' }],
      },
      {
        // Self-hosted Onest woff2 fayllari deploy'siz o'zgarmaydi.
        source: '/fonts/(.*)',
        headers: [{ key: 'Cache-Control', value: 'public, max-age=31536000, immutable' }],
      },
      {
        // Katalog suratlari statik va og'ir: brauzer/CDN qayta ishlataversin.
        source: '/catalog/(.*)',
        // Qisqa max-age + uzun stale-while-revalidate: tez ochiladi, almashtirilgan surat ~1 soatda ko'rinadi.
        headers: [{ key: 'Cache-Control', value: 'public, max-age=3600, stale-while-revalidate=604800' }],
      },
      {
        // PDF kataloglar (35–95 MB) siqilmasin: Traefik `compress` ularni yo'l-yo'lakay gzip/br qilardi —
        // foyda ~3%, lekin javobda Content-Length yo'qoladi va pdf.js Range bilan bo'laklab yuklay olmaydi:
        // varaqlagich birinchi betni ko'rsatish uchun butun faylni kutardi (95 MB). `Content-Encoding`
        // sarlavhasi qo'yilgan javobni Traefik siqmaydi, `identity` = «siqilmagan».
        source: '/catalog/pdf/(.*)',
        headers: [{ key: 'Content-Encoding', value: 'identity' }],
      },
      {
        source: '/images/(.*)',
        headers: [{ key: 'Cache-Control', value: 'public, max-age=604800, stale-while-revalidate=604800' }],
      },
      {
        // 3D modellar (GLB) va rasmlar statik: uzoq keshlanadi.
        source: '/3d/:path*',
        headers: [{ key: 'Cache-Control', value: 'public, max-age=604800, stale-while-revalidate=604800' }],
      },
      {
        // 3D sahifalarning HTML'i tez-tez yangilanadi (fon, tab) — 7 kun keshlanmasin: har safar tekshiriladi.
        // GLB/rasm/hashli bundle (/3d/assets/tering-<hash>.js) yuqoridagi uzoq keshda qoladi.
        source: '/3d/:id/index.html',
        headers: [{ key: 'Cache-Control', value: 'public, max-age=0, must-revalidate' }],
      },
      {
        source: '/3d',
        headers: [{ key: 'Cache-Control', value: 'public, max-age=0, must-revalidate' }],
      },
      {
        source: '/sw.js',
        headers: [{ key: 'Cache-Control', value: 'public, max-age=0, must-revalidate' }],
      },
    ];
  },
  /**
   * Migratsiya (HANDOFF 7): eski URL'lar → yangi marshrutlar, 301.
   *
   * Ro'yxat `scripts/redirects-2027.json` da (generator:
   * `scripts/extract/build_redirects_2027.py`). U eski `src/data/catalog.json`
   * (192 mahsulot, 3 kategoriya) va yangi `data/models-2027.json` ni
   * solishtirib, nom mos kelsa aniq model sahifasiga, kelmasa bo'lim/katalogga
   * yo'naltiradi. 2017-yilgi CMS manzillari ham shu yerda.
   */
  async redirects() {
    const migration = require('./scripts/redirects-2027.json').redirects;
    /**
     * Admin → SEO → "Yo'naltirishlar" (`redirects` jadvali). Build boshida
     * `scripts/export-snapshot.mjs` yozadi; git'da `[]`. Migratsiya xaritasidan
     * oldin turadi — admin eski qoidani ustidan yozishi mumkin.
     */
    let fromAdmin = [];
    try {
      fromAdmin = require('./src/data/redirects.generated.json');
    } catch {
      fromAdmin = [];
    }

    /**
     * Kanonik host — `spsplast.uz` (qaror 2026-11-17: rasmiy domen; avval `spsplast.com`, docs/SEO-2028-RU.md 0-bo'lim). Bir xil
     * kontent bir nechta hostda ochilsa duplikat hisoblanadi va canonical
     * signal kuchsizlanadi, shuning uchun `www` va eski `sps.uz` domeni yo'lni
     * saqlagan holda 301 bilan shu yerga keladi (eski `spsplast.com` ham): eski havolalar (va ularning
     * vazni) yo'qolmaydi, eski CMS manzillari esa keyingi qadamda migratsiya
     * xaritasidan o'tadi.
     */
    const CANONICAL_ORIGIN = 'https://spsplast.uz';
    const LEGACY_HOSTS = ['www.spsplast.uz', 'spsplast.com', 'www.spsplast.com', 'sps.uz', 'www.sps.uz'];
    // Next `has.value` ni `^value$` qilib RegExp ga aylantiradi: alternativalar
    // guruhda bo'lmasa `^a|b|c$` bo'lib, `^`/`$` faqat chetdagilarga tegadi.
    const legacyHostPattern = `(?:${LEGACY_HOSTS.map((h) => h.replace(/\./g, '\\.')).join('|')})`;
    const canonicalHost = {
      source: '/:path*',
      has: [{ type: 'host', value: legacyHostPattern }],
      destination: `${CANONICAL_ORIGIN}/:path*`,
      statusCode: 301,
    };

    return [canonicalHost, ...fromAdmin, ...migration];
  },
  async rewrites() {
    return [
      { source: '/sitemap.xml', destination: '/sitemap' },
      // 3D-katalog (QR sahifalar): public/3d/<id>/index.html papka manzilida ochilsin.
      { source: '/3d', destination: '/3d/index.html' },
      { source: '/3d/:id', destination: '/3d/:id/index.html' },
    ];
  },
};

module.exports = nextConfig;
