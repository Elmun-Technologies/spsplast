# yaproqchalar: 5 qator, har biri 3 ta egri chiziq (kvadratik)
import cv2,numpy as np
d=np.load('masks.npz');ros=d['ros'];S=2;Z=2400;C=(Z*S-1)/2
cn,_=cv2.findContours(ros,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
rows={}
for q in cn:
    q=q[:,0].astype(float);m=q.mean(0)-C;r=np.hypot(*m);a=np.degrees(np.arctan2(m[0],-m[1]))
    if r<30: continue
    b=round(a/15)*15
    if b not in(0,15): continue
    th=np.radians(b);Rm=np.array([[np.cos(th),np.sin(th)],[-np.sin(th),np.cos(th)]])
    u=(q-C)@Rm.T  # o'qi tepaga
    rows[round(r)]=(b,u)
out=[]
for r,(b,u) in sorted(rows.items()):
    u=np.stack([u[:,0],-u[:,1]],1)
    tip=u[np.argmax(u[:,1])]
    lo=u[np.argmax(-u[:,0]-.35*u[:,1]*0)];hi=u[np.argmax(u[:,0])]
    w=(hi[0]-lo[0])/2;yb=(lo[1]+hi[1])/2;T=np.array([0,tip[1]+2]);L=np.array([-w-2,yb-2]);Rr=np.array([w+2,yb-2])
    def ctl(A,B):
        # A-B kesmaga nisbatan o'rta og'ish (o'rtacha chap/o'ng)
        dv=(B-A)/np.linalg.norm(B-A);n=np.array([-dv[1],dv[0]]);best=[]
        for s in(1,-1):
            v=u*[s,1]-A;x=v@dv/np.linalg.norm(B-A);y=v@n;k=(x>.35)&(x<.65)&(np.abs(y)<np.linalg.norm(B-A)*.3);best.append(np.median(y[k]))
        h=np.mean(best);return (A+B)/2+n*h*2
    c1=ctl(L,T);c3=ctl(Rr,L)
    c2=c1*[-1,1];c3[0]=0
    out.append((b,T/S,L/S,c1/S,c3/S));print(r,b,T.round(1),L.round(1),c1.round(1),c3.round(1))
np.save('petals.npy',np.array([[*([o[0]]),*o[1],*o[2],*o[3],*o[4]] for o in out]))
