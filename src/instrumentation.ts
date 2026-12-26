/** Server ishga tushganda bir marta: rasm keshini isitish (src/server/imageWarmup.ts). */
export async function register() {
  if (process.env.NEXT_RUNTIME !== 'nodejs' || process.env.NODE_ENV !== 'production') return;
  if (process.env.NEXT_PHASE === 'phase-production-build') return;
  if (process.env.CI || process.env.IMAGE_WARMUP === '0') return;
  const { startImageWarmup } = await import('./server/imageWarmup');
  // Kutilmaydi: server so'rovlarni darhol qabul qilsin.
  void startImageWarmup().catch((e) => console.warn('[rasm-kesh]', e instanceof Error ? e.message : e));
}
