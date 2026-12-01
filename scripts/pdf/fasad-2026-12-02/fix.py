# Fasad catalogs fix (2026-12-02): model numbers off + logo to the right, spsplast.com -> spsplast.uz (text + QR),
# temporary sslip QR -> real site URLs, contents page without model numbers, decor mold photos (qolip), render stamp off.
# usage: fixfasad.py qolip|mahsulot <in.pdf> <out.pdf> <donor.pdf> [decor_dir]
import sys, re, io, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pikepdf, qrcode
from pikepdf import Name, PdfImage, ContentStreamInstruction as CSI
from PIL import Image
import ptxt, glyphs
KIND, SRC, DST, DONOR = sys.argv[1:5]
DEC = sys.argv[5] if len(sys.argv) > 5 else None
pdf = pikepdf.open(SRC); donor = pikepdf.open(DONOR)
lib = glyphs.Lib(pdf, [glyphs.Lib(donor)])
N = len(pdf.pages)
assert N == (72 if KIND == 'qolip' else 108), N
PXPT = 2520 / 420.75                      # left raster px per pt
UNIT = 0.75                               # content units -> pt
log = []

def jpeg(im, q=97):
    b = io.BytesIO(); im.save(b, 'JPEG', quality=q, subsampling=0, optimize=True); return b.getvalue()
def put_jpeg(xo, im):
    xo.write(jpeg(im), filter=Name.DCTDecode)
    xo.Width, xo.Height = im.size

# ---------- 1. text: domain + «Номер модели» ----------
PAIRS = [('spsplast.com', 'spsplast.uz'), ('Номер модели указан', 'Код модели указан')]
for pn, pg in enumerate(pdf.pages, 1):
    for obj, res, _ in ptxt.containers(pg):
        n = glyphs.edit_container(pdf, obj, res, lib, PAIRS)
        if n: log.append(f'p{pn}: text edits {n}')

# ---------- 2. QR codes ----------
def qr_img(url):
    q = qrcode.QRCode(version=3, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=24, border=1)
    q.add_data(url); q.make(fit=False)
    im = q.make_image(fill_color='black', back_color='white').convert('L')
    assert im.size == (744, 744), im.size
    return im
det = __import__('cv2').QRCodeDetector()
def decode(xo):
    a = np.asarray(PdfImage(xo).as_pil_image().convert('L'))
    a = np.pad(a, 40, constant_values=255)
    t, _, _ = det.detectAndDecode(a)
    return t
SPECIAL = {'qolip': {70: 'https://spsplast.uz/3d/', 71: 'https://spsplast.uz/ru/contact', 72: 'https://spsplast.uz'},
           'mahsulot': {3: 'https://spsplast.uz/ru/ready', 6: 'https://spsplast.uz/ru/ready', 105: 'https://spsplast.uz/ru/partners',
                        106: 'https://spsplast.uz/ru/ready', 107: 'https://spsplast.uz/ru/contact', 108: 'https://spsplast.uz'}}[KIND]
cache = {}
for pn, pg in enumerate(pdf.pages, 1):
    xd = pg.Resources.get('/XObject', {})
    for k in list(xd.keys()):
        v = xd[k]
        if v.get('/Subtype') != '/Image' or v.Width != 744 or v.Height != 744: continue
        if v.objgen not in cache: cache[v.objgen] = decode(v)
        t = cache[v.objgen]
        if not t: continue
        if 'sslip.io' in t or pn in SPECIAL:
            url = SPECIAL[pn]
        else:
            assert t.startswith('https://spsplast.com/'), (pn, t)
            url = 'https://spsplast.uz/' + t[len('https://spsplast.com/'):]
        im = qr_img(url)
        new = pikepdf.Stream(pdf, __import__('zlib').compress(im.tobytes(), 9))
        new.Type = Name.XObject; new.Subtype = Name.Image; new.Width = 744; new.Height = 744
        new.ColorSpace = Name.DeviceGray; new.BitsPerComponent = 8; new.Filter = Name.FlateDecode
        xd[k] = new
        log.append(f'p{pn}: QR {t} -> {url}')

# ---------- 3. model pages: number + № off, logo right ----------
def num_block(pg):
    bl, ops = ptxt.blocks(pg, pg.Resources)
    hit = [b for b in bl if re.fullmatch(r'\d{3}', b['text'].strip()) and b['fs'] > 30]
    return hit, bl, ops
def right_edge(ops, b, res):
    items = glyphs.glyph_items(list(ops), b['i0'], b['i1'], res)
    x = b['tm'][4]
    for g in items[1:]:
        x += float(ops[g['td']].operands[0])
    last = items[-1]
    return x + glyphs.width(res['/Font'][last['fk']], last['code'], last['fs'])
def is_no_form(xo):
    if xo.get('/Subtype') != '/Form' or '/Resources' not in xo: return False
    bl, _ = ptxt.blocks(xo, xo.Resources)
    return len(bl) == 1 and bl[0]['text'].strip() == '№'

def move_logo(im, right_px):
    a = np.asarray(im.convert('RGB')).astype(float)
    L = a.mean(2)
    band_col = np.median(a[20:60, 40:400].reshape(-1, 3), 0); bl = band_col.mean()
    # header band bottom: first row where column 40 departs from band colour
    hb = next(y for y in range(100, 800) if abs(a[y, 40].mean() - bl) > 40)
    reg = L[:hb, 1000:] > bl + 70
    ys, xs = np.where(reg)
    x0, x1, y0, y1 = xs.min() + 1000 - 10, xs.max() + 1000 + 10, max(ys.min() - 10, 0), min(ys.max() + 10, hb - 1)
    # band pattern period: shift with best match of band rows left of the logo
    best = None
    ys_ = slice(y0, y1)
    for s in range(x1 - x0 + 16, 1400):
        lo = max(s, 0)
        m1 = np.abs(a[ys_, lo:x0] - a[ys_, lo - s:x0 - s]).mean() if x0 - lo > 200 else None
        m2 = np.abs(a[ys_, x1 + s:2520] - a[ys_, x1:2520 - s]).mean() if 2520 - x1 - s > 150 else None
        ds = [m for m in (m1, m2) if m is not None]
        if not ds: continue
        d = sum(ds) / len(ds)
        if best is None or d < best[0] - 1e-9: best = (d, s)
    P = best[1]
    clean = a.copy()
    clean[y0:y1, x0:x1] = a[y0:y1, x0 - P:x1 - P]
    diff = a[y0:y1, x0:x1].mean(2) - clean[y0:y1, x0:x1].mean(2)
    alpha = np.clip(diff / (255 - clean[y0:y1, x0:x1].mean(2) + 1e-6), 0, 1)
    alpha[diff < 12] = 0
    logo_core = (xs.min() + 1000, xs.max() + 1000)
    dx = int(round(right_px - logo_core[1]))
    nx0, nx1 = x0 + dx, x1 + dx
    assert nx1 <= a.shape[1] and nx0 > x1, (nx0, nx1, x1)
    out = clean.copy()
    out[y0:y1, nx0:nx1] = clean[y0:y1, nx0:nx1] * (1 - alpha[:, :, None]) + 255 * alpha[:, :, None]
    return Image.fromarray(np.clip(out, 0, 255).round().astype(np.uint8)), (P, best[0], dx, hb)

DECOR = {}
if KIND == 'qolip' and DEC:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import decor
    DECOR = {23: ('m_fsd001.jpg', 0.88, True), 25: ('m_fsd002.jpg', 0.88, True), 30: ('m_fsd008.jpg', 0.88, False), 38: ('m_fsd016.jpg', 0.72, False)}

rights = []
model_pages = []
for pn, pg in enumerate(pdf.pages, 1):
    hit, bl, ops = num_block(pg)
    if not hit: continue
    assert len(hit) == 1, pn
    model_pages.append(pn)
    rights.append(right_edge(ops, hit[0], pg.Resources) * UNIT)
RIGHT_PT = float(np.median(rights))
log.append(f'model pages {len(model_pages)}; logo right edge {RIGHT_PT:.2f} pt (number right edges {min(rights):.1f}-{max(rights):.1f})')
for pn in model_pages:
    pg = pdf.pages[pn - 1]
    hit, bl, ops = num_block(pg); b = hit[0]
    ops = list(ops)
    keep = []
    xd = pg.Resources.XObject
    nos = {str(k) for k, v in xd.items() if is_no_form(v)}
    assert len(nos) == 1, (pn, nos)
    dropped = 0
    for i, ins in enumerate(ops):
        if b['i0'] <= i <= b['i1']: continue
        if str(ins.operator) == 'Do' and str(ins.operands[0]) in nos: dropped += 1; continue
        keep.append(ins)
    assert dropped == 1
    pg.obj.Contents = pdf.make_stream(pikepdf.unparse_content_stream(keep))
    big = [v for k, v in xd.items() if v.get('/Subtype') == '/Image' and v.Width == 2520 and v.Height == 3552]
    assert len(big) == 1
    xo = big[0]
    im = PdfImage(xo).as_pil_image().convert('RGB')
    im2, info = move_logo(im, RIGHT_PT * PXPT)
    if pn in DECOR:
        f, fw, wb = DECOR[pn]
        im2 = decor.compose(im2, os.path.join(DEC, f), fw, wb, 0.72)
        log.append(f'p{pn}: decor mold photo {f}')
    put_jpeg(xo, im2)
    log.append(f'p{pn}: number+№ removed, logo moved {info}')

# ---------- 4. contents page ----------
cpage = 4 if KIND == 'qolip' else 5
pg = pdf.pages[cpage - 1]
bl, ops = ptxt.blocks(pg, pg.Resources); ops = list(ops)
col = None; colat = {}
for i, ins in enumerate(ops):
    if str(ins.operator) == 'rg': col = tuple(round(float(x), 3) for x in ins.operands)
    if str(ins.operator) == 'BT': colat[i] = col
RED = (0.843, 0.149, 0.18)
nums = [b for b in bl if re.fullmatch(r'\d{3}', b['text'].strip()) and colat.get(b['i0']) == RED and b['fs'] < 10]
drop = set(); shift = {}
for b in nums:
    x, y = b['tm'][4], b['tm'][5]
    for i in range(b['i0'], b['i1'] + 1): drop.add(i)
    row = sorted([c for c in bl if abs(c['tm'][5] - y) < 0.6 and x < c['tm'][4] < x + 230 and c is not b], key=lambda c: c['tm'][4])
    if row and re.fullmatch(r'\d{3}', row[-1]['text'].strip()): row = row[:-1]      # page number stays
    if row:
        d = row[0]['tm'][4] - x
        for c in row: shift[c['i0']] = d
clipfix = {}
for i0, d in shift.items():
    j = i0 - 1
    while j > 0 and str(ops[j].operator) not in ('ET',):
        if str(ops[j].operator) == 're' and j + 2 < len(ops) and str(ops[j + 1].operator) in ('W', 'W*'):
            clipfix[j] = d; break
        j -= 1
new = []
cur_bt = None
for i, ins in enumerate(ops):
    if i in drop: continue
    if i in clipfix:
        o = [float(x) for x in ins.operands]; dd = clipfix[i] * 3.125
        o[0] -= dd; o[2] += dd; ins = CSI(o, ins.operator)
    if str(ins.operator) == 'BT': cur_bt = i
    if str(ins.operator) == 'Tm' and cur_bt in shift:
        o = list(ins.operands); o[4] = float(o[4]) - shift[cur_bt]; ins = CSI(o, ins.operator)
    new.append(ins)
pg.obj.Contents = pdf.make_stream(pikepdf.unparse_content_stream(new))
log.append(f'p{cpage}: contents — {len(nums)} model numbers removed, {len(shift)} name/code blocks shifted left')

# ---------- 5. render stamp on qolip back cover ----------
if KIND == 'qolip':
    pg = pdf.pages[71]
    for k, v in pg.Resources.XObject.items():
        if v.get('/Subtype') == '/Image' and v.Width == 5040:
            a = np.asarray(PdfImage(v).as_pil_image().convert('RGB')).copy()
            reg = a[3480:, 3000:].mean(2)
            ys, xs = np.where(reg > 120)
            if len(ys) > 500:
                y0, x0 = ys.min() + 3480 - 8, xs.min() + 3000 - 20
                a[y0:, x0:] = a[y0:, x0 - 1300:a.shape[1] - 1300]
                put_jpeg(v, Image.fromarray(a))
                log.append(f'p72: Corona render stamp removed ({x0},{y0})')

pdf.save(DST, object_stream_mode=pikepdf.ObjectStreamMode.generate)
print('\n'.join(log))
