import type { Locale } from '@/lib/i18n';
import { getModelBySlug, modelName, modelPath } from '@/lib/catalog2027';
import { MODEL3D } from '@/components/model2027/model3d.generated';
import { PIECES } from './pieces.ts';
import type { PieceLinks } from './FacadeBuilder';

/** Server: konstruktor detali → saytdagi sahifasi (qolip sahifasi, bo'lmasa — tayyor mahsulot). Sahifasi yo'q detal havolasiz qoladi. */
export function pieceLinks(lang: Locale): PieceLinks {
  const slugs = new Map(Object.entries(MODEL3D).map(([slug, e]) => [(e as { id: string }).id, slug]));
  const out: PieceLinks = {};
  for (const p of PIECES) {
    const slug = slugs.get(p.id);
    const m = slug ? (getModelBySlug(slug) ?? getModelBySlug(`${slug}-tayyor`)) : undefined;
    if (m) out[p.id] = { href: `/${lang}${modelPath(m)}`, slug: m.slug, code: m.code ?? null, name: modelName(m, lang) };
  }
  return out;
}

/** Model sahifasidan konstruktorga: shu qolip fasadda bormi. */
export function builderPiece(slug: string): string | null {
  const id = (MODEL3D as Record<string, { id: string }>)[slug.replace(/-tayyor$/, '')]?.id;
  return id && PIECES.some((p) => p.id === id) ? id : null;
}
