import cv2,numpy as np,sys
name=sys.argv[1]; out=sys.argv[2]; ang=float(sys.argv[3]) if len(sys.argv)>3 else -24
im=cv2.imread(f'/home/claude/agent/zb/r2/{name}.png')
if name=='milli_arka_qora': im=cv2.flip(im,0)
h,w=im.shape[:2]
# rounded-corner alpha
a=np.zeros((h,w),np.uint8); r=45
cv2.rectangle(a,(r,0),(w-r,h),255,-1); cv2.rectangle(a,(0,r),(w,h-r),255,-1)
for cx,cy in [(r,r),(w-r,r),(r,h-r),(w-r,h-r)]: cv2.circle(a,(cx,cy),r,255,-1)
a=cv2.GaussianBlur(a,(0,0),1.2)
OW,OH=1600,1500; S=3  # supersample
CW,CH=OW*S//1,OH*S//1
# scale mold so rotated bbox fits
th=np.deg2rad(abs(ang)); sc=min((CW*0.94)/(w*np.cos(th)+h*np.sin(th)),(CH*0.80)/(w*np.sin(th)+h*np.cos(th)))
M=cv2.getRotationMatrix2D((w/2,h/2),ang,sc); M[0,2]+=CW/2-w/2; M[1,2]+=CH/2-h/2
rgb=cv2.warpAffine(im,M,(CW,CH),flags=cv2.INTER_AREA if sc<1 else cv2.INTER_LANCZOS4)
al=cv2.warpAffine(a,M,(CW,CH),flags=cv2.INTER_LINEAR).astype(np.float32)/255
# background
yy,xx=np.mgrid[0:CH,0:CW].astype(np.float32)
d=np.sqrt(((xx-CW*0.42)/CW)**2+((yy-CH*0.38)/CH)**2)
bg=np.clip(78-58*d,32,80)[...,None]*np.array([1.0,1.0,1.03],np.float32)
sh=cv2.GaussianBlur(np.roll(np.roll(al,int(28*S/3*3),0),int(10*S),1),(0,0),26*S/3*2)
bg=bg*(1-0.62*sh[...,None])
res=bg*(1-al[...,None])+rgb.astype(np.float32)*al[...,None]
res=cv2.resize(np.clip(res,0,255).astype(np.uint8),(OW,OH),interpolation=cv2.INTER_AREA)
cv2.imwrite(out,res,[cv2.IMWRITE_JPEG_QUALITY,94])
