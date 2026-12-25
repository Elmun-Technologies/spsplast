'use client';

import { useEffect, useRef, useState } from 'react';
import type { Locale } from '@/lib/i18n';

/**
 * Fasad qoliplari uchun 3D oyna (2026-12-25, egasi: «qolipligi bilinmayapti», «orqa foni, temirchasi yo‘q»):
 *  - Qolip: beton quyiladi, qotadi, quyma qolipdan chiqib orqasida tik turadi (GLB ichidagi `quyish` animatsiyasi);
 *  - Mahsulot: tik turadi, orqasida asosi va osma plankalar; termopanelda asos tanlanadi (KHR_materials_variants);
 *  - Terilgan: g‘isht devorda.
 * Modellar: `scripts/3d/fasad/gen3d_fasad.py`. Fayl mazmuni o‘zgarsa — `V` ni oshiring (/3d/* 7 kun keshlanadi).
 */
const V = '20261225a';
/** `quyish` oxiri (generatordagi `quyish()` — 6,6 s), sekund. */
const END = 6.55;

type Vec = { x: number; y: number; z: number };
type MV = HTMLElement & {
  loaded: boolean; paused: boolean; currentTime: number; duration: number; variantName: string | null;
  cameraOrbit: string; cameraTarget: string; autoRotate: boolean;
  getDimensions(): Vec; getBoundingBoxCenter(): Vec; getFieldOfView(): number;
  jumpCameraToGoal(): void; resetTurntableRotation(t?: number): void; play(o?: { repetitions: number }): void; pause(): void;
};

const L = {
  uz: { play: 'Quyib ko‘rish', again: 'Qaytadan quyish', mold: 'Faqat qolip', front: 'Old tomoni', back: 'Orqa tomoni', core: 'Asosi', eps: 'Penoplast', wool: 'Bazalt', bar: '3D boshqaruvi' },
  ru: { play: 'Залить форму', again: 'Залить ещё раз', mold: 'Только форма', front: 'Лицевая сторона', back: 'Обратная сторона', core: 'Основа', eps: 'Пенопласт', wool: 'Базальт', bar: 'Управление 3D' },
  en: { play: 'Pour the mold', again: 'Pour again', mold: 'Mold only', front: 'Front', back: 'Back', core: 'Core', eps: 'EPS foam', wool: 'Basalt wool', bar: '3D controls' },
} as const;

/** Qutini kadrga sig‘diradi: `spread` — kamera/model shu burchakkacha (±, gradus) aylansa ham kesilmasin. */
function frame(mv: MV, c: Vec, s: Vec, th: number, ph: number, spread: number, jump: boolean) {
  const b = mv.getBoundingClientRect();
  if (!b.width || !b.height) return;
  const D = Math.PI / 180;
  const tv = Math.tan((mv.getFieldOfView() * D) / 2);
  const tH = tv * (b.width / b.height);
  let R = 0;
  for (let a = th - spread; a <= th + spread; a += 6) {
    const [T, P] = [a * D, ph * D];
    const d = [Math.sin(P) * Math.sin(T), Math.cos(P), Math.sin(P) * Math.cos(T)];
    const r = [Math.cos(T), 0, -Math.sin(T)];
    const u = [-Math.cos(P) * Math.sin(T), Math.sin(P), -Math.cos(P) * Math.cos(T)];
    for (let i = 0; i < 8; i++) {
      const p = [(i & 1 ? 0.5 : -0.5) * s.x, (i & 2 ? 0.5 : -0.5) * s.y, (i & 4 ? 0.5 : -0.5) * s.z];
      const dot = (q: number[]) => p[0] * q[0] + p[1] * q[1] + p[2] * q[2];
      R = Math.max(R, dot(d) + Math.abs(dot(r)) / (tH * 0.92), dot(d) + Math.abs(dot(u)) / (tv * 0.94));
    }
  }
  mv.cameraTarget = `${c.x.toFixed(4)}m ${c.y.toFixed(4)}m ${c.z.toFixed(4)}m`;
  mv.cameraOrbit = `${th}deg ${ph}deg ${R.toFixed(4)}m`;
  if (jump) mv.jumpCameraToGoal();
}

export function Detal3D({ id, tab, lang, poster }: { id: string; tab: string; lang: Locale; poster?: string }) {
  const t = L[lang];
  const ref = useRef<MV | null>(null);
  const [run, setRun] = useState<'mold' | 'pour' | 'done'>('mold');
  const [back, setBack] = useState(false);
  const [core, setCore] = useState<'penoplast' | 'bazalt'>('penoplast');
  const termo = id.startsWith('tp-');

  const view = (jump: boolean, st = run, bk = back) => {
    const mv = ref.current;
    if (!mv?.loaded) return;
    const s = mv.getDimensions();
    const c = mv.getBoundingBoxCenter();
    if (tab === 'qolip' && st !== 'mold') {
      // Yakuniy holat: qolip oldinda, quyma orqasida tik — o‘lchamlari generatordagi `quyish()` bilan bir xil.
      const top = Math.max(s.y, (s.z - 0.03) * 0.99 + 0.02);
      const z0 = -(s.z / 2 + 0.045 + s.y + s.z * 0.17);
      frame(mv, { x: 0, y: top / 2, z: (z0 + s.z / 2) / 2 }, { x: s.x, y: top, z: s.z / 2 - z0 }, 24, 66, 18, jump);
    } else if (tab === 'qolip') frame(mv, c, s, 24, 54, 40, jump);
    else frame(mv, c, s, bk ? 205 : 25, tab === 'mahsulot' ? 76 : 72, tab === 'mahsulot' ? 45 : 30, jump);
  };

  const pour = () => {
    const mv = ref.current;
    if (!mv?.loaded) return;
    // `animation-name` atributda turadi: bu yerda berilsa, model-viewer uni keyinroq cheksiz takror bilan qayta ishga tushiradi.
    mv.currentTime = 0;
    mv.play({ repetitions: 1 });
    setRun('pour');
    view(false, 'pour');
  };
  const moldOnly = () => {
    const mv = ref.current;
    if (!mv) return;
    mv.pause();
    mv.currentTime = 0;
    setRun('mold');
    view(false, 'mold');
  };
  const side = (b: boolean) => {
    const mv = ref.current;
    if (!mv) return;
    mv.autoRotate = false;
    mv.resetTurntableRotation(0);
    setBack(b);
    view(false, run, b);
  };

  useEffect(() => {
    const mv = ref.current;
    if (!mv) return;
    let timer = 0;
    const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const onLoad = () => {
      view(true);
      if (tab === 'mahsulot' && !still) mv.autoRotate = true;
      if (tab === 'qolip' && !still) timer = window.setTimeout(pour, 1400);
    };
    // Quyma qolip orqasida tik turgan holatda qoladi (6,4 s dan keyin harakat yo‘q).
    const hold = () => {
      mv.pause();
      mv.currentTime = END;
      setRun('done');
    };
    const onDone = hold;
    const watch = window.setInterval(() => !mv.paused && mv.currentTime >= END - 0.1 && hold(), 60);
    // Ro‘yxat o‘lchami o‘zgarsa (telefonni aylantirish) kadr qayta hisoblanadi.
    const ro = new ResizeObserver(() => mv.loaded && view(true));
    mv.addEventListener('load', onLoad);
    mv.addEventListener('finished', onDone);
    ro.observe(mv);
    if (mv.loaded) onLoad();
    return () => {
      window.clearTimeout(timer);
      window.clearInterval(watch);
      ro.disconnect();
      mv.removeEventListener('load', onLoad);
      mv.removeEventListener('finished', onDone);
    };
    // Komponent har tab uchun `key` bilan qayta yaratiladi.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const El = 'model-viewer' as unknown as React.ElementType;
  const btn = (label: string, on: boolean | undefined, act: () => void) => (
    <button key={label} type="button" className={`d3-btn${on ? ' is-on' : ''}`} aria-pressed={on} onClick={act}>
      {label}
    </button>
  );
  return (
    <div className="d3">
      <El
        ref={ref}
        src={`/3d/${id}/${tab}.glb?v=${V}`}
        poster={poster}
        camera-controls=""
        touch-action="pan-y"
        shadow-intensity="1.1"
        shadow-softness="0.8"
        environment-image="neutral"
        interaction-prompt="none"
        interpolation-decay="140"
        max-camera-orbit="auto 100deg 12m"
        min-camera-orbit="auto 5deg 0.05m"
        animation-name={tab === 'qolip' ? 'quyish' : undefined}
        variant-name={termo && tab === 'mahsulot' ? core : undefined}
        style={{ width: '100%', height: '100%', background: 'transparent' }}
      />
      {tab === 'terilgan' ? null : (
        <div className="d3-bar" role="group" aria-label={t.bar}>
          {tab === 'qolip' ? (
            <>
              {btn(run === 'mold' ? t.play : t.again, undefined, pour)}
              {run === 'mold' ? null : btn(t.mold, undefined, moldOnly)}
            </>
          ) : (
            <>
              {btn(t.front, !back, () => side(false))}
              {btn(t.back, back, () => side(true))}
              <span className="d3-sep">{t.core}:</span>
              {termo ? (
                <>
                  {btn(t.eps, core === 'penoplast', () => (setCore('penoplast'), side(true)))}
                  {btn(t.wool, core === 'bazalt', () => (setCore('bazalt'), side(true)))}
                </>
              ) : (
                <b>{t.eps}</b>
              )}
            </>
          )}
        </div>
      )}
    </div>
  );
}
