import Image from 'next/image';
import { notFound } from 'next/navigation';
import { isValidLocale, locales, type Locale } from '@/lib/i18n';
import { getUi } from '@/lib/ui';
import { getPages } from '@/lib/pages';
import { getSitePages } from '@/lib/pagesServer';
import { CONTACTS_2027 } from '@/lib/contacts2027';
import {
  SECTION_SLUGS,
  getModelBySlug,
  getModelsBySection,
  getReadyModels,
  getTotalCount,
  modelName,
  modelPath,
} from '@/lib/catalog2027';
import { isRenderImage, type Model } from '@/lib/catalogCore';
import { EXPORT_COUNTRIES, getSeoTags } from '@/lib/seoPages';
import { exportHref, tagHref } from '@/components/seo2028/SeoBlocks';
import { builderHref } from '@/components/lego/FacadePromo';
import { HomeCalc } from '@/components/home/HomeCalc';
import { HomeTabs, type HomeTab } from '@/components/home/HomeTabs';
import { MoldStage, type StageItem } from '@/components/home/MoldStage';
import { Icon } from '@/components/site/icons';
import { JsonLd } from '@/components/site/JsonLd';
import { Testimonials } from '@/components/site/Testimonials';
import { flipHref } from '@/lib/catalogPdf';
import { patternStyle } from '@/lib/patterns';
import { jsonLdFaq, jsonLdReview, pageMetadata } from '@/lib/seo';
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
    // <title> H1 dan qisqaroq va farqli (`p.home.seoTitle`).
    title: p.home.seoTitle(getTotalCount()),
    description: p.home.lead,
  });
}

/** Rasmi bor (sahna yoki kesma) — polkada bo'sh kartochka chiqmasin. */
const hasImage = (m: Model) => !!(m.images.scene || m.images.molds.A || m.images.tiles.A);
/** Egasining haqiqiy surati / terilgan rasmi (3D render emas). */
const hasLiveScene = (m: Model) => !!m.images.scene && !isRenderImage(m.images.scene);
const bySlugs = (slugs: string[]) => slugs.map((s) => getModelBySlug(s)).filter((m): m is Model => !!m);

/** Sahna: qolipi ham, terilgan rasmi ham aniq ko'rinadigan modellar. `pos` — sahnaning ko'rinadigan qismi. */
const STAGE: { slug: string; pos?: string }[] = [
  { slug: 'meandr-30-30', pos: '50% 78%' },
  { slug: 'girih', pos: '50% 85%' },
  { slug: 'oltiburchak-galka', pos: '50% 80%' },
  { slug: 'taxta-parket', pos: '50% 80%' },
  { slug: 'kristall', pos: '50% 70%' },
  { slug: 'altay', pos: '50% 80%' },
];

/** Kalkulyator: 1 m² dagi soni va qolip vazni aniq modellar. */
const CALC_MODELS = ['meandr-30-30', 'oltiburchak-galka', '01-monako', 'taxta-parket', '42-kerpich-10-20-5', '20-travertin-40-40'];

/** "Natijalar" — sahnadagidan boshqa modellar. */
const GALLERY = ['oyoq-izi', 'terratsso-2', 'sahara-aleya', 'naqshli-bordyur', '83-nikolay-2', 'daraxt-kesimi', 'antara-1', 'pletyonka'];

/** Yo'nalishlar mozaikasi: rasm (SPS materiali), bo'lim va `v3.dirs` kaliti. */
const DIRS = [
  { key: 'paving', section: 'trotuar', img: '/catalog/2027/trotuar-terratsso-1-scene.webp', pos: '50% 100%' },
  { key: 'thermal', section: 'termopanel', img: '/catalog/2027/termopanel-tp-009-25x50-brilliant-scene-3d.webp', pos: '40% 40%' },
  { key: 'decor', section: 'fasad_dekor', img: '/catalog/2027/fasad_dekor-fsd-004-120x40-dekor-4-scene-3d.webp', pos: '50% 40%' },
  { key: 'brick', section: 'fasad', img: '/catalog/2027/fasad-qatlamli-relyefli-gisht-scene.webp', pos: '50% 50%' },
  { key: 'fence', section: 'zabor', img: '/catalog/2027/zabor-yevrozabor-milli-arka-scene.webp', pos: '50% 55%' },
  { key: 'bench', section: 'skameyka', img: '/catalog/2027/skameyka-s02-skameyka-oyogi-2-scene.webp', pos: '40% 45%' },
  { key: 'ready', section: null, img: '/catalog/2027/tayyor-skameyka-komfort-tayyor-foto.webp', pos: '50% 40%' },
] as const;

/** Fasad sahnasi (PL-003, egasining asl renderi): detal → raqam o'rni (%) va o'sha detal qoliplari. */
const FACADE_IMG = '/3d/pl-003/r_04.jpg';
const FACADE_PARTS = [
  { key: 'cornice', x: 58.5, y: 11, path: 'facade-decor?kind=karniz' },
  { key: 'capital', x: 73.8, y: 28.5, path: 'facade-decor?kind=kapitel-baza' },
  { key: 'pilaster', x: 24.4, y: 40, path: 'facade-decor?kind=pilyastra' },
  { key: 'panel', x: 8, y: 52, path: 'facade-decor?kind=dekor-panel' },
  { key: 'thermal', x: 34, y: 62, path: 'thermal-panels' },
  { key: 'trim', x: 52.5, y: 82, path: 'facade-decor?kind=tyaga' },
] as const;

/** "18 000 m²" qator oxirida bo'linib qolmasin. */
const nbspNumbers = (s: string) => s.replace(/(\d) (\d{3}|m²|м²)/g, '$1\u00a0$2');

const Arrow = () => <Icon.arrowRight width={18} height={18} strokeWidth={2} aria-hidden="true" />;

/**
 * Bosh sahifa v3 (2026-12-26) — "qolip → natija" g'oyasi: sahna (qolip va undan chiqqan hovli) → raqamlar →
 * yo'nalishlar mozaikasi → bitta tabli polka → raqamli fasad → ishlaydigan kalkulyator → natijalar → eksport →
 * sharhlar → zavod va savol-javob (FAQPage). Hamma rasm SPS materiali.
 */
export default async function HomePage({ params }: { params: Promise<{ lang: string }> }) {
  const { lang: langParam } = await params;
  if (!isValidLocale(langParam)) notFound();
  const lang = langParam as Locale;
  const t = getUi(lang);
  const p = getPages(lang);
  const site = getSitePages(lang).seo;
  const v = p.home.v3;
  const catalog = `/${lang}/catalog`;
  const sectionHref = (s: string) => `${catalog}/${SECTION_SLUGS[s]}`;

  const stage: StageItem[] = STAGE.flatMap(({ slug, pos }) => {
    const m = getModelBySlug(slug);
    if (!m?.images.scene || !m.images.molds.A) return [];
    const set = m.molds.length > 1;
    return [
      {
        slug,
        pos,
        name: modelName(m, lang),
        href: `/${lang}${modelPath(m)}`,
        scene: m.images.scene,
        mold: m.images.molds.A,
        size: set ? (m.subtitle[lang] ?? m.subtitle.uz ?? null) : (m.tiles[0]?.size ?? null),
        per: set ? null : (m.tiles[0]?.per ?? null),
      },
    ];
  });

  // Polka tablari. Trotuar ro'yxati boshida — "Kolleksiya 2027" (bosma katalog tartibi, oxirgisi Terratsso 20×20).
  const paving = getModelsBySection('trotuar').filter(hasImage);
  const lastNew = paving.findIndex((m) => m.slug === 'terratsso-3');
  const newCount = lastNew >= 0 ? lastNew + 1 : 12;
  const ready = getReadyModels().filter(hasImage);
  const readyOf = (section: string, n: number) => ready.filter((m) => m.section === section).slice(0, n);
  const withMold = (section: string, n: number) => getModelsBySection(section).filter((m) => m.images.molds.A).slice(0, n);
  const uniq = (list: Model[]) => list.filter((m, i, a) => a.findIndex((x) => x.slug === m.slug) === i);
  const tabs: HomeTab[] = [
    { key: 'new', label: v.tabNew, href: sectionHref('trotuar'), models: paving.slice(0, newCount).filter((m) => m.molds[0]?.size).slice(0, 12) },
    { key: 'popular', label: v.tabPopular, href: sectionHref('trotuar'), models: paving.slice(newCount).filter(hasLiveScene).slice(0, 10) },
    {
      key: 'decor',
      label: v.tabFacade,
      href: sectionHref('fasad_dekor'),
      models: uniq([...bySlugs(['krn-007-35x120-karniz', 'fsd-004-120x40-dekor-4']), ...withMold('fasad_dekor', 10)]).slice(0, 10),
    },
    { key: 'thermal', label: v.tabThermal, href: sectionHref('termopanel'), models: withMold('termopanel', 10) },
    {
      key: 'ready',
      label: v.tabReady,
      href: `/${lang}/ready`,
      models: [
        ...readyOf('tayyor_skameyka', 3),
        ...readyOf('tayyor_termopanel', 3),
        ...readyOf('tayyor_zabor', 2),
        ...readyOf('tayyor_dekor', 2),
      ],
    },
  ].filter((x) => x.models.length);

  const calcModels = bySlugs(CALC_MODELS).filter((m) => m.images.molds.A);
  const gallery = bySlugs(GALLERY).filter(hasLiveScene);
  const tags = getSeoTags('trotuar').slice(0, 4);
  const testimonials = getTestimonials();

  return (
    <>
      <JsonLd
        data={[
          jsonLdFaq(v.faq),
          ...testimonials.map((item) =>
            jsonLdReview({
              authorName: testimonialAuthorName(item, lang),
              reviewBody: testimonialText(item, lang),
              rating: item.rating,
            }),
          ),
        ]}
      />

      {/* 1. Qolip → natija */}
      <section className="hx-hero pat" style={patternStyle('girih')}>
        <div className="wrap hx-hero__in">
          <div className="hx-hero__head">
            <p className="sps-eyebrow">{p.home.eyebrow}</p>
            <h1 className="hx-h1">{p.home.h1(getTotalCount())}</h1>
          </div>
          <MoldStage
            items={stage}
            labels={{
              stage: v.stageLabel,
              mold: v.moldTag,
              result: v.resultTag,
              perM2: v.perM2,
              pcs: v.calcPcs,
              open: v.openModel,
              pause: v.pause,
              play: v.play,
            }}
          />
          <div className="hx-hero__body">
            <p className="hx-lead">{p.home.lead}</p>
            <div className="hx-cta">
              <a className="sps-btn sps-btn--primary sps-btn--lg" href={catalog}>
                {v.ctaPick}
                <Arrow />
              </a>
              <a className="sps-btn sps-btn--outline sps-btn--lg" href={`/${lang}/request`}>
                {v.ctaRequest}
              </a>
            </div>
            <div className="hx-contacts">
              <a href={`tel:${CONTACTS_2027.mainPhoneRaw}`}>
                <Icon.phone width={18} height={18} strokeWidth={1.75} aria-hidden="true" />
                {CONTACTS_2027.mainPhone}
              </a>
              <a href={CONTACTS_2027.whatsappUrl} target="_blank" rel="noopener noreferrer">
                <Icon.whatsapp width={18} height={18} strokeWidth={1.75} aria-hidden="true" />
                WhatsApp
              </a>
              <a href={CONTACTS_2027.telegramUrl} target="_blank" rel="noopener noreferrer">
                <Icon.telegram width={18} height={18} strokeWidth={1.75} aria-hidden="true" />
                Telegram
              </a>
            </div>
          </div>
        </div>
        <div className="wrap">
          <dl className="hx-stats">
            {p.home.stats.map((s) => (
              <div key={s.label}>
                <dt>{s.label}</dt>
                <dd>
                  {s.value}
                  {s.unit ? <small>{s.unit}</small> : null}
                </dd>
              </div>
            ))}
          </dl>
        </div>
      </section>

      {/* 2. Yo'nalishlar */}
      <section className="hx-sec">
        <div className="wrap hx-stack">
          <div className="hx-head">
            <h2 className="hx-h2">{v.dirTitle}</h2>
            <p className="hx-lead">{v.dirLead}</p>
          </div>
          <div className="hx-dirs">
            {DIRS.map((d) => (
              <article key={d.key} className={`hx-dir hx-dir--${d.key}`}>
                <Image
                  src={d.img}
                  alt={v.dirs[d.key].title}
                  fill
                  quality={90}
                  sizes={d.key === 'paving' || d.key === 'ready' || d.key === 'bench' ? '(max-width: 760px) 92vw, 660px' : '(max-width: 760px) 60vw, 440px'}
                  loading="lazy"
                  className="cover"
                  style={{ objectPosition: d.pos }}
                />
                <div className="hx-dir__body">
                  <h3>
                    <a href={d.section ? sectionHref(d.section) : `/${lang}/ready`}>{v.dirs[d.key].title}</a>
                  </h3>
                  <p>{v.dirs[d.key].text}</p>
                  {d.key === 'paving' ? (
                    <ul className="hx-dir__tags">
                      {tags.map((x) => (
                        <li key={x.tag}>
                          <a href={tagHref(lang, x.section, x.tag)}>{site.tags[x.tag].name}</a>
                        </li>
                      ))}
                    </ul>
                  ) : null}
                </div>
                {isRenderImage(d.img) ? <span className="hx-note">{v.render}</span> : null}
              </article>
            ))}
          </div>
        </div>
      </section>

      {/* 3. Modellar */}
      <div className="hx-sec hx-sec--alt">
        <div className="wrap">
          <HomeTabs id="yangi" lang={lang} title={v.tabsTitle} tabs={tabs} labels={{ prev: v.prev, next: v.next, all: v.all }} />
        </div>
      </div>

      {/* 4. Raqamli fasad */}
      <section className="hx-fac">
        <div className="hx-fac__img">
          <Image src={FACADE_IMG} alt={v.facAlt} fill quality={90} sizes="(max-width: 1280px) 100vw, 1300px" loading="lazy" className="cover" />
          {FACADE_PARTS.map((x, i) => (
            <a
              key={x.key}
              className={`hx-pin hx-pin--${i + 1}`}
              href={`${catalog}/${x.path}`}
              style={{ left: `${x.x}%`, top: `${x.y}%` }}
              aria-label={`${i + 1} ${v.facParts[x.key]}`}
            >
              <span aria-hidden="true">{i + 1}</span>
              <b aria-hidden="true">{v.facParts[x.key]}</b>
            </a>
          ))}
          <span className="hx-note">{v.render}</span>
        </div>
        <div className="hx-fac__body">
          <h2 className="hx-h2">{v.facTitle}</h2>
          <p className="hx-lead">{v.facLead}</p>
          <ol className="hx-fac__list">
            {FACADE_PARTS.map((x) => (
              <li key={x.key}>
                <a href={`${catalog}/${x.path}`}>{v.facParts[x.key]}</a>
              </li>
            ))}
          </ol>
          <div className="hx-cta">
            <a className="sps-btn sps-btn--primary sps-btn--lg" href={builderHref(lang)}>
              {v.facBuild}
              <Arrow />
            </a>
            <a className="sps-btn sps-btn--on-ink sps-btn--lg" href={`/${lang}/ready`}>
              {v.facReady}
            </a>
          </div>
        </div>
      </section>

      {/* 5. Kalkulyator + uch qadam */}
      <section className="hx-sec">
        <div className="wrap hx-calcwrap">
          <div className="hx-stack">
            <div className="hx-head">
              <h2 className="hx-h2">{v.calcTitle}</h2>
              <p className="hx-lead">{v.calcLead}</p>
            </div>
            <ol className="hx-steps">
              {p.home.steps.map((s) => (
                <li key={s.n}>
                  <h3>{s.title}</h3>
                  <p>{s.text}</p>
                </li>
              ))}
            </ol>
          </div>
          <HomeCalc
            lang={lang}
            models={calcModels}
            labels={{ model: v.calcModel, volume: v.calcVolume, molds: v.calcMolds, kg: v.calcKg, pcs: v.calcPcs, kgUnit: v.calcKgUnit, send: v.calcSend, moldAlt: t.alt.mold }}
          />
        </div>
      </section>

      {/* 6. Natijalar */}
      <section className="hx-sec hx-sec--alt">
        <div className="wrap hx-stack">
          <div className="hx-head">
            <h2 className="hx-h2">{v.galleryTitle}</h2>
            <p className="hx-lead">{v.galleryLead}</p>
          </div>
          <div className="hx-gal">
            {gallery.map((m) => (
              <a key={m.slug} href={`/${lang}${modelPath(m)}`}>
                <Image
                  quality={90}
                  src={m.images.scene as string}
                  alt={`${t.alt.scene}: ${modelName(m, lang)}`}
                  fill
                  sizes="(max-width: 760px) 46vw, 320px"
                  loading="lazy"
                  className="cover"
                />
                <span>{modelName(m, lang)}</span>
              </a>
            ))}
          </div>
        </div>
      </section>

      {/* 7. Eksport */}
      <section className="hx-sec">
        <div className="wrap hx-exp">
          <div className="hx-head">
            <h2 className="hx-h2">{v.expTitle}</h2>
            <p className="hx-lead">{v.expLead}</p>
            <div className="hx-cta">
              <a className="sps-btn sps-btn--dark sps-btn--lg" href={`/${lang}/partners`}>
                {v.expWholesale}
                <Arrow />
              </a>
              <a className="sps-btn sps-btn--outline sps-btn--lg" href={flipHref(lang)}>
                {v.pdf}
              </a>
            </div>
          </div>
          <nav className="hx-exp__list" aria-label={v.expTitle}>
            <a href={`/${lang}/contact`}>{v.expHome}</a>
            {EXPORT_COUNTRIES.map((c) => (
              <a key={c.key} href={exportHref(lang, c.key)}>
                {site.geo.countries[c.key].name}
              </a>
            ))}
          </nav>
        </div>
      </section>

      <Testimonials
        items={testimonials}
        lang={lang}
        eyebrowLabel={p.home.testimonialsEyebrowLabel}
        eyebrow={p.home.testimonialsEyebrow}
        title={p.home.testimonialsTitle}
      />

      {/* 8. Zavod + savol-javob */}
      <section className="hx-sec hx-sec--alt">
        <div className="wrap hx-about">
          <div className="hx-about__plant">
            <div className="hx-about__img">
              <Image quality={90} src="/images/site/factory.webp" alt={p.home.wholesaleImg1} fill sizes="(max-width: 1100px) 92vw, 600px" loading="lazy" className="cover" />
            </div>
            <h2 className="hx-h2">{v.aboutTitle}</h2>
            <p className="hx-lead">{nbspNumbers(v.aboutText)}</p>
            <a className="hm-link" href={`/${lang}/production`}>
              {t.menu.productionExport}
              <Icon.arrowRight width={16} height={16} strokeWidth={2} aria-hidden="true" />
            </a>
          </div>
          <div className="hx-faq">
            <h2 className="hx-h2">{v.faqTitle}</h2>
            {v.faq.map((f, i) => (
              <details key={f.q} open={i === 0}>
                <summary>
                  <h3>{f.q}</h3>
                  <Icon.plus width={20} height={20} strokeWidth={1.75} aria-hidden="true" />
                </summary>
                <p>{f.a}</p>
              </details>
            ))}
          </div>
        </div>
      </section>
    </>
  );
}
