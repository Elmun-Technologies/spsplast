'use client';

import Image from 'next/image';
import { useEffect, useRef, useState } from 'react';
import { Icon } from '@/components/site/icons';

export type HeroSlide = {
  img: string;
  /** Rasmning qaysi qismi ko'rinsin (object-position), masalan '50% 60%'. */
  pos?: string;
  eyebrow: string;
  title: string;
  text: string;
  cta: string;
  href: string;
};

const AUTOPLAY_MS = 6500;

/**
 * Bosh sahifa banneri (santehnika-online uslubi, 2026-11-30): katta aylanuvchi rasm + matn.
 * Hamma slaydlar SSR'da (matn HTML'da bor), faqat bittasi ko'rinadi. Avtomatik almashish —
 * sichqoncha/fokus ustida va `prefers-reduced-motion` da to'xtaydi. Birinchi rasm — LCP (priority).
 */
export function HeroSlider({ slides, labels }: { slides: HeroSlide[]; labels: { prev: string; next: string; goTo: string } }) {
  const [i, setI] = useState(0);
  const paused = useRef(false);
  const n = slides.length;

  useEffect(() => {
    if (n < 2 || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const id = window.setInterval(() => {
      if (!paused.current && document.visibilityState === 'visible') setI((x) => (x + 1) % n);
    }, AUTOPLAY_MS);
    return () => window.clearInterval(id);
  }, [n]);

  const go = (k: number) => setI(((k % n) + n) % n);

  return (
    <div
      className="hm2-slider"
      onMouseEnter={() => (paused.current = true)}
      onMouseLeave={() => (paused.current = false)}
      onFocus={() => (paused.current = true)}
      onBlur={() => (paused.current = false)}
      aria-roledescription="carousel"
    >
      {slides.map((s, k) => (
        <a
          key={s.href + k}
          className={`hm2-slide${k === i ? ' is-on' : ''}`}
          href={s.href}
          aria-hidden={k === i ? undefined : true}
          tabIndex={k === i ? undefined : -1}
          aria-roledescription="slide"
        >
          <Image
            src={s.img}
            alt=""
            fill
            sizes="(max-width: 760px) 100vw, (max-width: 1100px) 100vw, 880px"
            priority={k === 0}
            loading={k === 0 ? undefined : 'lazy'}
            quality={90}
            style={{ objectFit: 'cover', objectPosition: s.pos ?? '50% 50%' }}
          />
          <span className="hm2-slide__shade" aria-hidden="true" />
          <span className="hm2-slide__body">
            <span className="hm2-slide__eyebrow">{s.eyebrow}</span>
            <span className="hm2-slide__title">{s.title}</span>
            <span className="hm2-slide__text">{s.text}</span>
            <span className="sps-btn sps-btn--primary hm2-slide__cta">
              {s.cta}
              <Icon.arrowRight width={18} height={18} strokeWidth={2} aria-hidden="true" />
            </span>
          </span>
        </a>
      ))}
      {n > 1 ? (
        <>
          <button type="button" className="hm2-arrow hm2-arrow--prev" aria-label={labels.prev} onClick={() => go(i - 1)}>
            <Icon.arrowRight width={20} height={20} strokeWidth={2} aria-hidden="true" />
          </button>
          <button type="button" className="hm2-arrow hm2-arrow--next" aria-label={labels.next} onClick={() => go(i + 1)}>
            <Icon.arrowRight width={20} height={20} strokeWidth={2} aria-hidden="true" />
          </button>
          <div className="hm2-dots">
            {slides.map((s, k) => (
              <button
                key={k}
                type="button"
                className={k === i ? 'is-on' : undefined}
                aria-label={`${labels.goTo} ${k + 1}: ${s.title}`}
                aria-current={k === i ? 'true' : undefined}
                onClick={() => go(k)}
              />
            ))}
          </div>
        </>
      ) : null}
    </div>
  );
}
