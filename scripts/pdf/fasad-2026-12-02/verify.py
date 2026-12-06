#!/usr/bin/env python3
# verify.py <qolip|mahsulot> old.pdf new.pdf : page-by-page text diff + footer numbers + stale strings + QR decode
import sys, re, subprocess, collections
import pikepdf, numpy as np, cv2
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import ptxt
kind, old, new = sys.argv[1:4]
po, pn_ = pikepdf.open(old), pikepdf.open(new)
def text(path, p): return subprocess.run(['pdftotext', '-f', str(p), '-l', str(p), '-layout', path, '-'], capture_output=True, text=True).stdout
RXC = re.compile(r'TP-\d{3}')
def codes(path, pdf):
    d = {}
    for p, pg in enumerate(pdf.pages, 1):
        t = text(path, p)
        m = re.search(r'(\d+×\d+) · (TP-\d{3})', t)
        if m: d[p] = m.group(2)
    return d
co, cn = codes(old, po), codes(new, pn_)
print('old termo pages', co); print('new termo pages', cn)
deleted = sorted(p for p, c in co.items() if c in ('TP-005', 'TP-007', 'TP-010', 'TP-011'))
nm = {}; k = 0
for p in range(1, len(po.pages) + 1):
    if p in deleted: continue
    k += 1; nm[k] = p                      # new page -> old page
assert k == len(pn_.pages), (k, len(pn_.pages))
# footer numbers
bad = []
for p, pg in enumerate(pn_.pages, 1):
    bl, _ = ptxt.blocks(pg, pg.Resources)
    c = [b['text'].strip() for b in bl if b['fs'] < 8.5 and re.fullmatch(r'\d{3}', b['text'].strip()) and b['tm'][5] > 700]
    op = nm[p]; bo, _ = ptxt.blocks(po.pages[op - 1], po.pages[op - 1].Resources)
    had = [b['text'].strip() for b in bo if b['fs'] < 8.5 and re.fullmatch(r'\d{3}', b['text'].strip()) and b['tm'][5] > 700]
    if had and f'{p:03d}' not in c and p > 5 and not (kind == 'mahsulot' and p in (5,)): bad.append((p, op, had, c))
print('footer mismatches:', bad[:10], len(bad))
# per page text diff for untouched pages
chg = collections.defaultdict(list)
for p in range(1, len(pn_.pages) + 1):
    a = text(old, nm[p]); b = text(new, p)
    strip = lambda s: re.sub(r'\b0\d\d\b', '###', re.sub(r'\s+', ' ', s))
    if strip(a) != strip(b): chg[p].append('text differs')
print('pages whose text differs (excluding 3-digit numbers):', sorted(chg))
# stale strings
alltxt = ''.join(text(new, p) for p in range(1, len(pn_.pages) + 1))
print('«ПРЯМАЯ» left:', alltxt.count('ПРЯМАЯ'), '| TP-005/007/010/011 occurrences:', {c: alltxt.count(c) for c in ('TP-005', 'TP-007', 'TP-010', 'TP-011')})
for s in ('№', '2026', 'spsplast.com'): print(f'{s!r}:', alltxt.count(s))
# QR decode on changed pages
det = cv2.QRCodeDetector()
for p in sorted(cn):
    pg = pn_.pages[p - 1]; ok = []
    for k, v in pg.Resources.XObject.items():
        if v.get('/Subtype') == '/Image' and v.Width == 744:
            from pikepdf import PdfImage
            a = np.asarray(PdfImage(v).as_pil_image().convert('L')); a = np.pad(a, 40, constant_values=255)
            t, _, _ = det.detectAndDecode(a); ok.append(t)
    print('QR p%d' % p, cn[p], ok)
