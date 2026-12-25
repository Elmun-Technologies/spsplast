import cv2,numpy as np
MM=0.1925   # 1 px (2400 kadr) = mm
def petals_mask(img,scale,off):
    P=np.load('petals.npy');n=30
    for b,*r in P:
        T,L,c1,c3=np.array(r).reshape(4,2);Rr=L*[-1,1];c2=c1*[-1,1]
        t=np.linspace(0,1,n)[:,None];bz=lambda A,C,B:(1-t)**2*A+2*t*(1-t)*C+t*t*B
        q=np.vstack([bz(L,c1,T)[:-1],bz(T,c2,Rr)[:-1],bz(Rr,c3,L)[:-1]])
        for k in range(12):
            th=np.radians(b+30*k);R=np.array([[np.cos(th),np.sin(th)],[-np.sin(th),np.cos(th)]])
            w=q@R.T;w=np.stack([w[:,0],-w[:,1]],1)*MM/scale+off
            cv2.fillPoly(img,[np.int32(np.round(w*16))],255,cv2.LINE_8,4)
    cv2.circle(img,(int(off*16),int(off*16)),int(48*MM/scale*16),255,-1,cv2.LINE_8,4)
def build(half=150.,step=0.1,slope=.45,h=1.0,grain=.22,seed=3):
    """qolip tubi: naqsh yuqoriga bo'rtgan (mm)"""
    n=int(2*half/step)+1;off=(n-1)/2
    m=np.zeros((n,n),np.uint8);petals_mask(m,step,off)
    m=((cv2.GaussianBlur(m,(0,0),.9/step*.35)>127)*255).astype(np.uint8)   # burchaklar r~0.8 mm
    d=np.load('masks.npz');rp=d['rope'];Z=rp.shape[0];s=2*step/MM;c=(Z-1)/2
    M=np.array([[s,0,c-off*s],[0,s,c-off*s]]);rope=cv2.warpAffine(rp,M,(n,n),flags=cv2.INTER_AREA|cv2.WARP_INVERSE_MAP)
    rope=((cv2.GaussianBlur(rope,(0,0),1.5)>127)*255).astype(np.uint8)
    def sm(a):
        sd=cv2.distanceTransform(a,cv2.DIST_L2,5)-cv2.distanceTransform(255-a,cv2.DIST_L2,5)
        x=np.clip(sd*step/slope*.5+.5,0,1);return x*x*(3-2*x),sd*step
    A,sa=sm(m);B,_=sm(rope)
    rng=np.random.default_rng(seed);N=rng.normal(size=(n,n)).astype(np.float32)
    g=cv2.GaussianBlur(N,(0,0),.28/step);g/=g.std();g2=cv2.GaussianBlur(N[::-1],(0,0),.6/step);g2/=g2.std()
    tex=np.clip(g*.6+g2*.6,-1.6,1.6)*grain*np.clip((sa-.9)/.5,0,1)
    return (h*A+tex+.8*h*B).astype(np.float32),step
if __name__=='__main__':
    H,_=build();np.save('floor.npy',H.astype(np.float16));print(H.shape,H.min(),H.max())
