const { test, after } = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');

const ROOT = path.join(__dirname, '..');
const read = (f) => fs.readFileSync(path.join(ROOT, f), 'utf8');
const LANGS = ['uz', 'ru', 'en'];

/** Bosh sahifa v3 (2026-12-26): "qolip → natija" sahnasi, FAQ va AI/GEO belgilar. */
let helper;
const load = async (rel) => {
  helper ??= await import(path.join(ROOT, 'tests/helpers/load-alias.mjs'));
  return helper.loadAliased(`src/${rel}`);
};
after(() => helper?.cleanupTmp());

test('1. Bosh sahifadagi har bir rasm diskda bor va sahna modellarida qolip ham, natija ham bor', async () => {
  const { getModelBySlug } = await load('lib/catalog2027.ts');
  const page = read('src/app/[lang]/page.tsx');
  for (const [, src] of page.matchAll(/'(\/(?:catalog|images|3d)\/[^']+\.(?:webp|jpg))'/g)) {
    assert.ok(fs.existsSync(path.join(ROOT, 'public', src)), `rasm yo'q: ${src}`);
  }
  const stage = page.match(/const STAGE[\s\S]*?\n\];/)[0];
  for (const [, slug] of stage.matchAll(/slug: '([^']+)'/g)) {
    const m = getModelBySlug(slug);
    assert.ok(m?.images.scene && m.images.molds.A, `sahnada qolip yoki natija yo'q: ${slug}`);
    assert.ok(!/-3d\.webp$/.test(m.images.scene), `sahnada render: ${slug}`);
  }
});

test('2. Kalkulyator modellari hisob beradi (qolip soni va vazni)', async () => {
  const { getModelBySlug, calcMolds, calcWeight } = await load('lib/catalog2027.ts');
  const list = read('src/app/[lang]/page.tsx').match(/const CALC_MODELS = \[([^\]]+)\]/)[1];
  for (const [, slug] of list.matchAll(/'([^']+)'/g)) {
    const m = getModelBySlug(slug);
    assert.ok(m, `model yo'q: ${slug}`);
    assert.ok(calcMolds(m, 100) > 0 && calcWeight(m, 100) > 0, `hisob chiqmaydi: ${slug}`);
  }
});

test('3. FAQ: uch tilda bir xil son, asosiy so\'rovlar bor, narx yo\'q', async () => {
  const { getPages } = await load('lib/pages.ts');
  const keys = { uz: ['bruschatka', 'termopanel', 'termodekor', 'fasad'], ru: ['брусчат', 'термопанел', 'термодекор', 'фасад'], en: ['paving', 'thermal panel', 'facade'] };
  for (const lang of LANGS) {
    const { faq } = getPages(lang).home.v3;
    assert.strictEqual(faq.length, 7, lang);
    const text = JSON.stringify(faq).toLowerCase();
    for (const k of keys[lang]) assert.ok(text.includes(k), `${lang}: FAQ'da "${k}" yo'q`);
    assert.ok(!/so[‘']m|₽|\$\s?\d|\d\s?usd/i.test(text), `${lang}: narx`);
  }
  assert.match(read('src/app/[lang]/page.tsx'), /jsonLdFaq\(v\.faq\)/);
});

test('4. Organization JSON-LD: 10 davlat = O\'zbekiston + EXPORT_COUNTRIES', async () => {
  const { jsonLdOrganization, AREA_SERVED } = await load('lib/seo.ts');
  const { EXPORT_COUNTRIES } = await load('lib/seoPages.ts');
  assert.strictEqual(AREA_SERVED.length, EXPORT_COUNTRIES.length + 1);
  for (const lang of LANGS) {
    const org = jsonLdOrganization(lang, 'x');
    assert.strictEqual(org.areaServed.length, AREA_SERVED.length);
    assert.ok(org.alternateName.includes('Stone Profy Servise') && org.knowsAbout.length >= 5);
  }
});

test('5. Eksport formasi: davlatlar va telefon kodlari bir xil tartibda, Afg\'oniston raqami o\'tadi', async () => {
  const { getPages } = await load('lib/pages.ts');
  const { isValidIntlPhone } = await load('lib/phone.ts');
  const dials = read('src/components/partners2027/PartnersForm.tsx').match(/COUNTRY_DIALS[^=]*= \[([^\]]+)\]/)[1].split(',').length;
  for (const lang of LANGS) assert.strictEqual(getPages(lang).partners.countries.length, dials, lang);
  assert.ok(isValidIntlPhone('+93 70 123 4567'));
  assert.ok(isValidIntlPhone('070 123 4567', '+93'));
  assert.ok(!isValidIntlPhone('+93 70 123'));
});

test('6. /llms.txt lug\'atdan yig\'iladi va statik', () => {
  const src = read('src/app/llms.txt/route.ts');
  assert.match(src, /force-static/);
  assert.match(src, /CONTACTS_2027/);
  assert.ok(!/\+998/.test(src), 'telefon qattiq yozilgan');
});
