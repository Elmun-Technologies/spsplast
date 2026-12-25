import cv2,numpy as np,sys
R=.7071
# kadr, x0, x1, y0 (asl kadrda); wb namunasi — oppoq beton (yakuniy kesimda, 0..1); pol ko'pburchagi; belgilar
C={
'modern':dict(n='092',x=(.045,.985),y=.115,wb=(.085,.12,.10,.2),fl=[(0,.69),(.12,.60),(.3,.62),(1,.52),(1,1),(0,1)]),
'usimlik':dict(n='098',x=(.05,.975),y=.135,wb=(.60,.56,.66,.60),ex=1.15,fl=[(0,.42),(.35,.52),(.95,.56),(1,.6),(1,1),(0,1)]),
'royal':dict(n='112',x=(0,1),y=.0571,wb=(.22,.52,.30,.56),fl=[(0,.63),(.12,.55),(.6,.47),(1,.17),(1,1),(0,1)]),
'komfort':dict(st=.3,lm=165,n='116',x=(0,1),y=.05,wb=(.35,.50,.38,.53),fl=[(0,.70),(.2,.62),(.6,.60),(1,.60),(1,1),(0,1)]),
'klassik':dict(n='125',x=(.08,1),y=.13,wb=(.33,.47,.42,.51),fl=[(0,.70),(.3,.6),(1,.45),(1,1),(0,1)]),
}
lin=lambda f:np.where(f<=.04045,f/12.92,((f+.055)/1.055)**2.4).astype(np.float32)
def enc(f): f=np.clip(f,0,None);return np.where(f<=.0031308,f*12.92,1.055*np.power(f,1/2.4)-.055).astype(np.float32)
def ncb(f,m,s,ds):
    a=cv2.resize(f*m[...,None],None,fx=1/ds,fy=1/ds,interpolation=3);w=cv2.resize(m,None,fx=1/ds,fy=1/ds,interpolation=3)
    r=cv2.GaussianBlur(a,(0,0),s/ds)/np.maximum(cv2.GaussianBlur(w,(0,0),s/ds),1e-3)[...,None];return cv2.resize(r,m.shape[::-1],interpolation=1)
def clone(i,poly,dx,dy,fe=14):
    H,W=i.shape[:2];m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[np.int32([(x*W,y*H) for x,y in poly])],255)
    s=cv2.warpAffine(i,np.float32([[1,0,-dx*W],[0,1,-dy*H]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    a=cv2.GaussianBlur(cv2.dilate(m,np.ones((fe,fe))),(0,0),fe/2.2).astype(np.float32)[...,None]/255
    mm=cv2.dilate(m,np.ones((61,61)))-cv2.dilate(m,np.ones((15,15)));k=mm>0
    return i,s,a,k
def run(k,W=2400):
    c=C[k];i=cv2.imread(f'dsc/{c["n"]}.jpg');h,w=i.shape[:2];X0,X1=int(c['x'][0]*w),int(c['x'][1]*w);cw=X1-X0;ch=int(cw/R);Y0=min(int(c['y']*h),h-ch);assert Y0>=0
    i=cv2.resize(i[Y0:Y0+ch,X0:X1],(W,int(round(W/R))),interpolation=cv2.INTER_AREA if cw>W else 2);H=i.shape[0]
    f=lin(i.astype(np.float32)/255);x0,y0,x1,y1=c['wb'];q=np.median(f[int(y0*H):int(y1*H),int(x0*W):int(x1*W)].reshape(-1,3),0);t=np.array([.985,1.,1.012])
    g=t*q[1]/q;g=1+(g-1)*.8;f*=g.astype(np.float32);e=np.clip(.80/(q[1]),1.,c.get('ex',1.45));f*=e;print(k,'wb',g.round(3),'exp',round(float(e),2),'namuna',(q*255).round())
    f=np.where(f>.75,.75+.25*(1-np.exp(-(f-.75)/.25)),f);s=enc(f)*255
    # pol: dog'lar
    m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[np.int32([(a*W,b*H) for a,b in c['fl']])],1)
    b=cv2.GaussianBlur(s,(0,0),4);L=b.mean(2);ch_=b.max(2)-b.min(2);fl=((m>0)&(L<c.get('lm',165))&(L>45)&(ch_<34)).astype(np.uint8)
    fl=cv2.morphologyEx(fl,cv2.MORPH_CLOSE,np.ones((25,25)));fl=cv2.morphologyEx(fl,cv2.MORPH_OPEN,np.ones((41,41)))
    d=cv2.distanceTransform(cv2.copyMakeBorder(fl,1,1,1,1,cv2.BORDER_REPLICATE),cv2.DIST_L2,5)[1:-1,1:-1];d=cv2.GaussianBlur(d,(0,0),6)
    A=np.clip((d-40)/160,0,1)[...,None];mf=fl.astype(np.float32)
    for _ in range(2): s=s-(ncb(s,mf,9,3)-ncb(s,mf,260,16))*A*c.get('st',.9)
    s=np.clip(s,0,255)
    return s.astype(np.float32),fl
FIX={}
P=lambda p,W,H:np.int32([(x*W,y*H) for x,y in p])
def mask(H,W,p,fe=5):
    m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[P(p,W,H)],255);return m
def shift(s,p,dx,dy,fe=5):
    H,W=s.shape[:2];m=mask(H,W,p);q=cv2.warpAffine(s,np.float32([[1,0,-dx*W],[0,1,-dy*H]]),(W,H),borderMode=cv2.BORDER_REFLECT);a=cv2.GaussianBlur(m,(0,0),fe).astype(np.float32)[...,None]/255;return s*(1-a)+q*a
def floorfill(s,m,box,fe=6):
    H,W=s.shape[:2];y0,x0=int(box[1]*H),int(box[0]*W);src=s[y0:y0+420,x0:x0+420];hp=src-cv2.GaussianBlur(src,(0,0),14);hp=np.clip(hp,-26,26)
    T=np.vstack([np.hstack([hp,hp[:,::-1]]),np.hstack([hp[::-1],hp[::-1,::-1]])]);T=np.tile(T,(H//T.shape[0]+1,W//T.shape[1]+1,1))[:H,:W]
    j=np.clip(cv2.resize(s,None,fx=.125,fy=.125,interpolation=3),0,255).astype(np.uint8);u=cv2.resize(m,j.shape[1::-1],interpolation=3)
    p=cv2.inpaint(j,(cv2.dilate(u,np.ones((5,5)))>20).astype(np.uint8),8,cv2.INPAINT_TELEA);p=cv2.resize(cv2.GaussianBlur(p,(0,0),2),(W,H),interpolation=1).astype(np.float32)
    a=cv2.GaussianBlur(m,(0,0),fe).astype(np.float32)[...,None]/255;return s*(1-a)+(p+T)*a
CLEAN={'modern':(.55,.88),'usimlik':(.45,.86),'royal':(.35,.88),'komfort':(.45,.86),'klassik':(.3,.86)}
def specks(s,fl,box):
    d=cv2.distanceTransform(cv2.copyMakeBorder(fl,1,1,1,1,cv2.BORDER_REPLICATE),cv2.DIST_L2,5)[1:-1,1:-1]
    L=np.clip(s.mean(2),0,255).astype(np.uint8);D=cv2.GaussianBlur(L,(0,0),2).astype(np.float32)-cv2.resize(cv2.medianBlur(cv2.resize(L,None,fx=.25,fy=.25),31),L.shape[::-1]).astype(np.float32)
    m=((np.abs(D)>9)&(d>75)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9)));n_,l_,st,_=cv2.connectedComponentsWithStats(m);ok=np.maximum(st[:,2],st[:,3])<150;ok[0]=False;m=(ok[l_]*255).astype(np.uint8);m=cv2.dilate(m,cv2.getStructuringElement(2,(23,23)));return floorfill(s,m,box,5),(m>0).mean()
def save(k):
    s,fl=run(k);H,W=s.shape[:2]
    if k=='komfort':
        for ln in ([(.545,.7195),(.562,.7252),(.76,.7915),(.975,.8635)],[(.462,.688),(.49,.702)]):
            m=np.zeros((H,W),np.uint8);cv2.polylines(m,[P(ln,W,H)],False,255,34);s=floorfill(s,m,CLEAN[k],5)
    if k=='royal':
        s=floorfill(s,cv2.dilate(mask(H,W,[(.058,.600),(.085,.590),(.113,.594),(.112,.612),(.09,.622),(.07,.613)]),np.ones((9,9))),CLEAN[k],4)
        s=shift(s,[(.128,.535),(.148,.530),(.150,.625),(.140,.618),(.128,.59)],-.026,.0105,4)
        s=shift(s,[(.146,.530),(.1565,.530),(.1595,.548),(.1625,.565),(.1645,.585),(.1635,.603),(.1595,.620),(.146,.626)],-.022,.009,2)
    if k=='royal':
        s=shift(s,[(.79,.507),(.865,.500),(.95,.52),(.96,.60),(.87,.61),(.775,.545)],-.16,.11,13)
    s,r=specks(s,fl,CLEAN[k]);print(k,'nuqtalar',round(r,3))
    b=cv2.GaussianBlur(s,(0,0),1.1);s=s+(s-b)*.45;o=np.clip(s+.5,0,255).astype(np.uint8);cv2.imwrite(f'cut/{k}_sc.png',o);return o
if __name__=='__main__':
    r=[]
    for k in C: v=cv2.resize(save(k),(560,792),interpolation=3);r.append(v)
    cv2.imwrite('SC1.jpg',np.hstack(r))
