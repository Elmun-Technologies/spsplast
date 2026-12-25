import numpy as np,cv2,json
from scipy.optimize import least_squares
P='/home/claude/spsplast/public/3d/%s/r_04.jpg'
C={'pl-009':dict(sz=(2600,1950),h=.4,L=[(485,105),(447,475),(408,873),(365,1295),(325,1745)],R=[(2360,565),(2378,855),(2395,1160),(2415,1478),(2440,1813)],M=[(1135,262),(1122,608),(1108,972),(1095,1360),(1088,1768)],V=[[(1150,130),(1105,1450)]]),
'pl-002':dict(sz=(2600,1950),h=.4,L=[(437,185),(415,462),(395,748),(373,1050),(350,1365),(322,1695)],R=[(2146,632),(2158,835),(2172,1049),(2185,1269),(2197,1495),(2210,1727)],M=[(890,302),(940,573),(930,838),(922,1114),(913,1403),(880,1704)],V=[[(940,573),(930,838),(922,1114),(913,1403)],[(1848,768),(1858,996),(1868,1228),(1878,1470)]]),
'nl-001':dict(sz=(2447,1836),h=.3,L=[(402,265),(395,465),(385,668),(375,880),(365,1090),(358,1310)],R=[(1882,620),(1888,768),(1895,918),(1905,1078),(1915,1235),(1930,1410)],M=[(820,375),(820,560),(815,745),(810,935),(805,1140),(890,1345)],V=[[(838,150),(830,560),(822,900),(815,1180)]])}
def proj(v,X,sz):
    R=cv2.Rodrigues(np.float64(v[1:4]))[0]; Y=np.c_[X[:,0],np.zeros(len(X)),X[:,1]]@R.T+v[4:7]; return Y[:,:2]/Y[:,2:]*v[0]+np.array(sz)/2
def solve(n):
    c=C[n]; k=len(c['L']); Z=-np.arange(k)*c['h']; nv=sum(len(q) for q in c['V'])
    def res(v):
        Xr=v[7]; xm=v[8:8+k]; o=[proj(v,np.c_[np.zeros(k),Z],c['sz'])-c['L'],proj(v,np.c_[np.full(k,Xr),Z],c['sz'])-c['R'],proj(v,np.c_[xm,Z],c['sz'])-c['M']]
        i=8+k; j=i+len(c['V'])
        for a,q in enumerate(c['V']): z=v[j:j+len(q)]; j+=len(q); o.append(proj(v,np.c_[np.full(len(q),v[i+a]),z],c['sz'])-q)
        return np.concatenate([x.ravel() for x in o])
    best=None
    for f in(2000,3000,4500):
        for yaw in(-.6,-.3,.3,.6):
            R0=cv2.Rodrigues(np.float64([0,yaw,0]))[0]@np.array([[1,0,0],[0,0,-1],[0,1,0.]])
            v0=np.r_[f,cv2.Rodrigues(R0)[0].ravel(),-1.2,-1,f/700,2.4,np.full(k,.95),np.full(len(c['V']),1.),np.full(nv,-1.)]
            s=least_squares(res,v0,x_scale='jac',max_nfev=3000,loss='soft_l1',f_scale=4)
            if s.x[0]>0 and s.x[6]>0 and(best is None or s.cost<best.cost): best=s
    v=best.x; print(n,'f %.0f'%v[0],'rms %.1f'%np.sqrt((res(v)**2).mean()),'eni %.2f'%v[7],'X',v[8+k:8+k+len(c['V'])].round(2)); R=cv2.Rodrigues(v[1:4])[0]
    return dict(f=float(v[0]),R=R.tolist(),t=v[4:7].tolist(),sz=c['sz'],W=float(v[7]))
if __name__=='__main__':
    json.dump({n:solve(n) for n in C},open('cams.json','w'))
