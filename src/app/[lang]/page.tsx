import Image from 'next/image';
import type { CSSProperties, ReactNode } from 'react';
import { isValidLocale, locales, type Locale } from '@/lib/i18n';
import { FacadePromo } from '@/components/lego/FacadePromo';
import { getUi } from '@/lib/ui';
import { getPages } from '@/lib/pages';
import { CONTACTS_2027 } from '@/lib/contacts2027';
import {
  SECTION_SLUGS,
  calcMolds,
  calcWeight,
  getActiveSections,
  getModelBySlug,
  getModelsBySection,
  getPopular,
  getReadyModels,
  getTotalCount,
  modelName,
  modelPerM2,
  sectionLabel,
} from '@/lib/catalog2027';
import { isRenderImage, isStudioImage, type Model } from '@/lib/catalogCore';
import { HeroSlider, type HeroSlide } from '@/components/home/HeroSlider';
import { HomeShelf } from '@/components/home/HomeShelf';
import { Icon } from '@/components/site/icons';
import { jsonLdReview, pageMetadata } from '@/lib/seo';
import { JsonLd } from '@/components/site/JsonLd';
import { flipHref } from '@/lib/catalogPdf';
import { notFound } from 'next/navigation';
import { Testimonials } from '@/components/site/Testimonials';
import { getTestimonials, testimonialAuthorName, testimonialText } from '@/lib/testimonials2027';

export function generateStaticParams() {
  return locales.map((lang) => ({ lang }));
}

export async function generateMetadata({ params }: { params: Promise<{ lang: string }> }) {
  const { lang } = await params;
  const locale = isValidLocale(lang) ? (lang as Locale) : 'uz';
  const p = getPages(locale);
  return pageMetadata({
    lang: locale,
    path: '',
    // H1 (`p.home.h1`) maket matni — <title> uchun qisqa `seoTitle` ishlatiladi.
    title: p.home.seoTitle(getTotalCount()),
    description: p.home.lead,
  });
}

/** Model sahifasi manzili (ProductCard.productHref client modulda — server'dan chaqirib bo'lmaydi). */
const modelHref = (lang: Locale, m: { section: string; slug: string }) =>
  `/${lang}/catalog/${SECTION_SLUGS[m.section]}/${m.slug}`;

/** 1100 → "1 100" (formatNumber faqat o'nlik ajratgichni almashtiradi). */
const groupDigits = (n: number) => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, '\u00a0');

/** Kalkulyator misoli uchun kunlik hajm (model sahifasidagi kalkulyator standarti ham 100). */
const CALC_EXAMPLE_M2 = 100;

/** Rasmi bor (sahna yoki kesma) — polkada bo'sh kartochka chiqmasin. */
const hasImage = (m: Model) => !!(m.images.scene || m.images.molds.A || m.images.tiles.A);
/** Egasining haqiqiy surati / terilgan rasmi (3D render emas). */
const hasLiveScene = (m: Model) => !!m.images.scene && !isRenderImage(m.images.scene);

/** Bosh sahifa banneri: haqiqiy terilgan rasmlar (egasi tasdiqlagan sahnalar), `pos` — kadrning ko'rinadigan qismi. */
const HERO_IMAGES = [
  // Kolleksiya 2027 — Terratsso №1 (1700×2400 sahna). Natsional 3 sahnasi kichik (1200×896), bannerda xira edi (egasi, 2026-11-30).
  { img: '/catalog/2027/trotuar-terratsso-1-scene.webp', pos: '50% 100%' },
  { img: '/catalog/2027/trotuar-meandr-30-30-scene.webp', pos: '50% 62%' },
  { img: '/catalog/2027/termopanel-tp-009-25x50-brilliant-scene-3d.webp', pos: '50% 45%' },
  { img: '/catalog/2027/tayyor-skameyka-royal-tayyor-foto.webp', pos: '50% 50%' },
];

/** "Natijalar" galereyasi — egasining terilgan suratlari, har biri model sahifasiga olib boradi. */
const GALLERY = ['girih', 'oyoq-izi', 'terratsso-2', 'taxta-parket', 'naqshli-bordyur', 'antara-1', 'meandr-30-30', 'kristall'];

/** Bo'lim plitkasidagi qolip (eng "o'qiladigan" naqshli kesma); bo'lmasa bo'limning birinchi kesmasi. */
const TILE_MODEL: Record<string, string> = {
  trotuar: '01-monako',
  fasad: 'qoya-relyefli-gisht',
  termopanel: 'tp-008-25x50-3d',
  fasad_dekor: 'krn-007-35x120-karniz',
  zabor: 'naqshli-ustun-qopqogi',
  skameyka: 's04-skameyka-oyogi-4',
};

/** "Tayyor mahsulotlar" bo'lim plitkasi — fonsiz skameyka kesmasi (haqiqiy surat). */
const READY_TILE_IMG = '/images/site/home/ready-tile.webp';

/**
 * Bosh sahifa (2026-11-30, santehnika-online uslubi — egasi tanlovi): katta aylanuvchi banner + o'ng promo plitkalar,
 * katalog bo'limlari (kesmalar), mahsulot polkalari (yangi / ommabop / fasad / tayyor), afzalliklar, eksport va ulgurji
 * bannerlari, "uch qadamda narx" + kalkulyator, natijalar galereyasi, mijozlar fikri, kompaniya haqida.
 * Header bosh sahifada ham qidiruv va bo'lim tablari bilan (HeaderClient).
 */
export default async function HomePage({ params }: { params: Promise<{ lang: string }> }) {
  const { lang: langParam } = await params;
  if (!isValidLocale(langParam)) notFound();
  const lang = langParam as Locale;
  const t = getUi(lang);
  const p = getPages(lang);
  const v = p.home.v2;
  const total = getTotalCount();
  const sections = getActiveSections();
  const popular = getPopular(12);
  const sectionHref = (s: string) => `/${lang}/catalog/${SECTION_SLUGS[s]}`;

  // Polkalar. Trotuar ro'yxati boshida — "Kolleksiya 2027" novinkalari (bosma katalog tartibi, oxirgisi Terratsso №3).
  const paving = getModelsBySection('trotuar').filter(hasImage);
  const lastNew = paving.findIndex((m) => m.slug === 'terratsso-3');
  const newCount = lastNew >= 0 ? lastNew + 1 : 12;
  const newModels = paving.slice(0, newCount).filter((m) => m.molds.length && m.molds[0]?.size);
  const popularPaving = paving.slice(newCount).filter(hasLiveScene).slice(0, 12);
  const pick = (section: string, n: number) => getModelsBySection(section).filter((m) => m.images.molds.A).slice(0, n);
  const facade = [
    ...['krn-007-35x120-karniz', 'fsd-004-120x40-dekor-4', 'qoya-relyefli-gisht', 'tp-008-25x50-3d']
      .map((slug) => getModelBySlug(slug))
      .filter((m): m is Model => !!m?.images.molds.A),
    ...pick('fasad_dekor', 6),
    ...pick('fasad', 4),
    ...pick('termopanel', 4),
  ].filter((m, i, a) => a.findIndex((x) => x.slug === m.slug) === i).slice(0, 12);
  const readyAll = getReadyModels().filter(hasImage);
  const readyPick = [
    ...readyAll.filter((m) => m.section === 'tayyor_skameyka' && hasLiveScene(m)).slice(0, 3),
    ...readyAll.filter((m) => m.section === 'tayyor_termopanel').slice(0, 3),
    ...readyAll.filter((m) => m.section === 'tayyor_zabor').slice(0, 2),
    ...readyAll.filter((m) => m.section === 'tayyor_dekor').slice(0, 2),
    ...readyAll.filter((m) => m.section === 'tayyor_karniz').slice(0, 2),
  ];
  const shelfLabels = { prev: v.sliderPrev, next: v.sliderNext };

  const slideLinks = [
    sectionHref('trotuar'),
    sectionHref('trotuar'),
    sectionHref('termopanel'),
    `/${lang}/ready`,
  ];
  const slides: HeroSlide[] = v.slides.map((s, i) => ({ ...s, ...HERO_IMAGES[i], href: slideLinks[i] }));

  // Bo'lim plitkalari: fonsiz qolip kesmasi (santehnika uslubidagi och kulrang kartochka).
  const tiles = sections.map((s) => {
    const pinned = TILE_MODEL[s] ? getModelBySlug(TILE_MODEL[s]) : undefined;
    const m = pinned?.images.molds.A ? pinned : getModelsBySection(s).find((x) => x.images.molds.A);
    return { key: s, href: sectionHref(s), label: sectionLabel(s, lang), img: m?.images.molds.A ?? null };
  });

  const gallery = GALLERY.map((slug) => getModelBySlug(slug)).filter((m): m is Model => !!m && hasLiveScene(m));

  // Kalkulyator misoli: sahna + qolip surati bor eng mashhur model (hozir № 01 Monako).
  // Hisob chiqadigan (1 m² dagi soni aniq) birinchi model — "33 + 33" kabi to'plamlar hisoblanmaydi.
  const featured =
    getPopular(60).find(
      (m) => m.images.scene && m.images.molds.A && m.code && calcMolds(m, CALC_EXAMPLE_M2) !== null,
    ) ?? popular[0];
  const featuredName = featured ? modelName(featured, lang) : '';
  const featuredPer = featured ? modelPerM2(featured) : null;
  const exMolds = featured ? calcMolds(featured, CALC_EXAMPLE_M2) : null;
  const exWeight = featured ? calcWeight(featured, CALC_EXAMPLE_M2) : null;
  const testimonials = getTestimonials();

  return (
    <>
      {testimonials.length ? (
        <JsonLd
          data={testimonials.map((item) =>
            jsonLdReview({
              authorName: testimonialAuthorName(item, lang),
              reviewBody: testimonialText(item, lang),
              rating: item.rating,
            }),
          )}
        />
      ) : null}

      {/* 1. Banner + promo plitkalar */}
      <section className="hm2-top" aria-label={p.home.eyebrow}>
        <div className="wrap hm2-hero">
          <HeroSlider slides={slides} labels={{ prev: v.sliderPrev, next: v.sliderNext, goTo: v.sliderGoTo }} />
          <div className="hm2-promos">
            <a className="hm2-promo" href="#yangi">
              <Image src="/catalog/2027/trotuar-girih-scene.webp" alt="" fill sizes="(max-width: 760px) 50vw, 440px" quality={90} className="cover" />
              <span className="hm2-promo__body">
                <span className="hm2-promo__label">{v.promoNewLabel}</span>
                <b>{v.promoNewTitle}</b>
                <span>{v.promoNewText}</span>
              </span>
            </a>
            <a className="hm2-promo hm2-promo--ink" href={flipHref(lang)}>
              <Image src="/catalog/2027/trotuar-versache-setka-bordyur-scene.webp" alt="" fill sizes="(max-width: 760px) 50vw, 440px" quality={90} className="cover" />
              <span className="hm2-promo__body">
                <span className="hm2-promo__label">
                  <Icon.download width={14} height={14} strokeWidth={2} aria-hidden="true" /> {v.promoPdfLabel}
                </span>
                <b>{v.promoPdfTitle}</b>
                <span>{v.promoPdfText}</span>
              </span>
            </a>
          </div>
        </div>
      </section>

      {/* 2. H1 + katalog bo'limlari */}
      <section className="hm2-sec">
        <div className="wrap hm2-stack">
          <div className="hm2-intro">
            <h1 className="hm2-h1">{p.home.h1(total)}</h1>
            <p className="hm2-lead">{p.home.lead}</p>
          </div>
          <nav className="hm2-cats" aria-label={v.catsTitle} style={{ '--n': tiles.length + 1 } as CSSProperties}>
            {tiles.map((c) => (
              <a key={c.key} className="hm2-cat" href={c.href}>
                <span className={`hm2-cat__img${isStudioImage(c.img) ? ' hm2-cat__img--studio' : ''}`}>
                  {c.img ? <Image quality={90} src={c.img} alt="" fill sizes="(max-width: 760px) 30vw, 150px" loading="lazy" /> : null}
                </span>
                <span className="hm2-cat__name">{c.label}</span>
              </a>
            ))}
            <a className="hm2-cat hm2-cat--ready" href={`/${lang}/ready`}>
              <span className="hm2-cat__img">
                <Image quality={90} src={READY_TILE_IMG} alt="" fill sizes="(max-width: 760px) 30vw, 150px" loading="lazy" />
              </span>
              <span className="hm2-cat__name">{v.readyTile}</span>
            </a>
          </nav>
        </div>
      </section>

      {/* 3. Yangi qoliplar (Kolleksiya 2027) */}
      <div className="wrap hm2-sec hm2-sec--tight">
        <HomeShelf
          id="yangi"
          lang={lang}
          eyebrow={v.newEyebrow}
          title={v.newTitle}
          allLabel={v.all}
          allHref={sectionHref('trotuar')}
          models={newModels}
          labels={shelfLabels}
        />
      </div>

      {/* 4. Afzalliklar */}
      <section className="hm2-sec hm2-adv-wrap" aria-label={v.advTitle}>
        <div className="wrap">
          <ul className="hm2-adv">
            {v.adv.map((a, i) => (
              <li key={a.title}>
                <span className="hm2-adv__ic" aria-hidden="true">
                  {ADV_ICONS[i]}
                </span>
                <b>{a.title}</b>
                <span>{a.text}</span>
              </li>
            ))}
          </ul>
        </div>
      </section>

      {/* 5. Ommabop trotuar qoliplari */}
      <div className="wrap hm2-sec hm2-sec--tight">
        <HomeShelf
          lang={lang}
          title={v.popularTitle}
          allLabel={v.all}
          allHref={`/${lang}/catalog`}
          models={popularPaving}
          labels={shelfLabels}
        />
      </div>

      {/* 6. Bannerlar: ulgurji + eksport */}
      <section className="wrap hm2-sec hm2-banners">
        <a className="hm2-banner" href={`/${lang}/partners`}>
          <Image quality={90} src="/images/site/factory.webp" alt={p.home.wholesaleImg1} fill sizes="(max-width: 760px) 100vw, 640px" loading="lazy" className="cover" />
          <span className="hm2-banner__body">
            <span className="hm2-promo__label">{p.home.wholesaleEyebrowLabel}</span>
            <b>{p.home.wholesaleTitle}</b>
            <span>{p.home.wholesaleLead}</span>
            <span className="sps-btn sps-btn--primary hm2-banner__cta">
              {p.home.wholesaleCta}
              <Icon.arrowRight width={18} height={18} strokeWidth={2} aria-hidden="true" />
            </span>
          </span>
        </a>
        <a className="hm2-banner hm2-banner--light" href={`/${lang}/production#eksport`}>
          <span className="hm2-banner__body">
            <span className="hm2-promo__label">{v.exportLabel}</span>
            <b>{v.exportTitle}</b>
            <span>{v.exportText}</span>
            <span className="sps-btn sps-btn--outline hm2-banner__cta">
              {v.exportCta}
              <Icon.arrowRight width={18} height={18} strokeWidth={2} aria-hidden="true" />
            </span>
          </span>
          <span className="hm2-banner__map">
            <Image src="/images/site/map-uz.webp" alt="" fill sizes="(max-width: 760px) 60vw, 320px" loading="lazy" style={{ objectFit: 'contain' }} />
          </span>
        </a>
      </section>

      {/* 6b. Fasad konstruktori (2026-12-24) */}
      <div className="wrap hm2-sec hm2-sec--tight">
        <FacadePromo lang={lang} />
      </div>

      {/* 7. Fasad va termopanel qoliplari */}
      <div className="wrap hm2-sec hm2-sec--tight">
        <HomeShelf
          lang={lang}
          title={v.facadeTitle}
          allLabel={v.all}
          allHref={sectionHref('fasad')}
          models={facade}
          labels={shelfLabels}
        />
      </div>

      {/* 8. Tayyor mahsulotlar */}
      <div className="wrap hm2-sec hm2-sec--tight">
        <HomeShelf
          lang={lang}
          title={v.readyTitle}
          allLabel={v.all}
          allHref={`/${lang}/ready`}
          models={readyPick}
          labels={shelfLabels}
        />
      </div>

      {/* 9. Natijalar galereyasi */}
      {gallery.length ? (
        <section className="hm2-sec">
          <div className="wrap hm2-stack">
            <div className="hm2-shelf__head">
              <div>
                <p className="sps-eyebrow">{v.galleryEyebrow}</p>
                <h2 className="hm2-h2">{v.galleryTitle}</h2>
                <p className="hm2-lead">{v.galleryLead}</p>
              </div>
            </div>
            <div className="hm2-gallery">
              {gallery.map((m) => (
                <a key={m.slug} className="hm2-gal" href={modelHref(lang, m)}>
                  <Image quality={90}
                    src={(m.images.sceneSm || m.images.scene) as string}
                    alt={`${t.alt.scene}: ${modelName(m, lang)}`}
                    fill
                    sizes="(max-width: 760px) 50vw, 320px"
                    loading="lazy"
                    className="cover"
                  />
                  <span className="hm2-gal__name">{modelName(m, lang)}</span>
                </a>
              ))}
            </div>
          </div>
        </section>
      ) : null}

      {/* 10. Uch qadamda narx + kalkulyator misoli */}
      <section className="sec sec-alt">
        <div className="wrap hm-steps">
          <div className="hm-stack">
            <div>
              <p className="sps-eyebrow">
                <b>{p.home.stepsEyebrowLabel}</b> · {p.home.stepsEyebrow}
              </p>
              <h2 className="h1">{p.home.stepsTitle}</h2>
              <p className="lead muted" style={{ marginTop: 12 }}>
                {p.home.stepsLead}
              </p>
            </div>
            <ol className="hm-steps__list">
              {p.home.steps.map((s) => (
                <li key={s.n}>
                  <span className="hm-steps__n">{s.n}</span>
                  <h3 className="h3">{s.title}</h3>
                  <p className="body muted">{s.text}</p>
                </li>
              ))}
            </ol>
            <div className="cta-row row">
              <a className="sps-btn sps-btn--primary sps-btn--lg" href={`/${lang}/request`}>
                {t.header.cta}
              </a>
              <a
                className="sps-btn sps-btn--outline sps-btn--lg"
                href={CONTACTS_2027.telegramUrl}
                target="_blank"
                rel="noopener noreferrer"
              >
                {p.home.stepsCtaTelegram}
              </a>
            </div>
          </div>
          {featured && exMolds ? (
            <aside className="hm-calc" aria-label={p.model.calcTitle}>
              <div className="hm-calc__head">
                <b>{p.model.calcTitle}</b>
                <span>
                  {p.home.calcExample}: {featured.code ? `№ ${featured.code} ` : ''}
                  {featuredName}
                </span>
              </div>
              <div className="hm-calc__in">
                <span>{p.model.calcVolume}</span>
                <b>{CALC_EXAMPLE_M2}</b>
              </div>
              <div className="hm-calc__out">
                <div className="hm-calc__dark">
                  <span>{p.model.calcMolds}</span>
                  <b>≈ {groupDigits(exMolds)}</b>
                </div>
                {exWeight ? (
                  <div>
                    <span>{p.model.calcKg}</span>
                    <b>
                      {groupDigits(Math.round(exWeight))} {lang === 'ru' ? 'кг' : 'kg'}
                    </b>
                  </div>
                ) : null}
              </div>
              <p className="sps-help">
                {CALC_EXAMPLE_M2} m² × {featuredPer} {t.catalog.dona}/m², {p.model.calcTurn}.
              </p>
              <a className="hm-link" href={modelHref(lang, featured)}>
                {p.home.calcMore}
                <Icon.arrowRight width={16} height={16} strokeWidth={2} aria-hidden="true" />
              </a>
            </aside>
          ) : null}
        </div>
      </section>

      <Testimonials
        items={testimonials}
        lang={lang}
        eyebrowLabel={p.home.testimonialsEyebrowLabel}
        eyebrow={p.home.testimonialsEyebrow}
        title={p.home.testimonialsTitle}
      />

      {/* 11. Kompaniya haqida (zavod surati + qisqa matn) */}
      <section className="sec">
        <div className="wrap hm2-about">
          <div className="hm2-about__media">
            <Image quality={90} src="/images/site/factory.webp" alt={p.home.wholesaleImg1} fill sizes="(max-width: 760px) 100vw, 560px" loading="lazy" className="cover" />
          </div>
          <div className="hm2-stack">
            <p className="sps-eyebrow">
              <b>{p.home.productionEyebrow}</b>
            </p>
            <h2 className="hm2-h2">{v.aboutTitle}</h2>
            <p className="hm2-lead">{v.aboutText}</p>
            <ul className="hm-checks hm2-checks">
              {p.home.usp.map((u) => (
                <li key={u.title}>
                  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                    <path d="m5 12 5 5L20 7" />
                  </svg>
                  <span>
                    <b>{u.title}.</b> {u.text}
                  </span>
                </li>
              ))}
            </ul>
            <div className="cta-row row">
              <a className="sps-btn sps-btn--outline" href={`/${lang}/production`}>
                {t.menu.productionExport}
                <Icon.arrowRight width={18} height={18} strokeWidth={2} aria-hidden="true" />
              </a>
              <a className="sps-btn sps-btn--link" href={`/${lang}/contact`}>
                {CONTACTS_2027.mainPhone}
              </a>
            </div>
          </div>
        </div>
      </section>
    </>
  );
}

const svg = (d: ReactNode) => (
  <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round">
    {d}
  </svg>
);

/** Afzalliklar ikonkalari (tartib `v2.adv` bilan bir xil): zavod, quvvat, eksport, hisob, qolip+natija, narx. */
const ADV_ICONS = [
  svg(<path d="M3 21V10l5 3V10l5 3V6l8 4v11H3Zm4-4h2m4 0h2" />),
  svg(<><rect x="3" y="3" width="7" height="7" rx="1" /><rect x="14" y="3" width="7" height="7" rx="1" /><rect x="3" y="14" width="7" height="7" rx="1" /><rect x="14" y="14" width="7" height="7" rx="1" /></>),
  svg(<><circle cx="12" cy="12" r="9" /><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18" /></>),
  svg(<><rect x="5" y="3" width="14" height="18" rx="2" /><path d="M8 7h8M8 12h2m4 0h2M8 16h2m4 0h2" /></>),
  svg(<><path d="M4 7l8-4 8 4-8 4-8-4Z" /><path d="M4 12l8 4 8-4M4 17l8 4 8-4" /></>),
  svg(<><path d="M4 5h16v11H8l-4 4V5Z" /><path d="M9 10h6" /></>),
];
