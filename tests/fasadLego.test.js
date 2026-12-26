// Fasad konstruktori ("Fasadni o'zingiz tering", /facade-builder) va katalog QR'lari (/q/<kod>) — 2026-12-25.
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');

const ROOT = path.join(__dirname, '..');
const DIR = path.join(ROOT, 'public/3d/fasad-lego');
const load = () => Promise.all(['pieces', 'layout', 'relief.generated'].map((f) => import(path.join(ROOT, `src/components/lego/${f}.ts`))));

test('1. Har detalning fayllari bor va yengil; generator ro‘yxati (pieces.json) manbaga mos', async () => {
  const [{ PIECES }, { FRAMED }, { RELIEF }] = await load();
  assert.ok(PIECES.length >= 82, `detallar: ${PIECES.length}`);
  assert.strictEqual(new Set(PIECES.map((p) => p.id)).size, PIECES.length, 'takror id');
  for (const p of PIECES) {
    assert.ok(fs.existsSync(path.join(DIR, `${p.id}.webp`)), `${p.id}: kichik rasm yo‘q`);
    for (const n of FRAMED.has(p.id) ? [p.id, `${p.id}-t`] : [p.id]) {
      const files = [`${n}.glb`, ...(RELIEF.has(n) ? [`${n}-n.webp`, `${n}-c.webp`] : [])];
      for (const f of files) {
        assert.ok(fs.existsSync(path.join(DIR, f)), `${f} yo‘q`);
        assert.ok(fs.statSync(path.join(DIR, f)).size < 320 * 1024, `${f} juda og‘ir`);
      }
    }
  }
  const json = JSON.parse(fs.readFileSync(path.join(ROOT, 'scripts/3d/fasad-lego/pieces.json'), 'utf8'));
  assert.deepStrictEqual(json, PIECES.map(({ id, cat, gw, gh, d }) => ({ id, cat, gw, gh, d })), '`npm run 3d:lego` ni ishga tushiring');
});

test('2. Har bir mahsulot bilan devor to‘g‘ri yig‘iladi: joylar devor ichida, bir-birini bosmaydi, hamma joyi yopiladi', async () => {
  const [{ PIECES, BY_ID }, { layout, fitSel, DEFAULT_SEL, CATS, W, H }] = await load();
  const hit = (a, b) => Math.min(a.x + a.w / 2, b.x + b.w / 2) - Math.max(a.x - a.w / 2, b.x - b.w / 2) > 1 && Math.min(a.y + a.h / 2, b.y + b.h / 2) - Math.max(a.y - a.h / 2, b.y - b.h / 2) > 1;
  for (const p of PIECES) {
    const sel = fitSel({ ...DEFAULT_SEL, [p.cat]: p.id }, p.cat);
    assert.strictEqual(sel[p.cat], p.id);
    assert.strictEqual(BY_ID[sel.capital].fit, BY_ID[sel.pilaster].gw, `${p.id}: kapitel pilyastraga mos emas`);
    const l = layout(sel);
    for (const c of CATS) {
      const s = l.slots.filter((x) => x.cat === c);
      assert.ok(s.length, `${p.id}: ${c} joyi yo‘q`);
      s.forEach((a, i) => s.slice(i + 1).forEach((b) => assert.ok(!hit(a, b), `${p.id}: ${c} joylari ustma-ust`)));
    }
    for (const s of l.slots.filter((x) => !['wall', 'decor', 'capital'].includes(x.cat))) assert.ok(s.x - s.w / 2 > -1 && s.x + s.w / 2 < W + 1 && s.y - s.h / 2 > -1 && s.y + s.h / 2 < H + 1, `${p.id}: ${s.cat} devordan chiqqan`);
    assert.ok(l.holes[1].y > l.field.y && l.holes[2].y + l.holes[2].h < l.field.y + l.field.h, `${p.id}: deraza devorga sig‘maydi`);
    assert.ok(l.field.w > 2600, `${p.id}: devor maydoni tor`);
    // Devor panellari maydonni to'liq yopadi (derazadan tashqari)
    const walls = l.slots.filter((x) => x.cat === 'wall');
    for (let x = l.field.x + 15; x < l.field.x + l.field.w; x += 97) for (let y = l.field.y + 15; y < l.field.y + l.field.h; y += 89) {
      if (l.holes.some((h) => x >= h.x - 12 && x <= h.x + h.w + 12 && y >= h.y - 12 && y <= h.y + h.h + 12)) continue;
      assert.ok(walls.some((s) => Math.abs(s.x - x) <= s.w / 2 && Math.abs(s.y - y) <= s.h / 2), `${p.id}: ${x},${y} ochiq qolgan`);
    }
  }
});

test('3. Bosish: har joyning markazini bossa — aynan o‘sha detal (yoki uning ustidagi kichikrog‘i) topiladi', async () => {
  const [, { layout, pick, DEFAULT_SEL }] = await load();
  const l = layout(DEFAULT_SEL);
  l.slots.forEach((s, i) => {
    const k = pick(l, s.x, s.y);
    if ((s.cat === 'wall' || s.cat === 'decor') && k !== i) return; // markazi deraza yoki karniz ostida qolgan kesilgan panel
    assert.ok(k === i || ['wincap', 'capital', 'lintel'].includes(l.slots[k]?.cat), `${s.cat} #${i}`);
  });
  assert.strictEqual(pick(l, l.win.x + l.win.w / 2, l.win.y + l.win.h / 2), -1, 'oynaga detal qo‘yilmaydi');
});

test('4. Bosma katalog QR’i: /q/<kod> vaqtinchalik yo‘naltiriladi va har kod konstruktorda bor', async () => {
  const [{ BY_ID }] = await load();
  const { GET } = await import(path.join(ROOT, 'src/app/q/[id]/route.ts'));
  const go = async (id) => { const r = await GET(new Request('https://spsplast.uz/q/x'), { params: Promise.resolve({ id }) }); return [r.status, r.headers.get('location')]; };
  assert.deepStrictEqual(await go('krn-005'), [307, '/uz/facade-builder?m=krn-005'], 'bosilgan kataloglar shu yo‘naltirishga bog‘liq');
  assert.deepStrictEqual(await go('KRN-004_35'), [307, '/uz/facade-builder?m=krn-004_35']);
  const ru = await GET(new Request('https://spsplast.uz/q/x?l=ru'), { params: Promise.resolve({ id: 'krn-005' }) });
  assert.strictEqual(ru.headers.get('location'), '/ru/facade-builder?m=krn-005', 'ruscha katalog QR’i');
  assert.deepStrictEqual(await go('//evil.com'), [307, '/uz/facade-builder']);
  // Bosma katalogda (81 bet) chop etilgan kodlar — O'CHIRMANG
  const printed = 'tp-003 tp-008 tp-004 tp-012 tp-001 tp-009 tp-002 tp-006 tp-011 tp-005 govak-ramkali donador-tokchali govak-tarqoq bp-002 bp-001 bp-003 bp-004 fsd-001 fsd-002 fsd-008 fsd-016 fsd-003 fsd-004 fsd-005 fsd-006 fsd-007 fsd-009 fsd-010 fsd-011 fsd-012 fsd-013 fsd-014 fsd-015 krn-004_18 krn-001 krn-008 krn-004_35 krn-006 tishli-karniz krn-002 krn-003 krn-012 krn-005 krn-007 krn-011 nl-001 nl-003 nl-002 pl-008 pl-007 pl-006 pl-012 pl-015 pl-003 pl-016 pl-002 kpl-005 kpl-007 kpl-004 kpl-008 sl-002 sokol-bir sokol-ikki sl-001 sl-003 sl-004'.split(' ');
  for (const id of printed) assert.ok(BY_ID[id], `bosma QR kodi konstruktorda yo‘q: ${id}`);
});

test('5. three.js sahifa bilan birga yuklanmaydi; matnlarda narx va taqiqlangan so‘z yo‘q; eski 3D sahifalardan tugma bor', async () => {
  const read = (f) => fs.readFileSync(path.join(ROOT, f), 'utf8');
  const ui = read('src/components/lego/FacadeBuilder.tsx');
  assert.match(ui, /import\('\.\/engine'\)/);
  assert.ok(!/import \{[^}]*\} from '\.\/engine'/.test(ui), 'engine faqat dynamic import (tip importi mumkin)');
  assert.ok(!/yarat|narx|цен[аы]|price/i.test(read('src/components/lego/text.ts')));
  const { patch } = await import(path.join(ROOT, 'scripts/3d/fasad-lego/link.mjs'));
  for (const id of ['tp-001', 'krn-005', 'kpl-007']) {
    const html = read(`public/3d/${id}/index.html`);
    assert.strictEqual(patch(html, id), html, `${id}: \`npm run 3d:lego-link\``);
  }
});

test('6. Devor asoslari: olti xil devor va yelim fakturalari bor, yengil, uch tilda nomlangan', async () => {
  const { WALLS } = await import(path.join(ROOT, 'src/components/lego/walls.ts'));
  assert.deepStrictEqual(WALLS.map((w) => w.id).sort(), ['gisht', 'osb', 'penoblok', 'samon', 'shlakoblok', 'suvoq'], 'bosma katalog 3-betidagi olti asos');
  const files = [...WALLS.flatMap((w) => [`devor-${w.id}`, `devor-${w.id}-n`, `devor-${w.id}-k`]), 'devor-yelim', 'devor-yelim-n'];
  for (const f of files) assert.ok(fs.statSync(path.join(DIR, `${f}.webp`)).size < 260 * 1024, `${f} juda og‘ir`);
  for (const w of WALLS) for (const l of ['uz', 'ru', 'en']) assert.ok(w.name[l] && w.note[l], `${w.id}: ${l} matni yo‘q`);
});
