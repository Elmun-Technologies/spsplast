import type { L3 } from './pieces.ts';

/**
 * Konstruktordagi uy devori nimadan qurilgan — bosma katalog 3-betidagi olti asos. `mm` — fakturaning haqiqiy eni
 * (`public/3d/fasad-lego/devor-<id>.webp`, generator: scripts/3d/fasad-lego/walls.py). `glue` — ustiga surtiladigan qatlam.
 */
export type WallId = 'samon' | 'gisht' | 'suvoq' | 'penoblok' | 'shlakoblok' | 'osb';
export type Wall = { id: WallId; mm: number; name: L3; note: L3; glue: 'cement' | 'foam' };

export const WALLS: Wall[] = [
  {
    id: 'gisht', mm: 1400, glue: 'cement', name: { uz: 'G‘isht devor', ru: 'Кирпичная стена', en: 'Brick wall' },
    note: { uz: 'To‘g‘ridan-to‘g‘ri g‘ishtga, qurilish bosqichidayoq o‘rnatsa bo‘ladi.', ru: 'Крепится прямо на кирпич, можно уже на этапе стройки.', en: 'Fixed straight onto the brick, even while the house is being built.' },
  },
  {
    id: 'samon', mm: 2000, glue: 'cement', name: { uz: 'Samon devor', ru: 'Саманная стена', en: 'Adobe wall' },
    note: { uz: 'Loy devorning o‘ziga o‘rnatiladi: yangi qurilishda ham, eski uyni yangilashda ham.', ru: 'Крепится прямо на саман: и в новом доме, и при обновлении старого.', en: 'Fixed onto the adobe itself, in a new build or when renewing an old house.' },
  },
  {
    id: 'suvoq', mm: 1500, glue: 'cement', name: { uz: 'Shtukaturkali devor', ru: 'Оштукатуренная стена', en: 'Plastered wall' },
    note: { uz: 'Suvalgan tekis devorga to‘g‘ridan-to‘g‘ri o‘rnatiladi.', ru: 'Крепится прямо на ровную оштукатуренную стену.', en: 'Fixed straight onto an even plastered wall.' },
  },
  {
    id: 'penoblok', mm: 2400, glue: 'cement', name: { uz: 'Penoblok, gazoblok', ru: 'Пеноблок, газоблок', en: 'Aerated block' },
    note: { uz: 'Tayyor asosga to‘g‘ridan-to‘g‘ri o‘rnatiladi.', ru: 'Крепится прямо на готовое основание.', en: 'Fixed straight onto the ready surface.' },
  },
  {
    id: 'shlakoblok', mm: 2000, glue: 'cement', name: { uz: 'Shlakoblok', ru: 'Шлакоблок', en: 'Cinder block' },
    note: { uz: 'Tayyor asosga oson o‘rnatiladi.', ru: 'Легко крепится на готовое основание.', en: 'Easily fixed onto the ready surface.' },
  },
  {
    id: 'osb', mm: 2500, glue: 'foam', name: { uz: 'OSB panel', ru: 'Плита OSB', en: 'OSB board' },
    note: { uz: 'Ko‘pik yelim (penokley) bilan yopishtiriladi.', ru: 'Приклеивается на клей-пену.', en: 'Bonded with foam adhesive.' },
  },
];
export const WALL_BY_ID = Object.fromEntries(WALLS.map((w) => [w.id, w])) as Record<WallId, Wall>;
