# fix12.py — out10_<VAR>.pdf -> out12_<VAR>.pdf (2026-12-01, egasi: «Сланец yo'q, bunday model yo'q»): №007 Сланец beti o'chirildi,
# keyingi barcha model va bet raqamlari −1 (Вегас 2 = №120, 128 bet), «Коллекция 2027» 16 katakcha (p9/build.py, qizil katak 2 ustun).
import pikepdf, re, sys, subprocess, cv2
from pikepdf import Name
VAR = sys.argv[1]
SRC = f'/tmp/pdfw/out10_{VAR}.pdf'
pdf = pikepdf.open(SRC); assert len(pdf.pages) == 129
src = pikepdf.open(SRC)
BLK = re.compile(r'BT\n/(F\w+) ([\d.]+) Tf\n1 0 0 -1 (-?[\d.]+) (-?[\d.]+) Tm\n(.*?)ET\n', re.S)
def cmap(font):
    m = {}
    if '/ToUnicode' not in font: return m
    tu = font.ToUnicode.read_bytes().decode('latin1')
    for blk in re.findall(r'beginbfchar(.*?)endbfchar', tu, re.S):
        for a, b in re.findall(r'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>', blk):
            try: m[a.upper()] = bytes.fromhex(b).decode('utf-16-be')
            except Exception: pass
    for blk in re.findall(r'beginbfrange(.*?)endbfrange', tu, re.S):
        for a, b, c in re.findall(r'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>', blk):
            for i in range(int(a, 16), int(b, 16) + 1): m[f'{i:0{len(a)}X}'] = chr(int(c, 16) + i - int(a, 16))
    return m
def widths(font):
    D = font.DescendantFonts[0]; W = list(D.get('/W', [])); out = {}; i = 0
    while i < len(W):
        a = int(W[i]); b = W[i + 1]
        if isinstance(b, pikepdf.Array):
            for j, w in enumerate(b): out[a + j] = float(w)
            i += 2
        else:
            for g in range(a, int(b) + 1): out[g] = float(W[i + 2])
            i += 3
    return out, float(D.get('/DW', 1000))
def forms(res, d=0):
    for k, v in res.get('/XObject', {}).items():
        if v.get('/Subtype') == '/Form':
            yield v
            if '/Resources' in v and d < 3: yield from forms(v.Resources, d + 1)
def gl(body): return re.findall(r'<([0-9A-F]{4})>', body)
MISS = []
def renum(idx, fs, old, new):
    """idx-betdagi fs o'lchamli 3 xonali `old` raqamni `new` ga almashtiradi (o'ngga tekislangan)."""
    hits = 0
    for f in forms(pdf.pages[idx].Resources):
        if '/Resources' not in f or '/Font' not in f.Resources: continue
        c = f.read_bytes().decode('latin1'); changed = False
        for m in list(BLK.finditer(c))[::-1]:
            fn, fss, x, y, body = m.groups()
            if fss != fs: continue
            font = f.Resources.Font.get('/' + fn)
            if font is None or '/DescendantFonts' not in font: continue
            cm = cmap(font); g = gl(body)
            if len(g) != 3 or ''.join(cm.get(x_, '?') for x_ in g) != old: continue
            rev = {v: k for k, v in cm.items()}
            if not all(ch in rev for ch in new):
                MISS.append((idx, fs, old, new, fn)); hits += 1
                c = c[:m.start()] + c[m.end():]; changed = True; continue
            W, DW = widths(font); fsv = float(fss); adv = lambda gg: W.get(int(gg, 16), DW) * fsv / 1000
            td = [float(v) for v in re.findall(r'(-?[\d.]+) 0 Td', body)]; ls = td[0] - adv(g[0])
            ng = [rev[ch] for ch in new]
            ow = sum(adv(a) for a in g) + 2 * ls; nw = sum(adv(a) for a in ng) + 2 * ls
            s = f'BT\n/{fn} {fss} Tf\n1 0 0 -1 {float(x) + ow - nw:.5f} {y} Tm\n<{ng[0]}> Tj\n'
            for i in range(1, 3): s += f'{adv(ng[i - 1]) + ls:.7f} 0 Td <{ng[i]}> Tj\n'
            c = c[:m.start()] + s + 'ET\n' + c[m.end():]; changed = True; hits += 1
        if changed: f.write(c.encode('latin1'))
    assert hits == 1, (idx + 1, fs, old, new, hits)


F = '/tmp/pdfw/node_modules/@fontsource/inter/files'
PW, PH = 793.28, 560.0; SX, SY = 1.00053792, 0.99888095
# 1) Сланец (10-bet, idx 9) — o'chirish
t = subprocess.run(['pdftotext', '-f', '10', '-l', '10', SRC, '-'], capture_output=True, text=True).stdout
assert 'СЛАНЕЦ' in t, t[:80]
del pdf.pages[9]; assert len(pdf.pages) == 128
# 2) Keyingi betlar: model va bet raqami −1 (yangi idx q = eski idx q+1)
TERR = None
for q in range(9, 124):
    if q == 19: continue                                    # «Каталог» kirish beti — raqamsiz
    old = q + 1; model = old - 2 if old <= 19 else old - 3
    t = subprocess.run(['pdftotext', '-f', str(old + 1), '-l', str(old + 1), SRC, '-'], capture_output=True, text=True).stdout
    if 'ТЕРРАЦЦО' in t.replace(' ', '') or 'Т Е Р РА Ц Ц О' in t:
        TERR = (q, model); continue
    renum(q, '26.66', f'{model:03d}', f'{model - 1:03d}')
    renum(q, '6', f'{old + 1:03d}', f'{old:03d}')
# Терраццо: raqamlar fix10 qatlamida (Nb…) — eski qatlam olinadi, yangisi qo'yiladi
q, model = TERR; pg = pdf.pages[q]
nb = [k for k in pg.Resources.XObject.keys() if k.startswith('/Nb')]; assert len(nb) == 1, nb
cs = pg.Contents if isinstance(pg.Contents, pikepdf.Array) else [pg.Contents]
gone = 0
for st in cs:
    c = st.read_bytes().decode('latin1')
    c2, n = re.subn(r'q\n[\d.]+ 0 0 [\d.]+ 0 0 cm\n' + re.escape(nb[0]) + r' Do\nQ\n', '', c)
    if n: st.write(c2.encode('latin1')); gone += n
assert gone == 1
del pg.Resources.XObject[nb[0]]
faces2 = ''.join(f"@font-face{{font-family:Inter;font-weight:{w};src:url({F}/inter-latin-{w}-normal.woff2) format('woff2')}}" for w in (400, 800))
open('/tmp/pdfw/n12.html', 'w').write(f"""<!doctype html><meta charset="utf-8"><style>{faces2}@page{{size:{PW}px {PH}px;margin:0}}*{{margin:0;padding:0}}
section{{position:relative;width:{PW}px;height:{PH}px;overflow:hidden}}
.num{{position:absolute;right:{PW - 371.12 - 0.536}px;top:{43 - 0.86378 * 26.66:.3f}px;font:800 26.66px/26.66px Inter;letter-spacing:-.536px;color:#fff;white-space:nowrap}}
.ft{{position:absolute;left:351.7px;top:{551 - 0.86378 * 6:.3f}px;font:400 6px/6px Inter;letter-spacing:1.2px;color:#b3ada5;white-space:nowrap}}
</style><section><div class="num">{model - 1:03d}</div><div class="ft">{q + 1:03d}</div></section>""")
subprocess.run(['node', '-e', """
const {chromium}=require('/home/claude/spsplast/node_modules/playwright');(async()=>{const b=await chromium.launch({executablePath:'/opt/pw-browsers/chromium-1254/chrome-linux64/chrome'});const p=await b.newPage();
await p.goto('file:///tmp/pdfw/n12.html',{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
await p.pdf({path:'/tmp/pdfw/n12.pdf',printBackground:true,preferCSSPageSize:true});await b.close()})()"""], check=True)
o2 = pikepdf.open('/tmp/pdfw/n12.pdf')
fx2 = pdf.copy_foreign(o2.pages[0].as_form_xobject()); nm2 = pg.add_resource(fx2, Name.XObject, prefix='Nc')
pg.contents_add(pdf.make_stream(f'q\n{SX} 0 0 {SY} 0 0 cm\n{nm2} Do\nQ\n'.encode()), prepend=False)
# 3) «Коллекция 2027» — 16 katakcha
p9 = pikepdf.open(f'/tmp/pdfw/p9/pages9_{VAR}.pdf'); assert len(p9.pages) == 22
pdf.pages[2] = p9.pages[2]
assert not MISS, MISS
pdf.save(f'/tmp/pdfw/out12_{VAR}.pdf', linearize=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)
print('ok', VAR, len(pdf.pages), 'terr', TERR)
