# Decor pages: accurate re-renders instead of the owner's raw phone photos (FSD-008, FSD-016), FSD-001/002 back to the
# designer's renders (their pattern matches the real molds), corrected scenes and product images.
# usage: patch_pdfs.py qolip|mahsulot <in.pdf> <out.pdf> <assets dir>
import sys, io, os
import numpy as np, pikepdf
from pikepdf import Name, PdfImage
from PIL import Image
KIND, SRC, DST, A = sys.argv[1:5]
SQ = (206, 516, 2313, 2520)
def jpeg(im, q=97):
    b = io.BytesIO(); im.convert('RGB').save(b, 'JPEG', quality=q, subsampling=0, optimize=True); return b.getvalue()
def put(xo, im): xo.write(jpeg(im), filter=Name.DCTDecode); xo.Width, xo.Height = im.size
def imgs(pg):
    return {(int(v.Width), int(v.Height)): v for k, v in pg.Resources.XObject.items() if v.get('/Subtype') == '/Image'}
pdf = pikepdf.open(SRC); log = []
def left(pg): return imgs(pg)[(2520, 3552)]
if KIND == 'qolip':
    for pn, src in ((23, 'L23.png'), (25, 'L25.png')):      # designer render back (photo removed); logo move kept
        xo = left(pdf.pages[pn - 1]); cur = PdfImage(xo).as_pil_image().convert('RGB')
        orig = Image.open(os.path.join(A, src)).convert('RGB')
        cur.paste(orig.crop(SQ), SQ[:2]); put(xo, cur); log.append(f'p{pn}: designer render restored in studio square')
    for pn, sq, inset, scene in ((30, 'SQ30.png', 'IN30.jpg', 'S30.jpg'), (38, 'SQ38.png', 'IN38.jpg', 'S38.jpg')):
        pg = pdf.pages[pn - 1]; xs = imgs(pg)
        xo = xs[(2520, 3552)]; cur = PdfImage(xo).as_pil_image().convert('RGB')
        cur.paste(Image.open(os.path.join(A, sq)).convert('RGB'), SQ[:2]); put(xo, cur)
        put(xs[(1400, 1400)], Image.open(os.path.join(A, inset)))
        sc = Image.open(os.path.join(A, scene)); put(xs[sc.size], sc)
        log.append(f'p{pn}: mold render, product inset, scene replaced')
else:
    for pn, src, box, scene in ((41, 'M41new.png', (200, 1140, 2330, 1880), 'S30.jpg'), (49, 'M49new.png', (780, 640, 1900, 2600), 'S38.jpg')):
        pg = pdf.pages[pn - 1]; xs = imgs(pg)
        xo = xs[(2520, 3552)]; cur = PdfImage(xo).as_pil_image().convert('RGB')
        new = Image.open(os.path.join(A, src)).convert('RGB')
        cur.paste(new.crop(box), box[:2]); put(xo, cur)
        sc = Image.open(os.path.join(A, scene)); put(xs[sc.size], sc)
        log.append(f'p{pn}: product image + scene replaced')
pdf.save(DST, object_stream_mode=pikepdf.ObjectStreamMode.generate)
print('\n'.join(log))
