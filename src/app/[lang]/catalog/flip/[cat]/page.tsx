import { notFound } from 'next/navigation';
import { isValidLocale, locales, type Locale } from '@/lib/i18n';
import { getUi } from '@/lib/ui';
import { pageMetadata } from '@/lib/seo';
import { CATALOG_PDFS, catalogBySlug, catalogCover, catalogFile, flipHref } from '@/lib/catalogPdf';
import { CONTACTS_2027 } from '@/lib/contacts2027';
import { FlipBook } from '@/components/flip2027/FlipBook';

export const dynamicParams = false;

export function generateStaticParams() {
  return locales.flatMap((lang) => CATALOG_PDFS.map((c) => ({ lang, cat: c.slug })));
}

export async function generateMetadata({ params }: { params: Promise<{ lang: string; cat: string }> }) {
  const { lang, cat } = await params;
  const c = catalogBySlug(cat);
  if (!isValidLocale(lang) || !c) return {};
  const t = getUi(lang as Locale).flip;
  return pageMetadata({ lang: lang as Locale, path: `/catalog/flip/${c.slug}`, title: t.names[c.key], description: t.lead, image: catalogCover(c, lang as Locale), noindex: true });
}

/** Bitta katalog, bitta til — mijozga yuboriladigan sahifa (2026-12-26, egasi: «har bittasining o'z linki»). Qisqasi: `/k/{slug}-{lang}`. */
export default async function CatalogFlipPage({ params }: { params: Promise<{ lang: string; cat: string }> }) {
  const { lang: langParam, cat } = await params;
  const c = catalogBySlug(cat);
  if (!isValidLocale(langParam) || !c) notFound();
  const lang = langParam as Locale;
  const ui = getUi(lang);
  const t = ui.flip;
  const name = t.names[c.key];
  const wa = `${CONTACTS_2027.whatsappUrl}?text=${encodeURIComponent(t.waText.replace('{name}', name))}`;
  return (
    <section className="sec flip-sec">
      <div className="wrap">
        <h1 className="h1">{name}</h1>
        <p className="lead muted">{t.leadOne}</p>
        <div className="flip__cta">
          <a className="sps-btn sps-btn--primary" href={wa} target="_blank" rel="noopener noreferrer">WhatsApp</a>
          <a className="sps-btn sps-btn--outline" href={`/${lang}${c.models}`}>{t.models}</a>
        </div>
        <FlipBook cats={[{ key: c.key, file: catalogFile(c, lang), label: name }]} initial={c.key} aliases={{}} t={t} />
        <nav className="flip__others" aria-label={t.others}>
          <span className="muted">{t.others}:</span>
          {CATALOG_PDFS.filter((x) => x.key !== c.key).map((x) => (
            <a key={x.key} href={flipHref(lang, x.key)}>{t.tabs[x.key]}</a>
          ))}
        </nav>
      </div>
    </section>
  );
}
