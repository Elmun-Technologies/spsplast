import cv2,numpy as np
from scipy.optimize import minimize
im=cv2.imread('../drv/IMG_3939.png'); s=3024/975
g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
# rozetka tashqi uchlari (12 ta) taxminiy ko'rish koordinatalari -> burchak
pts={90:(488,478),0:(753,738),270:(498,1004),180:(229,737)}
N=1600;C=N/2;R=C*0.62
src=np.float32([pts[a] for a in(90,0,270,180)])*s
dst=np.float32([(C,C-R),(C+R,C),(C,C+R),(C-R,C)])
H0=cv2.getPerspectiveTransform(dst,src)   # dst->src
# chekka xaritasi
gf=g.astype(np.float32);hp=gf-cv2.GaussianBlur(gf,(0,0),25);sd=np.sqrt(cv2.GaussianBlur(hp*hp,(0,0),25))+4
e=hp/sd
gx=cv2.Sobel(cv2.GaussianBlur(e,(0,0),3),cv2.CV_32F,1,0);gy=cv2.Sobel(cv2.GaussianBlur(e,(0,0),3),cv2.CV_32F,0,1)
E=np.minimum(np.hypot(gx,gy),4)
n=400
yy,xx=np.mgrid[0:n,0:n];rr=np.hypot(xx-n/2+.5,yy-n/2+.5);mask=((rr<n/2*.66)&(rr>n/2*.18)).astype(np.float32)
S=np.diag([N/n,N/n,1.])
def warp(H,sz=n,A=E,SS=S,fl=cv2.INTER_LINEAR): return cv2.warpPerspective(A,H@SS,(sz,sz),flags=fl|cv2.WARP_INVERSE_MAP)
rot=[cv2.getRotationMatrix2D(((n-1)/2,(n-1)/2),a,1) for a in (30,60,90,180,270)]
def cost(p,blur):
    d=dst+p.reshape(4,2).astype(np.float32); H=cv2.getPerspectiveTransform(d,src)
    w=cv2.GaussianBlur(warp(H),(0,0),blur);w=(w-w[mask>0].mean())*mask;c=0
    for M in rot:
        c+=(cv2.warpAffine(w,M,(n,n))*w).sum()
    c+=(w[:,::-1]*w).sum()+(w[::-1]*w).sum()
    return -c/7/(w*w).sum()
p=np.zeros(8)
for b,st in((5,25),(3,12),(1.5,5)):
    sim=np.vstack([p]+[p+np.eye(8)[i]*st for i in range(8)])
    r=minimize(cost,p,args=(b,),method='Nelder-Mead',options=dict(initial_simplex=sim,maxiter=900,xatol=.05,fatol=1e-6));p=r.x;print(b,r.fun,p.round(1))
d=dst+p.reshape(4,2).astype(np.float32);H=cv2.getPerspectiveTransform(d,src);np.save('H.npy',H)
k=1.0 # kengroq kadr
Z=2400;zoom=1.35
SS=np.array([[N*zoom/Z,0,-(zoom-1)*C],[0,N*zoom/Z,-(zoom-1)*C],[0,0,1.]])
out=cv2.warpPerspective(im,H@SS,(Z,Z),flags=cv2.INTER_AREA|cv2.WARP_INVERSE_MAP) if 0 else cv2.warpPerspective(im,H@SS,(Z,Z),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP)
cv2.imwrite('rect.png',out);cv2.imwrite('rect_v.jpg',cv2.resize(out,(1100,1100),interpolation=cv2.INTER_AREA))
