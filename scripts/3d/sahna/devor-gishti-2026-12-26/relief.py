import numpy as np,cv2
from fit import P,model
S=480   # 1 birlik = g'isht eni (~65 mm) -> 7.4 px/mm
G=lambda a,s: cv2.GaussianBlur(a,(0,0),s,borderType=cv2.BORDER_REFLECT)
def cell(k,H,c,L,m=.035):
    q=model(*L)[c]; W,Hh=int(S*(1-2*m)),int(S*(L[0]-2*m)); x,y=q[0]+m
    T=np.array([[1/S,0,x],[0,1/S,y],[0,0,1]]); im=cv2.imread(P[k][0]); g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32)
    v=cv2.warpPerspective(np.ones_like(g),H@T,(W,Hh),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP); g=cv2.warpPerspective(g,H@T,(W,Hh),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    v=cv2.erode((v>.99).astype(np.uint8),np.ones((25,25))) ; return g,v.astype(np.float32)
def flat(g,s=45):
    l=np.log(np.maximum(g,0)+12); l=l-G(l,s); sd=np.sqrt(G(l*l,s*1.4)); return np.clip(l/(sd+.04),-2.6,2.6)
def sfs(I,lx,ly,lo=S*.55):
    h,w=I.shape; J=np.vstack([np.hstack([I,I[:,::-1]]),np.hstack([I[::-1],I[::-1,::-1]])]) if False else I
    p=120; J=cv2.copyMakeBorder(I,p,p,p,p,cv2.BORDER_REFLECT); Hh,W=J.shape
    wx=2*np.pi*np.fft.fftfreq(W)[None];wy=2*np.pi*np.fft.fftfreq(Hh)[:,None]
    T=1j*(wx*lx+wy*ly); w2=wx**2+wy**2; F=np.fft.fft2(J); e=.22*w2+(2*np.pi/lo)**2*.6
    X=F*np.conj(T)/(np.abs(T)**2+e); return np.fft.ifft2(X).real[p:-p,p:-p].astype(np.float32)
if __name__=='__main__':
    for n,(a,c) in (('qatlamli','AC'),('qoya','BD')):
        z=np.load(f'L_{n}.npz'); L=z['L']; F={};V={}
        for k in (a,c):
            for q in('UL','LL','RU','LR'): g,v=cell(k,z[k],q,L); F[k,q]=flat(g);V[k,q]=v
        lc=(.35,.94); ref={q:sfs(F[c,q],*lc) for q in('LL','RU')}
        best=max((np.mean([np.corrcoef(G(sfs(F[a,q],np.cos(t),np.sin(t)),3).ravel(),G(ref[q],3).ravel())[0,1] for q in('LL','RU')]),t) for t in np.radians(range(0,360,15)))
        print(n,'A-view light',np.degrees(best[1]),'corr',best[0]); la=(np.cos(best[1]),np.sin(best[1]))
        out={}
        for q in('UL','LL','RU','LR'):
            ha=sfs(F[a,q],*la); hc=sfs(F[c,q],*lc); ha/=ha.std(); m=V[c,q]
            if m.mean()>.1: hc/=hc[m>0].std()
            w=np.clip(cv2.distanceTransform(m.astype(np.uint8),cv2.DIST_L2,5)/70,0,1) if m.min()==0 else m
            h=hc*w+ha*(1-w) if m.mean()>.1 else ha
            out[q]=-h[:,::-1]                       # quyma = qolipning teskarisi va ko'zgu aksi
        np.savez(f'H_{n}.npz',**out)
        v=[]
        for q,h in out.items():
            gy,gx=np.gradient(G(h,1.2)); s=np.clip(.55+(-gx*.5-gy*.9)*5.5,0,1); v.append((s*255).astype(np.uint8))
        b=[np.rot90(x) for x in v]; cv2.imwrite(f's_{n}.jpg',np.vstack([np.hstack(b[:2]),np.hstack(b[2:])]))
