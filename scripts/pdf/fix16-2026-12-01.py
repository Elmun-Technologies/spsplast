# fix16.py — out15_<VAR>.pdf -> out16_<VAR>.pdf (2026-12-01, egasi: «Кирпич 7 см hozir yo'q»): №053 beti (57-bet) o'chirildi,
# keyingi barcha model va bet raqamlari −1 (Вегас 2 = №119, 127 bet). Yordamchi funksiyalar fix12 dan.
import pikepdf, re, sys, subprocess, cv2
from pikepdf import Name
VAR = sys.argv[1]
SRC = f'/tmp/pdfw/out15_{VAR}.pdf'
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



t = subprocess.run(['pdftotext', '-f', '57', '-l', '57', SRC, '-'], capture_output=True, text=True).stdout
assert 'КИРПИЧ 7 СМ' in t, t[:80]
del pdf.pages[56]; assert len(pdf.pages) == 127
for q in range(56, 123):                       # yangi idx q = eski idx q+1 (model №(q-2) -> №(q-3))
    old = q + 1; model = old - 3
    renum(q, '26.66', f'{model:03d}', f'{model - 1:03d}')
    renum(q, '6', f'{old + 1:03d}', f'{old:03d}')
assert not MISS, MISS
pdf.save(f'/tmp/pdfw/out16_{VAR}.pdf', linearize=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)
print('ok', VAR, len(pdf.pages))
