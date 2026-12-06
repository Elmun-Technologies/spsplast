# PL-004 «Рифленый» (2026-12-06): real mould = 7 flat strips (2,4,6 raised in the mould -> flat channels in the product), 25 mm end bands.
# usage: patch_pl004.py qolip|mahsulot <in.pdf> <out.pdf> <assets dir with SQ47.png IN47.jpg PROF47.png S47.jpg L71.png>
import sys, io, os
import pikepdf
from pikepdf import Name, PdfImage
from PIL import Image
KIND, SRC, DST, A = sys.argv[1:5]
def jpeg(im, q=97):
    b = io.BytesIO(); im.convert('RGB').save(b, 'JPEG', quality=q, subsampling=0, optimize=True); return b.getvalue()
def put(xo, im): xo.write(jpeg(im), filter=Name.DCTDecode); xo.Width, xo.Height = im.size
def imgs(pg): return {(int(v.Width), int(v.Height)): v for k, v in pg.Resources.XObject.items() if v.get('/Subtype') == '/Image'}
ld = lambda n: Image.open(os.path.join(A, n))
pdf = pikepdf.open(SRC)
if KIND == 'qolip':
    pg = pdf.pages[46]; xs = imgs(pg); xo = xs[(2520, 3552)]; cur = PdfImage(xo).as_pil_image().convert('RGB')
    cur.paste(ld('SQ47.png').convert('RGB'), (206, 516)); put(xo, cur)
    put(xs[(640, 640)], ld('IN47.jpg')); put(xs[(900, 900)], ld('PROF47.png')); put(xs[(1553, 2232)], ld('S47.jpg'))
else:
    pg = pdf.pages[70]; xs = imgs(pg); xo = xs[(2520, 3552)]; cur = PdfImage(xo).as_pil_image().convert('RGB')
    new = ld('L71.png').convert('RGB'); box = (780, 400, 1800, 2900); cur.paste(new.crop(box), box[:2]); put(xo, cur)
    put(xs[(900, 900)], ld('PROF47.png')); put(xs[(1553, 2232)], ld('S47.jpg'))
pdf.save(DST, object_stream_mode=pikepdf.ObjectStreamMode.generate)
print(KIND, 'ok')
