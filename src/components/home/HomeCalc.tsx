'use client';

import Image from 'next/image';
import { useId, useState, type CSSProperties } from 'react';
import { calcMolds, calcWeight, modelName, type Model } from '@/lib/catalogCore';
import type { Locale } from '@/lib/i18n';
import { useRequestList } from '@/lib/store/spsLists';
import { Icon } from '@/components/site/icons';

/** 1100 → "1 100" (bo'linmas bo'shliq bilan). */
const group = (n: number) => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, '\u00a0');

const MIN = 10;
const MAX = 500;
const STEP = 10;

/**
 * Bosh sahifadagi ishlaydigan kalkulyator (oldin faqat bitta tayyor misol matni turardi): model + kunlik m² →
 * qolip soni va vazni. Formula model sahifasidagi bilan bir xil (`calcMolds` / `calcWeight`). Tugma modelni
 * hajmi bilan zayafka ro'yxatiga qo'shib, `/request` ga olib boradi.
 */
export function HomeCalc({
  lang,
  models,
  labels,
}: {
  lang: Locale;
  models: Model[];
  labels: { model: string; volume: string; molds: string; kg: string; pcs: string; kgUnit: string; send: string; moldAlt: string };
}) {
  const [slug, setSlug] = useState(models[0].slug);
  const [m2, setM2] = useState(100);
  const list = useRequestList();
  const id = useId();
  const model = models.find((m) => m.slug === slug) ?? models[0];
  const molds = calcMolds(model, m2);
  const kg = calcWeight(model, m2);

  const save = () => {
    if (list.has(model.slug)) list.update(model.slug, m2);
    else list.add({ slug: model.slug, code: model.code, name: modelName(model, lang), m2 });
  };

  return (
    <div className="hx-calc">
      <fieldset className="hx-calc__models">
        <legend>{labels.model}</legend>
        {models.map((m) => (
          <label key={m.slug}>
            <input type="radio" name={`${id}-model`} value={m.slug} checked={m.slug === slug} onChange={() => setSlug(m.slug)} />
            <span className="hx-calc__cut">
              <Image src={m.images.molds.A as string} alt={labels.moldAlt} fill sizes="110px" quality={90} loading="lazy" />
            </span>
            <span className="hx-calc__name">{modelName(m, lang)}</span>
            <span className="hx-calc__size">{m.tiles[0]?.size}</span>
          </label>
        ))}
      </fieldset>

      <div className="hx-calc__vol">
        <label htmlFor={`${id}-m2`}>{labels.volume}</label>
        <output htmlFor={`${id}-m2`}>{m2} m²</output>
        <input
          id={`${id}-m2`}
          type="range"
          min={MIN}
          max={MAX}
          step={STEP}
          value={m2}
          onChange={(e) => setM2(Number(e.target.value))}
          style={{ '--p': `${((m2 - MIN) / (MAX - MIN)) * 100}%` } as CSSProperties}
        />
      </div>

      <div className="hx-calc__out" aria-live="polite">
        <p>
          <span>{labels.molds}</span>
          <b>{molds ? group(molds) : '—'}</b>
          <span>{labels.pcs}</span>
        </p>
        <p>
          <span>{labels.kg}</span>
          <b>{kg ? group(Math.round(kg)) : '—'}</b>
          <span>{labels.kgUnit}</span>
        </p>
      </div>

      <a className="sps-btn sps-btn--primary sps-btn--lg" href={`/${lang}/request`} onClick={save}>
        {labels.send}
        <Icon.arrowRight width={18} height={18} strokeWidth={2} aria-hidden="true" />
      </a>
    </div>
  );
}
