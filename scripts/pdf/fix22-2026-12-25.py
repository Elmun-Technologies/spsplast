# fix22.py <kirish.pdf> <chiqish.pdf> <rasmlar papkasi> — trotuar katalogi, bosmadan oldingi oxirgi tekshiruv (2026-12-25, egasi).
#  76  — Эксклюзив qolipi egasining suratidagi haqiqiy naqsh bilan (new_qolip.png, scripts/3d/sahna/eksklyuziv-2026-12-25)
#  40  — Калифорния Г: suv belgisiz sahna (bosma katalogdagi o'sha qolipning toza sahnasi, P38.jpg)
#  42, 77, 119 — sahnadagi SPS suv belgisi / telefon yozuvi tozalangan (N42/N77/N119.jpg)
#  42  — to'plam vazni qo'shildi (10,5×340 + 10,5/6×150 = 3 830 г)
#  106, 110, 118, 119, 120, 122 — eskiz qolipga moslandi; 5 — eskiz sarlavha ustiga chiqib qolgan edi; 18, 19 — eskizga o'lcham
#  19 ta bet (5–19, 63, 72, 94) — QR umumiy /3d/ o'rniga shu modelning o'z sahifasiga
# Saqlash: `qpdf --object-streams=generate` (linearizatsiyasiz — docs: CLAUDE.md «PDF varaqlagich tez ochiladi»).
import re, sys, io
import numpy as np, pikepdf, segno
from PIL import Image
from shapely.geometry import Polygon
from pikepdf import Name, Dictionary, Stream

SRC, OUT, IM = sys.argv[1:4]
pdf = pikepdf.open(SRC); assert len(pdf.pages) == 128
QR3D = {5: 't113', 6: 't114', 7: 't115', 8: 't116', 9: 't117', 10: 't118', 11: 't119', 12: 't120', 13: 't121', 14: 't122', 15: 't123',
        16: 't124', 17: 't125', 18: 't126', 19: 't127', 63: 't128', 72: 't129', 94: 't130'}

def cmap(font):
    m = {}
    if '/ToUnicode' not in font: return m
    tu = font.ToUnicode.read_bytes().decode('latin1')
    for blk in re.findall(r'beginbfchar(.*?)endbfchar', tu, re.S):
        for a, b in re.findall(r'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>', blk): m[a.upper()] = bytes.fromhex(b).decode('utf-16-be')
    for blk in re.findall(r'beginbfrange(.*?)endbfrange', tu, re.S):
        for a, b, c in re.findall(r'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>', blk):
            for i in range(int(a, 16), int(b, 16) + 1): m[f'{i:0{len(a)}X}'] = chr(int(c, 16) + i - int(a, 16))
    return m
def forms(p, w=1241):
    return [v for k, v in pdf.pages[p - 1].Resources.XObject.items() if v.Subtype == '/Form' and abs(float(v.BBox[2]) - w) < 1]
def split(c):
    out, d, st = [], 0, 0
    for m in re.finditer(r'(?m)^(q|Q)$', c):
        if m.group(1) == 'q':
            if d == 0: st = m.start()
            d += 1
        else:
            d -= 1
            if d == 0: out.append((st, m.end() + 1))
    return out
def clean(c):                                   # belgilangan kontent (tag) qavslari — tahrirlangan formada keraksiz
    return re.sub(r'(?m)^(/\w+ ?<<.*?>> ?BDC|EMC)\n', '', c, flags=re.S)
def load(p):
    f = forms(p)[0]; c = clean(f.read_bytes().decode('latin1')); return f, c, split(c)
def fork(f):                                    # resurslar boshqa betlar bilan umumiy bo'lsa ham buzilmasin
    r = Dictionary()
    for k, v in f.Resources.items(): r[k] = Dictionary({a: b for a, b in v.items()}) if isinstance(v, Dictionary) and k in ('/Font', '/XObject', '/ExtGState', '/ColorSpace', '/Pattern') else v
    f.Resources = r
def graft(dst, src, text, tag):                 # src formasidagi operatorlarni dst ga ko'chirish (resurs nomlari qayta nomlanadi)
    for cat, op in (('/Font', 'F'), ('/ExtGState', 'G'), ('/XObject', 'X')):
        for n in set(re.findall(r'/(' + op + r'\d+) ', text)):
            if cat not in dst.Resources: dst.Resources[cat] = Dictionary()
            dst.Resources[cat]['/' + tag + n] = src.Resources[cat]['/' + n]
            text = re.sub(r'/' + n + r' ', '/' + tag + n + ' ', text)
    return text
def rebuild(f, c, bl, repl):                    # repl: {blok raqami: yangi matn}
    o, pos = [], 0
    for i, (a, b) in enumerate(bl):
        o.append(c[pos:a]); o.append(repl.get(i, c[a:b])); pos = b
    o.append(c[pos:]); f.write(''.join(o).encode('latin1'))
SH = lambda dx, dy, t: f'q\n1 0 0 1 {dx * 3.125:.4f} {dy * 3.125:.4f} cm\n{t}\nQ\n'
def rec(t, col): return re.sub(r'(?m)^\.7216 \.3137 \.1843 (RG|rg) \.7216 \.3137 \.1843 (RG|rg)|\.7216 \.3137 \.1843 (?=RG|rg)', lambda m: m.group(0).replace('.7216 .3137 .1843', col), t)

# --- matn: hujjatdagi Inter fontlari (glif teskari xaritasi + /W kengliklari)
def font(p, name):
    f = forms(p)[0].Resources.Font['/' + name]; inv = {}
    for g, u in cmap(f).items(): inv.setdefault(u, g)
    d = f.DescendantFonts[0]; w = {}; W = list(d.get('/W', [])); i = 0
    while i < len(W):
        a = int(W[i])
        if isinstance(W[i + 1], pikepdf.Array):
            for k, v in enumerate(W[i + 1]): w[a + k] = float(v)
            i += 2
        else:
            for k in range(a, int(W[i + 1]) + 1): w[k] = float(W[i + 2])
            i += 3
    return f, inv, w, float(d.get('/DW', 1000))
class Overlay:
    def __init__(s): s.c, s.fonts = [], Dictionary()
    def text(s, F, t, fs, x, y, rgb, ls=0., anchor='l', rot=False):
        f, inv, w, dw = F; key = f'/K{f.objgen[0]}'; s.fonts[key] = f
        adv = [w.get(int(inv[ch], 16), dw) * fs / 1000 + ls for ch in t]; W = sum(adv) - ls
        x0 = -W / 2 if anchor == 'c' else 0
        m = f'0 -1 1 0 {x:.3f} {y:.3f} cm' if rot else f'1 0 0 1 {x:.3f} {y:.3f} cm'
        o = [f'q {m} {rgb} rg BT {key} {fs} Tf 1 0 0 -1 {x0:.3f} 0 Tm']
        for ch, a in zip(t, adv): o.append(f'<{inv[ch]}> Tj {a:.4f} 0 Td')
        s.c.append(' '.join(o) + ' ET Q')
    def raw(s, t): s.c.append(t)
    def put(s, p):
        body = 'q 1.00053792 0 0 .99888095 0 0 cm .23999999 0 0 -.23999999 0 420 cm 3.125 0 0 3.125 0 0 cm\n' + '\n'.join(s.c) + '\nQ\n'
        x = Stream(pdf, body.encode()); x.Type = Name.XObject; x.Subtype = Name.Form; x.BBox = [0, 0, 595.28, 419.53]
        x.Resources = Dictionary(Font=s.fonts); pg = pdf.pages[p - 1]; x = pdf.make_indirect(x)
        pg.contents_coalesce(); pg.Contents.write(b'q\n' + pg.Contents.read_bytes() + b'\nQ\n/Fix22 Do\n')
        r = Dictionary({k: v for k, v in pg.Resources.items()}); r.XObject = Dictionary({k: v for k, v in r.XObject.items()}); r.XObject['/Fix22'] = x; pg.Resources = r
def jpeg(old, path, q=93):
    im = Image.open(path).convert('RGB'); W, H = int(old.Width), int(old.Height)
    raw = open(path, 'rb').read() if im.size == (W, H) and path.endswith('.jpg') else None
    if raw is None:
        if im.size != (W, H): im = im.resize((W, H), Image.LANCZOS)
        b = io.BytesIO(); im.save(b, 'JPEG', quality=q, subsampling=0, optimize=True); raw = b.getvalue()
    for k in ('/DecodeParms', '/SMask', '/Decode', '/Intent'):
        if k in old: del old[k]
    old.ColorSpace = Name.DeviceRGB; old.BitsPerComponent = 8; old.write(raw, filter=Name.DCTDecode)

# --- 76: qolip; sahnalar
m76 = [x for f in forms(76) for k, v in f.Resources.XObject.items() if v.Subtype == '/Form' and '/Resources' in v
       for n, x in v.Resources.get('/XObject', {}).items() if x.Subtype == '/Image' and int(x.Width) == 1700][0]
jpeg(m76, f'{IM}/new_qolip.png', 95)
for p, f in ((40, 'P38.jpg'), (42, 'N42.jpg'), (77, 'N77.jpg'), (119, 'N119.jpg')):
    x = [v for k, v in pdf.pages[p - 1].Resources.XObject.items() if v.Subtype == '/Image']; assert len(x) == 1, p
    jpeg(x[0], f'{IM}/{f}')

# --- 106: Б — 2 katakli 110×110 (107-betdagi eskiz)
f, c, bl = load(106); s, cs, bs = load(107); fork(f); ACC = '.5412 .3529 .2667'
new = ''.join(cs[a:b] for a, b in bs[9:15]); new = SH(-5.4, 0, graft(f, s, rec(new, ACC), 'p'))
lab = re.search(r'BT\n/F10 5\.46 Tf\n1 0 0 -1 116\.5 6065 Tm\n(.*?)ET\n', cs, re.S); blk = c[bl[15][0]:bl[15][1]]
blk = re.sub(r'(BT\n/F10 5\.46 Tf\n1 0 0 -1 111\.09375 5505 Tm\n).*?ET\n', lambda m: m.group(1).replace('/F10', '/pF10') + lab.group(1) + 'ET\n', blk, count=1, flags=re.S)
f.Resources.Font['/pF10'] = s.Resources.Font['/F10']
rebuild(f, c, bl, {9: new, 10: '', 11: '', 12: '', 13: '', 14: '', 15: blk})

# --- 118: В — bitta katakli 100×100 (X shakli yo'q); 110: Б — bitta katak
def path(sub): return [tuple(map(float, m)) for m in re.findall(r'(?m)^([-\d.]+) ([-\d.]+) [ml]$', sub)]
def poly(q): return f'{q[0][0]:.2f} {q[0][1]:.2f} m\n' + ''.join(f'{x:.2f} {y:.2f} l\n' for x, y in q[1:]) + 'h\nS\n'
for p, i, d in ((118, 16, 13), (110, 4, 12)):
    f, c, bl = load(p); t = c[bl[i][0]:bl[i][1]]; u = t.split('\nS\n'); assert len(u) == 3
    g = re.match(r'(?:/G\d+ gs\n)', u[1]).group(0); P = Polygon(path(u[0])).buffer(0)
    q = list(P.buffer(-d, join_style='round').exterior.coords)
    rebuild(f, c, bl, {i: u[0] + '\nS\n' + g + poly(q) + 'Q\n'})

# --- 122: А va Б — trapetsiya (radiusli) juft katak; ikkala qolip shunday, chiziqli to'rtburchak xato edi
f, c, bl = load(122); T6 = c[bl[6][0]:bl[6][1]]; t3 = c[bl[3][0]:bl[3][1]]; t5 = c[bl[5][0]:bl[5][1]]
two = [g for g, u in cmap(f.Resources.Font['/F10']).items() if u == '2'][0]; three = re.search(r'Tm\n<(\w{4})>', t3).group(1)
t3, t5 = (x.replace(f'Tm\n<{three}>', f'Tm\n<{two}>', 1) for x in (t3, t5))
rebuild(f, c, bl, {2: SH(35.5 - 228.5, -5.5, T6), 3: t3, 4: SH(132.5 - 228.5, -5.5, T6), 5: t5, 6: ''})

# --- 119, 120: 121-betdagidek 3 katakli eskiz va o'lchamlar
s, cs, bs = load(121); lab = re.search(r'BT\n(/F\d+ 5\.46 Tf\n1 0 0 -1 35\.140625 [\d.]+ Tm\n.*?)ET\n', cs[bs[12][0]:bs[12][1]], re.S).group(1)
for p, acc in ((119, '.6392 .2314 .2314'), (120, '.2314 .3725 .4706')):
    f, c, bl = load(p); fork(f)
    new = graft(f, s, rec(''.join(cs[a:b] for a, b in bs[1:12]), acc), 'p'); blk = c[bl[3][0]:bl[3][1]]
    y = re.search(r'1 0 0 -1 35\.140625 ([\d.]+) Tm', blk).group(1)
    L = graft(f, s, lab + ' ', 'p'); L = re.sub(r'(35\.140625) [\d.]+ Tm', rf'\1 {y} Tm', L)
    blk, n = re.subn(r'BT\n/F\d+ 5\.46 Tf\n1 0 0 -1 35\.140625 [\d.]+ Tm\n.*?ET\n', lambda m: 'BT\n' + L + '\nET\n', blk, count=1, flags=re.S); assert n == 1
    rebuild(f, c, bl, {1: new, 2: '', 3: blk})

# --- 5: eskiz sarlavhadan pastga (5 px) — QR va jadvalga tegmaydi
f = [x for x in forms(5, 594.96) if len(x.read_bytes()) > 5000][0]; c = f.read_bytes().decode('latin1')
a = c.index('q\n0 0 1240.625 1750 re'); b = c.index('q\n0 0 2478.125 1750 re', a); f.write((c[:a] + SH(0, 4.2, c[a:b].rstrip('\n')) + c[b:]).encode('latin1'))

# --- 42: to'plam vazni
f, c, bl = load(42); R = font(43, 'F10'); GREY, INK = '.549 .5294 .5059', '.0902 .0902 .102'
c2, n = re.subn(r'1 0 0 -1 34\.015625 (2766|2777) Tm', r'1 0 0 -1 177.03125 \1 Tm', c); assert n == 2; f.write(c2.encode('latin1'))
s, cs, bs = load(43); m = re.search(r'BT\n/F10 5\.46 Tf\n1 0 0 -1 34\.015625 3326 Tm\n.*?ET\n', cs, re.S).group(0)
o = Overlay(); o.fonts['/F10'] = s.Resources.Font['/F10']
o.raw(f'q 1 0 0 1 0 -2800 cm {GREY} rg\n{m}Q'); o.text(R, '3 830 г', 8.26, 34.0156, 537, INK); o.put(42)

# --- 18, 19: bordyur eskizi (600 × 160) o'lcham chiziqlari
F = font(43, 'F10')
for p, x0, x1, y0, y1, col in ((18, 35.4, 62.2, 458.2, 533.9, '.7216 .3137 .1843'), (19, 35.4, 62.2, 437.1, 540.7, '.3098 .4431 .2784')):
    o = Overlay(); X = x1 + 9
    o.raw(f'q {col} RG .55 w {x1 + 1.5} {y0 + 3} m {X + 3} {y0 + 3} l {x1 + 1.5} {y1 - 3} m {X + 3} {y1 - 3} l {X} {y0 + 1} m {X} {y1 - 1} l S '
          f'1 w {X - 2} {y0 + 5} m {X + 2} {y0 + 1} l {X - 2} {y1 - 1} m {X + 2} {y1 - 5} l S Q')
    o.text(F, '600', 6.49, X + 7.2, (y0 + y1) / 2, col, anchor='c', rot=True)
    o.put(p)

# --- QR
def qr_images(p):
    r = []
    def walk(res):
        for k, v in list(res.get('/XObject', {}).items()):
            if v.Subtype == '/Image' and int(v.Width) == int(v.Height) and 150 <= int(v.Width) <= 320: r.append((res, k, v))
            elif v.Subtype == '/Form' and '/Resources' in v: walk(v.Resources)
    walk(pdf.pages[p - 1].Resources); return r
for p, t in QR3D.items():
    q = segno.make(f'https://spsplast.uz/3d/{t}/', error='m', micro=False); a = np.array([list(r) for r in q.matrix], np.uint8)
    a = np.pad(a, 1); a = np.kron(255 * (1 - a), np.ones((8, 8), np.uint8)).astype(np.uint8)
    f = qr_images(p); assert len(f) == 1, (p, len(f)); res, k, v = f[0]
    x = Stream(pdf, a.tobytes()); x.Type = Name.XObject; x.Subtype = Name.Image; x.Width = x.Height = a.shape[0]; x.ColorSpace = Name.DeviceGray; x.BitsPerComponent = 8; x.Mask = [255, 255]
    nx = Dictionary({a_: b_ for a_, b_ in res.XObject.items()}); nx[k] = pdf.make_indirect(x); res.XObject = nx
pdf.remove_unreferenced_resources()
pdf.save(OUT, object_stream_mode=pikepdf.ObjectStreamMode.generate, compress_streams=True)
print('ok', OUT)
