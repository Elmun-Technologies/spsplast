import { notFound } from 'next/navigation';
import { modelSeoTitle } from '@/lib/seoTitles';
import {
  getMoldBySlug,
  getReadyBySlug,
  modelPath,
  getModels,
  modelImage,
  modelPerM2,
  modelThickness,
  relatedModels,
  SECTION_SLUGS,
  sectionFromSlug,
  localizedText,
  modelName,
  sectionLabel,
  hasAnyImage,
} from '@/lib/catalog2027';
import { isValidLocale, locales, type Locale } from '@/lib/i18n';
import { getUi } from '@/lib/ui';
import { getPages } from '@/lib/pages';
import { FacadeTry } from '@/components/lego/FacadePromo';
import { builderPiece } from '@/components/lego/links';
import { model3dEntry } from '@/components/model2027/model3dEntry';
import { ModelClient } from '@/components/model2027/ModelClient';
import { JsonLd } from '@/components/site/JsonLd';
import { jsonLdBreadcrumb, jsonLdFaq, jsonLdProduct, pageMetadata } from '@/lib/seo';

type Params = { lang: string; section: string; slug: string };

/** Noma'lum slug uchun qattiq 404 (soft-404 emas). */
export const dynamicParams = false;

export function generateStaticParams() {
  return locales.flatMap((lang) =>
    getModels().map((m) => ({ lang, section: SECTION_SLUGS[m.section], slug: m.slug })),
  );
}

/**
 * Bir xil bo'lim + o'lcham modellari bir xil tavsif olardi (~560 sahifa, SERP'da takror). Model nomi bosh qismga qo'shiladi;
 * tavsif nomni allaqachon o'z ichiga olsa yoki 160 belgidan oshsa — o'zgarmaydi.
 */
function modelDescription(name: string, base: string, code?: string | null): string {
  if (base.toLowerCase().includes(name.toLowerCase())) return base;
  // Kod bir xil nom/o'lchamli qoliplarni (KPL-001/007, PL-002/012/014) ajratadi.
  const full = `${name}${code ? ` (${code})` : ''} — ${base}`;
  return full.length <= 160 ? full : base;
}

export async function generateMetadata({ params }: { params: Promise<Params> }) {
  const { lang, section, slug } = await params;
  const locale = isValidLocale(lang) ? (lang as Locale) : 'uz';
  const sec = sectionFromSlug(section);
  const model = getMoldBySlug(slug);
  if (!sec || !model || model.section !== sec) return { title: 'SPS' };
  const name = modelName(model, locale);
  const subtitle = localizedText(model.subtitle, locale) || localizedText(model.note, locale);
  const size = model.tiles[0]?.size || model.molds[0]?.size;
  return pageMetadata({
    lang: locale,
    path: `/catalog/${section}/${model.slug}`,
    title: modelSeoTitle(model, locale),
    // Qisqa tavsif ("Termopanel") SERP uchun yetmaydi (≥ 50 belgi): bo'lim/o'lcham/CTA bilan to'ldiriladi.
    description: modelDescription(
      name,
      subtitle && subtitle.length >= 50
        ? subtitle
        : `${subtitle || sectionLabel(model.section, locale)}${size ? ` · ${size} mm` : ''}. ${getUi(locale).seo.leadCta}`,
      model.code,
    ),
    image: modelImage(model) ?? undefined,
    imageAlt: name,
    // Rasmsiz model — yupqa sahifa: rasm kelguncha indekslanmaydi (havolalar kuchi saqlanadi).
    noindex: !hasAnyImage(model),
  });
}

export default async function ModelPage({ params }: { params: Promise<Params> }) {
  const { lang: langParam, section, slug } = await params;
  if (!isValidLocale(langParam)) notFound();
  const lang = langParam as Locale;
  const sec = sectionFromSlug(section);
  const model = getMoldBySlug(slug);
  if (!sec || !model || model.section !== sec) notFound();

  const p = getPages(lang);
  // Shu qolipning tayyor mahsuloti (slug + "-tayyor", scripts/extract/build_ready_fasad_2027.py).
  const readyTwin = getReadyBySlug(`${model.slug}-tayyor`);
  const t = getUi(lang);
  const name = modelName(model, lang);
  const path = `/catalog/${SECTION_SLUGS[model.section]}/${model.slug}`;
  const thickness = modelThickness(model);
  const per = modelPerM2(model);

  return (
    <>
      <JsonLd
        data={[
          jsonLdBreadcrumb(lang, [
            { name: 'SPS', path: '' },
            { name: t.header.catalog, path: '/catalog' },
            { name: sectionLabel(model.section, lang), path: `/catalog/${SECTION_SLUGS[model.section]}` },
            { name: `${model.code ? `№ ${model.code} ` : ''}${name}`, path },
          ]),
          jsonLdProduct({
            lang,
            path,
            name,
            // Tavsif bo'sh bo'lmasin (Search Console tavsiyasi): bo'lim + o'lcham + zayafka matni.
            description:
              localizedText(model.subtitle, lang) ||
              localizedText(model.note, lang) ||
              `${modelSeoTitle(model, lang)}. ${t.seo.leadCta}`,
            image: modelImage(model),
            sku: model.code,
            category: sectionLabel(model.section, lang),
            service: t.seo.offerService,
            extra: {
              additionalProperty: [
                ...(model.tiles[0]?.size
                  ? [{ '@type': 'PropertyValue', name: p.model.spec.tile, value: model.tiles[0].size }]
                  : []),
                ...(thickness
                  ? [{ '@type': 'PropertyValue', name: p.compare.rows.thickness, value: `${thickness} mm` }]
                  : []),
                ...(per
                  ? [{ '@type': 'PropertyValue', name: p.model.spec.per, value: `${per} ${p.model.keyPerUnit}` }]
                  : []),
                ...(model.kg
                  ? [{ '@type': 'PropertyValue', name: p.model.spec.kgM2, value: `${model.kg} ${p.model.keyKg}` }]
                  : []),
                ...(model.molds[0]?.g
                  ? [{ '@type': 'PropertyValue', name: p.model.spec.moldWeight, value: `${model.molds[0].g} ${p.model.keyGram}` }]
                  : []),
              ],
            },
          }),
          jsonLdFaq(p.model.faq),
        ]}
      />
      <ModelClient lang={lang} model={model} related={relatedModels(model, 4)} model3d={model3dEntry(model.slug)} t={t} p={{ model: p.model, partners: p.partners }} />
      <FacadeTry lang={lang} piece={builderPiece(model.slug)} />
      {readyTwin ? (
        // Qolip ↔ tayyor mahsulot (2026-11-23): fasad qoliplarining katalogdagi tayyor varianti.
        <section className="wrap sec rd-cross">
          <div className="ct-note">
            <b>{p.ready.crossFromMold}</b>
            <a className="sps-btn sps-btn--primary" href={`/${lang}${modelPath(readyTwin)}`}>
              {p.ready.crossFromMoldCta}
            </a>
          </div>
        </section>
      ) : null}
    </>
  );
}
