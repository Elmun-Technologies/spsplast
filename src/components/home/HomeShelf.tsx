'use client';

import dynamic from 'next/dynamic';
import { useRef, useState } from 'react';
import type { Model } from '@/lib/catalogCore';
import type { Locale } from '@/lib/i18n';
import { ProductCard } from '@/components/catalog2027/ProductCard';
import { Icon } from '@/components/site/icons';

const QuickRequestModal = dynamic(
  () => import('@/components/catalog2027/QuickRequestModal').then((m) => m.QuickRequestModal),
  { ssr: false },
);
const QuickViewModal = dynamic(
  () => import('@/components/catalog2027/QuickViewModal').then((m) => m.QuickViewModal),
  { ssr: false },
);

/**
 * Bosh sahifa "polkasi" (santehnika-online uslubi): sarlavha + "Hammasi" + gorizontal aylanadigan
 * kartochkalar qatori. Kartochka — katalogdagi `ProductCard` (zayafka / solishtirish / tez ko'rish bir xil).
 */
export function HomeShelf({
  id,
  lang,
  eyebrow,
  title,
  allLabel,
  allHref,
  models,
  labels,
}: {
  id?: string;
  lang: Locale;
  eyebrow?: string;
  title: string;
  allLabel: string;
  allHref: string;
  models: Model[];
  labels: { prev: string; next: string };
}) {
  const [requestModel, setRequestModel] = useState<Model | null>(null);
  const [quickModel, setQuickModel] = useState<Model | null>(null);
  const track = useRef<HTMLDivElement>(null);

  const scroll = (dir: 1 | -1) => {
    const el = track.current;
    if (!el) return;
    el.scrollBy({ left: dir * el.clientWidth * 0.9, behavior: 'smooth' });
  };

  return (
    <section className="hm2-shelf" id={id} aria-label={title}>
      <div className="hm2-shelf__head">
        <div>
          {eyebrow ? <p className="sps-eyebrow">{eyebrow}</p> : null}
          <h2 className="hm2-h2">{title}</h2>
        </div>
        <div className="hm2-shelf__nav">
          <a className="hm-link" href={allHref}>
            {allLabel}
            <Icon.arrowRight width={16} height={16} strokeWidth={2} aria-hidden="true" />
          </a>
          <button type="button" className="hm2-arrow hm2-arrow--inline hm2-arrow--prev" aria-label={labels.prev} onClick={() => scroll(-1)}>
            <Icon.arrowRight width={18} height={18} strokeWidth={2} aria-hidden="true" />
          </button>
          <button type="button" className="hm2-arrow hm2-arrow--inline" aria-label={labels.next} onClick={() => scroll(1)}>
            <Icon.arrowRight width={18} height={18} strokeWidth={2} aria-hidden="true" />
          </button>
        </div>
      </div>
      <div className="hm2-shelf__track" ref={track}>
        {models.map((m) => (
          <div className="hm2-shelf__item" key={m.slug}>
            <ProductCard model={m} lang={lang} onRequest={setRequestModel} onQuick={setQuickModel} />
          </div>
        ))}
      </div>

      {requestModel ? (
        <QuickRequestModal key={requestModel.slug} model={requestModel} lang={lang} onClose={() => setRequestModel(null)} />
      ) : null}
      {quickModel ? (
        <QuickViewModal
          key={`q-${quickModel.slug}`}
          model={quickModel}
          lang={lang}
          onClose={() => setQuickModel(null)}
          onRequest={(m) => {
            setQuickModel(null);
            setRequestModel(m);
          }}
        />
      ) : null}
    </section>
  );
}
