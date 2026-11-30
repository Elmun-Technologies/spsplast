import cv2, numpy as np
from skimage.morphology import skeletonize
def lines(S, thr, px):
    S=cv2.GaussianBlur(S.astype(np.float32),(0,0),1.0)
    m=S>thr
    m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2),np.uint8))
    sk=skeletonize(m>0)
    # remove tiny specks
    n,l,st,_=cv2.connectedComponentsWithStats(sk.astype(np.uint8),connectivity=8)
    keep=np.isin(l,np.where(st[:,4]>=px)[0]) & (l>0)
    return keep
def height(S, out_wh, mm_w, thr=1.25, minlen=12, slope=0.55, cap=2.6, sym=None):
    W,H=out_wh; S=cv2.resize(S,(W,H),interpolation=cv2.INTER_CUBIC)
    L=lines(S,thr,minlen*W/700)
    if sym=='d4':
        L=np.max([np.rot90(L,k) for k in range(4)]+[np.rot90(L[:, ::-1],k) for k in range(4)],axis=0)
    elif sym=='d2':
        L=np.max([L,L[:, ::-1],L[::-1,:],L[::-1,::-1]],axis=0)
    pxmm=W/mm_w
    dt=cv2.distanceTransform((~L).astype(np.uint8),cv2.DIST_L2,5)/pxmm
    h=cap*(1-np.exp(-dt*slope/cap))
    return h, L
def shade(h, pxmm, az=315, alt=40):
    h=h.astype(np.float32)
    gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)/8*pxmm; gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)/8*pxmm
    a=np.radians(az); e=np.radians(alt)
    n=np.dstack([-gx,-gy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
    l=np.array([np.cos(e)*np.cos(a),np.cos(e)*np.sin(a),np.sin(e)])
    return np.clip(n@l,0,1)
if __name__=='__main__':
    for nm,f,wh,mm,sym in (('A','SA.npy',(2100,2100),300,'d4'),('B','SB.npy',(700,2100),100,'d2'),('C','SC.npy',(700,700),100,'d4')):
        S=np.load(f); h,L=height(S,wh,mm,sym=sym); np.save(f'h{nm}.npy',h)
        sh=shade(h,wh[0]/mm); cv2.imwrite(f'sh{nm}.png',(sh*255).astype(np.uint8)); cv2.imwrite(f'L{nm}.png',(L*255).astype(np.uint8))
        print(nm, h.shape, round(float(h.max()),2), round(float(L.mean()),4))
