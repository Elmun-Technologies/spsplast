import pymupdf as fitz, numpy as np, cv2, json, os, sys
R='/home/claude/spsplast/'
D=fitz.open('/home/claude/dr/bosma/2. Fasad qoliplari BOSMA.pdf')
d=json.load(open(R+'data/models-2027.json')); M=d['models'] if isinstance(d,dict) else d
by={m['slug']:m for m in M}; code={m['code']:m['slug'] for m in M if m['code'] and not m['slug'].endswith('-tayyor')}
P={'TP-001':11,'TP-002':13,'TP-003':7,'TP-004':9,'TP-005':16,'TP-006':14,'TP-007':11,'TP-008':8,'TP-009':12,'TP-010':7,'TP-011':15,'TP-012':10,
'FSD-001':26,'FSD-002':27,'FSD-003':30,'FSD-004':31,'FSD-005':32,'FSD-006':33,'FSD-007':34,'FSD-008':28,'FSD-009':35,'FSD-010':36,'FSD-011':37,'FSD-012':38,'FSD-013':39,'FSD-014':40,'FSD-015':41,'FSD-016':29,
'KPL-001':72,'KPL-002':72,'KPL-004':72,'KPL-005':70,'KPL-006':70,'KPL-007':71,'KRN-005':53,'KRN-006':48,'KRN-007':54,'KRN-008':45,'KRN-010':45,'NL-001':57,'NL-003':58,
'PL-002':68,'PL-004':66,'PL-006':63,'PL-007':62,'PL-008':61,'PL-009':65,'PL-012':64,'PL-014':64,'PL-015':65,'PL-016':67,'SL-001':78,'SL-002':75,'SL-003':79,'SL-004':80}
REND={50,51,52,53,54,55,68,79}
N=1600
def rgba(x):
    pm=fitz.Pixmap(D,x); sm=D.extract_image(x).get('smask',0)
    if pm.colorspace.n!=3: pm=fitz.Pixmap(fitz.csRGB,pm)
    a=np.frombuffer(pm.samples,np.uint8).reshape(pm.h,pm.w,pm.n)[:,:,:3]
    if sm:
        s=fitz.Pixmap(D,sm); k=np.frombuffer(s.samples,np.uint8).reshape(s.h,s.w,s.n)[:,:,0]
        if k.shape!=a.shape[:2]: k=cv2.resize(k,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_CUBIC)
    else: k=np.full(a.shape[:2],255,np.uint8)
    return np.dstack([a,k]).astype(np.float32)
_bg=None
def bg():
    global _bg
    if _bg is None:
        # katalogdagi fon: betdan qolipsiz joylari o'lchanib, silliq radial maydonga moslanadi
        L=fitz.open('/home/claude/dr/2. SPS Fasad qoliplari katalogi.pdf'); acc=[]
        for p in (24,28,30,35):
            pm=L[p-1].get_pixmap(dpi=144,clip=fitz.Rect(34,82,387,395)); acc.append(np.frombuffer(pm.samples,np.uint8).reshape(pm.h,pm.w,pm.n)[:,:,:3])
        a=np.median(np.stack(acc),0).astype(np.float32); h,w=a.shape[:2]
        yy,xx=np.mgrid[0:h,0:w]; u=xx/w*2-1; v=yy/h*2-1
        ok=(np.abs(v)>.78)|(np.abs(u)>.93); ok[:4]=ok[-4:]=False; ok[:,:4]=ok[:,-4:]=False
        F=lambda u,v:np.stack([np.ones_like(u),u,v,u*u,v*v,u*v,u*u*v,v**3,u**4,v**4],-1)
        c,*_=np.linalg.lstsq(F(u[ok],v[ok]),a[ok],rcond=None)
        y,x=np.mgrid[0:N,0:N].astype(np.float32); _bg=np.clip(F(x/N*2-1,y/N*2-1)@c,20,120).astype(np.float32)
        print('bg burchak/markaz',_bg[0,0],_bg[N//2,N//2],_bg[-1,-1],'pdf',a[8,8],a[-9,-9])
    return _bg.copy()
def over(c,im,x,y,w,h):
    M=np.float32([[w/im.shape[1],0,x],[0,h/im.shape[0],y]])
    im=im.copy(); al=im[:,:,3:]/255; im[:,:,:3]*=al
    s=w/im.shape[1]
    if s<1: im=cv2.GaussianBlur(im,(0,0),max(.01,.45*(1/s-1)+.2)) if s<.75 else im
    t=cv2.warpAffine(im,M,(N,N),flags=cv2.INTER_CUBIC if s>=1 or s>.75 else cv2.INTER_AREA,borderValue=(0,0,0,0)); t=np.clip(t,0,255); k=t[:,:,3:]/255
    return c*(1-k)+t[:,:,:3]
def page(p,frac=.84):
    I=[(m['xref'],m['bbox'],m['width']) for m in D[p-1].get_image_info(xrefs=True) if m['xref'] and m['bbox'][2]<430 and m['bbox'][1]>100]
    it=[i for i in I if i[2]>354]; X0=min(b[0] for _,b,_ in it);Y0=min(b[1] for _,b,_ in it);X1=max(b[2] for _,b,_ in it);Y1=max(b[3] for _,b,_ in it)
    s=N*frac/max(X1-X0,Y1-Y0); ox=N/2-(X0+X1)/2*s; oy=N/2-(Y0+Y1)/2*s-N*.008
    c=bg()
    for x,b,w in I: c=over(c,rgba(x),b[0]*s+ox,b[1]*s+oy,(b[2]-b[0])*s,(b[3]-b[1])*s)
    return np.clip(c,0,255).round().astype(np.uint8)
def brick(p):
    x=[m['xref'] for m in D[p-1].get_image_info(xrefs=True) if m['width']==1800][0]; a=rgba(x)[:,:,:3]; h,w=a.shape[:2]; o=(w-h)//2
    return cv2.resize(a[:,o:o+h],(N,N),interpolation=cv2.INTER_CUBIC).clip(0,255).round().astype(np.uint8)
if __name__=='__main__':
    os.makedirs('o',exist_ok=True); rows=[]; cache={}
    J=[(c,code[c],p) for c,p in P.items()]+[('b',s,p) for s,p in (('qoya-relyefli-gisht',82),('qatlamli-relyefli-gisht',83),('pogonali-gisht-paneli',84))]
    for c,s,p in J:
        if p not in cache: cache[p]=brick(p) if p>81 else page(p)
        im=cache[p]; cv2.imwrite(f'o/{s}{"-3d" if p in REND else ""}.png',im[:,:,::-1])
        cur=cv2.imread(R+'public'+by[s]['images']['molds']['A'],-1); k=cur[:,:,3:]/255. if cur.shape[2]==4 else 1; cu=(cur[:,:,:3]*k+np.array([74,64,60])*(1-k)).astype(np.uint8)
        a=np.hstack([cv2.resize(cu,(300,300),interpolation=cv2.INTER_AREA),cv2.resize(im[:,:,::-1],(300,300),interpolation=cv2.INTER_AREA)]); cv2.putText(a,f'{c} {s[:26]} p{p}',(6,16),0,.45,(90,220,255),1); rows.append(a)
    while len(rows)%5: rows.append(np.zeros_like(rows[0]))
    n=0
    for i in range(0,len(rows),30): cv2.imwrite(f's{n}.jpg',np.vstack([np.hstack(rows[j:j+5]) for j in range(i,min(i+30,len(rows)),5)])); n+=1
