# A) RELYEF: muqova relyef xaritalari (mm). 297x210, 6 px/mm
import numpy as np,cv2,json
K=6; M=5; W,H=(297+2*M)*K,(210+2*M)*K; R='/home/claude/spsplast/scripts/3d/'
X,Y=np.meshgrid((np.arange(W)+.5)/K-M,(np.arange(H)+.5)/K-M); sm=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
def fans(r=49):
    best=np.full(X.shape,-1.); 
    for j in range(-2,12):
        cy=j*r-18; 
        for i in range(-2,6):
            cx=i*2*r+(j%2)*r+101+6; d=np.hypot(X-cx,Y-cy); m=(d<r)
            # pastki uchidan yoyilgan qovurg'alar
            ax,ay=cx,cy+r; dx,dy=X-ax,ay-Y; q=np.hypot(dx,dy); an=np.arctan2(dx,np.maximum(dy,1e-6)); lim=r-d
            n=13; u=an/(np.pi/2)*n/2+.5*(n%2==0); rib=np.sqrt(np.clip(1-(2*(u-np.floor(u+.5)))**2,0,1)); e=sm(lim/3.2); inner=sm(np.abs(q-r*.62)/2.2); core=sm((q-8)/3)
            h=(.35+.65*rib*core)*e*(.25+.75*inner)*3.0+.0
            best=np.where(m,h,best)
    return np.maximum(best,0)
def flower():
    Z=np.load(R+'fasad/hm/28.npz')['Z'].astype(np.float32); Z=Z[6:-6,6:-6]; s=3.72; Z=cv2.resize(cv2.GaussianBlur(Z,(0,0),1.2),None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC); z=Z-Z.mean()
    t=z[:,60:460]; P=min(range(300,560),key=lambda p:np.abs(z[:,60:460]-z[:,60+p:460+p]).mean()); print('davr',P,Z.shape)
    x=np.arange(P); w=np.clip((x-P+60)/60,0,1)[None]; T=Z[:,60:60+P]*(1-w)+Z[:,60-0:60+P]*w; T=np.tile(T,(1,8)); T=np.vstack([T,T[::-1]]); y0=80; Z=T[y0:y0+H,100:100+W]; Z=Z-Z.min(); return Z/Z.max()*4.2
def cornice():
    p=json.load(open(R+'sahna/karniz-2026-12-07/profil.json')); k=p['KRN-007']; pts=np.array(k['pts'],float); print(k['W'],k['D'],pts[:3],len(pts))
    o=np.argsort(pts[:,0]); x=pts[o,0]; y=pts[o,1]; t=np.linspace(x.min(),x.max(),H); h=np.interp(t,x,y); h=(h-h.min())/np.ptp(h)
    return np.repeat(h[::-1][:,None] if h[0]<h[-1] else h[:,None],W,1)*7.0
def facet():
    # har piramida = o'z yuzalari tekisliklarining minimumi (facet_planes.npz — SPS xaritasidan ajratilgan), oraliq — tekis 31.6 mm
    from scipy import ndimage as N
    Z=np.load(R+'fasad/hm/35.npz')['Z'].astype(np.float32); f=np.load('facet_planes.npz'); seg,pl=f['seg'],f['pl']; k=6.05; h,w=Z.shape
    X2,Y2=np.meshgrid((np.arange(int(w*k))+.5)/k-.5,(np.arange(int(h*k))+.5)/k-.5); L,m=N.label(Z>37); out=np.full(X2.shape,31.6,np.float32)
    for j in range(1,m+1):
        I=L==j; P=[n for n in np.unique(seg[I]) if n and (seg==n).sum()>=150 and np.hypot(*pl[n-1][:2])>.9 and ((seg==n)&I).sum()>.8*(seg==n).sum()]
        if not P: continue
        v=np.min([pl[n-1][0]*X2+pl[n-1][1]*Y2+pl[n-1][2] for n in P],0).astype(np.float32); D=cv2.remap(cv2.distanceTransform(np.uint8(~I),cv2.DIST_L2,5),X2.astype(np.float32),Y2.astype(np.float32),cv2.INTER_LINEAR); v[D>(40 if len(P)==3 else 12)]=0; out=np.maximum(out,v)
    t=int(12*k); Z=out[t:-t,t:-t]; y0=max(0,(Z.shape[0]-H)//2); x0=min(230,Z.shape[1]-W); Z=Z[y0:y0+H,x0:x0+W]; Z=Z-Z.min(); return Z/Z.max()*7.5
def hexa(s=21):
    q=(np.sqrt(3)/3*(X-101)-1/3*(Y-6))/s; r=(2/3*(Y-6))/s; x,z=q,r; y=-x-z; rx,ry,rz=np.round(x),np.round(y),np.round(z); a,b,c=np.abs(rx-x),np.abs(ry-y),np.abs(rz-z)
    rx=np.where((a>b)&(a>c),-ry-rz,rx); rz=np.where(~((a>b)&(a>c))&~(b>c),-rx-ry,rz); cx=s*np.sqrt(3)*(rx+rz/2)+101; cy=s*1.5*rz+6; dx,dy=np.abs(X-cx),np.abs(Y-cy)
    d=np.maximum(dx,dx*.5+dy*np.sqrt(3)/2); e=s*np.sqrt(3)/2-d; v=((rx*7+rz*13)%5)/5
    return sm((e-1.2)/3.4)*(2.2+1.6*v)
def build():
    o={n:cv2.GaussianBlur(f().astype(np.float32),(0,0),1.1 if n!='p3' else 2.) for n,f in dict(p1=fans,p2=flower,p3=facet,p4=hexa).items()}
    np.savez_compressed('a/hmf.npz',**o); return o
if __name__=='__main__':
    for n,h in build().items(): print(n,h.shape,h.min(),h.max())
