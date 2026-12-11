# Qolip katalogiga yangi bet: o'xshash qolip betining nusxasi + mahsulot katalogidagi sahna / profil / изделие + yangi qolip rasmi
import sys, io, re, numpy as np, pikepdf
from pikepdf import Name
from PIL import Image
sys.path.insert(0,'/home/claude/wt-fasad/scripts/pdf/fasad-2026-12-02')
import ptxt, glyphs
src=open('compose_run.py').read().split('\ndef build(pn):')[0]
C={}; exec(src,C)                      # load(), place(), page_base(), bg, W, H
SQ=(206,516,2107,2004)
def xo(pg): 
    d=pg.Resources.XObject; ks=sorted(d.keys(),key=lambda k:int(k[2:])); return ks
def pil(x): return pikepdf.PdfImage(x).as_pil_image().convert("RGB")
def jstream(pdf,im,q=96,ss=0):
    b=io.BytesIO(); im.convert('RGB').save(b,'JPEG',quality=q,subsampling=ss)
    return pikepdf.Stream(pdf,b.getvalue(),Type=Name.XObject,Subtype=Name.Image,Width=im.width,Height=im.height,ColorSpace=Name.DeviceRGB,BitsPerComponent=8,Filter=Name.DCTDecode)
def square(cut,base_pn,wmax=1500,hmax=1680):
    c=C['load'](cut,0,wmax,hmax); o=C['place'](C['page_base'](base_pn),c,1053,1001)
    return Image.fromarray(np.clip(o+0.5,0,255).astype(np.uint8))
def izdelie(raster):
    a=np.asarray(raster).astype(int); r,g,b=a[...,0],a[...,1],a[...,2]
    m=((r-b)>14)&(r>150); m[:470]=False; m[2640:]=False
    import cv2
    m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((9,9),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(m,8); i=1+int(np.argmax(st[1:,4])); x,y,w,h=st[i,:4]
    s=int(max(w,h)*1.10); s=max(s,1100); cx,cy=x+w/2,y+h/2
    s=min(s,2520,2640-470)
    x0=int(min(max(cx-s/2,0),2520-s)); y0=int(min(max(cy-s/2,470),2640-s))
    return raster.crop((x0,y0,x0+s,y0+s)).resize((1400,1400),Image.LANCZOS),(x,y,w,h)
def dup(pdf,src_idx,at_idx):
    pdf.pages.insert(at_idx,pdf.pages[src_idx]); pg=pdf.pages[at_idx]
    res=pikepdf.Dictionary(pg.Resources); res.XObject=pikepdf.Dictionary(res.XObject); res.Font=pikepdf.Dictionary(res.Font)
    pg.obj.Resources=res; pg.obj.Contents=pdf.make_stream(pg.Contents.read_bytes())
    return pg
def add(pdf,prod,lib,tpl_pn,at_pn,prod_pn,cut,pairs,base_pn=None,sketch=None):
    pg=dup(pdf,tpl_pn-1,at_pn-1); ks=xo(pg); X=pg.Resources.XObject; pp=prod.pages[prod_pn-1]; pk=xo(pp); PX=pp.Resources.XObject
    ras=pil(X[ks[0]]); ras.paste(square(cut,base_pn or tpl_pn),SQ[:2]); X[ks[0]]=jstream(pdf,ras,97,0)
    X[ks[2]]=jstream(pdf,sketch,96,0) if sketch is not None else pdf.copy_foreign(PX[pk[2]])
    iz,bb=izdelie(pil(PX[pk[0]])); X[ks[5]]=jstream(pdf,iz,95,0)
    X[ks[4]]=pdf.copy_foreign(PX[pk[-1]])
    cs=pg.Contents.read_bytes(); pc=pp.Contents.read_bytes()
    m=re.search(rb'([\d.]+ 0 0 -[\d.]+ [\d.]+ [\d.]+ cm\n(?:[^\n]*\n){3})'+ks[4].encode()+rb' Do',cs); pm=re.search(rb'([\d.]+ 0 0 -[\d.]+ [\d.]+ [\d.]+ cm\n(?:[^\n]*\n){3})'+pk[-1].encode()+rb' Do',pc)
    cs=cs[:m.start(1)]+pm.group(1)+cs[m.end(1):]
    arrow=re.search(rb'% sps-strelka\n.*? f Q\n',pc,flags=re.S)
    cs=re.sub(rb'% sps-strelka\n.*? f Q\n',lambda _:(arrow.group(0) if arrow else b''),cs,count=1,flags=re.S)
    pg.obj.Contents=pdf.make_stream(cs)
    n=glyphs.edit_container(pdf,pg,pg.Resources,lib,pairs)
    return pg,n,bb
if __name__=='__main__':
    pdf=pikepdf.open('/home/claude/outputs/SPS_fasad_qoliplar_katalogi_MAX.pdf'); prod=pikepdf.open('/home/claude/outputs/SPS_fasad_mahsulot_katalogi_MAX.pdf')
    lib=glyphs.Lib(pdf)
    pg,n,bb=add(pdf,prod,lib,36,37,48,'cut5/K10.png',[('35×120 · KRN-007','18×120 · KRN-001'),('350','180'),('115 мм','65 мм'),('КАРНИЗ · KRN-007','КАРНИЗ · KRN-001')])
    print('edits',n,'izdelie bbox',bb)
    out=pikepdf.Pdf.new(); out.pages.append(pdf.pages[36]); out.save('/tmp/sample.pdf')
