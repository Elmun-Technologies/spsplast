import cv2,numpy as np
PAD=40
def spl(p,closed=False):  # Catmull-Rom
    p=np.array(p,float);o=[]
    for i in range(len(p)-1):
        a,b,c,d=p[max(i-1,0)],p[i],p[i+1],p[min(i+2,len(p)-1)]
        for t in np.linspace(0,1,12,endpoint=False): o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    o.append(p[-1]);return np.array(o)
CFG={
'royal':dict(add=[[(55,650),(33,668),(27,695),(33,720),(55,741),(85,748),(112,743),(130,727),(142,706),(170,675),(205,632),(120,630)]],
  ext=[(594,212),(600,218),(612,235),(619,258),(618,282),(611,303),(600,318),(594,322)],hide=[(600,150),(660,150),(660,400),(600,400)]),
'komfort':dict(ext=[(590,570),(600,606),(607,640),(611,680),(612,715),(609,745),(600,765),(583,776),(570,740)],hide=[(600,560),(660,560),(660,800),(572,800),(580,768),(585.6,745),(585.2,718),(584.5,707),(597,686)],cut=[[(95,160),(112,160),(112,196),(95,196)]]),
'panjara':dict(ext=[(585,115),(592,130),(600,153),(602,180),(595,205),(580,223),(570,230)],hide=[(588,128),(660,100),(660,280),(576,226),(571,200),(574,175),(580,150)]),
'modern':{}, 'usimlik':{}, 'klassik':{}}
for k,c in CFG.items():
    i=cv2.imread(f'cut/{k}_src.png');s=max(i.shape[:2])/900;h,w=i.shape[:2]
    m=cv2.imread(f'cut/{k}_isnet-general-use.png',0);P=int(PAD*s)
    i=cv2.copyMakeBorder(i,0,0,0,P,cv2.BORDER_REPLICATE);m=cv2.copyMakeBorder(m,0,0,0,P,cv2.BORDER_CONSTANT)
    b=((m>127)*255).astype(np.uint8);U=lambda p:np.int32(np.array(p)*s)
    if k in('klassik','usimlik'):
        q=cv2.GaussianBlur(i,(0,0),4).astype(int);wood=(q[...,2]-q[...,0]>45);b[wood]=0
    if k=='royal':
        q=cv2.GaussianBlur(i,(0,0),3).astype(int);z=np.zeros_like(b);cv2.fillPoly(z,[U(c['add'][0])],255);b=np.maximum(b,z)
    for p in c.get('cut',[]): cv2.fillPoly(b,[U(p)],0)
    if 'hide' in c:
        z=np.zeros_like(b);cv2.fillPoly(z,[U(c['hide'])],255);e=np.zeros_like(b)
        cen=np.array(c['ext']).mean(0);cv2.fillPoly(e,[U(spl(c['ext']))],255);b[z>0]=0;b=np.maximum(b,e)
        H=cv2.bitwise_and(z,e);H=cv2.dilate(H,np.ones((9,9)))
        # yashiringan gardish: past chastotali to'ldirish + o'sha gardishning mayda donasi
        sm=.12;j=cv2.resize(i,None,fx=sm,fy=sm,interpolation=3);hh=cv2.resize(H,j.shape[1::-1],interpolation=1);hh=((hh>0)*255).astype(np.uint8)
        # fon piksellari ta'sir qilmasin
        ob=cv2.resize(b,j.shape[1::-1],interpolation=1);out=((ob==0)*255).astype(np.uint8);bad=cv2.dilate(np.maximum(hh,out),np.ones((3,3)))
        f=cv2.inpaint(j,bad,6,cv2.INPAINT_TELEA);f=cv2.GaussianBlur(f,(0,0),5);f=cv2.resize(f,i.shape[1::-1],interpolation=cv2.INTER_CUBIC).astype(np.float32)
        rng=np.random.default_rng(1);n=cv2.GaussianBlur(rng.normal(0,3,(*i.shape[:2],1)).astype(np.float32),(0,0),1.2)[...,None]*1.6
        a=cv2.GaussianBlur(H,(0,0),9).astype(np.float32)[...,None]/255;a[H>0]=1 if False else np.maximum(a[H>0],.98)
        i=np.clip(i*(1-a)+(f+n)*a,0,255).astype(np.uint8)
    n,l,st,_=cv2.connectedComponentsWithStats(b);b=((l==1+np.argmax(st[1:,4]))*255).astype(np.uint8)
    ii=cv2.bitwise_not(b);n,l,st,_=cv2.connectedComponentsWithStats(ii)  # teshiklar
    for t in range(1,n):
        if st[t,4]<.02*b.size and st[t,0]>0 and st[t,1]>0: b[l==t]=255
    r=int(9*s/6.67)*2+1;K=cv2.getStructuringElement(2,(r,r));b=cv2.morphologyEx(cv2.morphologyEx(b,cv2.MORPH_OPEN,K),cv2.MORPH_CLOSE,K)
    # kontur silliq, 2 px ichkariga
    g=cv2.GaussianBlur(b,(0,0),2.2*s);b=((g>140)*255).astype(np.uint8);a=cv2.GaussianBlur(cv2.erode(b,np.ones((3,3))),(0,0),1.3)
    x,y,ww,hh=cv2.boundingRect(b);p=30;x0,y0=max(0,x-p),max(0,y-p);x1,y1=min(i.shape[1],x+ww+p),min(i.shape[0],y+hh+p)
    cv2.imwrite(f'cut/{k}_rgb.png',i[y0:y1,x0:x1]);cv2.imwrite(f'cut/{k}_a.png',a[y0:y1,x0:x1]);print(k,x1-x0,y1-y0)
