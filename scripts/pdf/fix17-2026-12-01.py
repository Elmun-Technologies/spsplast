# fix17.py — out16_<VAR>.pdf -> out17_<VAR>.pdf (2026-12-01, egasi: «kubikchalar izli bo'lishi kerak»):
# Рояль 2 (104-bet) va Виндовс (110-bet) natija rasmidagi 100×100 kubiklarga qolipdagi naqsh qo'yilgan sahna
# (public/3d/t69|t84/r_04.jpg — scripts/3d/sahna/kubik-izi-2026-12-01/); Рокки (102-bet) — qolipdan 3D render
# (public/3d/t63/r_04.jpg — scripts/3d/sahna/rokki-2026-12-01/). MAX = 1700×2400, web = asl o'lchamda q90.
import pikepdf, sys, io
from pikepdf import Name
from PIL import Image
VAR = sys.argv[1]; R = '/home/claude/spsplast/public/3d'
pdf = pikepdf.open(f'/tmp/pdfw/out16_{VAR}.pdf'); assert len(pdf.pages) == 127
for page, key, tid in ((102, '/X191', 't63'), (104, '/X239', 't69'), (110, '/X91', 't84')):
    x = pdf.pages[page - 1].Resources.XObject[key]; assert x.Subtype == '/Image'
    im = Image.open(f'{R}/{tid}/r_04.jpg').convert('RGB')
    if (im.width, im.height) != (int(x.Width), int(x.Height)): im = im.resize((int(x.Width), int(x.Height)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'JPEG', quality=95 if VAR == 'max' else 90, subsampling=0 if VAR == 'max' else 2)
    x.write(b.getvalue(), filter=Name.DCTDecode)
    for k in ('/DecodeParms', '/SMask', '/Decode'):
        if k in x: del x[k]
    x.ColorSpace = Name.DeviceRGB; x.BitsPerComponent = 8
pdf.save(f'/tmp/pdfw/out17_{VAR}.pdf', linearize=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)
print('ok', VAR)
