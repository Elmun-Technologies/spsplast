import numpy as np, cv2, json
W,H=2107,2004
Q23={'black':[[607,200],[1702,216],[1640,703],[544,660]],
     'white':[[525,728],[1628,796],[1565,1293],[463,1179]],
     'prod':[[457,1263],[1509,1382],[1456,1798],[405,1643]]}
DIM={'black':(1290,490),'white':(1290,490),'prod':(1200,400)}
def solve(f,Q,DIM):
    K=np.array([[f,0,W/2],[0,f,H/2],[0,0,1.]])
    tot=0; res={}
    for k,q in Q.items():
        L,Wd=DIM[k]
        obj=np.array([[-L/2,-Wd/2,0],[L/2,-Wd/2,0],[L/2,Wd/2,0],[-L/2,Wd/2,0]],float)  # x right, y down (image-like), z toward camera? 
        ok,r,t=cv2.solvePnP(obj,np.array(q,float),K,None,flags=cv2.SOLVEPNP_IPPE)
        pr,_=cv2.projectPoints(obj,r,t,K,None); e=np.abs(pr.reshape(-1,2)-np.array(q)).mean(); tot+=e
        res[k]=(r.ravel().tolist(),t.ravel().tolist(),e)
    return tot,res
if __name__=='__main__':
    for f in [1500,2000,3000,4000,6000,10000]:
        tot,res=solve(f,Q23,DIM); print(f,round(tot,2),{k:[round(x,3) for x in v[0]] for k,v in res.items()})
