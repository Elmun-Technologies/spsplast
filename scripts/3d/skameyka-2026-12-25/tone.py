import cv2,numpy as np
DARK=('royal','panjara','usimlik')
def nb(f,m,s,ds=8):
    f=cv2.resize(f*m,None,fx=1/ds,fy=1/ds,interpolation=3);w=cv2.resize(m,None,fx=1/ds,fy=1/ds,interpolation=3)
    f=cv2.GaussianBlur(f,(0,0),s/ds)/np.maximum(cv2.GaussianBlur(w,(0,0),s/ds),1e-3);return f
for k in('royal','komfort','panjara','modern','usimlik','klassik'):
    i=cv2.imread(f'cut/{k}_rgb.png');a=cv2.imread(f'cut/{k}_a.png',0);H,W=a.shape;S=max(H,W)/4000;dk=k in DARK
    # tomchi/chang nuqtalari
    g=cv2.cvtColor(i,6);n=int(13*S)*2+1;K=cv2.getStructuringElement(2,(n,n))
    th=cv2.morphologyEx(g,cv2.MORPH_TOPHAT,K);bh=cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,K);sp=np.zeros_like(a)
    for t,q in((th,26 if dk else 14),(bh,16 if dk else 22)):
        b=(t>q).astype(np.uint8);c,l,st,_=cv2.connectedComponentsWithStats(b)
        w_,h_,ar=st[:,2],st[:,3],st[:,4];ok=(np.maximum(w_,h_)<20*S)&(ar>.35*w_*h_)&(np.maximum(w_,h_)<2.4*np.minimum(w_,h_));ok[0]=False;sp[ok[l]]=255
    sp=cv2.dilate(sp,np.ones((5,5)));i=cv2.inpaint(i,sp,4,cv2.INPAINT_TELEA)
    f=cv2.cvtColor(i.astype(np.float32)/255,cv2.COLOR_BGR2LAB);m=(a>200).astype(np.float32);L=f[...,0]
    up=lambda x:cv2.resize(x,(W,H),interpolation=cv2.INTER_LINEAR)
    big=up(nb(L,m,330*S));med=up(nb(L,m,60*S));mean=(L*m).sum()/m.sum();A,B=f[...,1],f[...,2]
    if dk:
        base=(big-mean)*.35+(med-big)*.95;d=L-med;N=27+base+d*1.18
        N=np.where(N>0,N,0);N=N+4.5*np.exp(-N/9)          # soyani ko'tarish
        A=A*.12-.1;B=B*.12-1.1
    else:
        base=(big-mean)*.25+(med-big)*1.0;d=L-med;N=88.5+base+d*1.75
        N=np.where(N>95,95+(N-95)*.45,N);bb=up(nb(B,m,45*S));ba=up(nb(A,m,45*S));B=(B-bb)*.5+7.5;A=(A-ba)*.5+.2
    o=cv2.cvtColor(np.dstack([np.clip(N,0,100),A,B]).astype(np.float32),cv2.COLOR_LAB2BGR);o=(np.clip(o,0,1)*255+.5).astype(np.uint8)
    b=cv2.GaussianBlur(o,(0,0),1.4*S+.6);o=cv2.addWeighted(o,1.45,b,-.45,0);cv2.imwrite(f'cut/{k}_t.png',np.dstack([o,a]));print(k,int((sp>0).sum()))
def studio(k,W,H,mar=.06):
    r=cv2.imread(f'cut/{k}_t.png',-1);dk=k in DARK
    y,x=np.mgrid[0:H,0:W].astype(np.float32);d=np.hypot((x-W*.5)/W,(y-H*.42)/H);c0,c1=((236,240,242),(196,203,208)) if dk else ((82,78,77),(34,31,31))
    t=np.clip(d/.75,0,1)[...,None]**1.5;bg=np.array(c0,np.float32)*(1-t)+np.array(c1,np.float32)*t
    s=min(W*(1-2*mar)/r.shape[1],H*(1-2*mar)/r.shape[0]);r=cv2.resize(r,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else 2);h,w=r.shape[:2];X,Y=(W-w)//2,(H-h)//2
    al=np.zeros((H,W),np.float32);al[Y:Y+h,X:X+w]=r[...,3]/255.;q=np.zeros((H,W,3),np.float32);q[Y:Y+h,X:X+w]=r[...,:3]
    sh=lambda dx,dy,sg:cv2.GaussianBlur(cv2.warpAffine(al,np.float32([[1,0,dx],[0,1,dy]]),(W,H)),(0,0),sg)
    o1,o2=(.30,.26) if dk else (.5,.38);bg*=(1-o1*sh(W*.008,H*.022,W*.02))[...,None];bg*=(1-o2*sh(W*.002,H*.005,W*.004))[...,None]
    rng=np.random.default_rng(2);bg+=rng.normal(0,.8,(H,W,1));return np.clip(bg*(1-al[...,None])+q*al[...,None]+.5,0,255).astype(np.uint8)
if __name__=='__main__':
    v=[studio(k,700,656) for k in('klassik','usimlik','panjara','royal','komfort','modern')];cv2.imwrite('ST.jpg',np.vstack([np.hstack(v[:3]),np.hstack(v[3:])]))
