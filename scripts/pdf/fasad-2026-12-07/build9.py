# Fasad qolip katalogi: eski mahsulot katalogidagi hamma kod qolipi bilan (2026-12-09). 68 -> 89 bet.
#   python3 build9.py <qolip MAX kirish> <mahsulot MAX> <chiqish MAX>
import sys, io, re, os, math, json, subprocess, numpy as np, pikepdf, qrcode
from pikepdf import Name
from PIL import Image
sys.path.insert(0,'/home/claude/wt-fasad/scripts/pdf/fasad-2026-12-02'); sys.path.insert(0,'/home/claude/wt-fasad/scripts/3d/sahna/karniz-2026-12-07')
import ptxt, glyphs, chizma
import addpage as A
X9=''
# ---------- profil chizmalari (t: tepadan mm, z: chiqish mm)
def sk(code,W,D,pts):
    pts=[(float(t),float(z)) for t,z in pts]
    if pts[0][0]>pts[-1][0]: pts=pts[::-1]
    zmax=max(z for _,z in pts); pts=[(t,z*D/zmax) for t,z in pts]
    chizma.draw(code,W,D,pts,'sk9'); return Image.open(f'sk9/{code}.png').convert('RGB')
from sketch_new import K4 as _K4, KPL8 as _K8
N2=[[0.0,0.0],[1.1,26.1],[3.2,27.9],[27.9,28.4],[29.9,30.5],[31.0,48.9],[33.1,51.0],[117.1,51.0],[119.3,48.9],[120.2,35.5],[126.1,33.6],[129.8,33.2],[133.5,32.0],[136.9,30.0],[140.1,27.2],[143.0,23.8],[145.4,19.8],[147.4,15.3],[148.8,10.4],[149.7,5.3],[150.0,0.0]]
N3=[(0,60),(29,60),(33,51),(43,51),(47,60),(103,60),(107,51),(117,51),(121,60),(150,60)]
K2=[[0.0,17.5],[6.5,18.0],[7.1,20.9],[11.9,21.4],[12.6,24.5],[17.5,25.0],[18.9,29.1],[24.6,30.2],[29.5,26.5],[81.8,27.1],[88.2,32.3],[100.9,32.7],[107.9,38.2],[114.3,38.6],[114.6,40.4],[115.3,42.2],[116.6,43.9],[118.4,45.5],[120.7,47.1],[123.4,48.5],[126.5,49.9],[130.0,51.1],[133.8,52.2],[138.0,53.1],[142.3,53.8],[146.9,54.4],[151.6,54.8],[156.4,55.0],[179.3,55.0]]
K3=[(178,59.4),(157,59.4),(155,54),(153,52)]+[(140-32*math.cos(math.radians(t)),27+24*math.sin(math.radians(t))) for t in range(90,-1,-6)]+[(64,27),(61,19.6),(20,19.6),(15.6,11),(0,11)]
KB=[(720,150),(140,150),(125,170),(125,440),(140,455),(210,465),(216,482),(226,540),(260,600),(320,640),(385,655),(385,845),(360,860),(300,875),(272,910),(266,950),(274,990),(300,1020),(360,1035),(385,1042),(385,1195),(400,1210),(720,1212)]
def SKETCH(code,D=None):
    if code=='NL-002': return sk(code,150,50,[(150-x,z) for x,z in N2[1:-1]])
    if code=='NL-003': return sk(code,150,60,[(t,z) for t,z in N3])
    if code=='KRN-002': return sk(code,180,55,[(180-s,z) for s,z in K2])
    if code=='KRN-003': return sk(code,180,60,[(180-x,z) for x,z in K3])
    if code=='KRN-004-18': return sk(code,180,65,[((y-330)/(1350-330)*180,(x-305)) for x,y in _K4[1:-1]])
    if code=='KPL-008': 
        ys=[p[1] for p in _K8]; y0,y1=min(ys),max(ys); return sk(code,125,85,[((y-y0)/(y1-y0)*125,x) for x,y in _K8[1:-1]])
    if code.startswith('KPL'): return sk(code,125,D or 65,[((y-150)/(1212-150)*125,(720-x)) for x,y in KB[1:-1]])
    if code=='KRN-011': return sk(code,450,115,[(0,105),(74,105),(74,82),(158,82),(158,59),(242,59),(242,36),(326,36),(326,30),(342,30),(342,22),(450,22)])
# ---------- yordamchilar
def cms(pg):
    cs=pg.Contents.read_bytes(); X=pg.Resources.XObject; out=[]
    for m in re.finditer(rb'([\d.]+) 0 0 -([\d.]+) ([\d.]+) ([\d.]+) cm\n(?:[^\n]*\n){3}(/X\d+) Do',cs):
        k=m.group(5).decode(); out.append(dict(k=k,sx=float(m.group(1)),w=int(X[k].get('/Width',0)),h=int(X[k].get('/Height',0)),m=m))
    return cs,out
def role(items):
    r={}
    for it in items:
        if it['w']==2520 and it['h']==3552: r['raster']=it
        elif abs(it['sx']-518.75)<1: r['panel']=it
        elif it['w']==744: r['qr']=it
        elif abs(it['sx']-421.875)<1: r['izd']=it
        else: r['scene']=it
    return r
def blocks(pg): return ptxt.blocks(pg,pg.Resources)
def setb(pdf,pg,lib,pred,new):
    bl,ops=blocks(pg); hit=[b for b in bl if pred(b)]
    if not hit: raise KeyError(('blok yo\'q',new))
    b=hit[0]
    if b['text']==new: return
    ops=glyphs.replace_in_block(list(ops),b,pg.Resources,lib,b['text'],new); glyphs.write_ops(pdf,pg,ops)
def qr_img(url):
    q=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,box_size=10,border=2); q.add_data(url); q.make(fit=True)
    return q.make_image(fill_color='black',back_color='white').convert('RGB').resize((744,744),Image.NEAREST)
def ptext(prod,pn):
    bl,_=blocks(prod.pages[pn-1]); t=[b['text'] for b in bl]; d=dict(title=t[0],line=t[1])
    for i,x in enumerate(t):
        if x.startswith('РАЗМЕР, ММ'): d['size']=t[i+1]
        if x=='ТОЛЩИНА': d['dep']=t[i+1]
    return d
def put_square(pdf,pg,cut,base_pn,wmax=1500,hmax=1680):
    r=role(cms(pg)[1]); ras=A.pil(pg.Resources.XObject[r['raster']['k']]); ras.paste(A.square(cut,base_pn,wmax,hmax),A.SQ[:2])
    pg.Resources.XObject[r['raster']['k']]=A.jstream(pdf,ras,97,0)
def put_panel(pdf,pg,im): pg.Resources.XObject[role(cms(pg)[1])['panel']['k']]=A.jstream(pdf,im,96,0)
def new_page(pdf,prod,lib,S):
    code=S['code']; tpl=S['tpl']; pg=A.dup(pdf,tpl-1,len(pdf.pages)); X=pg.Resources.XObject; pp=prod.pages[S['prod']-1]; PX=pp.Resources.XObject
    cs,it=cms(pg); r=role(it); pcs,pit=cms(pp); pr=role(pit)
    T=ptext(prod,S['prod']); T.update(S.get('text',{}))
    bl,_=blocks(pg); t0=[b['text'] for b in bl]; tt,tl=t0[0],t0[1]
    # rasmlar
    put_square(pdf,pg,S['cut'],tpl)
    skc=S.get('sketch'); panel=SKETCH(skc if isinstance(skc,str) else code, S.get('D')) if skc else None
    X[r['panel']['k']]=A.jstream(pdf,panel,96,0) if panel is not None else pdf.copy_foreign(PX[pr['panel']['k']])
    iz,_=A.izdelie(A.pil(PX[pr['raster']['k']])); X[r['izd']['k']]=A.jstream(pdf,iz,95,0)
    X[r['scene']['k']]=pdf.copy_foreign(PX[pr['scene']['k']])
    X[r['qr']['k']]=A.jstream(pdf,qr_img('https://spsplast.uz/3d/'+S.get('slug',code.lower())+'/'),96,0)
    cs=pg.Contents.read_bytes()
    cs=re.sub(rb'% sps-strelka\n.*? f Q\n',b'',cs,flags=re.S)
    m=role(cms(pg)[1])['scene']['m']; pm=pr['scene']['m']
    arrow=re.search(rb'% sps-strelka\n.*? f Q\n',pcs,flags=re.S)
    mat=pcs[pm.start():pm.start(5)]        # matritsa + 3 qator (mahsulot betidan)
    end=cs.find(b'Do\nQ\n',m.start())+5
    cs=cs[:m.start()]+mat+r['scene']['k'].encode()+b' Do\nQ\n'+(arrow.group(0) if arrow else b'')+cs[end:]
    pg.obj.Contents=pdf.make_stream(cs)
    # matn
    title=T['title']; line=T['line']; cd=line.split('· ')[-1]
    setb(pdf,pg,lib,lambda b:b['text']==tt and b['fs']>15,title)
    setb(pdf,pg,lib,lambda b:b['text']==tl,line)
    bl,_=blocks(pg); t=[b['text'] for b in bl]; i=t.index('РАЗМЕР, ММ'); old_size=t[i+1]; j=t.index('ГЛУБИНА'); old_dep=t[j+1]
    setb(pdf,pg,lib,lambda b:b['text']==old_size and abs(b['fs']-11.87)<.1,T['size'])
    setb(pdf,pg,lib,lambda b:b['text']==old_dep and abs(b['fs']-11.87)<.1 and b['tm'][4]>280,T['dep'])
    setb(pdf,pg,lib,lambda b:abs(b['fs']-8.29)<.1,f'{title} · {cd}')
    return pg
NEW=[  # code, shablon bet, mahsulot beti, qolip kesmasi
 dict(code='BP-001',tpl=42,prod=24,cut='cut5/u19m.png',after=18), dict(code='BP-003',tpl=42,prod=25,cut='cut5/K19.png',after=18),
 dict(code='BP-002',tpl=42,prod=26,cut='cut5/K17.png',after=18), dict(code='BP-004',tpl=42,prod=27,cut='cut5/u19m.png',after=18),
 dict(code='BP-005',tpl=42,prod=28,cut='cut5/K25.png',after=18),
 dict(code='KRN-004-18',slug='krn-004_18',tpl=36,prod=47,cut='cut5/K11.png',sketch=True,after=34), dict(code='KRN-001',tpl=36,prod=48,cut='cut6/KRN-001.png',after=34),
 dict(code='KRN-003',tpl=36,prod=49,cut='cut6/KRN-003.png',sketch=True,after=34), dict(code='KRN-002',tpl=36,prod=50,cut='cut6/KRN-002.png',sketch=True,after=34),
 dict(code='KRN-004-35',slug='krn-004_35',tpl=36,prod=51,cut='cut6/KRN-004-35.png',after=34),
 dict(code='KRN-009',tpl=36,prod=56,cut='cut5/K21.png',after=38),
 dict(code='KRN-011',tpl=36,prod=58,cut='cut6/KRN-011.png',sketch=True,after=39,text=dict(size='450'+X9+'1200',dep='115 мм')),
 dict(code='KRN-012',tpl=36,prod=59,cut='cut6/KRN-012.png',after=39),
 dict(code='NL-002',tpl=40,prod=63,cut='cut6/NL-002.png',sketch=True,after=41,text=dict(dep='50 мм')),
 dict(code='PL-003',tpl=42,prod=66,cut='cut4/P30m.png',after=42), dict(code='PL-005',tpl=42,prod=69,cut='cut6/PL-005.png',after=44),
 dict(code='PL-010',tpl=42,prod=72,cut='cut6/PL-010.png',after=46), dict(code='PL-011',tpl=42,prod=74,cut='cut6/PL-011.png',after=47),
 dict(code='PL-013',tpl=42,prod=77,cut='cut6/PL-013.png',after=49),
 dict(code='KPL-003',tpl=52,prod=82,cut='cut6/KPL-003.png',sketch='KPL-003',after=52),
 dict(code='KPL-008',tpl=52,prod=88,cut='cut6/KPL-008.png',sketch=True,after=57,text=dict(size='125'+X9+'350')),
]
FIX={40:('cut6/NL-001.png',None),41:('cut6/NL-003.png','NL-003'),47:('cut6/PL-009.png',None),48:('cut6/PL-012.png',None),49:('cut6/PL-014.png',None),50:('cut6/PL-015.png',None),
     52:(None,'KPL-001'),54:('cut6/KPL-004.png','KPL-004'),55:('cut6/KPL-005.png','KPL-005'),57:(None,'KPL-006')}
if __name__=='__main__':
    src,prodf,out=sys.argv[1:4]; only=sys.argv[4:] 
    pdf=pikepdf.open(src); prod=pikepdf.open(prodf); lib=glyphs.Lib(pdf,donors=[glyphs.Lib(prod)]); n0=len(pdf.pages); assert n0==68
    made=[]
    for S in NEW:
        if only and S['code'] not in only: continue
        new_page(pdf,prod,lib,S); made.append(S); print('yangi',S['code'],flush=True)
    if not only:
        for pn,(cut,skc) in FIX.items():
            pg=pdf.pages[pn-1]
            if cut: pg.obj.Resources=pikepdf.Dictionary(pg.Resources); pg.Resources.XObject=pikepdf.Dictionary(pg.Resources.XObject); put_square(pdf,pg,cut,pn)
            if skc:
                bl,_=blocks(pg); t=[b['text'] for b in bl]; D=int(t[t.index('ГЛУБИНА')+1].split()[0])
                pg.obj.Resources=pikepdf.Dictionary(pg.Resources); pg.Resources.XObject=pikepdf.Dictionary(pg.Resources.XObject); put_panel(pdf,pg,SKETCH(skc,D))
            print('tuzatildi',pn,flush=True)
    # tartib
    order=[]; 
    for pn in range(1,n0+1):
        order.append(pn)
        for k,S in enumerate(made):
            if S['after']==pn: order.append(n0+1+k)
    pdf.save('/tmp/b9_raw.pdf'); json.dump(dict(order=order,codes=[S['code'] for S in made]),open('/tmp/b9_order.json','w'))
    if only:
        o=pikepdf.Pdf.new(); p2=pikepdf.open('/tmp/b9_raw.pdf')
        for k in range(len(made)): o.pages.append(p2.pages[n0+k])
        o.save(out); print('namuna',out)
    else:
        subprocess.run(['qpdf','/tmp/b9_raw.pdf','--pages','.',','.join(map(str,order)),'--',out],check=True); print('ok',out,len(order))
