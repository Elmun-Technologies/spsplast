import cv2, numpy as np
P=40
spec={'a1_3263':(1440,1440,0.050),'b2_3262':(1220,1720,0.052),'c4_3261':(1400,1400,0.052)}
def rrect(w,h,r,ss=4):
    W,H=(w+2*P)*ss,(h+2*P)*ss; m=np.zeros((H,W),np.uint8); R=int(r*ss)
    I=3*ss; x0,y0,x1,y1=P*ss+I,P*ss+I,(P+w)*ss-1-I,(P+h)*ss-1-I
    cv2.rectangle(m,(x0+R,y0),(x1-R,y1),255,-1); cv2.rectangle(m,(x0,y0+R),(x1,y1-R),255,-1)
    for cx,cy in ((x0+R,y0+R),(x1-R,y0+R),(x1-R,y1-R),(x0+R,y1-R)): cv2.circle(m,(cx,cy),R,255,-1)
    return cv2.resize(m,(w+2*P,h+2*P),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def neutral(img,a):
    f=img.astype(np.float32); sel=a>0.99
    mean=f[sel].mean(0); g=mean.mean(); f=f*(g/mean)       # gray-world on mold only
    return f
parts={}
for f,(w,h,rf) in spec.items():
    im=cv2.imread(f+'_w.png'); a=rrect(w,h,rf*min(w,h))
    # chegarada och fon (brezent) qoldig'ini kesish: faqat 30 px tasmada
    L=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32)
    dist=cv2.distanceTransform((a>0.5).astype(np.uint8),cv2.DIST_L2,5)
    band=dist<30
    keep=np.clip((185-cv2.GaussianBlur(L,(0,0),1.5))/35,0,1)
    a=np.where(band,a*keep,a); a=cv2.GaussianBlur(a,(0,0),0.8)
    parts[f]=(neutral(im,a),a)
# brightness match: scale each so median of mold = common
med={f:np.median(p[0][p[1]>0.99].mean(1)) for f,p in parts.items()}; tgt=np.mean(list(med.values()))
for f in parts: parts[f]=(np.clip(parts[f][0]*tgt/med[f],0,255),parts[f][1]); print(f,round(med[f],1))
np.save('tgt.npy',tgt)
def scaled(f,side_px):
    img,a=parts[f]; w,h=spec[f][:2]; s=side_px/max(w,h)
    nw,nh=int(round(img.shape[1]*s)),int(round(img.shape[0]*s))
    return cv2.resize(img,(nw,nh),interpolation=cv2.INTER_AREA),cv2.resize(a,(nw,nh),interpolation=cv2.INTER_AREA)
def compose(W,H,u,bg=255,shadow=True,alpha_out=False):
    A=scaled('a1_3263',724*u); B=scaled('b2_3262',715*u); C=scaled('c4_3261',683*u)
    gap=int(40*u); pad=int(P*724*u/1440)
    wA=A[0].shape[1]; colw=max(B[0].shape[1],C[0].shape[1])
    tw=wA+colw-2*pad+gap; th=max(A[0].shape[0], B[0].shape[0]+C[0].shape[0]-2*pad+gap)
    ox=(W-tw)//2; oy=(H-th)//2
    canvas=np.full((H,W,3),bg,np.float32); alpha=np.zeros((H,W),np.float32)
    pos={'A':(ox,oy+(th-A[0].shape[0])//2),'B':(ox+wA-pad+gap-pad+ (colw-B[0].shape[1])//2,oy),'C':(ox+wA-pad+gap-pad+(colw-C[0].shape[1])//2,oy+B[0].shape[0]-2*pad+gap)}
    items={'A':A,'B':B,'C':C}
    if shadow:
        sh=np.zeros((H,W),np.float32)
        for k,(img,a) in items.items():
            x,y=pos[k]; sh[y:y+a.shape[0],x:x+a.shape[1]]=np.maximum(sh[y:y+a.shape[0],x:x+a.shape[1]],a)
        sh=np.roll(np.roll(sh,int(18*u),0),int(10*u),1); sh=cv2.GaussianBlur(sh,(0,0),22*u)*0.30
        canvas*=1-sh[...,None]
    for k,(img,a) in items.items():
        x,y=pos[k]; reg=canvas[y:y+a.shape[0],x:x+a.shape[1]]
        reg[:]=reg*(1-a[...,None])+img*a[...,None]
        alpha[y:y+a.shape[0],x:x+a.shape[1]]=np.maximum(alpha[y:y+a.shape[0],x:x+a.shape[1]],a)
    print('layout',tw,th,W,H)
    return canvas,alpha
W,H=2864,2550
u=min((W*0.94)/(724+683+40),(H*0.94)/(715+683+40))
# account pads roughly: iterate
c,a=compose(W,H,u*0.98)
cv2.imwrite('nat1_mold_max.jpg',np.clip(c,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,95])
c2,a2=compose(1100,979,u*0.98*1100/2864)
cv2.imwrite('nat1_mold_web.jpg',np.clip(c2,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,90])
# site live photo: same layout on white, 2400 wide-ish (alpha saved for mask)
c3,a3=compose(2400,2137,u*0.98*2400/2864)
cv2.imwrite('kristall-qolip.jpg',np.clip(c3,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,93])
cv2.imwrite('kristall-qolip-alpha.png',(a3*255).astype(np.uint8))
