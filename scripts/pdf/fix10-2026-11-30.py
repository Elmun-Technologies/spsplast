# fix10.py — out9_<VAR>.pdf -> out10_<VAR>.pdf (2026-11-30): Национал 3 — yangi №005 bet (Сланец beti nusxasidan, Natsional 2 dan keyin),
# keyingi barcha model va bet raqamlari +1 (Вегас 2 = №121, 129 bet), «Коллекция 2027» beti 17 katakcha bilan (p9/build.py).
import pikepdf, re, sys, subprocess, cv2
from pikepdf import Name
VAR = sys.argv[1]
SRC = f'/tmp/pdfw/out9_{VAR}.pdf'
pdf = pikepdf.open(SRC); assert len(pdf.pages) == 128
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

# 1) Национал 3 — Сланец betining mustaqil nusxasi (foreign copy => o'z obyektlari)
pdf.pages.insert(7, src.pages[8]); NP = pdf.pages[7]
OLDC, NEWC = '0.5412 0.3529 0.2667', '0.6588 0.2196 0.1686'      # jigarrang -> terrakota (Национал 3 xochi rangi)
top = NP.Resources.XObject['/X169']
for f in [top] + list(forms(top.Resources)):
    c = f.read_bytes().decode('latin1')
    if OLDC in c: f.write(c.replace(OLDC, NEWC).encode('latin1'))
pc = b''.join(x.read_bytes() for x in (NP.Contents if isinstance(NP.Contents, pikepdf.Array) else [NP.Contents])).decode('latin1')
pc = pc.replace(OLDC, NEWC)
pc, n = re.subn(r'397 \d+ [\d.]+ 18 re\nf\n', '', pc); assert n == 1
pc, n = re.subn(r'BT\n/F\d+ 6 Tf\n.*?ET\n', '', pc, flags=re.S); assert n == 1
NP.Contents = pdf.make_stream(pc.encode('latin1'))
c = top.read_bytes().decode('latin1')
c, n = re.subn(r'BT\n/F\w+ 15\.3299999 Tf\n.*?ET\n', '', c, count=1, flags=re.S); assert n == 1
top.write(c.encode('latin1'))
def setimg(o, path):
    h, w = cv2.imread(path).shape[:2]
    assert abs(w / h - int(o.Width) / int(o.Height)) < 0.01, (path, w, h, int(o.Width), int(o.Height))
    o.write(open(path, 'rb').read(), filter=Name.DCTDecode); o.Width, o.Height = w, h
    for k in ('/ColorTransform', '/DecodeParms', '/SMask', '/Decode'):
        if k in o: del o[k]
    o.ColorSpace = Name.DeviceRGB; o.BitsPerComponent = 8
setimg(top.Resources.XObject['/X162'].Resources.XObject['/X161'], f'/tmp/n3/nat3_mold_{VAR}.jpg')
setimg(NP.Resources.XObject['/X170'], f'/tmp/n3/nat3_scene_{VAR}.jpg')
renum(7, '26.66', '006', '005'); renum(7, '6', '009', '008')
# sarlavha va yorliq — shaffof qatlam (Chromium, Inter)
F = '/tmp/pdfw/node_modules/@fontsource/inter/files'
faces = ''.join(f"@font-face{{font-family:Inter;font-weight:{w};src:url({F}/inter-{s}-{w}-normal.woff2) format('woff2');unicode-range:{u}}}" for w in (600, 700) for s, u in (('cyrillic', 'U+0400-04FF'), ('latin', 'U+0000-00FF')))
PW, PH = 793.28, 560.0; SX, SY = 1.00053792, 0.99888095
open('/tmp/pdfw/n3.html', 'w').write(f'''<!doctype html><meta charset="utf-8"><style>{faces}@page{{size:{PW}px {PH}px;margin:0}}*{{margin:0;padding:0}}
body{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}section{{position:relative;width:{PW}px;height:{PH}px;overflow:hidden}}
.t{{position:absolute;left:34.02px;top:{30 - 0.86378 * 15.33:.3f}px;font:600 15.33px/15.33px Inter;letter-spacing:1.992px;color:#fff;white-space:nowrap}}
.tab{{position:absolute;left:397px;top:519px;height:18px;padding:0 11px 0 11.94px;font:700 6px/18px Inter;letter-spacing:1.32px;color:#fff;white-space:nowrap;background:#8a5a44}}
</style><section><div class="t">НАЦИОНАЛ 3</div><div class="tab">НАЦИОНАЛ 3</div></section>''')
subprocess.run(['node', '-e', '''
const {chromium}=require('/home/claude/spsplast/node_modules/playwright');(async()=>{const b=await chromium.launch({executablePath:'/opt/pw-browsers/chromium-1254/chrome-linux64/chrome'});const p=await b.newPage();
await p.goto('file:///tmp/pdfw/n3.html',{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
await p.pdf({path:'/tmp/pdfw/n3.pdf',printBackground:true,preferCSSPageSize:true});await b.close()})()'''], check=True)
ov = pikepdf.open('/tmp/pdfw/n3.pdf'); fx = pdf.copy_foreign(ov.pages[0].as_form_xobject()); nm = NP.add_resource(fx, Name.XObject, prefix='N3')
NP.contents_add(pdf.make_stream(f'q\n{SX} 0 0 {SY} 0 0 cm\n{nm} Do\nQ\n'.encode()), prepend=False)

# 2) Keyingi betlar: model va bet raqami +1 (eski bet p -> yangi idx p)
for p in range(8, 125):
    if p == 20: continue                                   # «Наши формы» kirish beti — raqamsiz
    model = p - 3 if p <= 19 else p - 4
    renum(p, '26.66', f'{model:03d}', f'{model + 1:03d}')
    renum(p, '6', f'{p:03d}', f'{p + 1:03d}')
# 3) «Коллекция 2027» beti — 17 katakcha (p9/build.py qayta terdi)
p9 = pikepdf.open(f'/tmp/pdfw/p9/pages9_{VAR}.pdf'); assert len(p9.pages) == 23
pdf.pages[2] = p9.pages[2]
print('MISS', MISS)
# to'liq qayta terilgan bet(lar) (Терраццо): shriftda kerakli raqam yo'q — eski blok olindi, yangisi qatlam bilan (build8 full() joylashuvi)
for idx in sorted({m[0] for m in MISS}):
    num = next(m[3] for m in MISS if m[0] == idx and m[1] == '26.66'); foot = next(m[3] for m in MISS if m[0] == idx and m[1] == '6')
    faces2 = ''.join(f"@font-face{{font-family:Inter;font-weight:{w};src:url({F}/inter-latin-{w}-normal.woff2) format('woff2')}}" for w in (400, 800))
    open('/tmp/pdfw/n3b.html', 'w').write(f'''<!doctype html><meta charset="utf-8"><style>{faces2}@page{{size:{PW}px {PH}px;margin:0}}*{{margin:0;padding:0}}
section{{position:relative;width:{PW}px;height:{PH}px;overflow:hidden}}
.num{{position:absolute;right:{PW - 371.12 - 0.536}px;top:{43 - 0.86378 * 26.66:.3f}px;font:800 26.66px/26.66px Inter;letter-spacing:-.536px;color:#fff;white-space:nowrap}}
.ft{{position:absolute;left:351.7px;top:{551 - 0.86378 * 6:.3f}px;font:400 6px/6px Inter;letter-spacing:1.2px;color:#b3ada5;white-space:nowrap}}
</style><section><div class="num">{num}</div><div class="ft">{foot}</div></section>''')
    subprocess.run(['node', '-e', '''
const {chromium}=require('/home/claude/spsplast/node_modules/playwright');(async()=>{const b=await chromium.launch({executablePath:'/opt/pw-browsers/chromium-1254/chrome-linux64/chrome'});const p=await b.newPage();
await p.goto('file:///tmp/pdfw/n3b.html',{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
await p.pdf({path:'/tmp/pdfw/n3b.pdf',printBackground:true,preferCSSPageSize:true});await b.close()})()'''], check=True)
    o2 = pikepdf.open('/tmp/pdfw/n3b.pdf'); pg = pdf.pages[idx]
    fx2 = pdf.copy_foreign(o2.pages[0].as_form_xobject()); nm2 = pg.add_resource(fx2, Name.XObject, prefix='Nb')
    pg.contents_add(pdf.make_stream(f'q\n{SX} 0 0 {SY} 0 0 cm\n{nm2} Do\nQ\n'.encode()), prepend=False)
pdf.save(f'/tmp/pdfw/out10_{VAR}.pdf', linearize=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)
print('ok', VAR, len(pdf.pages))
