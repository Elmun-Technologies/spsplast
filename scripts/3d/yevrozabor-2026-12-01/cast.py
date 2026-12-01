import cv2, numpy as np, sys
# mold photo (rectified, cleaned) -> concrete cast panel appearance
name=sys.argv[1]; out=sys.argv[2]
im=cv2.imread(f'/home/claude/agent/zb/r2/{name}.png')
im=cv2.flip(im,0)          # vertical flip = cast viewed, panel turned in plane
g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32)/255
# normalise shading around flat level
base=cv2.GaussianBlur(g,(0,0),80)
sh=g/np.maximum(base,1e-3)
sh=np.clip(1+(sh-1)*1.15,0.35,1.5)
rng=np.random.default_rng(1)
h,w=g.shape
noise=cv2.GaussianBlur(rng.normal(0,1,(h,w)).astype(np.float32),(0,0),1.1)*0.035
blot=cv2.GaussianBlur(rng.normal(0,1,(h//8,w//8)).astype(np.float32),(0,0),6)
blot=cv2.resize(blot,(w,h))*0.05
pores=(rng.random((h,w))<0.0016).astype(np.float32)
pores=cv2.GaussianBlur(pores,(0,0),1.3)*-2.5
tone=np.array([168,174,178],np.float32)/255  # BGR concrete
lum=sh*(1+noise+blot)+pores*0.5
res=np.clip(lum[...,None]*tone[None,None,:]*1.05,0,1)
cv2.imwrite(out,(res*255).astype(np.uint8))

# ---- cavity crop: strongest straight edge near each side
c=cv2.imread(out); G=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY).astype(np.float32)
G=cv2.GaussianBlur(G,(0,0),2)
gx=np.abs(cv2.Sobel(G,cv2.CV_32F,1,0,ksize=3)); gy=np.abs(cv2.Sobel(G,cv2.CV_32F,0,1,ksize=3))
H,W=G.shape
colp=np.median(gx[int(H*.2):int(H*.8)],axis=0); rowp=np.median(gy[:,int(W*.2):int(W*.8)],axis=1)
def pk(p,a,b): return a+int(np.argmax(p[a:b]))
L=pk(colp,int(W*.004),int(W*.05)); R=pk(colp,int(W*.95),int(W*.996))
T=pk(rowp,int(H*.01),int(H*.16)); B=pk(rowp,int(H*.84),int(H*.99))
m=6
crop=c[T+m:B-m,L+m:R-m]
crop=cv2.resize(crop,(3800,int(3800*500/1900)),interpolation=cv2.INTER_LANCZOS4)
cv2.imwrite(out,crop); print(name,L,R,T,B)
