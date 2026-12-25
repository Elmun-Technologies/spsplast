# A) RELYEF: muqova relyef xaritalari (mm). 297x210, 6 px/mm
import numpy as np,cv2,json
K=6; W,H=297*K,210*K; R='/home/claude/spsplast/scripts/3d/'
X,Y=np.meshgrid((np.arange(W)+.5)/K,(np.arange(H)+.5)/K); sm=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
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
    x=np.arange(P); w=np.clip((x-P+60)/60,0,1)[None]; T=Z[:,60:60+P]*(1-w)+Z[:,60-0:60+P]*w; T=np.tile(T,(1,8)); T=np.vstack([T,T[::-1]]); y0=110; Z=T[y0:y0+H,130:130+W]; Z=Z-Z.min(); return Z/Z.max()*4.2
def cornice():
    p=json.load(open(R+'sahna/karniz-2026-12-07/profil.json')); k=p['KRN-007']; pts=np.array(k['pts'],float); print(k['W'],k['D'],pts[:3],len(pts))
    o=np.argsort(pts[:,0]); x=pts[o,0]; y=pts[o,1]; t=np.linspace(x.min(),x.max(),H); h=np.interp(t,x,y); h=(h-h.min())/np.ptp(h)
    return np.repeat(h[::-1][:,None] if h[0]<h[-1] else h[:,None],W,1)*7.0
def facet():
    Z=np.load(R+'fasad/hm/35.npz')['Z'].astype(np.float32); print(Z.shape); Z=Z[12:-12,12:-12]; s=5.8; Z=cv2.resize(cv2.GaussianBlur(Z,(0,0),.8),None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC); print(Z.shape); y0=(Z.shape[0]-H)//2; x0=min(260,Z.shape[1]-W); Z=Z[y0:y0+H,x0:x0+W]; Z=Z-Z.min(); return Z/Z.max()*7.5
def hexa(s=21):
    q=(np.sqrt(3)/3*(X-101)-1/3*(Y-6))/s; r=(2/3*(Y-6))/s; x,z=q,r; y=-x-z; rx,ry,rz=np.round(x),np.round(y),np.round(z); a,b,c=np.abs(rx-x),np.abs(ry-y),np.abs(rz-z)
    rx=np.where((a>b)&(a>c),-ry-rz,rx); rz=np.where(~((a>b)&(a>c))&~(b>c),-rx-ry,rz); cx=s*np.sqrt(3)*(rx+rz/2)+101; cy=s*1.5*rz+6; dx,dy=np.abs(X-cx),np.abs(Y-cy)
    d=np.maximum(dx,dx*.5+dy*np.sqrt(3)/2); e=s*np.sqrt(3)/2-d; v=((rx*7+rz*13)%5)/5
    return sm((e-1.2)/3.4)*(2.2+1.6*v)
def build():
    o={}
    for i,(n,f) in enumerate(dict(p1=fans,p2=flower,p3=facet,p4=hexa).items()):
        h=f().astype(np.float32); m=sm((X-101)/.9); h=np.where(X<101,h.max()*0+1.0,h); h=1.0*(1-m)*1+h*m; o[n]=cv2.GaussianBlur(h,(0,0),1.1).astype(np.float32)
    np.savez_compressed('a/hm.npz',**o); return o
if __name__=='__main__':
    o=build(); v=[]
    for n,h in o.items():
        gx=cv2.Sobel(h,5,1,0,ksize=3)*K/8; gy=cv2.Sobel(h,5,0,1,ksize=3)*K/8; nz=1/np.sqrt(1+gx**2+gy**2); L=np.array([-.55,-.6,.58]); L/=np.linalg.norm(L); s=np.clip((-gx*L[0]-gy*L[1]+L[2])*nz,0,1); v.append(np.uint8(np.clip(s*235,0,255))); print(n,h.min(),h.max())
    cv2.imwrite('w.jpg',cv2.resize(np.vstack([np.hstack(v[:2]),np.hstack(v[2:])]),None,fx=.45,fy=.45,interpolation=cv2.INTER_AREA))
