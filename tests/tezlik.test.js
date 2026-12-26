const { test } = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');

const read = (f) => fs.readFileSync(path.join(__dirname, '..', f), 'utf8');

test('1. warmUrls: brauzer srcset + sizes bo\'yicha tanlaydigan o\'lchamlarning o\'zi', async () => {
  const { sizesToPx, warmUrls } = await import('../src/lib/imageSizes.ts');
  assert.strictEqual(sizesToPx('(max-width: 760px) 80vw, 560px', 390), 312);
  assert.strictEqual(sizesToPx('(max-width: 760px) 80vw, 560px', 1440), 560);
  const u = (w) => `/_next/image?url=%2Fa.webp&amp;w=${w}&amp;q=90`;
  const html = `<img sizes="(max-width: 760px) 80vw, 560px" srcSet="${[640, 750, 1080, 1200, 1920].map((w) => `${u(w)} ${w}w`).join(', ')}" src="x"/>`;
  // 312×3=936→1080 · 329,6×2,625=865→1080 · 560→640 · 1120→1200
  assert.deepStrictEqual(warmUrls(html).map((x) => Number(x.match(/w=(\d+)/)[1])), [1080, 640, 1200]);
  assert.ok(warmUrls(html).every((x) => !x.includes('&amp;')));
  assert.deepStrictEqual(warmUrls('<img src="/logo.webp" srcset="https://begona.uz/x.png 1x">'), []);
});

test('2. Rasm keshi server bilan birga isiydi: build va CI\'da emas, so\'rovlarni to\'xtatmaydi', () => {
  const src = read('src/instrumentation.ts');
  for (const x of ['NEXT_RUNTIME', 'phase-production-build', 'process.env.CI', "IMAGE_WARMUP === '0'", 'void startImageWarmup()']) assert.ok(src.includes(x), x);
});

test('3. Keyingi sahifa faqat prefetch qilinadi (prerender tashrifni ikki marta sanardi)', () => {
  const src = read('src/components/site/SpeculationRules.tsx');
  assert.match(src, /prefetch: \[/);
  assert.ok(!/prerender: \[/.test(src));
  assert.match(read('src/app/[lang]/layout.tsx'), /<SpeculationRules \/>/);
});

test('4. GA4 va Metrika kutubxonasi sahifa yuklangach keladi, navbat esa darhol ochiq', () => {
  const src = read('src/components/analytics/AnalyticsScripts.tsx');
  assert.match(src, /gtag\/js\?id=\$\{GA_ID\}`\}\s*strategy="lazyOnload"/);
  assert.match(src, /id="ga4-init" strategy="afterInteractive"/);
  assert.match(src, /addEventListener\('load',idle\)/);
});

test('5. Bosh sahifa polkasi: yashirin tab kartochkalari HTML\'ga chizilmaydi', () => {
  assert.match(read('src/components/home/HomeTabs.tsx'), /seen\.includes\(k\)/);
});
