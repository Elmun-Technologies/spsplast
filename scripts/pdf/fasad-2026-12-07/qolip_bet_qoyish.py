import sys, io, os, numpy as np, cv2, pikepdf
from pikepdf import Name, PdfImage
from PIL import Image, ImageFilter
sys.path.insert(0,'/home/claude/work')
import compose as C
SRC,DST=sys.argv[1:3]
SQ=(206,516)
PAGES={'KRN-001':41,'KRN-003':42,'KRN-002':43,'KRN-005':45,'KRN-007':46,'KRN-009':49,'KRN-010':50,'KRN-011':51,'KRN-012':52,'NL-003':54,'NL-002':55,'PL-002':56,'PL-005':60,'PL-014':67,'PL-016':70,'KPL-007':76,'KPL-008':78}
SRCDIR=os.environ.get('SRCDIR','/home/claude/work/neg/ref4')
def jpeg(im,q=97):
    b=io.BytesIO(); im.convert('RGB').save(b,'JPEG',quality=q,subsampling=0,optimize=True); return b.getvalue()
def imgs(pg):
    out={}
    def walk(res):
        for k,v in res.XObject.items():
            if v.get('/Subtype')=='/Image': out[(int(v.Width),int(v.Height))]=v
            elif v.get('/Subtype')=='/Form' and '/Resources' in v and '/XObject' in v.Resources: walk(v.Resources)
    walk(pg.Resources); return out
pdf=pikepdf.open(SRC)
only=set(sys.argv[3:])
for code,pn in PAGES.items():
    if only and code not in only: continue
    xo=imgs(pdf.pages[pn-1])[(2520,3552)]
    L=PdfImage(xo).as_pil_image().convert('RGB')
    cur=np.asarray(L.crop((SQ[0],SQ[1],SQ[0]+C.W,SQ[1]+C.H))).astype(float)
    border=np.zeros((C.H,C.W),bool); border[:120]=True; border[-90:]=True; border[:,:120]=True; border[:,-110:]=True
    base=C.bg.astype(float)+np.median((cur-C.bg)[border],axis=0)[None,None,:]
    cut=Image.open(f'{SRCDIR}/{code}.png').convert('RGBA'); cut=cut.crop(cut.getbbox())
    s=min(1850/cut.width,1500/cut.height); cut=cut.resize((round(cut.width*s),round(cut.height*s)),Image.LANCZOS)
    out=C.place(base,cut,1053,1001)
    L.paste(Image.fromarray(np.clip(out+0.5,0,255).astype(np.uint8)),SQ)
    xo.write(jpeg(L),filter=Name.DCTDecode); print(code,pn,flush=True)
pdf.save(DST,object_stream_mode=pikepdf.ObjectStreamMode.generate); print('saved',DST)
