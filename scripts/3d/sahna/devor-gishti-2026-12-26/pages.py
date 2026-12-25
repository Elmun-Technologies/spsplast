"""Fasad qoliplari katalogiga «Devor g'ishti» bo'limi: ajratgich + 3 bet; 5-betdagi bo'limlar ro'yxati; orqa muqova raqamsiz siljiydi."""
import sys,io,base64,cv2,numpy as np,qrcode,subprocess,pikepdf,json,glob
SRC,DST=(sys.argv+['',''])[1:3]; WEB='https://spsplast.uz/uz/catalog/facade/'
LOGO=None
D=[('qoya','qoya-relyefli-gisht','QOYA RELYEFLI DEVOR GʻISHTI','Yuzasi yorilgan tosh kabi. Bitta panelda ikki qator, toʻrtta gʻisht.','4 ta'),
('qatlamli','qatlamli-relyefli-gisht','QATLAMLI RELYEFLI GʻISHT','Mayin notekis yuza va egri chuqur izlar. Bitta panelda ikki qator, toʻrtta gʻisht.','4 ta'),
('panel','pogonali-gisht-paneli','POGʻONALI GʻISHT PANELI','Silliq yuzali, qirrasi yumaloq gʻishtlar. Bitta panelda olti qator, oʻn ikkita gʻisht.','12 ta')]
def b64(im,q=93,ext='.jpg'):
    ok,b=cv2.imencode(ext,im,[1,q] if ext=='.jpg' else []); return f'data:image/{"jpeg" if ext==".jpg" else "png"};base64,'+base64.b64encode(b).decode()
def studio(W,H,lo=(206,203,200),hi=(243,241,239),c=(.5,.40)):
    y,x=np.mgrid[0:H,0:W].astype(np.float32); d=np.hypot((x/W-c[0])*1.0,(y/H-c[1])*1.0*H/W)/.75; d=np.clip(d,0,1)[...,None]**1.5; g=np.float32(hi)*(1-d)+np.float32(lo)*d
    return g+np.random.default_rng(1).normal(0,.6,(H,W,1)).astype(np.float32)
def put(bg,fg,fill,ang=0,cy=.5,sh=.42,soft=1.):
    H,W=bg.shape[:2]; f=fg.astype(np.float32)
    if ang:
        h,w=f.shape[:2]; M=cv2.getRotationMatrix2D((w/2,h/2),ang,1); c,s=abs(M[0,0]),abs(M[0,1]); nw,nh=int(h*s+w*c),int(h*c+w*s); M[:,2]+=[nw/2-w/2,nh/2-h/2]; f[...,:3]*=f[...,3:]/255; f=cv2.warpAffine(f,M,(nw,nh),flags=cv2.INTER_CUBIC); f=np.clip(f,0,255); f[...,:3]=np.where(f[...,3:]>.5,f[...,:3]*255/np.maximum(f[...,3:],.5),0)
    ys,xs=np.where(f[...,3]>8); f=f[ys.min():ys.max()+1,xs.min():xs.max()+1]; k=min(W*fill/f.shape[1],H*fill/f.shape[0]); f[...,:3]*=f[...,3:]/255; f=cv2.resize(f,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); f=np.clip(f,0,255)
    h,w=f.shape[:2]; x,y=(W-w)//2,int(H*cy-h/2); A=np.zeros((H,W),np.float32); A[y:y+h,x:x+w]=f[...,3]/255; o=bg.copy()
    for s_,dy,a in((W*.022*soft,W*.016*soft,sh),(W*.006*soft,W*.005*soft,sh*.6)):
        S=cv2.GaussianBlur(cv2.warpAffine(A,np.float32([[1,0,dy*.45],[0,1,dy]]),(W,H)),(0,0),s_)[...,None]; o*=1-S*a
    r=o[y:y+h,x:x+w]; o[y:y+h,x:x+w]=r*(1-f[...,3:]/255)+f[...,:3]; return np.uint8(np.clip(o,0,255))
def qr(u):
    q=qrcode.QRCode(border=0,error_correction=qrcode.constants.ERROR_CORRECT_M); q.add_data(u); q.make(); m=q.get_matrix(); n=len(m); return f'<svg viewBox="0 0 {n} {n}" shape-rendering="crispEdges">'+''.join(f'<rect x="{x}" y="{y}" width="1.02" height="1.02" fill="#17171a"/>' for y,r in enumerate(m) for x,v in enumerate(r) if v)+'</svg>'
def scheme(n):
    r,ch={'qoya':(.203,3.01),'qatlamli':(.213,3.035),'panel':(.139,3.49)}[n]; s=(ch+r)/2; o=[]; rows=6 if n=='panel' else 2
    for i in range(rows):
        x0=(s if i%2==0 else 0) if n=='panel' else (0 if i==0 else s)
        o+= [f'<rect x="{x0+j*(ch+r):.3f}" y="{i*(1+r):.3f}" width="{ch}" height="1" fill="#fff" stroke="#17171a" stroke-width="{.055 if rows==2 else .06}"/>' for j in(0,1)]
    W,H=s+2*ch+r,rows*(1+r)-r; return f'<svg viewBox="-.1 -.1 {W+.2} {H+.2}">'+''.join(o)+'</svg>'
FONT=''.join(f"@font-face{{font-family:I;font-weight:{w};src:url('file:///usr/share/fonts/opentype/inter/Inter-{n}.otf')}}" for w,n in((400,'Regular'),(600,'SemiBold'),(700,'Bold'),(800,'ExtraBold')))
import os
FONT=''.join(f"@font-face{{font-family:I;font-weight:{w};src:url('file:///home/claude/w/dg/inter{w}.ttf')}}" for w in(400,600,700,800))
CSS=FONT+"""@page{size:858.96pt 612pt;margin:0}*{box-sizing:border-box;margin:0}body{font-family:I;font-feature-settings:'calt' 0;color:#17171a;-webkit-print-color-adjust:exact}
.p{position:relative;width:858.96pt;height:612pt;overflow:hidden;page-break-after:always;background:#fff}.p>*,.a{position:absolute}.l{font-weight:600;color:#73787d;letter-spacing:.12em;font-size:4.8pt;line-height:1;white-space:nowrap}.v{font-weight:700;font-size:8.2pt;line-height:1;white-space:nowrap}.h{height:.75pt;background:#c9ccd0}"""
at=lambda x,y,w=None,h=None: f'left:{x}pt;top:{y}pt;'+(f'width:{w}pt;' if w is not None else '')+(f'height:{h}pt;' if h is not None else '')
def build(logo):
    P=[]; molds={n:cv2.imread(f'q_{n}.png',-1) for n,*_ in D}; sc={n:cv2.imread(f'W_{n}.png') for n,*_ in D}; ca={n:cv2.imread(f'K_{n}.png',-1) for n,*_ in D}
    c0=sc['qatlamli']; h=c0.shape[0]
    div=c0[:,310:310+int(h*492.5/430)]
    P.append(f'''<div class=p><img style="{at(0,0,366.7,429.7)}" src="{b64(put(studio(1500,1758),molds['qatlamli'],.80))}"><img style="{at(366.7,0,492.5,429.7)};object-fit:cover" src="{b64(div)}">
<div style="{at(40.5,480)};font-weight:800;font-size:69pt;letter-spacing:-.035em;line-height:1.2">Devor gʻishti</div><div style="{at(567,475.5,33,3)};background:#e22128"></div>
<div style="{at(567.2,492,250)};font-size:10.5pt;line-height:15.75pt">Bir necha gʻisht birga quyiladi: devor tez teriladi, chok bir xil chiqadi.</div><div style="{at(567.2,549)};font-weight:700;font-size:9.75pt;line-height:1">82–84-betlar</div></div>''')
    for i,(n,slug,t,d,cnt) in enumerate(D):
        s=sc[n]; H_=s.shape[0]; w=int(H_*429.3/612); x0,ix,iy={'qoya':(330,695,212),'qatlamli':(430,695,212),'panel':(400,646,205)}[n]; s=s[:,x0:x0+w]
        P.append(f'''<div class=p><div style="{at(0,0,429.7,72.7)};background:#f3f5f7"></div><div class=h style="{at(0,72.7,429.7)};background:#cfd4d9"></div>
<div style="{at(42.5,30.6)};font-weight:800;font-size:11.5pt;letter-spacing:.06em;line-height:1.15;white-space:nowrap">{t}</div><div style="{at(42.5,49)};font-weight:800;font-size:9pt;color:#e22128;line-height:1.1">{cnt.replace(' ta','')} gʻishtli qolip</div><img style="{at(340.5,21,54.7,33.7)}" src="{logo}">
<img style="{at(42.7,90.7,352.5,312)};box-shadow:0 5pt 16pt rgba(20,24,30,.20)" src="{b64(put(studio(1800,1593),molds[n],.86 if n!='panel' else .84,ang=0 if n=='panel' else -62))}">
<div style="{at(42.5,412,352.7)};font-size:8.2pt;line-height:10.5pt;color:#262629">{d}</div><div class=h style="{at(42.7,440,352.5)}"></div>
<div style="{at(42.7,446.2,198,121)};background:#f3f5f7"></div><div class=l style="{at(49.3,451.8)};font-size:4.5pt">OLD KOʻRINISH</div><div style="{at(62,466,159,94)};display:flex;align-items:center;justify-content:center"><div style="width:{104 if n=='panel' else 150}pt">{scheme(n)}</div></div>
<div class=l style="{at(252.3,451)}">OʻLCHAM</div><div class=v style="{at(252.3,460)}">Soʻrov boʻyicha</div><div class=h style="{at(252,473.2,73.5)}"></div>
<div class=l style="{at(334.2,451)}">GʻISHTLAR</div><div class=v style="{at(334.2,460)}">{cnt}</div><div class=h style="{at(334.5,473.2,60.7)}"></div>
<div class=l style="{at(252.3,544.8)}">QOLIP MATERIALI</div><div class=v style="{at(252.3,553.6)};font-size:7.4pt">Polipropilen · ABS</div><div class=h style="{at(252,566.2,90.7)}"></div>
<div style="{at(353.2,516.7,42,42)}">{qr(WEB+slug)}</div><div style="{at(353.2,562.2,42)};font-weight:600;font-size:4.2pt;letter-spacing:.1em;line-height:1;text-align:center">BATAFSIL</div><div class=l style="{at(381.4,578.9)};font-size:5.3pt;letter-spacing:.14em">0{82+i}</div>
<img style="{at(429.7,0,429.3,612)};object-fit:cover" src="{b64(s,94)}">
<div style="{at(ix-1.5,iy-1.5,150,93)};border:1.5pt solid #fff;box-shadow:0 3pt 10pt rgba(0,0,0,.28)"><img style="width:100%;height:100%;object-fit:cover;display:block" src="{b64(put(studio(1500,922,(196,193,190),(232,230,228)),ca[n],.80 if n!='panel' else .86,soft=.8))}"></div>
<div style="{at(ix,iy,50.6,13)};background:#fff;font-weight:700;font-size:5pt;letter-spacing:.14em;display:flex;align-items:center;justify-content:center">MAHSULOT</div>
<div style="{at(429.7,558,67,20.3)};background:#fff;font-weight:700;font-size:6pt;letter-spacing:.18em;display:flex;align-items:center;justify-content:center">3D MAKET</div></div>''')
    # 5-bet: bo'limlar ro'yxatiga qator (shaffof qatlam)
    P.append(f'''<div class=p style="background:none"><div style="{at(388.5,434.2,6.75,6.75)};background:#e22128"></div><div style="{at(404.2,433.6)};font-weight:700;font-size:9.75pt;line-height:1.1">Devor gʻishti</div><div style="{at(500,433.6,92.5)};text-align:right;font-size:9.75pt;line-height:1.1">82–84</div><div class=h style="{at(388.5,453,204)}"></div></div>''')
    return f'<!doctype html><meta charset=utf-8><style>{CSS}</style>'+''.join(P)
if __name__=='__main__':
    pdf=pikepdf.open(SRC); pg=pdf.pages[28]
    logo=None
    import pdfplumber
    with pdfplumber.open(SRC) as pl: im=[x for x in pl.pages[28].images if x['srcsize']==(955,583)][0]; nm=im['name']
    def find(res,depth=0):
        for k,o in (res.get('/XObject') or {}).items():
            if o.get('/Subtype')=='/Image' and int(o.Width)==955: return o
            if o.get('/Subtype')=='/Form' and '/Resources' in o:
                r=find(o.Resources,depth+1)
                if r is not None: return r
    o=find(pg.Resources); rgb=np.array(pikepdf.PdfImage(o).as_pil_image().convert('RGB'))[...,::-1]
    if '/SMask' in o: a=np.array(pikepdf.PdfImage(o.SMask).as_pil_image().convert('L')); rgb=np.dstack([rgb,cv2.resize(a,rgb.shape[1::-1])])
    logo=b64(rgb,ext='.png'); open('pages.html','w').write(build(logo))
    ch=glob.glob('/opt/pw-browsers/chromium-*/chrome-linux64/chrome')[0]
    open('pr.mjs','w').write(f"""import {{createRequire}} from 'module';const r=createRequire('/home/claude/spsplast/package.json');const {{chromium}}=r('playwright');const b=await chromium.launch({{executablePath:'{ch}'}});const p=await b.newPage();await p.goto('file:///home/claude/w/dg/pages.html',{{waitUntil:'load'}});await p.evaluate(()=>document.fonts.ready);await p.pdf({{path:'/home/claude/w/dg/pages.pdf',width:'1145.28px',height:'816px',printBackground:true,preferCSSPageSize:true}});await b.close();""")
    subprocess.check_call(['node','pr.mjs']); new=pikepdf.open('pages.pdf'); print('yangi betlar',len(new.pages),new.pages[0].MediaBox)
    ref=pdf.pages[79]; last=len(pdf.pages)-1
    pdf.pages[4].add_overlay(new.pages[4],pikepdf.Rectangle(*[float(v) for v in pdf.pages[4].MediaBox]))
    for i in range(4):
        pdf.pages.insert(last+i,new.pages[i]); q=pdf.pages[last+i]
        for b in('/MediaBox','/CropBox','/TrimBox','/BleedBox','/ArtBox'):
            if b in ref: q[b]=pdf.copy_foreign(ref[b]) if False else pikepdf.Array([float(v) for v in ref[b]])
    for i,(n,slug,*_) in enumerate(D):   # QR bosiladigan havola
        q=pdf.pages[last+1+i]; y=float(q.MediaBox[3]); q.Annots=pdf.make_indirect(pikepdf.Array([pdf.make_indirect(pikepdf.Dictionary(Type=pikepdf.Name.Annot,Subtype=pikepdf.Name.Link,Rect=[350,y-568,398,y-514],Border=[0,0,0],A=pikepdf.Dictionary(S=pikepdf.Name.URI,URI=WEB+slug)))]))
    pdf.save(DST,object_stream_mode=pikepdf.ObjectStreamMode.generate,compress_streams=True); print(len(pdf.pages),os.path.getsize(DST)/1e6)
