'use client';

import dynamic from 'next/dynamic';
import { useRef, useState, type KeyboardEvent } from 'react';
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

export type HomeTab = { key: string; label: string; href: string; models: Model[] };

/**
 * Bosh sahifa "polkasi": bitta qator, yuqorisida yo'nalish tablari (oldin 4 ta alohida polka bor edi —
 * sahifa bir xil kartochkalar bilan cho'zilib ketardi). HTML'da faqat birinchi panel kartochkalari turadi,
 * qolganlari tab ochilganda chiziladi (yengil HTML va gidratatsiya; bu modellar bo'lim sahifalarida bor).
 * Kartochka katalogdagi `ProductCard` ning o'zi.
 */
export function HomeTabs({
  id,
  lang,
  title,
  tabs,
  labels,
}: {
  id?: string;
  lang: Locale;
  title: string;
  tabs: HomeTab[];
  labels: { prev: string; next: string; all: string };
}) {
  const [on, setOn] = useState(0);
  const [seen, setSeen] = useState<number[]>([0]);
  const [requestModel, setRequestModel] = useState<Model | null>(null);
  const [quickModel, setQuickModel] = useState<Model | null>(null);
  const panels = useRef<(HTMLDivElement | null)[]>([]);
  const btns = useRef<(HTMLButtonElement | null)[]>([]);

  const open = (k: number) => {
    setOn(k);
    setSeen((s) => (s.includes(k) ? s : [...s, k]));
  };

  const scroll = (dir: 1 | -1) => {
    const el = panels.current[on];
    el?.scrollBy({ left: dir * el.clientWidth * 0.9, behavior: 'smooth' });
  };

  const onKey = (e: KeyboardEvent) => {
    const step = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
    if (!step) return;
    e.preventDefault();
    const k = (on + step + tabs.length) % tabs.length;
    open(k);
    btns.current[k]?.focus();
  };

  return (
    <section className="hx-shelf" id={id} aria-label={title}>
      <h2 className="hx-h2">{title}</h2>
      <div className="hx-shelf__head">
        <div className="hx-tabs" role="tablist" aria-label={title} onKeyDown={onKey}>
          {tabs.map((t, k) => (
            <button
              key={t.key}
              ref={(el) => {
                btns.current[k] = el;
              }}
              type="button"
              role="tab"
              id={`hx-tab-${t.key}`}
              aria-controls={`hx-panel-${t.key}`}
              aria-selected={k === on}
              tabIndex={k === on ? 0 : -1}
              onClick={() => open(k)}
            >
              {t.label}
            </button>
          ))}
        </div>
        <div className="hx-shelf__nav">
          <a className="hm-link" href={tabs[on].href}>
            {labels.all}
            <Icon.arrowRight width={16} height={16} strokeWidth={2} aria-hidden="true" />
          </a>
          <button type="button" className="hx-arrow hx-arrow--prev" aria-label={labels.prev} onClick={() => scroll(-1)}>
            <Icon.arrowRight width={18} height={18} strokeWidth={2} aria-hidden="true" />
          </button>
          <button type="button" className="hx-arrow" aria-label={labels.next} onClick={() => scroll(1)}>
            <Icon.arrowRight width={18} height={18} strokeWidth={2} aria-hidden="true" />
          </button>
        </div>
      </div>
      {tabs.map((t, k) => (
        <div
          key={t.key}
          ref={(el) => {
            panels.current[k] = el;
          }}
          className="hx-shelf__track"
          role="tabpanel"
          id={`hx-panel-${t.key}`}
          aria-labelledby={`hx-tab-${t.key}`}
          hidden={k !== on}
        >
          {seen.includes(k)
            ? t.models.map((m) => (
                <div className="hx-shelf__item" key={m.slug}>
                  <ProductCard model={m} lang={lang} onRequest={setRequestModel} onQuick={setQuickModel} />
                </div>
              ))
            : null}
        </div>
      ))}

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
