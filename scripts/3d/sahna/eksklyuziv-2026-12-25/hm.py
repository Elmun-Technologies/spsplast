import cv2,numpy as np
Z=2400;c=(Z-1)/2;S=2
big=np.zeros((Z*S,Z*S),np.uint8);band=big.copy();hole=big.copy()
o=np.array([1110,440.]);U=lambda q:np.asarray(q,float)+o
def rotpt(q,k):
    q=np.asarray(q,float)-c
    for _ in range(k): q=np.stack([-q[:,1],q[:,0]],1)
    return q+c
def poly(img,q,v): cv2.fillPoly(img,[np.int32(np.round((q+.5)*S*16-8))],v,cv2.LINE_8,4)
def rnd(q,r):
    # burchaklarini yumaloqlash
    q=np.asarray(q,float);out=[];n=len(q)
    for i in range(n):
        a,b,d=q[i-1],q[i],q[(i+1)%n];u=(a-b)/np.linalg.norm(a-b);w=(d-b)/np.linalg.norm(d-b)
        for t in np.linspace(0,1,9): out.append((1-t)**2*(b+u*r)+2*t*(1-t)*b+t*t*(b+w*r))
    return np.array(out)
R=29.8;tm=np.array([(-29.5,-19),(3.5,-19),(29.5,19),(-3.5,19)])
holes=[];discs=[];caps=[];mid=[]
rt=np.array([(-y,x) for x,y in tm])            # o'ng tomon: 90° burilgan
for k in range(16):
    y=366.5+(1184.5-366.5)/15*k;cc=np.array([767.,y]);holes.append(rt+cc);mid.append(cc)
    # yuqori tomonda tashqi yoy markazi = teshik-8 (s), t=+13.2; o'ngda: s->+y, tashqi->+x
    discs+=[cc+(13.2,-8),cc+(-13.2,8)]
dg=lambda x,y:(470+x/2.4,(y-180)/2.4)
for cx,cy in((369,518.5),(460,610),(552,704),(645,798)):
    holes.append(np.array([dg(cx+a,cy+b) for a,b in((-26,-78),(26,-28),(26,78),(-26,28))]));mid.append(np.array(dg(cx,cy)))
for p in((379,483),(467,580),(558,672),(651,763),(356,559),(446,649),(536,741),(626,836),(262,460),(690,965)): discs.append(np.array(dg(*p)))
caps+=[(dg(222,335),dg(285,388)),(dg(738,858),dg(738,925))]
holes.append(np.array([(541,61),(570,60.5),(592,85),(592,131),(568,103),(567,91)]))
holes.append(np.array([dg(*p) for p in((707,810),(760,860),(760,936),(668,1022),(667,945),(706,905))]))
mid+= [np.array(dg(262,395)),np.array(dg(728,900))]
order=[np.array((514.5,79.))]+[mid[-2]]+mid[16:20]+[mid[-1]]+mid[:16]
for k in range(4):
    for q in holes: poly(hole,rotpt(U(rnd(q,3.2)),k),255)
    pl=rotpt(U(np.array(order)),k);cv2.polylines(band,[np.int32(np.round((pl+.5)*S*16))],False,255,int(54*S),cv2.LINE_8,4)
    for d in discs:
        p=rotpt(U(d)[None],k)[0];cv2.circle(band,tuple(np.int32(np.round((p+.5)*S*16))),int(R*S*16),255,-1,cv2.LINE_8,4)
    for a,b in caps:
        p=rotpt(U(np.array([a,b])),k);cv2.line(band,*[tuple(np.int32(np.round((v+.5)*S*16))) for v in p],255,int(2*R*S),cv2.LINE_8,4)
rope=cv2.bitwise_and(band,255-hole)
# rozetka: 12x2 o'rtachadan
g=cv2.imread('rect.png',0).astype(np.float32);e=np.load('e.npy');eb=cv2.GaussianBlur(e,(0,0),1.6)
E=np.hypot(cv2.Sobel(eb,cv2.CV_32F,1,0),cv2.Sobel(eb,cv2.CV_32F,0,1));st=[]
for k in range(12):
    w=cv2.warpAffine(E,cv2.getRotationMatrix2D((c,c),30*k,1),(Z,Z));st+=[w,w[:,::-1]]
med=np.median(np.stack([s[540:1130,900:1500] for s in st]),0)
med=cv2.resize(med,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC);med=(med+med[:,::-1])/2
t=np.percentile(med,97)*.45;m=(med>t).astype(np.uint8)
m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5)));m[:100]=0
cn,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
f=np.zeros_like(m);
for q in cn:
    if cv2.contourArea(q)>2500: cv2.drawContours(f,[q],-1,255,-1)
f=cv2.erode(f,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))   # chiziq o'rtasigacha
ros=np.zeros((Z*S,Z*S),np.uint8);ros[540*S:1130*S,900*S:1500*S]=f
C=(Z*S-1)/2;yy,xx=np.mgrid[0:Z*S,0:Z*S].astype(np.float32);sec=((np.abs(np.arctan2(xx-C,C-yy))<=np.pi/12+.004)&(yy<C)).astype(np.uint8)
ros*=sec;full=np.zeros_like(ros)
for k in range(12): full=np.maximum(full,cv2.warpAffine(ros,cv2.getRotationMatrix2D((C,C),30*k,1),(Z*S,Z*S),flags=cv2.INTER_LINEAR))
cv2.circle(full,(int(C),int(C)),int(48*S),255,-1)
full=((cv2.GaussianBlur(full,(0,0),2.2)>127)*255).astype(np.uint8)
rope=((cv2.GaussianBlur(rope,(0,0),1.5)>127)*255).astype(np.uint8)
np.savez_compressed('masks.npz',rope=rope,ros=full)
im=cv2.convertScaleAbs(cv2.imread('rect.png'),alpha=1.7,beta=15)
for mm,col in((rope,(0,200,255)),(full,(80,255,80))):
    q,_=cv2.findContours(cv2.resize(mm,(Z,Z),interpolation=cv2.INTER_AREA)//128,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE);cv2.drawContours(im,q,-1,col,1)
cv2.imwrite('fit1.jpg',np.vstack([np.hstack([im[440:1040,1400:2000],im[1400:2000,1400:2000]]),np.hstack([im[1400:2000,420:1020],im[420:1020,420:1020]])]))
cv2.imwrite('mask.png',cv2.resize(np.maximum(rope,full),(1000,1000),interpolation=cv2.INTER_AREA))
