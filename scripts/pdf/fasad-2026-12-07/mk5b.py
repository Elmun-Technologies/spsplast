import numpy as np, cv2, sys
from PIL import Image
from rembg import new_session, remove
from mk5 import tint
s=new_session('isnet-general-use'); SS=4
for n in sys.argv[1:]:
    im=Image.open(f'/home/claude/agent/drv_fasad/jpg/IMG_{n}.jpg').convert('RGB'); im=im.resize((im.width//2,im.height//2),Image.LANCZOS); rgb=np.asarray(im)
    o=np.asarray(remove(im,session=s,post_process_mask=True)); m=(o[...,3]>128).astype(np.uint8)
    k,lab,st,_=cv2.connectedComponentsWithStats(m); big=1+np.argmax(st[1:,4]); m=(lab==big).astype(np.uint8); H,W=m.shape
    cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=max(cs,key=cv2.contourArea)
    q=cv2.approxPolyDP(cv2.convexHull(c),0.02*cv2.arcLength(c,True),True)
    hull=q if len(q)==4 else cv2.convexHull(c)
    bm=np.zeros((H*SS,W*SS),np.uint8); cv2.fillConvexPoly(bm,(hull*SS).astype(np.int32),255)
    a=cv2.resize(bm,(W,H),interpolation=cv2.INTER_AREA); a=cv2.erode(a,np.ones((5,5),np.uint8)); a=cv2.GaussianBlur(a,(0,0),0.8)
    Image.fromarray(np.dstack([rgb,a])).save(f'cut5/i{n}.png'); print(n,len(q),flush=True)
    tint(f'cut5/i{n}.png',f'cut5/i{n}m.png','gray')
