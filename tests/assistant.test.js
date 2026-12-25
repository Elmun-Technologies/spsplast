// AI yordamchi (yashil tugma): katalog qidiruvi, o'z-o'zidan turadigan ovoz fayllari, xavfsizlik — 2026-12-25.
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');

const ROOT = path.join(__dirname, '..');
const read = (f) => fs.readFileSync(path.join(ROOT, f), 'utf8');
const load = (f) => import(path.join(ROOT, f));

test('1. Qidiruv: xato eshitilgan nom, kirill, kod, o‘lcham (sm va mm) va sinonim topiladi; yo‘q narsa — bo‘sh', async () => {
  const [{ searchModels }, c] = await Promise.all([load('src/lib/assistant/search.ts'), load('src/lib/catalog2027.ts')]);
  const all = [...c.getModels(), ...c.getReadyModels()];
  const find = (a) => searchModels(all, a);
  assert.strictEqual(find({ bolim: 'hammasi', soz: 'Manako' })[0]?.name.uz, 'Monako');
  assert.strictEqual(find({ bolim: 'hammasi', soz: 'монако' })[0]?.name.uz, 'Monako');
  assert.ok(find({ bolim: 'hammasi', soz: 'krn 005' }).slice(0, 2).every((m) => m.code === 'KRN-005'));
  const sm = find({ bolim: 'trotuar', olcham: '30x30' });
  assert.ok(sm.length > 5 && sm.length === find({ bolim: 'trotuar', olcham: '300×300' }).length, 'sm va mm bir xil natija');
  assert.ok(sm.every((m) => m.section === 'trotuar'));
  assert.ok(find({ bolim: 'fasad_dekor', soz: 'karnis' }).every((m) => /Karniz/i.test(m.name.uz)));
  assert.ok(find({ bolim: 'tayyor_termopanel', soz: 'g‘isht' }).length > 0);
  assert.deepStrictEqual(find({ bolim: 'hammasi', soz: 'xyzzyq' }), []);
});

test('2. Agentga beriladigan ma’lumotda faqat katalog maydonlari bor: narx yo‘q, o‘lcham yo‘q bo‘lsa — ochiq aytiladi', async () => {
  const [{ modelFacts, toCard }, c] = await Promise.all([load('src/lib/assistant/search.ts'), load('src/lib/catalog2027.ts')]);
  for (const m of [...c.getModels(), ...c.getReadyModels()]) {
    const f = modelFacts(m, 'uz');
    assert.ok(f.slug && f.name && f.size_mm, m.slug);
    assert.ok(!Object.keys(f).some((k) => /price|narx|cost/i.test(k)));
    assert.match(toCard(m, 'ru').href, /^\/ru\/(catalog|ready)\/[a-z-]+\/[a-z0-9-]+$/);
  }
});

test('3. Uch vosita kodda va yo‘riqnomada bir xil; narx aytmaslik va «yuborildi» demaslik qoidasi bor', () => {
  const hook = read('src/components/assistant/useAssistant.ts');
  const prompt = read('scripts/assistant/prompt.md');
  for (const n of ['mahsulot_qidir', 'sahifa_och', 'zayafka_formasi']) {
    assert.match(hook, new RegExp(`${n}:`), n);
    assert.ok(prompt.includes(`- ${n}:`) || prompt.includes(n), n);
  }
  assert.match(prompt, /must never give, estimate or hint at one/);
  assert.match(prompt, /Never claim it was sent/);
  assert.doesNotMatch(hook, /submitLead/, 'zayafkani agent emas, mijoz yuboradi');
});

test('4. Ovoz fayllari o‘zimizda va paket versiyasi bilan bir xil; API kalit yo‘q; og‘ir qism kechiktirib yuklanadi', async () => {
  const { VOICE_ASSETS } = await load('src/lib/assistant/config.ts');
  const pkg = JSON.parse(read('node_modules/@elevenlabs/client/package.json'));
  assert.ok(VOICE_ASSETS.endsWith(`/${pkg.version}`), 'docs/ASSISTANT.md: paket yangilansa fayllar ham yangilanadi');
  for (const f of ['rawAudioProcessor.js', 'audioConcatProcessor.js']) assert.strictEqual(read(`public${VOICE_ASSETS}/${f}`), read(`node_modules/@elevenlabs/client/worklets/${f}`), f);
  assert.ok(fs.existsSync(path.join(ROOT, 'public', VOICE_ASSETS, 'libsamplerate.worklet.js')));
  for (const f of ['config.ts', 'search.ts']) assert.doesNotMatch(read(`src/lib/assistant/${f}`), /xi-api-key|sk_[a-z0-9]{20}/i);
  assert.match(read('src/components/assistant/AssistantFab.tsx'), /dynamic\(\(\) => import\('\.\/AssistantPanel'\)/);
  const hook = read('src/components/assistant/useAssistant.ts');
  assert.match(hook, /import type \{[^}]+\} from '@elevenlabs\/client'/);
  assert.match(hook, /await import\('@elevenlabs\/client'\)/);
});

test('5. CSP va maxfiylik: ulanish faqat api.elevenlabs.io, saqlash muddati uch tilda yozilgan', () => {
  const cfg = read('next.config.js');
  assert.match(cfg, /connect-src 'self' blob: https:\/\/api\.elevenlabs\.io wss:\/\/api\.elevenlabs\.io/);
  for (const l of ['uz', 'ru', 'en']) assert.match(read(`src/dictionaries/pagesServer/${l}.ts`), /ElevenLabs[^"]+90/, l);
});
