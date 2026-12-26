'use client';

import { useEffect, useMemo, useState } from 'react';
import Image from 'next/image';
import {
  type Model,
  SECTION_SLUGS,
  calcMolds,
  calcWeight,
  moldLetters,
  modelImage,
  modelName,
  modelPerM2,
  modelPerM2List,
  modelThickness,
  localizedText,
  sectionLabel,
  isRenderImage,
  isPpOnlySection,
  isStudioImage,
} from '@/lib/catalogCore';
import { formatNumber, type Locale } from '@/lib/i18n';
import type { UiDictionary } from '@/lib/ui';
import type { PagesDictionary } from '@/lib/pages';
import { CONTACTS_2027 } from '@/lib/contacts2027';
import { useCompareList, useRequestList } from '@/lib/store/spsLists';
import dynamic from 'next/dynamic';
import { Icon } from '@/components/site/icons';
import { ZoomButton } from '@/components/site/ZoomButton';
import { trackEvent } from '@/lib/analytics';
import { Model3D } from './Model3D';
import type { Model3DEntry } from './model3dEntry';

/** Tez zayafka oynasi faqat ochilganda yuklanadi (yopiqda `null` qaytaradi). */
const QuickRequestModal = dynamic(
  () => import('@/components/catalog2027/QuickRequestModal').then((m) => m.QuickRequestModal),
  { ssr: false },
);

type GalleryItem = { src: string; label: string; cover: boolean; render?: boolean };

const num = (lang: Locale, n: number) =>
  new Intl.NumberFormat(lang === 'en' ? 'en-US' : 'ru-RU', { maximumFractionDigits: 1 }).format(n);

/**
 * Model sahifasi (HANDOFF 4.2): galereya + 4 ta asosiy raqam + kalkulyator +
 * tablar + CTA. Mobil pastda sticky panel (qo'ng'iroq · ro'yxat · zayafka).
 */
export function ModelClient({
  lang,
  model,
  related,
  model3d,
  t,
  p,
}: {
  lang: Locale;
  model: Model;
  related: Model[];
  /** 3D yozuvi serverdan (`model3dEntry`) — to'liq ro'yxat JS'ga tushmasin. */
  model3d: Model3DEntry | null;
  /** Server komponentdan tayyor holda keladi (audit 2026-11-02, 3.4-band): mijozga
   * uch tilning HAM lug'ati emas, faqat joriy til ma'lumoti RSC orqali yuboriladi —
   * `@/lib/ui`/`@/lib/pages` modullari (barcha til obyektlari) klient bundle'iga tushmaydi.
   * Faqat kerakli bo'limlar (`Pick`) — `p.home` kabi boshqa bo'limlar (funksiya maydonlari
   * bor, RSC orqali o'ta olmaydi) umuman uzatilmaydi. */
  t: UiDictionary;
  p: Pick<PagesDictionary, 'model' | 'partners'>;
}) {
  const request = useRequestList();
  const compare = useCompareList();
  const [leadOpen, setLeadOpen] = useState(false);
  const [tab, setTab] = useState<'spec' | 'use' | 'delivery' | 'faq'>('spec');
  const [m2, setM2] = useState('100');
  const modelLabel = `${model.code ? `№ ${model.code} ` : ''}${modelName(model, lang)}`;
  const photoAskMessage = p.model.photoAskMessageTemplate.replace('{label}', modelLabel);
  const waAboutMessage = p.model.waAboutTemplate.replace('{label}', modelLabel);

  const gallery = useMemo<GalleryItem[]>(() => {
    const out: GalleryItem[] = [];
    // 2026-11-16: birinchi — qolip (biz qolip sotamiz), keyin natija (sahna).
    const mold = model.images.molds.A;
    if (mold) {
      const render = isRenderImage(mold);
      out.push({ src: mold, label: render ? p.model.gallery.moldRender : p.model.gallery.mold, cover: isStudioImage(mold), render });
    }
    // 3D render (tirik surat hali yo'q) — yorlig'i "haqiqiy surat" demasligi kerak.
    if (model.images.scene) {
      const render = isRenderImage(model.images.scene);
      out.push({ src: model.images.scene, label: render ? p.model.gallery.sceneRender : p.model.gallery.scene, cover: true, render });
    }
    const tile = model.images.tiles.A;
    if (tile) out.push({ src: tile, label: p.model.gallery.tile, cover: isStudioImage(tile) });
    // `sceneSm` — o'sha sahnaning kichik nusxasi (ko'pincha bayt-ma-bayt bir xil), galereyada takrorlanmaydi.
    return out;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [model.slug]);

  // Analitika: model sahifasi ko'rildi (GA4 `view_item`)
  useEffect(() => {
    trackEvent('view_item', {
      item_id: model.slug,
      item_code: model.code ?? '',
      item_name: modelName(model, lang),
      item_category: model.section,
      lang,
    });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [model.slug]);

  const [shot, setShot] = useState(0);
  // Galereya almashganda yumshoq o'tish — faqat foydalanuvchi bosgandan keyin. Birinchi
  // rasm (LCP) animatsiyasiz chiqadi: opacity 0 dan boshlansa Chrome LCP'ni kechiktiradi.
  const [picked, setPicked] = useState(false);
  const current = gallery[shot] ?? gallery[0];
  const hero = current ?? (modelImage(model) ? { src: modelImage(model) as string, label: '', cover: true } : null);

  const volume = Math.max(0, Number(String(m2).replace(',', '.')) || 0);
  /** Qolip/plitka surati (fonsiz) ko'rinishida o'lcham chizig'i: plitka/qolip eni, mm. */
  // O'lcham chizig'i faqat bitta kvadrat qolipda: «300×600» ning qaysi tomoni suratda yotiqligi ma'lum emas
  // (TP-001 da uzun tomon ostida «300 mm» chiqardi), to'plamda esa chiziq uch qolip ostidan o'tardi. O'lcham yonidagi jadvalda bor.
  const dims = (model.tiles[0]?.size || model.molds[0]?.size || '').split('×').map((x) => x.trim());
  const dimWidth = model.molds.length === 1 && dims[0] && dims[0] === dims[1] ? dims[0] : null;
  const stepM2 = (delta: number) => setM2(String(Math.max(0, (Number(String(m2).replace(',', '.')) || 0) + delta)));
  const molds = calcMolds(model, volume);
  const weight = calcWeight(model, volume);
  const per = modelPerM2(model);
  const perAll = modelPerM2List(model);
  const thickness = modelThickness(model);
  const inList = request.has(model.slug);
  const inCompare = compare.has(model.slug);

  // Qolip bo'lmagan mahsulot (termopanel, fasad dekor): kalkulyator va qolip raqamlari ko'rsatilmaydi.
  const isMold = model.molds.length > 0;
  const showCalc = isMold && !!(per || model.kg);
  const keyItems: { label: string; value: string }[] = isMold
    ? [
        model.tiles[0]?.size ? { label: p.model.keyTile, value: `${model.tiles[0].size}${model.sizeEstimated ? ' *' : ''}` } : null,
        per ? { label: p.model.keyPer, value: `${perAll ?? formatNumber(lang, per)} ${p.model.keyPerUnit}` } : null,
        model.molds[0]?.g ? { label: p.model.keyMoldWeight, value: `${model.molds[0].g} ${p.model.keyGram}` } : null,
        model.kg ? { label: p.model.keyKgM2, value: `${formatNumber(lang, model.kg)} ${p.model.keyKg}` } : null,
      ].filter((x): x is { label: string; value: string } => !!x)
    : model.specs
        .slice(0, 4)
        .map((sp) => ({ label: localizedText(sp.k, lang) ?? '', value: localizedText(sp.v, lang) ?? '' }))
        .filter((x) => x.label && x.value);

  const specRows: { k: string; v: string }[] = model.specs.length
    ? model.specs.map((s) => ({
        k: localizedText(s.k, lang) ?? '—',
        v: localizedText(s.v, lang) ?? '—',
      }))
    : [
        { k: p.model.spec.code, v: model.code ? `№ ${model.code}` : '—' },
        ...model.molds.map((m, i) => ({
          k: model.molds.length > 1 ? `${p.model.spec.mold} ${m.l}` : p.model.spec.moldSize,
          // O'lcham allaqachon 3 o'lchamli bo'lsa (300×300×30) qalinlik qayta qo'shilmaydi.
          v: m.size ? `${m.size}${m.depth && m.size.split('×').length < 3 ? ` × ${m.depth}` : ''} mm` : m.depth ? `${m.depth} mm` : '—',
        })),
        { k: p.model.spec.tile, v: model.tiles.map((x) => x.size).filter(Boolean).join(', ') || '—' },
        { k: p.model.spec.per, v: perAll ? `${perAll} ${p.model.keyPerUnit}` : per ? `${formatNumber(lang, per)} ${p.model.keyPerUnit}` : '—' },
        {
          k: p.model.spec.moldWeight,
          v: model.molds.some((m) => m.g)
            ? model.molds.map((m) => (m.g ? `${m.g} ${p.model.keyGram}` : '')).filter(Boolean).join(' · ')
            : '—',
        },
        { k: p.model.spec.kgM2, v: model.kg ? `${formatNumber(lang, model.kg)} ${p.model.keyKg}` : '—' },
        { k: p.model.spec.material, v: isPpOnlySection(model.section) ? p.model.spec.materialValuePaving : p.model.spec.materialValue },
      ];

  const useText =
    model.section === 'trotuar'
      ? thickness === null
        ? p.model.use.walk
        : thickness <= 30
          ? p.model.use.walk
          : thickness <= 40
            ? p.model.use.yard
            : p.model.use.car
      : model.section === 'fasad' || model.section === 'termopanel' || model.section === 'fasad_dekor'
        ? p.model.use.facade
        : model.section === 'dekor'
          ? p.model.use.decor
          : model.section === 'skameyka'
            ? p.model.use.bench
            : p.model.use.fence;

  const subtitle = localizedText(model.subtitle, lang) || localizedText(model.note, lang);

  const toggleList = () => {
    if (inList) request.remove(model.slug);
    else
      request.add({
        slug: model.slug,
        code: model.code,
        name: modelName(model, lang),
        m2: volume || undefined,
      });
  };

  return (
    <>
      <section className="pd-sec">
        {/* Mobilda bo'sh joy ixchamroq (audit 2026-11-02): H1 bo'lmasa, sahna+miniatyuralardan
            keyin yopishqoq pastki panel (.mbar) ostida to'liq yashiringan edi. */}
        <div className="wrap" style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-4)' }}>
          <nav className="crumbs" aria-label="breadcrumb">
            <a href={`/${lang}`}>{p.model.breadcrumbHome}</a>
            <span>/</span>
            <a href={`/${lang}/catalog`}>{t.header.catalog}</a>
            <span>/</span>
            <a href={`/${lang}/catalog/${SECTION_SLUGS[model.section]}`}>{sectionLabel(model.section, lang)}</a>
            <span>/</span>
            <span>
              {model.code ? `№ ${model.code} ` : ''}
              {modelName(model, lang)}
            </span>
          </nav>

          <div className="pdp">
            <div className="th">
              {gallery.map((g, i) => (
                <button
                  key={g.src}
                  type="button"
                  className={`${i === shot ? 'on' : ''} ${g.cover ? '' : 'contain'}`}
                  onClick={() => {
                    setShot(i);
                    setPicked(true);
                  }}
                  aria-label={`${p.model.gallery.thumbA11y}: ${g.label}`}
                  aria-pressed={i === shot}
                >
                  <Image quality={90} src={g.src} alt="" width={96} height={96} />
                </button>
              ))}
            </div>

            <div
              className={`stage${hero && !hero.cover ? ' stage--drawing' : ''}`}
              {...(hero
                ? {
                    'data-zoom': hero.src,
                    'data-lens': hero.src,
                    'data-zoom-index': Math.max(0, gallery.indexOf(hero)),
                    'data-zoom-list': JSON.stringify(
                      gallery.map((g) => ({ src: g.src, alt: `${modelName(model, lang)} — ${g.label}`, ...(isStudioImage(g.src) && g.src !== model.images.molds.A ? { bg: 'light' } : g.cover ? {} : { bg: 'studio' }) })),
                    ),
                  }
                : {})}
            >
              {hero ? <ZoomButton label={t.a11y.zoom} /> : null}
              {hero ? (
                <Image
                  key={hero.src}
                  className={[picked ? 'fade-in' : '', hero.cover ? '' : 'stage-tilt'].filter(Boolean).join(' ') || undefined}
                  src={hero.src}
                  alt={`${modelName(model, lang)} — ${hero.label}`}
                  fill
                  // Sahna kvadrat oynada `cover`: yotiq rasm balandlik bo'yicha to'ldiriladi, shuning uchun kerakli kenglik
                  // oynadan ~1,4–1,8 baravar katta (2026-11-29: 760px da 2x ekranda 25% cho'zilib xira edi).
                  sizes="(max-width: 1100px) 150vw, 1150px"
                  quality={90}
                  priority
                  fetchPriority="high"
                  // Fonsiz qolip/mahsulot surati markazda, chetlardan joy bilan (avval chap-yuqoriga siqilib qolardi).
                  style={{ objectFit: hero.cover ? 'cover' : 'contain', padding: hero.cover ? undefined : '8%' }}
                />
              ) : null}
              {hero ? null : (
                <div className="stage-nophoto">
                  <Icon.grid width={32} height={32} strokeWidth={1.25} aria-hidden="true" />
                  <b>{p.model.photoAskTitle}</b>
                  <span className="small muted">{p.model.photoAskText}</span>
                  <span className="row" style={{ justifyContent: 'center' }}>
                    <a
                      className="sps-btn sps-btn--dark sps-btn--sm"
                      href={`${CONTACTS_2027.whatsappUrl}?text=${encodeURIComponent(photoAskMessage)}`}
                      target="_blank"
                      rel="noopener noreferrer"
                    >
                      {p.model.photoAskWa}
                    </a>
                    <a className="sps-btn sps-btn--outline sps-btn--sm" href={CONTACTS_2027.telegramUrl} target="_blank" rel="noopener noreferrer">
                      Telegram
                    </a>
                  </span>
                </div>
              )}
              {hero?.label ? <span className="sps-tag">{hero.label}</span> : null}
              {hero && !hero.cover && dimWidth && model.sizeEstimated !== true ? (
                <span className="dimline" aria-hidden="true">
                  <s />
                  <i />
                  {dimWidth} mm
                  <i />
                  <s />
                </span>
              ) : null}
            </div>

            <div className="side-sticky">
              <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 12 }}>
                  <span className="mono" style={{ fontSize: 14, color: 'var(--ink-muted)' }}>
                    {model.code ? `№ ${model.code} · ` : ''}
                    {sectionLabel(model.section, lang)}
                  </span>
                  {isMold ? <span className="sps-tag">{isPpOnlySection(model.section) ? p.model.materialTagPaving : p.model.materialTag}</span> : null}
                </div>
                <h1 className="disp-l">{modelName(model, lang)}</h1>
                {subtitle ? <p className="body muted">{subtitle}</p> : null}
              </div>

              {keyItems.length ? (
                <div className="key">
                  {keyItems.map((k) => (
                    <div key={k.label}>
                      <span>{k.label}</span>
                      <b>{k.value}</b>
                    </div>
                  ))}
                </div>
              ) : null}
              {model.sizeEstimated ? (
                <p className="small muted" style={{ marginTop: -12 }}>
                  {p.model.spec.estimated}
                </p>
              ) : null}

              {showCalc ? (
              <div className="calc">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline' }}>
                  <b style={{ font: '600 16px/22px var(--font-sans)' }}>{p.model.calcTitle}</b>
                  <span className="small muted">{p.model.calcTurn}</span>
                </div>
                <div className="calc-row">
                  <div className="sps-field">
                    <label className="sps-label" htmlFor="calc-m2">
                      {p.model.calcVolume}
                    </label>
                    <div className="calc-step">
                      <button type="button" aria-label="−10 m²" onClick={() => stepM2(-10)}>
                        −
                      </button>
                      <input
                        className="mono"
                        id="calc-m2"
                        inputMode="decimal"
                        value={m2}
                        onChange={(e) => setM2(e.target.value.replace(/[^\d.,]/g, ''))}
                      />
                      <button type="button" aria-label="+10 m²" onClick={() => stepM2(10)}>
                        +
                      </button>
                    </div>
                  </div>
                  <div className="calc-out calc-out--dark">
                    <span className="sps-label">{p.model.calcMolds}</span>
                    <b className="mono">{molds === null ? '—' : num(lang, molds)}</b>
                  </div>
                  <div className="calc-out">
                    <span className="sps-label">{p.model.calcKg}</span>
                    <b className="mono">{weight === null ? '—' : `${num(lang, weight)} ${p.model.keyKg}`}</b>
                  </div>
                </div>
                {molds === null ? <p className="small muted" style={{ margin: 0 }}>{p.model.calcSetNote}</p> : null}
              </div>
              ) : null}

              <div className="desk-cta">
                <button type="button" className="sps-btn sps-btn--primary sps-btn--lg" onClick={() => setLeadOpen(true)}>
                  {p.model.ctaLead}
                </button>
                <div style={{ display: 'flex', gap: 10 }}>
                  <button
                    type="button"
                    className={`sps-btn ${inList ? 'sps-btn--dark' : 'sps-btn--outline'}`}
                    onClick={toggleList}
                    style={{ flex: 1 }}
                  >
                    {inList ? p.model.ctaListOn : p.model.ctaList}
                  </button>
                  <button
                    type="button"
                    className={`sps-btn ${inCompare ? 'sps-btn--dark' : 'sps-btn--outline'}`}
                    onClick={() => compare.toggle(model.slug)}
                    style={{ flex: 1 }}
                  >
                    {inCompare ? p.model.ctaCompareOn : p.model.ctaCompare}
                  </button>
                </div>
              </div>

              <div className="pd-contact" style={{ display: 'flex', gap: 16, flexWrap: 'wrap', alignItems: 'center', paddingTop: 4, fontSize: 14 }}>
                <a className="mono" style={{ fontSize: 15, fontWeight: 500, color: 'var(--ink)', textDecoration: 'none' }} href={`tel:${CONTACTS_2027.mainPhoneRaw}`}>
                  {CONTACTS_2027.mainPhone}
                </a>
                <a href={CONTACTS_2027.telegramUrl} target="_blank" rel="noopener noreferrer">
                  Telegram
                </a>
                <a href={CONTACTS_2027.whatsappUrl} target="_blank" rel="noopener noreferrer">
                  WhatsApp
                </a>
                <span className="muted">{t.header.hours}</span>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* 3D: qolip / mahsulot / terilgan (faqat 3D modeli bor mahsulotlarda) */}
      <Model3D entry={model3d} lang={lang} />

      {/* Tablar */}
      <section style={{ paddingBottom: 'var(--space-9)' }}>
        <div className="wrap" style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-5)' }}>
          {/* Barcha panellar HTML'da (yashirini `hidden`): tab matni va FAQ qidiruvchiga ko'rinadi,
              FAQPage JSON-LD sahifadagi matnga mos (audit 2026-11-02, SEO). */}
          <div className="tabs" role="tablist">
            {(['spec', 'use', 'delivery', 'faq'] as const).map((k) => (
              <button
                key={k}
                type="button"
                role="tab"
                id={`tab-${k}`}
                aria-selected={tab === k}
                aria-controls={`panel-${k}`}
                className={tab === k ? 'on' : ''}
                onClick={() => setTab(k)}
              >
                {p.model.tabs[k]}
              </button>
            ))}
          </div>

            <div className="spec-split" id="panel-spec" hidden={tab !== 'spec'} role="tabpanel" aria-labelledby="tab-spec">
              <table className="sps-spec">
                <tbody>
                  {specRows.filter((r) => r.v !== '—').map((r) => (
                    <tr key={r.k + r.v}>
                      <th>{r.k}</th>
                      <td>{r.v}</td>
                    </tr>
                  ))}
                  {model.molds.length > 1 ? (
                    <tr>
                      <th>{p.model.spec.setNote}</th>
                      <td>
                        {model.molds.length} · {moldLetters(model)}
                      </td>
                    </tr>
                  ) : null}
                </tbody>
              </table>
              {model.images.tiles.A || model.images.scene ? (
                <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
                  <div
                    className="zoomable"
                    data-zoom={(model.images.tiles.A || model.images.scene) as string}
                    data-lens={(model.images.tiles.A || model.images.scene) as string}
                    data-zoom-alt={`${modelName(model, lang)} — ${p.model.spec.tile}`}
                    data-zoom-bg={isStudioImage(model.images.tiles.A) ? 'light' : undefined}
                    style={{ background: 'var(--surface-alt)', aspectRatio: '4 / 3', display: 'flex', alignItems: 'center', justifyContent: 'center', position: 'relative', overflow: 'hidden' }}
                  >
                    <ZoomButton label={t.a11y.zoom} />
                    <Image quality={90}
                      src={(model.images.tiles.A || model.images.scene) as string}
                      alt={`${modelName(model, lang)} — ${p.model.spec.tile}`}
                      fill
                      sizes="(max-width: 1100px) 100vw, 420px"
                      style={isStudioImage(model.images.tiles.A) ? { objectFit: 'cover' } : { objectFit: 'contain', padding: 16 }}
                      loading="lazy"
                    />
                  </div>
                  <p className="small muted" style={{ margin: 0 }}>
                    {p.model.spec.tileNote}
                  </p>
                </div>
              ) : null}
            </div>

            <div className="g2" id="panel-use" hidden={tab !== 'use'} role="tabpanel" aria-labelledby="tab-use" style={{ gap: 'var(--space-6)' }}>
              {/* Ierarxiya h1 → h2 → h3: panel sarlavhasi tab tugmasida ko'rinadi, bu yerda ekran o'quvchi uchun. */}
              <h2 className="sr-only">{p.model.tabs.use}</h2>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
                <h3 className="h3">{p.model.use.title}</h3>
                <p className="body muted">{useText}</p>
                <h3 className="h3">{p.model.use.title2}</h3>
                <p className="body muted">{p.model.use.laying}</p>
              </div>
              {model.images.scene ? (
                <div
                  className="zoomable"
                  data-zoom={model.images.scene}
                  data-zoom-alt={`${modelName(model, lang)} — ${t.alt.scene}`}
                  style={{ aspectRatio: '4 / 3', overflow: 'hidden', position: 'relative', borderRadius: 'var(--radius-card)' }}
                >
                  <ZoomButton label={t.a11y.zoom} />
                  <Image src={model.images.scene} alt={`${modelName(model, lang)} — ${t.alt.scene}`} fill sizes="(max-width: 1100px) 100vw, 520px" quality={90} style={{ objectFit: 'cover' }} loading="lazy" />
                </div>
              ) : (
                <div className="ph" style={{ aspectRatio: '4 / 3' }}>
                  {model.code || modelName(model, lang)}
                </div>
              )}
            </div>

            <table className="sps-spec" id="panel-delivery" hidden={tab !== 'delivery'} role="tabpanel" aria-labelledby="tab-delivery" style={{ maxWidth: 760 }}>
              <tbody>
                <tr>
                  <th>{p.model.delivery.price}</th>
                  <td>{p.model.delivery.priceValue}</td>
                </tr>
                <tr>
                  <th>{p.model.delivery.uz}</th>
                  <td>{p.model.delivery.uzValue}</td>
                </tr>
                <tr>
                  <th>{p.model.delivery.export}</th>
                  <td>{p.model.delivery.exportValue}</td>
                </tr>
                <tr>
                  <th>{p.model.delivery.docs}</th>
                  <td>{p.model.delivery.docsValue}</td>
                </tr>
                <tr>
                  <th>{p.model.delivery.minVolume}</th>
                  <td>{p.partners.who[0].rows[0].v}</td>
                </tr>
              </tbody>
            </table>

            <div id="panel-faq" hidden={tab !== 'faq'} role="tabpanel" aria-labelledby="tab-faq" style={{ maxWidth: 860 }}>
              <h2 className="sr-only">{p.model.tabs.faq}</h2>
              {p.model.faq.map((f, i) => (
                <div className="faq" key={f.q} style={i === p.model.faq.length - 1 ? { borderBottom: '1px solid var(--line)' } : undefined}>
                  <h3 className="h3">{f.q}</h3>
                  <p className="body muted">{f.a}</p>
                </div>
              ))}
            </div>
        </div>
      </section>

      {/* O'xshash modellar */}
      {related.length ? (
        <section className="sec-alt" style={{ paddingBlock: 'var(--space-8)' }}>
          <div className="wrap" style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-5)' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end', flexWrap: 'wrap', gap: 12 }}>
              <h2 className="h1">
                {related.every((r) => r.tiles[0]?.size && r.tiles[0]?.size === model.tiles[0]?.size)
                  ? model.tiles[0]?.size
                  : sectionLabel(model.section, lang)}{' '}
                — {p.model.related}
              </h2>
              <a className="sps-btn sps-btn--link" href={`/${lang}/catalog/${SECTION_SLUGS[model.section]}`}>
                {p.model.relatedAll}
              </a>
            </div>
            <div className="rel">
              {related.map((r) => (
                <a className="rc" key={r.slug} href={`/${lang}/catalog/${SECTION_SLUGS[r.section]}/${r.slug}`}>
                  {modelImage(r) ? (
                    <Image quality={90} src={(r.images.sceneSm || modelImage(r)) as string} alt={modelName(r, lang)} width={400} height={300} sizes="(max-width: 640px) 50vw, (max-width: 1100px) 25vw, 300px" loading="lazy" />
                  ) : (
                    <div className="ph" style={{ aspectRatio: '4 / 3' }}>
                      {r.code || modelName(r, lang)}
                    </div>
                  )}
                  <div>
                    <span className="mono">{r.code ? `№ ${r.code}` : sectionLabel(r.section, lang)}</span>
                    <b>{modelName(r, lang)}</b>
                    <span className="mono">
                      {[r.tiles[0]?.size, modelThickness(r) ? `${modelThickness(r)} mm` : null, modelPerM2(r) ? `${formatNumber(lang, modelPerM2(r))} ${p.model.keyPerUnit}/m²` : null]
                        .filter(Boolean)
                        .join(' · ')}
                    </span>
                  </div>
                </a>
              ))}
            </div>
          </div>
        </section>
      ) : null}

      {/* Mobil sticky panel */}
      <div className="mbar">
        <a
          className="sps-btn sps-btn--outline"
          href={`tel:${CONTACTS_2027.mainPhoneRaw}`}
          aria-label={p.model.callA11y}
          style={{ width: 52, padding: 0, justifyContent: 'center' }}
        >
          <Icon.phone size={20} aria-hidden="true" />
        </a>
        <a
          className="sps-btn sps-btn--outline"
          href={`${CONTACTS_2027.whatsappUrl}?text=${encodeURIComponent(waAboutMessage)}`}
          target="_blank"
          rel="noopener noreferrer"
          aria-label={t.menu.waWrite}
          style={{ width: 52, padding: 0, justifyContent: 'center' }}
        >
          <Icon.whatsapp size={20} aria-hidden="true" />
        </a>
        <button type="button" className={`sps-btn ${inList ? 'sps-btn--dark' : 'sps-btn--outline'}`} onClick={toggleList} style={{ flex: 1 }}>
          {inList ? p.model.ctaListOn : p.model.ctaListShort}
        </button>
        <button type="button" className="sps-btn sps-btn--primary" onClick={() => setLeadOpen(true)} style={{ flex: 1.4 }}>
          {t.catalog.cardRequest}
        </button>
      </div>

      {leadOpen ? <QuickRequestModal key={model.slug} model={model} lang={lang} initialVolume={volume || undefined} onClose={() => setLeadOpen(false)} /> : null}
    </>
  );
}
