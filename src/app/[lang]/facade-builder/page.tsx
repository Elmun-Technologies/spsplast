import { notFound } from 'next/navigation';
import { isValidLocale, locales, type Locale } from '@/lib/i18n';
import { getUi } from '@/lib/ui';
import { JsonLd } from '@/components/site/JsonLd';
import { jsonLdBreadcrumb, pageMetadata } from '@/lib/seo';
import { FacadeBuilder } from '@/components/lego/FacadeBuilder';
import { pieceLinks } from '@/components/lego/links';
import { TEXT } from '@/components/lego/text';

export function generateStaticParams() {
  return locales.map((lang) => ({ lang }));
}

export async function generateMetadata({ params }: { params: Promise<{ lang: string }> }) {
  const { lang } = await params;
  const locale = isValidLocale(lang) ? (lang as Locale) : 'uz';
  return pageMetadata({ lang: locale, path: '/facade-builder', title: TEXT[locale].seoTitle, description: TEXT[locale].desc, image: '/images/site/fasad-konstruktor.webp' });
}

/** Fasad konstruktori ("Lego"): SPS qoliplaridan quyilgan mahsulotlarni 3D uy devoriga terish. Katalogdagi QR'lar shu yerga ochiladi (`/q/<kod>`). */
export default async function FacadeBuilderPage({ params }: { params: Promise<{ lang: string }> }) {
  const { lang: langParam } = await params;
  if (!isValidLocale(langParam)) notFound();
  const lang = langParam as Locale;
  const t = TEXT[lang];
  return (
    <>
      <JsonLd data={jsonLdBreadcrumb(lang, [{ name: 'SPS', path: '' }, { name: getUi(lang).header.catalog, path: '/catalog' }, { name: t.title, path: '/facade-builder' }])} />
      <div className="wrap lg-page">
        <nav aria-label="breadcrumb">
          <ol className="crumbs">
            <li><a href={`/${lang}/catalog`}>{getUi(lang).header.catalog}</a></li>
            <li aria-current="page">{t.title}</li>
          </ol>
        </nav>
        <h1 className="h1">{t.title}</h1>
        <p className="lead muted">{t.lead}</p>
        <FacadeBuilder lang={lang} links={pieceLinks(lang)} />
      </div>
    </>
  );
}
