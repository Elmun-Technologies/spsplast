# fix20.py — out19_<VAR>.pdf -> out20_<VAR>.pdf (2026-12-01, egasi: «raqamlar kerak emas» — butun katalogdan).
# Har model betidagi «№ 0NN» (26.66 Tf raqam + 8 Tf «№») olib tashlanadi, logo raqam turgan o'ng chetga suriladi
# (o'ng cheti = 371.12 px). «Коллекция 2027» (3-bet) katakchalarida raqam yo'q, «Заказ» betida «номер модели» o'rniga
# «модель» (pages9). Bet raqamlari (pastdagi 6 Tf) qoladi.
import pikepdf, re, sys, subprocess
VAR = sys.argv[1]
W = '/tmp/pdfw'
pdf = pikepdf.open(f'{W}/out19_{VAR}.pdf'); assert len(pdf.pages) == 128
BLK = re.compile(r'BT\n/(F\w+) ([\d.]+) Tf\n1 0 0 -1 (-?[\d.]+) (-?[\d.]+) Tm\n(.*?)ET\n', re.S)
LG = re.compile(r'q\n1 0 0 1 (\d+(?:\.\d+)?) (\d+(?:\.\d+)?) cm\n((?:(?!Do\n)[^\n]*\n){0,4}?)(/[\w-]+) Do\n')
RIGHT = 371.12 * 3.125                       # raqamning o'ng cheti (forma birligida)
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
def forms(res, d=0):
    for k, v in res.get('/XObject', {}).items():
        if v.get('/Subtype') == '/Form':
            yield v
            if '/Resources' in v and d < 3: yield from forms(v.Resources, d + 1)
for idx in range(3, 124):
    if idx == 20: continue                   # «Каталог» kirish beti — raqamsiz
    num = no = logo = 0
    for f in forms(pdf.pages[idx].Resources):
        c = f.read_bytes().decode('latin1'); c0 = c
        if '/Resources' in f and '/Font' in f.Resources:
            for m in list(BLK.finditer(c))[::-1]:
                fn, fs, x, y, body = m.groups(); font = f.Resources.Font.get('/' + fn)
                cm = cmap(font) if font is not None else {}
                t = ''.join(cm.get(g, '?') for g in re.findall(r'<([0-9A-F]{4})>', body))
                if fs.startswith('26.66') and re.fullmatch(r'\d{3}', t): num += 1
                elif fs in ('8', '8.0') and t.strip() == '№': no += 1
                else: continue
                c = c[:m.start()] + c[m.end():]
        def mv(m):
            global logo
            x, y = float(m.group(1)), float(m.group(2))
            if not (760 <= x <= 880 and y <= 150): return m.group(0)
            xo = f.Resources.XObject[m.group(4)]; bb = [float(v) for v in xo.BBox]
            logo += 1
            return f'q\n1 0 0 1 {RIGHT - (bb[2] - bb[0]):.2f} {m.group(2)} cm\n{m.group(3)}{m.group(4)} Do\n'
        c = LG.sub(mv, c)
        if c != c0: f.write(c.encode('latin1'))
    assert num == 1 and no == 1 and logo == (2 if idx == 19 else 1), (idx + 1, num, no, logo)
p9 = pikepdf.open(f'{W}/p9/pages9_{VAR}.pdf'); assert len(p9.pages) == 23
t = subprocess.run(['pdftotext', '-f', '126', '-l', '126', f'{W}/out19_{VAR}.pdf', '-'], capture_output=True, text=True).stdout
assert 'ЗАКАЗ' in t, t[:60]
pdf.pages[2] = p9.pages[2]; pdf.pages[125] = p9.pages[3]
pdf.save(f'{W}/out20_{VAR}.pdf', linearize=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)
print('ok', VAR)
