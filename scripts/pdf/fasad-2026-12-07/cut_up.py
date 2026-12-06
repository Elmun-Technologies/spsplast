import numpy as np, cv2
from PIL import Image
from scipy.ndimage import binary_fill_holes
from rembg import new_session, remove
s=new_session('isnet-general-use')
HULL={11,14,15,16,17,19}
SS=4
for n in (11,12,13,14,15,16,17,19):
    im=Image.open(f'up2/{n:02d}.png').convert('RGB'); rgb=np.asarray(im)
    o=np.asarray(remove(im,session=s,post_process_mask=True))
    m=(o[...,3]>128).astype(np.uint8)
    k,lab,st,_=cv2.connectedComponentsWithStats(m); big=1+np.argmax(st[1:,4]); m=(lab==big).astype(np.uint8)
    H,W=m.shape
    if n in HULL:
        cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
        hull=cv2.convexHull(max(cs,key=cv2.contourArea))
        bm=np.zeros((H*SS,W*SS),np.uint8); cv2.fillConvexPoly(bm,(hull*SS).astype(np.int32),255)
        a=cv2.resize(bm,(W,H),interpolation=cv2.INTER_AREA)
    else:
        f=binary_fill_holes(m).astype(np.uint8)
        a=np.where(f>0,np.maximum(o[...,3],255*(cv2.erode(f,np.ones((5,5),np.uint8)))),0).astype(np.uint8)
    a=cv2.erode(a,np.ones((3,3),np.uint8)); a=cv2.GaussianBlur(a,(0,0),0.7)
    Image.fromarray(np.dstack([rgb,a])).save(f'cut3/u{n:02d}.png'); print(n,flush=True)
