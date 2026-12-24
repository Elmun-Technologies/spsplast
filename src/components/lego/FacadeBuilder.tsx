'use client';

import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Camera, House } from 'lucide-react';
import type { Locale } from '@/lib/i18n';
import { useRequestList } from '@/lib/store/spsLists';
import { BY_ID, PIECES, type Cat } from './pieces.ts';
import { CATS, DEFAULT_SEL, fitSel, type Sel } from './layout.ts';
import { COLORS, TABS, TEXT } from './text';
import { WALLS, WALL_BY_ID, type WallId } from './walls.ts';
import type { Counts, Engine, Paint } from './engine';

export type PieceLinks = Record<string, { href: string; slug: string; code: string | null; name: string }>;

const START_PAINT = Object.fromEntries(CATS.map((c) => [c, c === 'plinth' ? COLORS[3].hex : COLORS[0].hex])) as Paint;
const tabOf = (c: Cat) => TABS.find((t) => t.cats.includes(c)) ?? TABS[0];

/** QR (`/q/<kod>` → `?m=<kod>`): katalogdagi mahsulot shu yerda tanlangan holda ochiladi. */
function fromUrl(): string | null {
  const m = new URLSearchParams(window.location.search).get('m')?.toLowerCase() ?? '';
  return BY_ID[m] ? m : null;
}

export function FacadeBuilder({ lang, links }: { lang: Locale; links: PieceLinks }) {
  const t = TEXT[lang];
  const [sel, setSel] = useState<Sel>(DEFAULT_SEL);
  const [cat, setCat] = useState<Cat>('wall');
  const [wall, setWall] = useState<WallId>('gisht');
  const [paint, setPaint] = useState<Paint>(START_PAINT);
  const [counts, setCounts] = useState<Counts | null>(null);
  const [state, setState] = useState<'loading' | 'ready' | 'nogl' | 'load'>('loading');
  const view = useRef<HTMLDivElement>(null);
  const eng = useRef<Engine | null>(null);
  const tray = useRef<HTMLDivElement>(null);
  const tabs = useRef<HTMLDivElement>(null);
  const float = useRef<HTMLDivElement>(null);
  const drag = useRef<{ id: number; piece: string; x: number; y: number; on: boolean } | null>(null);
  const request = useRequestList();
  const tab = tabOf(cat);
  const list = useMemo(() => PIECES.filter((p) => tab.cats.includes(p.cat)), [tab]);

  useEffect(() => {
    const m = fromUrl();
    const c: Cat = m ? BY_ID[m].cat : 'wall';
    const start = m ? fitSel({ ...DEFAULT_SEL, [c]: m }, c) : DEFAULT_SEL;
    setSel(start);
    setCat(c);
    let dead = false;
    import('./engine').then(({ mount }) => {
      if (dead || !view.current) return;
      eng.current = mount(view.current, {
        sel: start,
        paint: START_PAINT,
        wall: 'gisht',
        active: c,
        onChange: setCounts,
        onPickCat: setCat,
        onFail: setState,
        onReady: () => {
          setState('ready');
          // Bir qismi o'zi terilib ko'rsatadi: devor, yelim, panel
          eng.current?.demo(c);
        },
      });
    }).catch(() => !dead && setState('load'));
    return () => {
      dead = true;
      eng.current?.dispose();
      eng.current = null;
    };
  }, []);

  useEffect(() => {
    // Tanlangan tab va kartochka ko'rinsin (faqat lenta suriladi, sahifa emas)
    const center = (box: HTMLElement | null, el: HTMLElement | null) => box && el && box.scrollTo({ left: el.offsetLeft - (box.clientWidth - el.offsetWidth) / 2, top: el.offsetTop - box.clientHeight / 2 });
    center(tray.current, tray.current?.querySelector<HTMLElement>('[aria-checked="true"]') ?? null);
    center(tabs.current, tabs.current?.querySelector<HTMLElement>('[aria-selected="true"]') ?? null);
  }, [tab]);

  const go = useCallback((c: Cat) => {
    setCat(c);
    eng.current?.setActive(c);
  }, []);

  const choose = useCallback((id: string) => {
    const c = BY_ID[id].cat;
    go(c);
    setSel((s) => {
      if (s[c] === id) return s;
      const next = fitSel({ ...s, [c]: id }, c);
      eng.current?.select(next);
      return next;
    });
  }, [go]);

  const color = (hex: string) => {
    const next = { ...paint };
    for (const c of tab.cats) next[c] = hex;
    setPaint(next);
    eng.current?.setPaint(next);
  };

  // Kartochkani devorga sudrash (barmoq yuqoriga tortilsa); oddiy bosish — tanlash, tanlanganini bosish — navbatdagi joyga qo'yish
  const down = (e: React.PointerEvent, id: string) => {
    if (e.pointerType === 'mouse' && e.button !== 0) return;
    drag.current = { id: e.pointerId, piece: id, x: e.clientX, y: e.clientY, on: false };
  };
  const move = (e: React.PointerEvent) => {
    const d = drag.current;
    if (!d || d.id !== e.pointerId) return;
    if (!d.on) {
      if (Math.hypot(e.clientX - d.x, e.clientY - d.y) < 8) return;
      d.on = true;
      (e.currentTarget as HTMLElement).setPointerCapture(e.pointerId);
      choose(d.piece);
    }
    const f = float.current;
    if (f) {
      f.hidden = false;
      f.style.transform = `translate(${e.clientX}px, ${e.clientY}px) translate(-50%, -70%)`;
      f.style.backgroundImage = `url(/3d/fasad-lego/${d.piece}.webp)`;
      f.classList.toggle('ok', !!eng.current?.drag(e.clientX, e.clientY, BY_ID[d.piece].cat));
    }
  };
  const end = (e: React.PointerEvent, commit: boolean) => {
    const d = drag.current;
    if (!d || d.id !== e.pointerId) return;
    drag.current = null;
    if (float.current) float.current.hidden = true;
    if (d.on) eng.current?.drop(commit);
  };
  const click = (e: React.MouseEvent, id: string) => {
    // sudrashdan keyingi "click" e'tiborsiz
    if ((e.currentTarget as HTMLElement).dataset.dragged) return;
    if (sel[BY_ID[id].cat] === id && cat === BY_ID[id].cat) eng.current?.placeNext(cat);
    else choose(id);
  };

  const photo = async () => {
    const b = await eng.current?.photo();
    if (!b) return;
    const file = new File([b], 'sps-fasad.jpg', { type: 'image/jpeg' });
    if (/Android|iPhone|iPad/i.test(navigator.userAgent) && navigator.canShare?.({ files: [file] })) {
      await navigator.share({ files: [file] }).catch(() => {});
      return;
    }
    const a = document.createElement('a');
    a.href = URL.createObjectURL(b);
    a.download = file.name;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 5000);
  };

  const cur = BY_ID[sel[cat]];
  const all = counts ? CATS.reduce((a, c) => ({ n: a.n + counts[c].placed, t: a.t + counts[c].total }), { n: 0, t: 0 }) : { n: 0, t: 0 };
  const used = counts ? CATS.filter((c) => counts[c].placed > 0) : [];
  const send = () => {
    for (const c of used) {
      const l = links[sel[c]];
      if (l) request.add({ slug: l.slug, code: l.code, name: l.name });
    }
  };
  const label = (id: string) => `${BY_ID[id].name[lang]}, ${BY_ID[id].size ?? t.ask}`;

  return (
    <>
      <div className="lg">
        <div className="lg-stage">
        <div className="lg-view" ref={view} role="group" aria-label={t.aria}>
          {state !== 'ready' && <div className="lg-msg" role="status">{state === 'loading' ? t.loading : state === 'nogl' ? t.nogl : t.fail}</div>}
          <div className="lg-count" aria-live="polite">{t.count.replace('{n}', String(all.n)).replace('{t}', String(all.t))}</div>
        </div>
        <div className="lg-walls">
          <div role="radiogroup" aria-label={t.wall}>
            {WALLS.map((w) => (
              <button key={w.id} type="button" role="radio" aria-checked={wall === w.id} aria-label={w.name[lang]} title={w.name[lang]} onClick={() => {
                setWall(w.id);
                eng.current?.setWall(w.id);
              }}>
                <i style={{ backgroundImage: `url(/3d/fasad-lego/devor-${w.id}-k.webp)` }} />
              </button>
            ))}
          </div>
          <b key={wall}>{WALL_BY_ID[wall].name[lang]}</b>
        </div>
        <div className="lg-tools">
          <button type="button" onClick={() => eng.current?.home()} aria-label={t.view} title={t.view}><House size={20} aria-hidden /></button>
          <button type="button" onClick={photo} aria-label={t.photo} title={t.photo}><Camera size={20} aria-hidden /></button>
        </div>
        </div>
        <div className="lg-side">
          <div className="lg-tabs" ref={tabs} role="tablist" aria-label={t.parts}>
            {TABS.map((x) => {
              const n = counts ? x.cats.reduce((a, c) => a + counts[c].total - counts[c].placed, 0) : 1;
              return (
                <button key={x.key} type="button" role="tab" id={`lg-tab-${x.key}`} aria-controls="lg-panel" aria-selected={x === tab} onClick={() => go(x.cats[0])}>
                  {x.name[lang]}
                  {n === 0 && <span className="lg-ok" aria-label={t.done}>✓</span>}
                </button>
              );
            })}
          </div>
          <div id="lg-panel" role="tabpanel" aria-labelledby={`lg-tab-${tab.key}`} className="lg-panel">
            <div className="lg-tray" ref={tray} role="radiogroup" aria-label={t.tray}>
              {list.map((p) => (
                <button
                  key={p.id}
                  type="button"
                  role="radio"
                  aria-checked={sel[p.cat] === p.id}
                  aria-label={label(p.id)}
                  className={sel[p.cat] === p.id && p.cat === cat ? 'on' : ''}
                  onPointerDown={(e) => {
                    delete (e.currentTarget as HTMLElement).dataset.dragged;
                    down(e, p.id);
                  }}
                  onPointerMove={(e) => {
                    move(e);
                    if (drag.current?.on) (e.currentTarget as HTMLElement).dataset.dragged = '1';
                  }}
                  onPointerUp={(e) => end(e, true)}
                  onPointerCancel={(e) => end(e, false)}
                  onClick={(e) => click(e, p.id)}
                >
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img src={`/3d/fasad-lego/${p.id}.webp`} alt="" width={110} height={110} loading="lazy" draggable={false} />
                  <span>{p.size ?? p.name[lang]}</span>
                </button>
              ))}
            </div>
            <div className="lg-cur">
              <div>
                <strong>{cur.name[lang]}</strong>
                <span>{cur.size ? `${cur.size} · ${t.depth} ${cur.d} mm` : t.ask}</span>
              </div>
              {links[cur.id] && <a href={links[cur.id].href}>{t.more}</a>}
            </div>
            <div className="lg-colors" role="radiogroup" aria-label={t.color}>
              {COLORS.map((c) => (
                <button key={c.hex} type="button" role="radio" aria-checked={paint[cat] === c.hex} aria-label={c.name[lang]} title={c.name[lang]} onClick={() => color(c.hex)}>
                  <i style={{ background: c.hex }} />
                </button>
              ))}
              <span>{COLORS.find((c) => c.hex === paint[cat])?.name[lang]}</span>
            </div>
          </div>
          <div className="lg-acts">
            <button type="button" className="sps-btn sps-btn--primary" disabled={state !== 'ready'} onClick={() => eng.current?.fill()}>{t.fillAll}</button>
            <button type="button" className="sps-btn sps-btn--outline" disabled={state !== 'ready'} onClick={() => tab.cats.forEach((c) => eng.current?.fill(c))}>{t.fillPart}</button>
            <button type="button" className="sps-btn sps-btn--outline" disabled={!all.n} onClick={() => eng.current?.clear()}>{t.clear}</button>
          </div>
        </div>
      </div>
      <p className="muted lg-hint">{t.hint}</p>
      <ol className="lg-steps" aria-label={t.steps}>
        <li><b>{WALL_BY_ID[wall].name[lang]}</b><span>{WALL_BY_ID[wall].note[lang]}</span></li>
        <li><b>{WALL_BY_ID[wall].glue === 'foam' ? t.foam : t.glue}</b><span>{WALL_BY_ID[wall].glue === 'foam' ? t.foamText : t.glueText}</span></li>
        <li><b>{t.panel}</b><span>{t.panelText}</span></li>
      </ol>
      <section className="lg-used" aria-labelledby="lg-used-h">
        <h2 id="lg-used-h">{t.usedTitle}</h2>
        {used.length === 0 ? (
          <p className="muted">{t.usedEmpty}</p>
        ) : (
          <>
            <ul>
              {used.map((c) => {
                const p = BY_ID[sel[c]];
                const l = links[p.id];
                return (
                  <li key={c}>
                    {/* eslint-disable-next-line @next/next/no-img-element */}
                    <img src={`/3d/fasad-lego/${p.id}.webp`} alt="" width={56} height={56} loading="lazy" />
                    <div>
                      {l ? <a href={l.href}>{p.name[lang]}</a> : <strong>{p.name[lang]}</strong>}
                      <span>{p.size ?? t.ask}</span>
                    </div>
                    <b>{counts![c].placed} {t.pcs}</b>
                  </li>
                );
              })}
            </ul>
            <a className="sps-btn sps-btn--primary" href={`/${lang}/request`} onClick={send}>{t.request}</a>
          </>
        )}
      </section>
      <div ref={float} className="lg-float" hidden aria-hidden />
    </>
  );
}
