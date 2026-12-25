import cv2,numpy as np
P2=np.float32([(172,20),(512,22),(618,104),(143,556),(28,438),(60,108),(540,556)])*1.7
P3=np.float32([(-104,165),(104,165),(165,104),(-104,-165),(-165,-104),(-165,104),(104,-165)]);P3=np.hstack([P3,np.zeros((7,1),np.float32)])
best=None
for f in np.arange(900,6000,50):
    K=np.array([[f,0,850],[0,f,511.5],[0,0,1.]])
    ok,r,t=cv2.solvePnP(P3,P2,K,None);p,_=cv2.projectPoints(P3,r,t,K,None);e=np.sqrt(((p[:,0]-P2)**2).sum(1).mean())
    if t[2]>0 and(best is None or e<best[0]): best=(e,f,r,t,p[:,0])
e,f,r,t,p=best;R=cv2.Rodrigues(r)[0];print(e,f,t.ravel(),R,(p-P2).round(1));np.savez('cam.npz',f=f,R=R,t=t)
