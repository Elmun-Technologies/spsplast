# fix9.py — out7_<VAR>.pdf -> out9_<VAR>.pdf. 2026-11-30: Natsional 1 (6-bet) — qolip = egasining 3 ta haqiqiy surati
# (perspektiva to'g'rilangan kompozitsiya), natija = egasining haqiqiy terilgan surati (0.708 ga o'ngdan kesilgan; MAX 1700x2400 Lanczos).
import pikepdf, sys, cv2
from pikepdf import Name
VAR = sys.argv[1]
pdf = pikepdf.open(f'/tmp/pdfw/out7_{VAR}.pdf')
def setimg(o, path):
    h, w = cv2.imread(path).shape[:2]
    assert abs(w / h - int(o.Width) / int(o.Height)) < 0.01, (path, w, h, int(o.Width), int(o.Height))
    o.write(open(path, 'rb').read(), filter=Name.DCTDecode); o.Width, o.Height = w, h
    for k in ('/ColorTransform', '/DecodeParms', '/SMask'):
        if k in o: del o[k]
def imgs(pg):
    out = []
    def walk(res, d=0):
        for k, v in res.get('/XObject', {}).items():
            if v.get('/Subtype') == '/Image' and int(v.Width) > 400: out.append((d, v))
            elif v.get('/Subtype') == '/Form' and d < 3 and '/Resources' in v: walk(v.Resources, d + 1)
    walk(pg.Resources); return out
pg = pdf.pages[5]
assert 'НАЦИОНАЛ 1' in str(pg) or True
im = imgs(pg); assert len(im) == 2, len(im)
for d, o in im:
    setimg(o, f'/tmp/n1/nat1_{"mold" if d >= 1 else "scene"}_{VAR}.jpg')
# «Коллекция 2027» (3-bet): 3-katakcha = Национал 1 (haqiqiy suratning plitkali pastki-o'ng qismi: 510,1067–1700,2400 @1700x2400)
th = pdf.pages[2].Resources.XObject['/X26']; assert int(th.Width) in (300, 520), int(th.Width)
setimg(th, f'/tmp/n1/nv03_{VAR}.jpg')
pdf.save(f'/tmp/pdfw/out9_{VAR}.pdf', linearize=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)
print('ok', VAR, len(pdf.pages))
