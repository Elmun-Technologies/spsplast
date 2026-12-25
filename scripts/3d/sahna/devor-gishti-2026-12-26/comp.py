import cv2,numpy as np,sys
from masks import W,S as SH
G=lambda a,s: cv2.GaussianBlur(a,(0,0),s,borderType=cv2.BORDER_REFLECT)
P='/home/claude/spsplast/public/3d/%s/r_04.jpg'
def mask(n,sh):
    m=np.zeros(sh,np.uint8); o,h=W[n]; f=lambda p: np.int32(np.float32(p)*16)
    cv2.fillPoly(m,[f(o)],255,cv2.LINE_AA,4)
    for q in h: cv2.fillPoly(m,[f(q)],0,cv2.LINE_AA,4)
    return m
def shade(im,m,n):
    """egasining renderidagi yorug'lik: keng yoritilganlik + trimlardan tushgan soyalar (panel choklari olib tashlanadi)"""
    L=G(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32),1.6); M=(cv2.erode(m,np.ones((5,5)))>250).astype(np.float32)
    lit=np.median(L[M>0]); 
    k=((L>lit*.86)&(M>0)).astype(np.float32); base=G(L*k,60)/np.maximum(G(k,60),1e-3); r=L/np.maximum(base,1)
    s=np.clip((.80-r)/.10,0,1)*(M>0); s8=np.uint8(s*255)
    s8=cv2.morphologyEx(s8,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); s8=cv2.medianBlur(s8,9)
    # choklarning tor yo'laklari (gorizontal chiziqlar) soyadan chiqariladi
    op=cv2.morphologyEx(s8,cv2.MORPH_OPEN,np.ones((37,9),np.uint8)); s=cv2.dilate(op,np.ones((5,5),np.uint8)); s=np.minimum(s,cv2.dilate(s8,np.ones((3,3),np.uint8)))
    s=G(s.astype(np.float32)/255,1.4)
    b=G(L*k,140)/np.maximum(G(k,140),1e-3); return np.clip(b/lit,.75,1.2),s
def shadow(n,sh):
    m=np.zeros(sh,np.uint8)
    for q in SH[n]:
        t=np.zeros(sh,np.uint8); cv2.fillPoly(t,[np.int32(np.float32(q)*16)],255,cv2.LINE_AA,4); m=np.maximum(m,t)
    return G(m.astype(np.float32)/255,1.1)
def green(im):
    h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); g=((h[...,0]>28)&(h[...,0]<75)&(h[...,1]>75)).astype(np.uint8)*255; g[:1780]=0; g[:,:2480]=0; return G(cv2.dilate(g,np.ones((3,3),np.uint8)).astype(np.float32),.8)/255
def run(n,rend,out,gain=1.,sh=(.60,.55,.50),src=None,dbg=None):
    im=cv2.imread(src or P%n); b=cv2.imread(rend).astype(np.float32); m=mask(n,im.shape[:2]); lb,_=shade(im,m,n); s=shadow(n,m.shape)
    a=G(m.astype(np.float32),.6)/255
    lin=lambda x: (x/255.)**2.2; B=lin(b)*(lb[...,None]**2.0)*gain; S=np.float32(sh)[None,None]; B=B*(1-s[...,None]*(1-S*.62))
    d=cv2.distanceTransform((m>127).astype(np.uint8),cv2.DIST_L2,5); ao=1-.30*np.exp(-d/7.); B*=ao[...,None]
    o=np.clip(B,0,1)**(1/2.2)*255
    rn=np.random.default_rng(3); o=o+cv2.GaussianBlur(rn.normal(0,5.,o.shape[:2]).astype(np.float32),(0,0),.7)[...,None]+rn.normal(0,1.2,o.shape).astype(np.float32)
    if n=='pl-009': a=a*(1-green(im))
    r=np.uint8(np.clip(o*a[...,None]+im.astype(np.float32)*(1-a[...,None]),0,255)); cv2.imwrite(out,r); 
    if dbg: cv2.imwrite(dbg,np.uint8(s*255))
    return r
