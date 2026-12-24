/**
 * Fasad konstruktorining devori: tanlangan mahsulotlarga qarab har bir detalning joyi (mm, koordinata boshi — chap past burchak).
 * Sof hisob — brauzersiz sinaladi (tests/fasadLego.test.js). Detal o'lchamlari katalogdagidek; faqat qator oxirida kesiladi.
 */
import { BY_ID, type Cat, type Piece } from './pieces.ts';

export type Sel = Record<Cat, string>;
export type Rect = { x: number; y: number; w: number; h: number };
/** x/y — markaz; w/h — devordagi eni/bo'yi; rot — chorak burilishlar soni (soatga teskari); flip — tepasi pastga. */
export type Slot = { cat: Cat; x: number; y: number; w: number; h: number; rot: number; flip?: boolean; top?: boolean };
export type Layout = { w: number; h: number; plinth: number; slots: Slot[]; field: Rect; band: Rect; holes: Rect[]; win: Rect; cornice: number };

export const CATS: Cat[] = ['wall', 'decor', 'pilaster', 'capital', 'cornice', 'trim', 'wincap', 'lintel', 'plinth'];
export const DEFAULT_SEL: Sel = {
  wall: 'tp-003', decor: 'fsd-010', pilaster: 'pl-012', capital: 'kpl-005', cornice: 'krn-004_35',
  trim: 'pl-009', wincap: 'kpl-007', lintel: 'krn-004_18', plinth: 'sl-002',
};
export const W = 5800;
export const H = 4300;
const WIN_W = 1300;
const WIN_H = 1450;
const CAP = 125;
/** Naqshi uzunasiga bir xil bo'lmagan karnizlar: kesilmaydi, qator bo'ylab teng bo'linadi. */
const PATTERNED = new Set(['krn-011', 'tishli-karniz']);
/** Tepasi alohida detal (`<id>-t`): ramka yoki ariqchalar uchi yopiladi. */
export const FRAMED = new Set(['pl-009', 'pl-010', 'pl-011', 'pl-012', 'pl-013', 'pl-015']);
/** Ichida g'isht naqshi bor panellar chorak panelga suriladi, qolganlari yarimga. */
const QUARTER = new Set(['tp-001', 'tp-007']);

/** Kapitel va pilyastra bir-biriga mos kelsin: 40 sm pilyastraga 45 sm kapitel va hokazo. */
export function fitSel(sel: Sel, changed?: Cat): Sel {
  const s = { ...sel };
  const pw = BY_ID[s.pilaster].gw;
  const fit = BY_ID[s.capital].fit;
  if (fit === pw) return s;
  if (changed === 'capital') s.pilaster = { 200: 'pl-007', 250: 'pl-010', 300: 'pl-011', 400: 'pl-012', 500: 'pl-013' }[fit ?? 400] ?? s.pilaster;
  else s.capital = { 200: 'kpl-002', 250: 'kpl-003', 300: 'kpl-004', 400: 'kpl-005', 500: 'kpl-006' }[pw] ?? s.capital;
  return s;
}

const placed = (p: Piece, vertical: boolean) => {
  const turn = vertical ? p.gw > p.gh : p.gh > p.gw;
  return { w: turn ? p.gh : p.gw, h: turn ? p.gw : p.gh, rot: turn ? 1 : 0 };
};

/** Uzun profil qatori: butun detallar + oxirgisi kesilgan. */
function run(p: Piece, len: number) {
  const L = Math.max(p.gw, p.gh);
  if (PATTERNED.has(p.id)) {
    const n = Math.round(len / L) || 1;
    return Array.from({ length: n }, (_, i) => ({ a: (i * len) / n, l: len / n }));
  }
  const out: { a: number; l: number }[] = [];
  for (let a = 0; a < len - 1; a += L) out.push({ a, l: Math.min(L, len - a) });
  return out;
}

const cover = (s: Rect, r: Rect) => Math.max(0, Math.min(s.x + s.w, r.x + r.w) - Math.max(s.x, r.x)) * Math.max(0, Math.min(s.y + s.h, r.y + r.h) - Math.max(s.y, r.y));

export function layout(sel: Sel): Layout {
  const p = (c: Cat) => BY_ID[sel[c]];
  const slots: Slot[] = [];
  const pw = p('pilaster').gw;
  const ck = p('cornice').gh;
  const hs = p('plinth').gh;
  const d = p('decor');
  const bw = d.gw === 500 ? 1000 : d.gw;
  const y0 = hs;
  const y1 = H - ck;
  const band: Rect = { x: pw, y: y0, w: bw, h: y1 - y0 };
  const field: Rect = { x: 2 * pw + bw, y: y0, w: W - 3 * pw - bw, h: y1 - y0 };

  // Sokol: butun son detal (eni 4% gacha moslanadi)
  const n = Math.round(W / p('plinth').gw);
  for (let i = 0; i < n; i++) slots.push({ cat: 'plinth', x: ((i + 0.5) * W) / n, y: hs / 2, w: W / n, h: hs, rot: 0 });

  // Tom osti karnizi
  for (const { a, l } of run(p('cornice'), W)) slots.push({ cat: 'cornice', x: a + l / 2, y: H - ck / 2, w: l, h: ck, rot: 0 });

  // Pilyastralar: baza, tana (tepadan pastga), kapitel
  const cap = p('capital');
  for (const x of [pw / 2, pw + bw + pw / 2, W - pw / 2]) {
    slots.push({ cat: 'capital', x, y: y0 + CAP / 2, w: cap.gw, h: CAP, rot: 0, flip: cap.id === 'kpl-008' });
    slots.push({ cat: 'capital', x, y: y1 - CAP / 2, w: cap.gw, h: CAP, rot: 0, flip: cap.id !== 'kpl-008' });
    run(p('pilaster'), y1 - y0 - 2 * CAP).forEach(({ a, l }, i) => slots.push({ cat: 'pilaster', x, y: y1 - CAP - a - l / 2, w: pw, h: l, rot: 0, top: i === 0 && FRAMED.has(sel.pilaster) }));
  }

  // Deraza: ikki yon, kichik kapitel/baza, tepasi va osti
  const tr = p('trim');
  const tw = Math.min(tr.gw, tr.gh);
  const cx = field.x + field.w / 2;
  const lh = p('lintel').gh;
  const wy = y0 + Math.max(420, Math.min(620, y1 - y0 - WIN_H - 2 * lh - 180));
  const win: Rect = { x: cx - WIN_W / 2, y: wy, w: WIN_W, h: WIN_H };
  const wc = p('wincap');
  for (const s of [-1, 1]) {
    const x = cx + s * (WIN_W / 2 + tw / 2);
    const t = placed(tr, true);
    slots.push({ cat: 'trim', x, y: wy + WIN_H / 2, w: tw, h: WIN_H - 2 * CAP, rot: t.rot, top: FRAMED.has(tr.id) });
    slots.push({ cat: 'wincap', x, y: wy + CAP / 2, w: wc.gw, h: CAP, rot: 0, flip: wc.id === 'kpl-007' });
    slots.push({ cat: 'wincap', x, y: wy + WIN_H - CAP / 2, w: wc.gw, h: CAP, rot: 0, flip: wc.id !== 'kpl-007' });
  }
  const lw = WIN_W + 2 * tw + 160;
  for (const y of [wy - lh / 2, wy + WIN_H + lh / 2]) for (const { a, l } of run(p('lintel'), lw)) slots.push({ cat: 'lintel', x: cx - lw / 2 + a + l / 2, y, w: l, h: lh, rot: 0 });
  const holes: Rect[] = [
    { x: win.x - tw, y: wy, w: WIN_W + 2 * tw, h: WIN_H },
    { x: cx - lw / 2, y: wy - lh, w: lw, h: lh },
    { x: cx - lw / 2, y: wy + WIN_H, w: lw, h: lh },
  ];

  // Naqshli tasma
  const dp = placed(d, false);
  for (let r = 0; r * dp.h < band.h - 1; r++) for (let c = 0; c * dp.w < bw - 1; c++) {
    // Piramida 4 xil burilib teriladi — katalogdagidek yulduz chiqadi
    const rot = d.id === 'fsd-015' ? [0, 3, 1, 2][(r % 2) * 2 + (c % 2)] : dp.rot;
    slots.push({ cat: 'decor', x: band.x + (c + 0.5) * dp.w, y: band.y + (r + 0.5) * dp.h, w: dp.w, h: dp.h, rot });
  }

  // Devor panellari: qatorlar surilib teriladi
  const wp = p('wall');
  const wd = placed(wp, false);
  for (let r = 0; r * wd.h < field.h - 1; r++) {
    const off = r % 2 ? (QUARTER.has(wp.id) ? wd.w / 4 : wd.w / 2) : 0;
    for (let x = field.x - off; x < field.x + field.w - 1; x += wd.w) {
      const s: Rect = { x, y: field.y + r * wd.h, w: wd.w, h: wd.h };
      const seen = cover(s, field) - holes.reduce((a, q) => a + cover(s, q), 0);
      if (seen > 0.02 * s.w * s.h) slots.push({ cat: 'wall', x: x + wd.w / 2, y: s.y + wd.h / 2, w: wd.w, h: wd.h, rot: wd.rot });
    }
  }
  return { w: W, h: H, plinth: hs, slots, field, band, holes, win, cornice: ck };
}

/** Nuqta ostidagi detal: kichik va oldinda turganlari birinchi. */
export const PICK_ORDER: Cat[] = ['wincap', 'lintel', 'trim', 'capital', 'pilaster', 'cornice', 'plinth', 'decor', 'wall'];
export const inRect = (r: Rect, x: number, y: number) => x >= r.x && x <= r.x + r.w && y >= r.y && y <= r.y + r.h;
export function pick(l: Layout, x: number, y: number): number {
  for (const c of PICK_ORDER) {
    if (c === 'wall' && (!inRect(l.field, x, y) || l.holes.some((q) => inRect(q, x, y)))) continue;
    if (c === 'decor' && !inRect(l.band, x, y)) continue;
    const i = l.slots.findIndex((s) => s.cat === c && Math.abs(x - s.x) <= s.w / 2 && Math.abs(y - s.y) <= s.h / 2);
    if (i >= 0) return i;
  }
  return -1;
}
