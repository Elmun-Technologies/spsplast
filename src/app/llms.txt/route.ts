import { SECTION_SLUGS, getActiveSections, sectionLabel } from '@/lib/catalog2027';
import { CONTACTS_2027 } from '@/lib/contacts2027';
import { getPages } from '@/lib/pages';
import { getSitePages } from '@/lib/pagesServer';
import { SITE_URL } from '@/lib/seo';
import { EXPORT_COUNTRIES } from '@/lib/seoPages';
import { siteStats } from '@/lib/siteContent';
import { getUi } from '@/lib/ui';

/**
 * `/llms.txt` — AI yordamchilari uchun sayt xulosasi (llmstxt.org shakli): kim, nima ishlab chiqaradi,
 * qayerga yetkazadi, asosiy sahifalar va savol-javob. Hammasi lug'at/sozlamalardan yig'iladi — sahifadagi
 * matn bilan bir xil, qo'lda yoziladigan ikkinchi nusxa yo'q. Narx yozilmaydi (biznes qoidasi).
 */
export const dynamic = 'force-static';

export function GET() {
  const s = siteStats('en');
  const en = getPages('en').home.v3;
  const ru = getPages('ru').home.v3;
  const geo = getSitePages('en').seo.geo.countries;
  const link = (path: string) => `${SITE_URL}${path}`;
  const mold = (lang: 'uz' | 'ru' | 'en', sec: string) => getUi(lang).seo.sectionMolds[sec] || sectionLabel(sec, lang);

  const body = [
    '# SPS Plast',
    '',
    `> ${getUi('en').footer.about} Also known as SPS / Stone Profy Servise. Завод пластиковых форм в Ташкенте. Toshkentdagi plastik qolip zavodi.`,
    '',
    '## Facts',
    '',
    `- Manufacturer (own factory in Tashkent, Uzbekistan), ${s.years} years of experience, capacity ${s.capacity} m² a month, ${s.objects} projects.`,
    `- Address: ${CONTACTS_2027.address.en}. Phone / WhatsApp: ${CONTACTS_2027.mainPhone}. Telegram: ${CONTACTS_2027.telegramHandle}.`,
    `- Export to ${s.countries} countries: ${s.countryList}.`,
    '- Prices are not published: the customer leaves a request and a manager calculates mold count, weight and price.',
    '- Languages: Uzbek (/uz), Russian (/ru), English (/en).',
    '',
    '## Mold catalog',
    '',
    ...getActiveSections().map(
      (sec) => `- [${mold('en', sec)}](${link(`/en/catalog/${SECTION_SLUGS[sec]}`)}): ${mold('ru', sec)}; ${mold('uz', sec)}`,
    ),
    `- [Ready concrete products](${link('/en/ready')}): ${en.dirs.ready.text}`,
    `- [3D facade builder](${link('/en/facade-builder')})`,
    '',
    '## Delivery by country',
    '',
    ...EXPORT_COUNTRIES.map((c) => `- [${geo[c.key].name}](${link(`/ru/export/${c.key}`)})`),
    '',
    '## Company',
    '',
    `- [Production and export](${link('/en/production')})`,
    `- [Wholesale and partners](${link('/en/partners')})`,
    `- [Contact](${link('/en/contact')})`,
    '',
    '## Questions and answers',
    '',
    ...en.faq.flatMap((f) => [`### ${f.q}`, '', f.a, '']),
    '## Вопросы и ответы',
    '',
    ...ru.faq.flatMap((f) => [`### ${f.q}`, '', f.a, '']),
  ].join('\n');

  return new Response(body, {
    headers: { 'content-type': 'text/plain; charset=utf-8', 'cache-control': 'public, max-age=3600' },
  });
}
