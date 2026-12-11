import json, numpy as np, cv2, sys
from PIL import Image, ImageFilter
bg=np.load('bg.npy'); g=bg.mean(2); H,W=g.shape
boxes=json.load(open('boxes.json'))
PAGE={19:1,20:3,21:2,22:4,23:5,24:7,25:6,26:8,27:9,28:11,29:10,30:12,31:13,32:15,33:14,34:16}
KRN={35:5,36:7,37:6,38:8,39:10}
SINGLE={35:'cut2/KRN-005.png',36:'cut2/KRN-007.png',37:'cut2/KRN-006.png',38:'cut2/KRN-008.png',39:'cut2/KRN-010.png',41:'cut3/u13.png',42:'cut3/u16.png',43:'cut3/u17.png',49:'cut3/u19.png',58:'cut3/u23.png',59:'cut3/u24.png'}
# 2026-12-08: egasining suratlari — K (Tyaga_va_karnizlar_26.zip, cut_k.py / rembg) va plakatlar (P05 Nalichnik 18×120, P29 Taroq 2)
SINGLE.update({35:'cut5/K02.png',36:'cut5/K03.png',39:'cut5/K27.png',40:'cut4/P06m.png',41:'cut5/P07m.png',42:'cut5/K18m.png',43:'cut5/P29m.png',44:'cut5/K36m.png',
 46:'cut5/K14m.png',49:'cut5/u19m.png',51:'cut5/i3919c.png',52:'cut5/K05.png',53:'cut5/K09.png',54:'cut5/K12_350.png',55:'cut5/K12_450.png',56:'cut5/KPL007.png',57:'cut5/K12.png'})
# Egasining 2-tekshiruvi (2026-12-09 yakuni). Hamma qolip sutrang (cream.npy): oq ABS -> kanal ko'paytiruvchisi, kulrang PP (u19) -> yorqinlik nisbati.
# K-suratlar: mk5c.py (rembg + pushti chet), plakatlar: P02/P06/P07/P30 (to'rtburchak kesma). KRN-007 = K03 (S-profil; K04 emas),
# PL-008 = K14 (pog'onali chet), PL-016 = P02 «30×120 Plaster» (3 ingichka qirra), PL-004 = P29 «Taroq 2» (3 keng kanal — mahsulotdagi 3 ta o'yiq; Taroq 1 da 4 chiziq), NL-003 = P07 «15×120», PL-014 = u19 sutrang tusda.
# Kapitel-baza: profil bir xil, uzunlik har xil -> K12 (550) suratining o'rta qismi perspektivaga mos qisqartirilgan (mk5d.py): 450 (KPL-005), 350 (KPL-004).
# KPL-007 = juft qolip: K08 (kapitel) + K09 (baza). 47/48/50 — avvalgi rasm (mahsulotga mos).
ROT={15:0,16:0}
import os
MOLDS_ONLY=os.environ.get('MOLDS_ONLY')=='1'; OUT='new2' if MOLDS_ONLY else 'new'
def load(name,rot,wmax,hmax):
    c=Image.open(name if name.endswith('.png') else f'cut2/{name}.png').convert('RGBA'); c=c.crop(c.getbbox())
    r=rot if rot is not None else -90
    c=c.rotate(r,expand=True,resample=Image.BICUBIC)
    c=c.crop(c.getbbox())
    s=min(wmax/c.width,hmax/c.height)
    c=c.resize((round(c.width*s),round(c.height*s)),Image.LANCZOS)
    if s>1.0: c=c.filter(ImageFilter.UnsharpMask(1.2,40,2))
    return c
def shadow(canvas_a,off=(26,40),blur=40,a=0.5):
    sh=Image.new('L',(W,H),0); sh.paste(Image.fromarray(canvas_a),off)
    return np.asarray(sh.filter(ImageFilter.GaussianBlur(blur))).astype(float)/255*a
def place(base,cut,cx,cy):
    x=int(cx-cut.width/2); y=int(cy-cut.height/2)
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); lay.alpha_composite(cut,(x,y)) if x>=0 and y>=0 else lay.paste(cut,(x,y))
    a=np.asarray(lay).astype(float); al=a[...,3:]/255
    sh=shadow(a[...,3].astype(np.uint8))
    out=base*(1-sh[...,None]); out=out*(1-al)+a[...,:3]*al
    return out
def product_layer(pn):
    sq=np.asarray(Image.open(f'sq/sq{pn}.png').convert('RGB')).astype(float)
    d=np.abs(sq.mean(2)-g)
    m=(d>22).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8))
    k,lab,st,_=cv2.connectedComponentsWithStats(m)
    comps=[i for i in range(1,k) if st[i,4]>20000]
    pi=max(comps,key=lambda i:st[i,1]+st[i,3])      # lowest component = product
    pm=(lab==pi).astype(np.uint8)
    CLIP={32:(440,1012,1345,1880),34:(505,1028,1350,1870)}
    if pn in CLIP:
        x0,y0,x1,y1=CLIP[pn]; r=np.zeros_like(pm); r[y0:y1,x0:x1]=1; pm=pm*r
    CUT={34:(1284,990,1520,1128)}
    al=cv2.dilate(pm,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*60+1,2*60+1)))
    al=cv2.GaussianBlur(al.astype(np.float32),(0,0),22)
    # do not take pixels belonging to other objects
    other=((m>0)&(cv2.dilate(pm,np.ones((7,7),np.uint8))==0)).astype(np.uint8)
    al=al*(1-cv2.dilate(other,np.ones((11,11),np.uint8)))
    al=cv2.GaussianBlur(al,(0,0),2)
    for i in comps:
        if i!=pi:
            o=cv2.dilate((lab==i).astype(np.uint8),np.ones((9,9),np.uint8)); al=al*(1-o)
    if pn in CUT:
        x0,y0,x1,y1=CUT[pn]; al[y0:y1,x0:x1]=0; al=cv2.GaussianBlur(al,(0,0),7)
    return sq,al[...,None]
def stack_slots(pn):
    return {'pp':(1123,453+ (0 if pn!=26 else 5)),'abs':(1045,1010+(0 if pn!=26 else 5))}
def page_base(pn):
    sq=np.asarray(Image.open(f'sq/sq{pn}.png').convert('RGB')).astype(float)
    border=np.zeros((H,W),bool); border[:120]=True; border[-90:]=True; border[:,:120]=True; border[:,-110:]=True
    dlt=np.median((sq-bg)[border],axis=0)
    return bg.astype(float)+dlt[None,None,:]
def build(pn):
    base=page_base(pn)
    if pn in SINGLE:
        c=load(SINGLE[pn],0,1400,1620)
        return place(base,c,1053,1001)
    fs=PAGE[pn]; rot=ROT.get(fs,-90)
    if MOLDS_ONLY:   # 2026-12-08 egasi: qolip blokida faqat qora PP + oq ABS (mahsulot «ИЗДЕЛИЕ» oynasida bor)
        if 19<=pn<=26: wm,hm,P,A=1620,640,(1085,640),(1025,1365)
        elif pn in (32,34): wm=hm=900; P,A=(585,1000),(1515,1010)
        else: wm,hm,P,A=1460,680,(1085,615),(1025,1385)
        pp=load(f'FSD-{fs:03d}-pp',rot,wm,hm); ab=load(f'FSD-{fs:03d}-abs',rot,wm,hm)
        return place(place(base,pp,*P),ab,*A)
    sq,al=product_layer(pn)
    if 19<=pn<=26:
        wm,hm=1215,520
        pp=load(f'FSD-{fs:03d}-pp',rot,wm,hm); ab=load(f'FSD-{fs:03d}-abs',rot,wm,hm)
        out=place(base,pp,1123,455); out=place(out,ab,1050,1015)
    elif pn in (32,34):
        wm=hm=760
        pp=load(f'FSD-{fs:03d}-pp',rot,wm,hm); ab=load(f'FSD-{fs:03d}-abs',rot,wm,hm)
        out=place(base,pp,655,600); out=place(out,ab,1440,610)
    else:
        pp=load(f'FSD-{fs:03d}-pp',rot,880,540); ab=load(f'FSD-{fs:03d}-abs',rot,880,540)
        out=place(base,pp,575,730); out=place(out,ab,1465,750)
    out=out*(1-al)+sq*al
    return out
if __name__=='__main__':
    pns=[int(x) for x in sys.argv[1:]] or list(PAGE)+list(SINGLE)
    for pn in pns:
        o=build(pn); Image.fromarray(np.clip(o+0.5,0,255).astype(np.uint8)).save(f'{OUT}/sq{pn}.png'); print(pn,flush=True)
