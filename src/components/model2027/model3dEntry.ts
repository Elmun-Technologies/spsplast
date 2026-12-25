import { MODEL3D } from './model3d.generated';
import { MODEL3D_PHOTOS } from './model3d-photos.generated';
import { TERING_HOLES } from './tering-holes.generated';
import { DETAL3D } from './detal3d.generated';

export type Model3DEntry = {
  id: string;
  have: string[];
  poster: boolean;
  photos: string[];
  hole?: [number, number, number] | null;
  detal: boolean;
};

/**
 * Faqat SERVERDA: bitta modelning 3D yozuvi. Ro'yxatlar (~53 KB) mijozga tushmasin —
 * aks holda har model sahifasi 200 KB JS chegarasidan oshadi (2026-12-25).
 */
export function model3dEntry(slug: string): Model3DEntry | null {
  const e = (MODEL3D as Record<string, { id: string; have: string[]; poster: boolean }>)[slug];
  if (!e) return null;
  return {
    ...e,
    photos: MODEL3D_PHOTOS[e.id] ?? [],
    ...(e.id in TERING_HOLES ? { hole: TERING_HOLES[e.id] } : {}),
    detal: DETAL3D.includes(e.id),
  };
}
