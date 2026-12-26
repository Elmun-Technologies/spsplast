import comp,cv2,numpy as np,json,pymupdf as fitz
from comp import N,R,by,over
def shadow(c,al,dx,dy,s,op):
    k=cv2.warpAffine(al,np.float32([[1,0,dx],[0,1,dy]]),(N,N)); q=cv2.resize(k,(N//4,N//4),interpolation=cv2.INTER_AREA); q=cv2.resize(cv2.GaussianBlur(q,(0,0),s/4),(N,N),interpolation=cv2.INTER_LINEAR)
    return c*(1-(q*op)[:,:,None])
def place(im,frac,light=False,rot=0,neutral=False):
    """im: RGBA float32 RGB; kadr markaziga soya bilan"""
    if rot:
        h,w=im.shape[:2]; D=int(np.hypot(h,w))+4; M=cv2.getRotationMatrix2D((w/2,h/2),rot,1); M[0,2]+=D/2-w/2; M[1,2]+=D/2-h/2
        p=im.copy(); p[:,:,:3]*=p[:,:,3:]/255; p=np.clip(cv2.warpAffine(p,M,(D,D),flags=cv2.INTER_CUBIC),0,255); p[:,:,:3]=np.where(p[:,:,3:]>1,p[:,:,:3]*255/np.maximum(p[:,:,3:],1),0); im=p
    ys,xs=np.where(im[:,:,3]>20); im=im[ys.min():ys.max()+1,xs.min():xs.max()+1]; h,w=im.shape[:2]; s=N*frac/max(h,w); w2,h2=w*s,h*s; x,y=(N-w2)/2,(N-h2)/2-N*.008
    c=lbg() if light else nbg() if neutral else comp.bg()
    al=over(np.zeros((N,N,3),np.float32),np.dstack([np.full(im.shape[:2]+(3,),255,np.float32),im[:,:,3]]),x,y,w2,h2)[:,:,0]/255
    c=shadow(c,al,N*.006,N*.03,N*.026,.42 if not light else .30); c=shadow(c,al,0,N*.007,N*.006,.40 if not light else .30)
    return np.clip(over(c,im,x,y,w2,h2),0,255).round().astype(np.uint8)
_l=None
def lbg():
    """katalogdagi och studiya (g'isht betlari) foni"""
    global _l
    if _l is None:
        a=np.stack([comp.brick(p).astype(np.float32) for p in (82,83,84)]); a=cv2.resize(np.median(a,0),(400,400),interpolation=cv2.INTER_AREA)
        yy,xx=np.mgrid[0:400,0:400]; u=xx/200-1; v=yy/200-1; ok=(a.min(2)>195)&((np.abs(u)>.8)|(np.abs(v)>.85))
        F=lambda u,v:np.stack([np.ones_like(u),u,v,u*u,v*v,u*v],-1); q,*_=np.linalg.lstsq(F(u[ok],v[ok]),a[ok],rcond=None)
        y,x=np.mgrid[0:N,0:N]; _l=np.clip(F(x/N*2-1,y/N*2-1)@q,180,248).astype(np.float32); print('och fon',_l[0,0],_l[N//2,N//2],_l[-1,-1])
    return _l.copy()
_n=None
def nbg():
    global _n
    if _n is None:
        Z=fitz.open('/home/claude/dr/bosma/4. Skameyka va zabor qoliplari BOSMA.pdf'); L=[]
        for p in (5,6,7,8,9,10,12):
            x=[m['xref'] for m in Z[p-1].get_image_info(xrefs=True) if (m['width'],m['height'])==(1600,1500)][0]; pm=fitz.Pixmap(Z,x); L.append(np.frombuffer(pm.samples,np.uint8).reshape(pm.h,pm.w,pm.n)[:,:,:3])
        a=cv2.resize(np.median(np.stack(L),0).astype(np.float32),(400,400),interpolation=cv2.INTER_AREA); yy,xx=np.mgrid[0:400,0:400]; u=xx/200-1; v=yy/200-1
        ok=(v+.05>.47*u+.62)|(v-.0<.47*u-.62)
        F=lambda u,v:np.stack([np.ones_like(u),u,v,u*u,v*v,u*v,u**4,v**4],-1); q,*_=np.linalg.lstsq(F(u[ok],v[ok]),a[ok],rcond=None)
        y,x=np.mgrid[0:N,0:N]; _n=np.clip(F(x/N*2-1,y/N*2-1)@q,18,120).astype(np.float32); print('neytral',_n[0,0],_n[N//2,N//2],_n[-1,-1])
    return _n.copy()
def cut(slug,k='A'):
    a=cv2.imread(R+'public'+by[slug]['images']['molds'][k],-1); return cv2.cvtColor(a,cv2.COLOR_BGRA2RGBA).astype(np.float32)
if __name__=='__main__':
    Z=fitz.open('/home/claude/dr/bosma/4. Skameyka va zabor qoliplari BOSMA.pdf'); rows=[]
    def save(s,im,ren=False):
        cv2.imwrite(f'o/{s}{"-3d" if ren else ""}.png',im[:,:,::-1]); t=cv2.resize(im[:,:,::-1],(300,300),interpolation=cv2.INTER_AREA); cv2.putText(t,s[:34],(5,15),0,.42,(0,0,255),1); rows.append(t)
    pl=cv2.cvtColor(cv2.imread('pl14.png',-1),cv2.COLOR_BGRA2RGBA).astype(np.float32)
    import os,glob
    for f in glob.glob('o/pl-014*'): os.remove(f)
    save('pl-014-40x120-pilyastra',place(pl,.84),True)
    for p,s in {4:'yevrozabor-milli-arka',5:'yevrozabor-milli-doira',6:'yevrozabor-milli-labirint',7:'yevrozabor-ornament',8:'yevrozabor-gisht-meandr',9:'yevrozabor-tosh',10:'yevrozabor-plitnyak',11:'z03-yevrozabor-reykalar',12:'yevrozabor-tosh-bloklar',13:'soty-ustun-qopqogi',14:'soty-ikki-qiyali-qopqoq',16:'s02-skameyka-oyogi-2',17:'s04-skameyka-oyogi-4',18:'s07-skameyka-oyogi-7',19:'skameyka-royal',20:'skameyka-komfort',21:'skameyka-modern'}.items():
        x=[(m['xref'],m['width'],m['height']) for m in Z[p-1].get_image_info(xrefs=True) if (m['width'],m['height']) in((1600,1500),(2000,1875))][0]
        pm=fitz.Pixmap(Z,x[0]); a=np.frombuffer(pm.samples,np.uint8).reshape(pm.h,pm.w,pm.n)[:,:,:3]; 
        if p<=12:   # uzun panel kadr chetiga tegmasin: foni bir oz kengaytiriladi
            W=1810; pt=(W-pm.h)//2; pl_=(W-pm.w)//2; b=cv2.copyMakeBorder(a,pt,W-pm.h-pt,pl_,W-pm.w-pl_,cv2.BORDER_REPLICATE); g=cv2.GaussianBlur(b,(0,0),25); k=np.zeros((W,W),np.float32); k[pt+12:pt+pm.h-12,pl_+12:pl_+pm.w-12]=1; k=cv2.GaussianBlur(k,(0,0),5)[:,:,None]; a=(b*k+g*(1-k)).round().astype(np.uint8); save(s,cv2.resize(a,(N,N),interpolation=cv2.INTER_AREA)); continue
        o=(pm.w-pm.h)//2
        save(s,np.clip(cv2.resize(a[:,o:o+pm.h].astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC if pm.h<N else cv2.INTER_AREA),0,255).round().astype(np.uint8))
    BL={'rus-3','kapitel-40-tepa','silliq-ustun-qopqogi','naqshli-ustun-qopqogi','chuqur-silliq-gisht'}
    for s in ['gul-naqshli-dekor','rus-2-2','rus-2','rus-3','zina-30-120-gladkiy','sokol','kapitel-40-tepa','silliq-ustun-qopqogi','naqshli-ustun-qopqogi','chuqur-silliq-gisht','s01-skameyka-oyogi-1','s03-skameyka-oyogi-3','s05-skameyka-oyogi-5','s06-skameyka-oyogi-6','z01-yevrozabor-okovka','z02-yevrozabor-gunchalar','z04-yevrozabor-tolqinli-tosh','z05-yevrozabor-gul','z06-yevrozabor-silliq','z07-yevrozabor-gisht-va-tosh','z08-yevrozabor-qoya-tosh','z09-yevrozabor-3d-romblar']:
        c=cut(s); r=0
        if s[0]=='z' and s[1].isdigit():
            ys,xs=np.where(c[:,:,3]>20); y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max(); q=c[y0:y1+1,x0:x1+1]; m=q[:,:,3]>128; sat=(q[:,:,:3].max(2)-q[:,:,:3].min(2)); bad=((sat>45)|(q[:,:,:3].mean(2)<110))&m
            fr=bad.mean(1)[:int(q.shape[0]*.14)]; w=np.where(fr>.05)[0]; t=int(w.max())+3 if len(w) else 0
            print(s,q.shape,'tepa',t,[round(float(f),2) for f in fr[:24]]); c=q[t:]
            r=-25
        if s in('gul-naqshli-dekor','rus-2-2','rus-2','rus-3','zina-30-120-gladkiy'): r=-14 if s!='gul-naqshli-dekor' else 76-90-0
        save(s,place(c,.86,s in BL,r,by[s]['section'] in('zabor','skameyka')),s[:2] in('s0',) or s=='chuqur-silliq-gisht')
    while len(rows)%8: rows.append(np.zeros_like(rows[0]))
    cv2.imwrite('r2.jpg',np.vstack([np.hstack(rows[i:i+8]) for i in range(0,len(rows),8)]))
