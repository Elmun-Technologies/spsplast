import Image from 'next/image';
import type { Locale } from '@/lib/i18n';
import { TEXT } from './text';

export const builderHref = (lang: Locale, piece?: string | null) => `/${lang}/facade-builder${piece ? `?m=${piece}` : ''}`;

/** Konstruktorga taklif bloki (bosh sahifa va fasad bo'limlari). Rasm — konstruktorning o'zidan olingan kadr. */
export function FacadePromo({ lang }: { lang: Locale }) {
  const t = TEXT[lang];
  return (
    <a className="lg-promo" href={builderHref(lang)}>
      <span className="lg-promo__img">
        <Image quality={90} src="/images/site/fasad-konstruktor.webp" alt="" fill sizes="(max-width: 760px) 100vw, 700px" loading="lazy" />
      </span>
      <span className="lg-promo__body">
        <b>{t.title}</b>
        <span>{t.band}</span>
        <span className="sps-btn sps-btn--primary">{t.open}</span>
      </span>
    </a>
  );
}

/** Mahsulot sahifasidagi qator: shu mahsulot konstruktorda tanlangan holda ochiladi. */
export function FacadeTry({ lang, piece }: { lang: Locale; piece: string | null }) {
  if (!piece) return null;
  const t = TEXT[lang];
  return (
    <section className="wrap sec rd-cross">
      <div className="ct-note">
        <b>{t.band}</b>
        <a className="sps-btn sps-btn--primary" href={builderHref(lang, piece)}>
          {t.open}
        </a>
      </div>
    </section>
  );
}
