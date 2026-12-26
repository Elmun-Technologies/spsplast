'use client';

import Image from 'next/image';
import { useEffect, useRef, useState } from 'react';
import { Icon } from '@/components/site/icons';

export type StageItem = {
  slug: string;
  name: string;
  href: string;
  scene: string;
  mold: string;
  /** Terilgan rasmning ko'rinadigan qismi (object-position). */
  pos?: string;
  size: string | null;
  per: string | null;
};

type Labels = {
  stage: string;
  mold: string;
  result: string;
  perM2: string;
  pcs: string;
  open: string;
  pause: string;
  play: string;
};

const AUTOPLAY_MS = 6000;

/**
 * Bosh sahifa sahnasi: chapda qolip, ortida undan terilgan hovli. Qolip almashsa, natija ham almashadi —
 * sayt nima sotishini bitta kadrda ko'rsatadi. Birinchi juftlik SSR'da (LCP); qolganlari navbati
 * yaqinlashganda yuklanadi. Avtomatik almashish: sichqoncha/fokus ustida, "To'xtatish" tugmasi bilan
 * va `prefers-reduced-motion` da to'xtaydi.
 */
export function MoldStage({ items, labels }: { items: StageItem[]; labels: Labels }) {
  const [active, setActive] = useState(0);
  const [prev, setPrev] = useState<number | null>(null);
  const [loaded, setLoaded] = useState<number[]>([0]);
  const [playing, setPlaying] = useState(false);
  const hold = useRef(false);
  const n = items.length;

  const load = (k: number) => setLoaded((a) => (a.includes(k) ? a : [...a, k]));
  const show = (k: number) => {
    if (k === active) return;
    load(k);
    setPrev(active);
    setActive(k);
  };

  // Avtomatik almashish gidratatsiyadan keyin yoqiladi: harakatni kamaytirish so'ralgan bo'lsa — hech qachon.
  useEffect(() => {
    if (n < 2 || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const id = window.setTimeout(() => setPlaying(true), 1500);
    return () => window.clearTimeout(id);
  }, [n]);

  useEffect(() => {
    if (!playing) return;
    const next = (active + 1) % n;
    const pre = window.setTimeout(() => load(next), 1500);
    const id = window.setInterval(() => {
      if (hold.current || document.visibilityState !== 'visible') return;
      setPrev(active);
      setActive(next);
      load(next);
    }, AUTOPLAY_MS);
    return () => {
      window.clearTimeout(pre);
      window.clearInterval(id);
    };
  }, [playing, active, n]);

  const cur = items[active];
  const layer = (k: number) => (k === active ? ` is-on${prev === null ? '' : ' is-in'}` : k === prev ? ' is-out' : '');

  return (
    <div
      className="hx-stage"
      role="group"
      aria-label={labels.stage}
      onMouseEnter={() => (hold.current = true)}
      onMouseLeave={() => (hold.current = false)}
      onFocus={() => (hold.current = true)}
      onBlur={() => (hold.current = false)}
    >
      <div className="hx-stage__view">
        <a className="hx-stage__scene" href={cur.href}>
          {items.map((it, k) =>
            loaded.includes(k) ? (
              <span key={it.slug} className={`hx-stage__layer${layer(k)}`}>
                <Image
                  src={it.scene}
                  alt={`${labels.result}: ${it.name}`}
                  fill
                  sizes="(max-width: 760px) 80vw, (max-width: 1100px) 84vw, 560px"
                  quality={90}
                  priority={k === 0}
                  fetchPriority={k === 0 ? 'high' : undefined}
                  className="cover"
                  style={it.pos ? { objectPosition: it.pos } : undefined}
                />
              </span>
            ) : null,
          )}
          <span className="hx-stage__tag hx-stage__tag--result" aria-hidden="true">{labels.result}</span>
        </a>
        <div className="hx-stage__mold" aria-hidden="true">
          {items.map((it, k) =>
            loaded.includes(k) ? (
              <span key={it.slug} className={`hx-stage__cut${layer(k)}`}>
                <Image src={it.mold} alt={`${labels.mold}: ${it.name}`} fill sizes="(max-width: 760px) 46vw, 340px" quality={90} loading="eager" />
              </span>
            ) : null,
          )}
          <span className="hx-stage__tag">{labels.mold}</span>
        </div>
      </div>

      <div className="hx-stage__bar">
        <p className="hx-stage__info">
          <b>{cur.name}</b>
          {cur.size ? <span>{cur.size}</span> : null}
          {cur.per ? (
            <span>
              {labels.perM2}: {cur.per} {labels.pcs}
            </span>
          ) : null}
        </p>
        <a className="hm-link hx-stage__open" href={cur.href}>
          {labels.open}
          <Icon.arrowRight width={16} height={16} strokeWidth={2} aria-hidden="true" />
        </a>
        <div className="hx-stage__picks">
          {items.map((it, k) => (
            <button
              key={it.slug}
              type="button"
              className="hx-pick"
              aria-pressed={k === active}
              aria-label={it.name}
              onMouseEnter={() => load(k)}
              onClick={() => {
                setPlaying(false);
                show(k);
              }}
            >
              <Image src={it.mold} alt="" fill sizes="64px" loading="lazy" />
            </button>
          ))}
          <button type="button" className="hx-play" aria-label={playing ? labels.pause : labels.play} onClick={() => setPlaying((v) => !v)}>
            {playing ? (
              <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
                <path d="M6 4h4v16H6zM14 4h4v16h-4z" />
              </svg>
            ) : (
              <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
                <path d="M7 4v16l13-8z" />
              </svg>
            )}
          </button>
        </div>
      </div>
    </div>
  );
}
