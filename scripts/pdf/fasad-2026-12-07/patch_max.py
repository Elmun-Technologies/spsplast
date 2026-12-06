import sys, io, glob, os, pikepdf
from pikepdf import Name, PdfImage
from PIL import Image
SRC, DST = sys.argv[1:3]
SQ = (206, 516, 2313, 2520)
def jpeg(im, q=97):
    b = io.BytesIO(); im.convert('RGB').save(b, 'JPEG', quality=q, subsampling=0, optimize=True); return b.getvalue()
pdf = pikepdf.open(SRC)
for f in sorted(glob.glob('new/sq*.png')):
    pn = int(os.path.basename(f)[2:-4]); pg = pdf.pages[pn - 1]
    xs = {(int(v.Width), int(v.Height)): v for k, v in pg.Resources.XObject.items() if v.get('/Subtype') == '/Image'}
    xo = xs[(2520, 3552)]; L = PdfImage(xo).as_pil_image().convert('RGB')
    L.paste(Image.open(f).convert('RGB'), SQ[:2])
    xo.write(jpeg(L), filter=Name.DCTDecode); xo.Width, xo.Height = L.size
    print(pn, end=' ', flush=True)
# extra scene/other replacements: new/scene_<pn>_<w>x<h>.jpg
for f in sorted(glob.glob('new/scene_*.jpg')):
    _, pn, wh = os.path.basename(f)[:-4].split('_'); w, h = map(int, wh.split('x')); pg = pdf.pages[int(pn) - 1]
    xs = {(int(v.Width), int(v.Height)): v for k, v in pg.Resources.XObject.items() if v.get('/Subtype') == '/Image'}
    im = Image.open(f); assert im.size == (w, h); xo = xs[(w, h)]; xo.write(jpeg(im), filter=Name.DCTDecode)
    print('scene', pn, end=' ', flush=True)
pdf.save(DST, object_stream_mode=pikepdf.ObjectStreamMode.generate)
print('\nsaved', DST)
