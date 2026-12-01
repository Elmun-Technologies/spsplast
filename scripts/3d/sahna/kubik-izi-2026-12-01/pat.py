import cv2, numpy as np
im=cv2.imread('media-src/ref/kubik-100x100-4yacheyka.png',cv2.IMREAD_UNCHANGED)
if im.shape[2]==4: im=im[...,:3]
ox,oy=250,230
src=(np.array([[525,112],[866,110],[866,432],[527,434]])+[ox,oy]).astype(np.float32)
S=512
M=cv2.getPerspectiveTransform(src,np.array([[0,0],[S,0],[S,S],[0,S]],np.float32))
w=cv2.warpPerspective(im,M,(S,S))
g=cv2.cvtColor(w,cv2.COLOR_BGR2GRAY).astype(np.float32)
hp=g-cv2.GaussianBlur(g,(0,0),18)
hp=cv2.GaussianBlur(hp,(0,0),1.0)
hp/=np.percentile(np.abs(hp),99.5)
hp=np.clip(hp,-1,1)
yy,xx=np.mgrid[0:S,0:S]; d=np.minimum.reduce([xx,yy,S-1-xx,S-1-yy]).astype(np.float32)
hp*=np.clip((d-6)/14,0,1)
np.save('pat.npy',hp)
cv2.imwrite('pat_vis.png',((hp*0.5+0.5)*255).astype(np.uint8))
cv2.imwrite('pat_src.png',w)
c=np.hstack([w,cv2.cvtColor(((hp*0.5+0.5)*255).astype(np.uint8),cv2.COLOR_GRAY2BGR)]); cv2.imwrite('pat2.jpg',c)
