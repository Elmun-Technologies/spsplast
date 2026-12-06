import cv2,numpy as np,sys
def bcast(im):
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
    g=cv2.medianBlur(g,7).astype(np.float32)   # yaltiroq qora sirt: tirnalish/aks chiziqlari relyef emas
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25))
    base=cv2.GaussianBlur(cv2.morphologyEx(g,cv2.MORPH_OPEN,k),(0,0),20)
    hp=cv2.GaussianBlur(g-base,(0,0),2.0)
    hp=np.clip(hp/np.percentile(hp,99.5),0,1)
    sh=0.90+1.0*hp-0.5*cv2.GaussianBlur(hp,(0,0),5)
    h,w=g.shape; r=np.random.default_rng(3)
    n=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(np.float32),(0,0),1.1)*0.03
    b=cv2.resize(cv2.GaussianBlur(r.normal(0,1,(h//8,w//8)).astype(np.float32),(0,0),6),(w,h))*0.04
    lum=sh*(1+n+b)
    return np.clip(lum[...,None]*np.array([168,174,178],np.float32),0,255).astype(np.uint8)
im=cv2.imread('/home/claude/agent/zb/r2/kirpich_rect_qora.png')
c=bcast(cv2.flip(im,0))
# r2 (clean.py) endi r3 asosida, 4000x1096
c=c[(1096-1075)+4:(1096-78)-8, 25+8:3895-8]   # qolip bo‘shlig‘i r3 da: L25 T78 R3895 B1075 (vertikal aksdan keyin)
cv2.imwrite('/home/claude/agent/zb/cast/kirpich_rect_qora.png',cv2.resize(c,(3800,1000),interpolation=cv2.INTER_LANCZOS4))
# arka: arch up, mirrored horizontally
im=cv2.imread('/home/claude/agent/zb/r2/milli_arka_qora.png')
c=cv2.flip(bcast(im),1)
x0,x1,yt,yb=90,3910,100,1005
c=c[yt:yb,x0:x1]
h,w=c.shape[:2]
# parabola through (0,190),(w/2,0),(w,190) in crop coords
xs=np.arange(w); top=190*((xs-w/2)/(w/2))**2
yy=np.arange(h)[:,None]
a=np.clip((yy-top[None,:]+1.5)/3,0,1)
rgba=np.dstack([c,(a*255).astype(np.uint8)])
H2=int(3800*h/w)
cv2.imwrite('/home/claude/agent/zb/cast/milli_arka_qora.png',cv2.resize(rgba,(3800,H2),interpolation=cv2.INTER_LANCZOS4))
print('arka',3800,H2, 'ratio top/sides', h/(h-190))
