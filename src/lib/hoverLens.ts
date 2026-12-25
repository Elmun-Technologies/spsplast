/**
 * Lupa (2026-12-25, egasi: «ustiga borganda lupadek katta bo'lsin»): `data-lens="<asl rasm>"` li oynaga sichqoncha kelsa,
 * rasm shu joyning o'zida kattalashadi va kursor ortidan suriladi. Bosish o'z ishini qiladi (havola yoki to'liq ekran).
 *
 * Butun saytga bitta tinglovchi (`ZoomLayer`). Avval turgan rasm darhol kattalashadi, asl (tiniq) fayl yuklangach ustiga
 * chiqadi. Faqat sichqoncha: sensorli ekranda barmoq bosishi sahifani ochadi, kattalashtirish — to'liq ekran lupasida.
 */
const SCALE = 2;
/** Kursor oyna chetiga yetmasdan rasm cheti ko'rinsin. */
const EDGE = 0.12;

export function attachLens(): () => void {
  if (!window.matchMedia('(hover: hover) and (pointer: fine)').matches) return () => {};
  let host: HTMLElement | null = null;

  const aim = (e: PointerEvent) => {
    if (!host) return;
    const r = host.getBoundingClientRect();
    const at = (v: number, size: number) => Math.min(1, Math.max(0, (v / size - EDGE) / (1 - 2 * EDGE))) * 100;
    host.style.setProperty('--lx', `${at(e.clientX - r.left, r.width).toFixed(2)}%`);
    host.style.setProperty('--ly', `${at(e.clientY - r.top, r.height).toFixed(2)}%`);
  };

  const leave = () => {
    if (!host) return;
    delete host.dataset.lensOn;
    host = null;
  };

  const enter = (el: HTMLElement, e: PointerEvent) => {
    leave();
    host = el;
    el.style.setProperty('--lz', String(SCALE));
    aim(e);
    el.dataset.lensOn = '1';
    const src = el.dataset.lens as string;
    const base = el.querySelector<HTMLImageElement>('img:not([data-lens-hi])');
    const old = el.querySelector<HTMLImageElement>('img[data-lens-hi]');
    if (!base || old?.getAttribute('src') === src) return;
    old?.remove();
    delete el.dataset.lensHi;
    const css = getComputedStyle(base);
    const hi = new Image();
    hi.dataset.lensHi = '1';
    hi.alt = '';
    hi.setAttribute('aria-hidden', 'true');
    hi.style.objectFit = css.objectFit;
    hi.style.padding = css.padding;
    hi.onload = () => {
      if (hi.isConnected) el.dataset.lensHi = '1';
    };
    hi.src = src;
    base.after(hi);
  };

  const onOver = (e: PointerEvent) => {
    if (e.pointerType !== 'mouse') return;
    const t = e.target as HTMLElement | null;
    // Lupa ustidagi tugmalar (masalan «kattalashtirish») rasmni siljitmasin.
    const el = t?.closest<HTMLElement>('[data-lens]') ?? null;
    if (el === host) return;
    if (el) enter(el, e);
    else leave();
  };
  const onMove = (e: PointerEvent) => aim(e);

  document.addEventListener('pointerover', onOver);
  document.addEventListener('pointermove', onMove, { passive: true });
  document.documentElement.addEventListener('pointerleave', leave);
  return () => {
    leave();
    document.removeEventListener('pointerover', onOver);
    document.removeEventListener('pointermove', onMove);
    document.documentElement.removeEventListener('pointerleave', leave);
  };
}
