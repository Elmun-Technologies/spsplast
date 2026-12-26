import type { Metadata } from 'next';
import type { Locale } from '@/lib/i18n';
import { locales } from '@/lib/i18n';
import { CONTACTS_2027 } from '@/lib/contacts2027';
import { seoOverride } from '@/lib/seoOverrides';

/**
 * SEO qatlami — redesign 2027 (HANDOFF 7): uz/ru/en, hreflang + x-default,
 * canonical, OpenGraph va JSON-LD (Organization, WebSite, BreadcrumbList,
 * Product, FAQPage, LocalBusiness).
 *
 * Eski versiya faqat uz/ru ni bilardi va `alternatePaths` ni mahsulot/kategoriya
 * slug'lari uchun talab qilardi. Yangi saytda slug'lar tillar bo'yicha bir xil
 * (model slugi lotin, nom tarjimasi `name.ru`/`name.en` dan keladi), shuning
 * uchun hreflang bitta `path` dan yig'iladi.
 */

/**
 * Kanonik domen — spsplast.uz (qaror 2026-11-17: rasmiy domen). Avval `.com`
 * tanlangan edi (qaror 2026-11-01, docs/SEO-2028-RU.md 0-bo'lim: `.uz` ccTLD
 * Google'da O'zbekistonga geo-bog'lanadi); tillar hreflang bilan ajraladi.
 * Eski `spsplast.com`, `sps.uz` va `www.*` hostlari next.config.js da shu domenga 301 qilinadi.
 */
export const SITE_URL = (process.env.NEXT_PUBLIC_SITE_URL || 'https://spsplast.uz').replace(/\/$/, '');
export const SITE_NAME = 'SPS Plast';
export const DEFAULT_OG_IMAGE = '/images/og-logo.jpg';

interface PageMetadataOptions {
  lang: Locale;
  /** Til prefiksisiz manzil: bosh sahifa uchun '', katalog uchun '/catalog'. */
  path: string;
  title: string;
  description: string;
  image?: string;
  imageAlt?: string;
  type?: 'website' | 'article';
  noindex?: boolean;
  /** Til bo'yicha manzil farq qilsa (hozircha farq yo'q). */
  alternatePaths?: Partial<Record<Locale, string>>;
}

/**
 * uz/ru/en + x-default. `x-default` — "aniq uz/ru/en'ga mos kelmagan" ziyoratchi uchun
 * (audit 2026-11-02, 3.5-band): avval o'zbekchaga qarardi, lekin MDH mamlakatlari
 * (Qozog'iston, Gruziya, Armaniston …) brauzerida o'z tili bo'lgan mijoz ko'pincha
 * ruschani o'zbekchadan ko'ra yaxshiroq tushunadi — shuning uchun endi ruscha
 * (`src/middleware.ts`dagi `preferredLocale()` ham xuddi shu MDH ro'yxatini ishlatadi).
 */
export function hreflang(path: string, alternatePaths?: Partial<Record<Locale, string>>): Record<string, string> {
  const out: Record<string, string> = {};
  for (const lang of locales) out[lang] = `/${lang}${alternatePaths?.[lang] ?? path}`;
  out['x-default'] = `/ru${alternatePaths?.ru ?? path}`;
  return out;
}

/**
 * Sitemap uchun mutlaq (absolute) hreflang manzillari.
 *
 * `metadata.alternates.languages` da Next nisbiy yo'lni `metadataBase` ga qarab
 * o'zi mutlaq qiladi, sitemap XML da esa bunday o'zgartirish yo'q — nisbiy
 * `href` qolsa Google alternate'ni hisobga olmaydi. Shuning uchun bu funksiya
 * darhol `SITE_URL` bilan birlashtiradi.
 */
export function hreflangAbsolute(path: string, alternatePaths?: Partial<Record<Locale, string>>): Record<string, string> {
  return Object.fromEntries(
    Object.entries(hreflang(path, alternatePaths)).map(([key, value]) => [key, `${SITE_URL}${value}`]),
  );
}

export function pageMetadata({
  lang,
  path,
  title,
  description,
  image,
  imageAlt,
  type = 'website',
  noindex = false,
  alternatePaths,
}: PageMetadataOptions): Metadata {
  // Admin → SEO → Sahifalar: title/description almashtirilgan bo'lsa shu ishlatiladi.
  const o = seoOverride(lang, path);
  if (o?.title) title = o.title;
  if (o?.description) description = o.description;
  if (o?.noindex) noindex = true;
  const canonical = `/${lang}${path}`;
  const ogImage = image || DEFAULT_OG_IMAGE;
  const ogLocale = lang === 'uz' ? 'uz_UZ' : lang === 'ru' ? 'ru_RU' : 'en_US';

  return {
    title,
    description,
    alternates: { canonical, languages: hreflang(path, alternatePaths) },
    openGraph: {
      title,
      description,
      url: canonical,
      siteName: SITE_NAME,
      locale: ogLocale,
      type,
      images: [{ url: ogImage, alt: imageAlt || title, ...(image ? {} : { width: 1200, height: 630 }) }],
    },
    twitter: { card: 'summary_large_image', title, description, images: [ogImage] },
    ...(noindex ? { robots: { index: false, follow: true } } : {}),
  };
}

/**
 * Foydalanuvchi holatiga bog'liq sahifalar (solishtirish, zayafka ro'yxati):
 * kontent foydali, lekin indekslanmasin — aks holda "bo'sh ro'yxat" duplikat bo'ladi.
 */
export function noindexMetadata(lang: Locale, title: string): Metadata {
  return {
    title,
    robots: { index: false, follow: true },
    alternates: { canonical: `/${lang}` },
  };
}

/* --- JSON-LD (HANDOFF 7) ---------------------------------------------------- */

export type JsonLdValue = Record<string, unknown>;

/**
 * Kontakt ma'lumotlari JSON-LD da ham `contacts2027.ts` dan olinadi (yagona
 * manba) — aks holda telefon/ijtimoiy tarmoq ikki joyda yozilib, biri
 * eskirishi mumkin.
 */
const CONTACT_PHONE = CONTACTS_2027.mainPhoneRaw;
const SOCIAL_PROFILES = [CONTACTS_2027.telegramUrl, CONTACTS_2027.instagramUrl];

const ORG_ID = `${SITE_URL}/#organization`;
/** ISO kodlari: O'zbekiston + 9 eksport davlati. */
export const AREA_SERVED = ['UZ', 'RU', 'KZ', 'BY', 'KG', 'TJ', 'AZ', 'AM', 'GE', 'AF'];
const countryName = (lang: Locale, code: string) => new Intl.DisplayNames([lang], { type: 'region' }).of(code) ?? code;
/** Mavzular qidiruvdagi so'zlar bilan (AI qidiruv tizimlari kompaniyani shu mavzularga bog'laydi). */
const KNOWS_ABOUT: Record<Locale, string[]> = {
  uz: ['Bruschatka qoliplari', 'Trotuar plitkasi qoliplari', 'Fasad qoliplari', 'Termopanel qoliplari', 'Termodekor va karniz qoliplari', 'Yevrozabor qoliplari', 'Beton skameyka qoliplari'],
  ru: ['Формы для брусчатки', 'Формы для тротуарной плитки', 'Формы для фасада', 'Формы для термопанелей', 'Формы для термодекора и карнизов', 'Формы для еврозабора', 'Формы для бетонных скамеек'],
  en: ['Paving stone molds', 'Paving slab molds', 'Facade molds', 'Thermal panel molds', 'Facade decor and cornice molds', 'Concrete fence molds', 'Concrete bench molds'],
};

/** Manzil — bitta manba (`CONTACTS_2027`, admin → Kontaktlar), sahifa tilida (audit 2026-11-02:
 *  Organization va LocalBusiness'da ikki xil o'zbekcha manzil turardi). */
function postalAddress(lang: Locale): JsonLdValue {
  return {
    '@type': 'PostalAddress',
    addressLocality: lang === 'ru' ? 'Ташкент' : lang === 'en' ? 'Tashkent' : 'Toshkent',
    streetAddress: CONTACTS_2027.address[lang] || CONTACTS_2027.address.uz,
    addressCountry: 'UZ',
  };
}

/**
 * `description` — sahifa tilidagi matn (`getUi(lang).footer.about`), kod ichida yozilmaydi.
 * `rating` — faqat kamida bitta sharhga baho qo'yilgan bo'lsa beriladi (`aggregateRating`
 * ishonch dalillari, audit 2026-11-02, 3-bosqich: `src/lib/testimonials2027.ts`).
 */
export function jsonLdOrganization(
  lang: Locale = 'uz',
  description?: string,
  rating?: { ratingValue: string; reviewCount: number },
): JsonLdValue {
  return {
    '@context': 'https://schema.org',
    '@type': 'Organization',
    '@id': ORG_ID,
    name: SITE_NAME,
    // Kataloglarda (yellowpages, goldenpages) kompaniya shu nomlar bilan ham uchraydi — bitta tashkilot ekani aniq bo'lsin.
    alternateName: ['SPS', 'Stone Profy Servise', 'SPS.UZ'],
    url: SITE_URL,
    logo: `${SITE_URL}/images/brand/logo-ink.webp`,
    description: description || undefined,
    telephone: CONTACT_PHONE,
    address: postalAddress(lang),
    contactPoint: {
      '@type': 'ContactPoint',
      contactType: 'sales',
      telephone: CONTACT_PHONE,
      availableLanguage: ['uz', 'ru', 'en'],
      areaServed: AREA_SERVED,
    },
    // Zavod O'zbekistonda, eksport — EXPORT_COUNTRIES bilan bir xil davlatlar (tests/seo2027.test.js).
    areaServed: AREA_SERVED.map((code) => ({ '@type': 'Country', name: countryName(lang, code) })),
    knowsAbout: KNOWS_ABOUT[lang],
    sameAs: [...SOCIAL_PROFILES],
    aggregateRating: rating
      ? { '@type': 'AggregateRating', ratingValue: rating.ratingValue, reviewCount: rating.reviewCount, bestRating: '5', worstRating: '1' }
      : undefined,
  };
}

/** Bitta mijoz sharhi (narxsiz — HANDOFF, faqat matn/baho). `rating` bo'lmasa `reviewRating` chiqmaydi. */
export function jsonLdReview(opts: { authorName: string; reviewBody: string; rating?: number | null }): JsonLdValue {
  return {
    '@context': 'https://schema.org',
    '@type': 'Review',
    itemReviewed: { '@type': 'Organization', name: SITE_NAME },
    author: { '@type': 'Person', name: opts.authorName },
    reviewBody: opts.reviewBody,
    reviewRating:
      opts.rating != null ? { '@type': 'Rating', ratingValue: String(opts.rating), bestRating: '5', worstRating: '1' } : undefined,
  };
}

export function jsonLdWebSite(): JsonLdValue {
  return {
    '@context': 'https://schema.org',
    '@type': 'WebSite',
    name: SITE_NAME,
    url: SITE_URL,
    publisher: { '@id': ORG_ID },
    inLanguage: ['uz', 'ru', 'en'],
    potentialAction: {
      '@type': 'SearchAction',
      target: { '@type': 'EntryPoint', urlTemplate: `${SITE_URL}/uz/catalog?q={search_term_string}` },
      'query-input': 'required name=search_term_string',
    },
  };
}

export function jsonLdLocalBusiness(lang: Locale = 'uz', priceRange?: string): JsonLdValue {
  return {
    '@context': 'https://schema.org',
    '@type': 'LocalBusiness',
    name: SITE_NAME,
    image: `${SITE_URL}/images/site/factory.webp`,
    url: `${SITE_URL}/${lang}/contact`,
    telephone: CONTACT_PHONE,
    priceRange: priceRange || undefined,
    address: postalAddress(lang),
    geo: { '@type': 'GeoCoordinates', latitude: CONTACTS_2027.coords.lat, longitude: CONTACTS_2027.coords.lng },
    openingHoursSpecification: [
      {
        '@type': 'OpeningHoursSpecification',
        dayOfWeek: ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'],
        opens: '09:00',
        closes: '18:00',
      },
    ],
    sameAs: [...SOCIAL_PROFILES],
  };
}

export function jsonLdBreadcrumb(lang: Locale, items: { name: string; path: string }[]): JsonLdValue {
  return {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: items.map((item, i) => ({
      '@type': 'ListItem',
      position: i + 1,
      name: item.name,
      item: `${SITE_URL}/${lang}${item.path}`,
    })),
  };
}

/**
 * Product JSON-LD. Narx saytda yo'q (HANDOFF 1.1) — `offers` faqat
 * "so'rov bo'yicha" holatini bildiradi va `price` maydonini o'z ichiga olmaydi.
 */
export function jsonLdProduct(opts: {
  lang: Locale;
  path: string;
  name: string;
  description?: string | null;
  image?: string | null;
  sku?: string | null;
  category: string;
  /** Offer.itemOffered nomi sahifa tilida (`getUi(lang).seo.offerService`). */
  service: string;
  extra?: JsonLdValue;
}): JsonLdValue {
  return {
    '@context': 'https://schema.org',
    '@type': 'Product',
    name: opts.name,
    description: opts.description || undefined,
    sku: opts.sku || undefined,
    category: opts.category,
    image: opts.image ? [`${SITE_URL}${opts.image}`] : undefined,
    url: `${SITE_URL}/${opts.lang}${opts.path}`,
    brand: { '@type': 'Brand', name: SITE_NAME },
    manufacturer: { '@type': 'Organization', '@id': ORG_ID, name: SITE_NAME },
    offers: {
      '@type': 'Offer',
      availability: 'https://schema.org/InStock',
      priceCurrency: 'UZS',
      url: `${SITE_URL}/${opts.lang}${opts.path}`,
      // Narx oshkor etilmaydi: hisob-kitob zayafka bo'yicha.
      itemOffered: { '@type': 'Service', name: opts.service },
    },
    ...(opts.extra ?? {}),
  };
}

export function jsonLdFaq(items: { q: string; a: string }[]): JsonLdValue {
  return {
    '@context': 'https://schema.org',
    '@type': 'FAQPage',
    mainEntity: items.map((i) => ({
      '@type': 'Question',
      name: i.q,
      acceptedAnswer: { '@type': 'Answer', text: i.a },
    })),
  };
}

export function jsonLdItemList(lang: Locale, items: { name: string; path: string; image?: string | null }[]): JsonLdValue {
  return {
    '@context': 'https://schema.org',
    '@type': 'ItemList',
    itemListElement: items.map((item, i) => ({
      '@type': 'ListItem',
      position: i + 1,
      url: `${SITE_URL}/${lang}${item.path}`,
      name: item.name,
      ...(item.image ? { image: `${SITE_URL}${item.image}` } : {}),
    })),
  };
}
