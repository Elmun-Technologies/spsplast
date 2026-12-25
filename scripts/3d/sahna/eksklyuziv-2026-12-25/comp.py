import cv2,numpy as np
W,H=1700,1023
i=cv2.imread('x115.jpg').astype(np.float32)
def lin(a,b): a=np.array([*a,1.]);b=np.array([*b,1.]);return np.cross(a,b)
Ls=[lin((1063.2,107),(1045.2,872)),lin((1090,83.2),(1610,70.4)),lin((1635.6,93),(1630.3,886.7)),lin((1070,898.6),(1610,907.3))]
X=lambda a,b:(lambda p:p[:2]/p[2])(np.cross(a,b))
C=[X(Ls[0],Ls[1]),X(Ls[1],Ls[2]),X(Ls[2],Ls[3]),X(Ls[3],Ls[0])]
q=[];r=27
for k in range(4):
    a,b,d=C[k-1],C[k],C[(k+1)%4];u=(a-b)/np.linalg.norm(a-b);w=(d-b)/np.linalg.norm(d-b)
    cen=b+(u+w)*r
    for t in np.linspace(0,np.pi/2,16): q.append(cen-w*r*np.cos(t)*1-u*r*np.sin(t)) 
q=np.array(q);m=np.zeros((H*4,W*4),np.uint8);cv2.fillPoly(m,[np.int32(np.round(((q+.5)*4-.5)*16))],255,cv2.LINE_8,4);mb=cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
A=cv2.imread('A.png',-1).astype(np.float32);A=A/(65535. if A.max()>300 else 255.) if A.max()>1.01 else A
a=A[...,3];rgb=A[...,:3]*a[...,None]
s=.955*.5;M=np.array([[s,0,30-24*.955+4],[0,s,18]],float)  # katalogdagi joyi
# markazga moslash
pre=cv2.warpAffine(np.dstack([rgb,a]).astype(np.float32),M,(W,H),flags=cv2.INTER_AREA) if 0 else None
hw=(int(A.shape[1]*s),int(A.shape[0]*s));pr=cv2.resize(np.dstack([rgb,a]).astype(np.float32),hw,interpolation=cv2.INTER_AREA)
ys,xs=np.where(pr[...,3]>.5);x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max();print(x0,x1,y0,y1)
L=np.zeros((H,W,4),np.float32);tx=34-x0;ty=int((985-(y1-y0))/2)-y0-12+2;hh,ww=pr.shape[:2]
ye=min(H,ty+hh);ys0=max(0,ty);xs0=max(0,tx);xe=min(W,tx+ww)
L[ys0:ye,xs0:xe]=pr[ys0-ty:ye-ty,xs0-tx:xe-tx]
aa=L[...,3]
print('A',[v for v in(np.where(aa>.5)[1].min(),np.where(aa>.5)[1].max(),np.where(aa>.5)[0].min(),np.where(aa>.5)[0].max())])
out=np.full((H,W,3),255.,np.float32)
def shadow(mask,dx,dy,sg,op):
    s=cv2.GaussianBlur(cv2.warpAffine(mask,np.float32([[1,0,dx],[0,1,dy]]),(W,H)),(0,0),sg);return 1-op*s
sh=shadow(aa,8,20,16,.42)*shadow(aa,3,7,5,.22);out*=sh[...,None]
out=out*(1-aa[...,None])+L[...,:3]*255
sh=shadow(mb,8,20,16,.42)*shadow(mb,3,7,5,.22);out*=sh[...,None]
out=out*(1-mb[...,None])+i*mb[...,None]
out=np.clip(out+.5,0,255).astype(np.uint8);cv2.imwrite('new_qolip.png',out)
np.save('alpha.npy',np.maximum(aa,mb));cv2.imwrite('new_v.jpg',cv2.resize(out,(1300,782),interpolation=cv2.INTER_AREA))
