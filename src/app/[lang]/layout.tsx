import React from 'react';
import { notFound } from 'next/navigation';
import { SiteHeader } from '@/components/site/SiteHeader';
import { SiteFooter } from '@/components/site/SiteFooter';
import { CompareBar } from '@/components/catalog2027/CompareBar';
import { SWCleanup } from '@/components/layout/SWCleanup';
import { HtmlLangSync } from '@/components/layout/HtmlLangSync';
import { VisitTracker } from '@/components/analytics/VisitTracker';
import { SpeculationRules } from '@/components/site/SpeculationRules';
import { MotionLayer } from '@/components/site/MotionLayer';
import { UiProvider } from '@/components/site/UiProvider';
import { ZoomLayer } from '@/components/site/ZoomLayer';
import { isValidLocale, locales, type Locale } from '@/lib/i18n';
import { getUi } from '@/lib/ui';
import { JsonLd } from '@/components/site/JsonLd';
import { jsonLdOrganization, jsonLdWebSite } from '@/lib/seo';
import { aggregateRating, getTestimonials } from '@/lib/testimonials2027';

/**
 * Til to'plami yopiq (uz/ru/en) — router build paytida bilishi uchun
 * enumerate qilamiz: barcha /[lang]/... sahifalari statik prerender bo'ladi.
 */
export function generateStaticParams() {
  return locales.map((lang) => ({ lang }));
}

export const dynamicParams = false;

export default async function LangLayout({
  children,
  params,
}: {
  children: React.ReactNode;
  params: Promise<{ lang: string }>;
}) {
  const { lang: langParam } = await params;

  if (!isValidLocale(langParam)) notFound();
  const lang = langParam as Locale;
  const t = getUi(lang);

  return (
    <UiProvider value={{ catalog: t.catalog, alt: t.alt, a11y: t.a11y, header: t.header, models: t.models }}>
      <HtmlLangSync lang={lang} />
      <a href="#main-content" className="skip-link">
        {t.a11y.skip}
      </a>
      {/* Eski PWA service worker'larni o'chirish (qaytgan foydalanuvchilar uchun) */}
      <SWCleanup />
      <VisitTracker />
      <MotionLayer />
      {/* Sayt darajasidagi strukturaviy ma'lumot (HANDOFF 7) — sahifa tilida (audit 2026-11-02). */}
      <JsonLd data={[jsonLdOrganization(lang, t.footer.about, aggregateRating(getTestimonials()) ?? undefined), jsonLdWebSite()]} />
      <SiteHeader lang={lang} />
      <main id="main-content">{children}</main>
      <CompareBar lang={lang} />
      <SiteFooter lang={lang} />
      <ZoomLayer />
      <SpeculationRules />
    </UiProvider>
  );
}
