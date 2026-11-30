import cv2, numpy as np, json
from scipy import ndimage
def isect(l1, l2):
    (vx1,vy1,x1,y1),(vx2,vy2,x2,y2)=l1,l2
    t=np.linalg.solve(np.array([[vx1,-vx2],[vy1,-vy2]]),np.array([x2-x1,y2-y1]))[0]
    return (x1+vx1*t, y1+vy1*t)
out={}; views=[]
for f in ['a1_3263','b2_3262','c4_3261']:
    m=cv2.imread(f+'_mask.png',0)>110
    m=ndimage.binary_fill_holes(cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((25,25),np.uint8))).astype(np.uint8)
    n,l,st,_=cv2.connectedComponentsWithStats(m); m=(l==1+np.argmax(st[1:,4])).astype(np.uint8)
    cnt=max(cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea).reshape(-1,2).astype(np.float32)
    hull=cv2.convexHull(cnt); q=cv2.approxPolyDP(hull,40,True).reshape(-1,2)
    # initial quad = 4 extreme corners via minAreaRect fallback
    box=cv2.boxPoints(cv2.minAreaRect(cnt))
    # order box TL,TR,BR,BL
    s=box.sum(1); d=np.diff(box,axis=1).ravel(); box=np.float32([box[np.argmin(s)],box[np.argmin(d)],box[np.argmax(s)],box[np.argmax(d)]])
    # snap to nearest contour points as rough corners
    rough=np.float32([cnt[np.argmin(((cnt-b)**2).sum(1))] for b in box])
    lines=[]
    for it in range(2):
        lines=[]
        for i in range(4):
            p0,p1=rough[i],rough[(i+1)%4]; L=np.linalg.norm(p1-p0); dvec=(p1-p0)/L; nvec=np.array([-dvec[1],dvec[0]])
            t=(cnt-p0)@dvec; dist=np.abs((cnt-p0)@nvec)
            sel=(t>0.15*L)&(t<0.85*L)&(dist<60)
            lines.append(cv2.fitLine(cnt[sel],cv2.DIST_HUBER,0,0.01,0.01).ravel())
        rough=np.float32([isect(lines[3],lines[0]),isect(lines[0],lines[1]),isect(lines[1],lines[2]),isect(lines[2],lines[3])])
    out[f]=rough.tolist(); print(f,np.round(rough,1).tolist())
    v=cv2.imread(f+'.jpg'); cv2.polylines(v,[np.int32(rough)],True,(0,255,0),4)
    for p in rough: cv2.circle(v,tuple(np.int32(p)),14,(0,0,255),4)
    views.append(cv2.resize(v,None,fx=.3,fy=.3))
json.dump(out,open('quads.json','w')); cv2.imwrite('quads.jpg',cv2.hconcat(views))
