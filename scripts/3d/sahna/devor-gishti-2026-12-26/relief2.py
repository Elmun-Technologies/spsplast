import numpy as np,cv2
from relief import *
W1=[[(115,25),(95,60),(92,110),(97,170),(105,195)],[(125,210),(130,245),(105,285),(93,312)],[(318,232),(295,268),(278,305),(290,370),(305,415),(328,455)],[(410,20),(395,80),(400,130),(412,170),(412,210),(398,255)],[(205,475),(200,530),(198,560),(208,610),(200,665)],[(358,510),(355,560),(362,610),(358,650),(350,685)],[(120,690),(118,770),(110,850),(108,930)],[(305,835),(330,890),(345,940),(355,980),(345,1030),(315,1055)],[(110,1035),(103,1080),(85,1120),(80,1200),(82,1290),(95,1350),(115,1375)],[(240,1110),(245,1180)],[(405,1240),(405,1300),(402,1400)]]
W2=[[(42,10),(45,80),(45,130),(45,185)],[(345,0),(348,60)],[(380,95),(380,180),(375,270),(355,340),(340,395)],[(120,370),(90,410),(95,460),(110,510),(125,555),(145,600)],[(345,490),(345,560),(335,630),(328,700),(322,740)],[(95,770),(90,850),(92,930)],[(255,800),(255,870),(252,980)],[(125,990),(150,1030),(165,1090),(170,1140),(150,1185)],[(365,1150),(340,1190),(330,1230)],[(345,1240),(358,1290),(360,1350),(350,1410)],[(60,1200),(45,1240),(48,1300),(58,1350),(50,1395)]]
def groove(shape,L,seed):
    """chuqurcha niqobi: eni 2.4 mm, ikki uchi ingichkalashadi, cheti notekis"""
    from scipy.interpolate import splprep,splev
    rng=np.random.default_rng(seed); d=np.zeros(shape,np.float32)
    for l in L:
        p=np.float64(l); k=min(3,len(p)-1); t,_=splprep(p.T,s=0,k=k); x,y=splev(np.linspace(0,1,200),t); u=np.linspace(0,1,200)
        j=np.cumsum(rng.normal(size=200))*.25; j-=np.linspace(j[0],j[-1],200); x=x+j
        r=8.5*np.minimum(1,np.minimum(u,1-u)*6+.35)*(1+.18*np.sin(u*17+rng.random()*6))
        m=np.zeros(shape,np.float32); [cv2.circle(m,(int(a*8),int(b*8)),int(max(c,2)*8),float(1),-1,cv2.LINE_AA,3) for a,b,c in zip(x,y,r)]
        d=np.maximum(d,m)
    return G(d,2.6)
def one(z,L,k,q,l,sm,top=62,bot=22,sd=20):
    """bitta katak: soya tushgan chetlar olib tashlanib, ichki qismi aks bilan to'ldiriladi"""
    g,v=cell(k,z[k],q,L); ys=np.where(v[:,20:-20].min(1)>0)[0]; Hh=g.shape[0]
    y0=max(ys[0]+4,top); y1=min(ys[-1]-4,Hh-bot); f=flat(G(g[y0:y1,sd:-sd],sm),70); h=sfs(1.9*np.tanh(f/1.9),*l); h/=h.std()
    pad=(y0,Hh-y1); w=np.zeros(Hh,np.float32); w[y0:y1]=1; n=y1-y0
    h=np.pad(h,((min(pad[0],n-1),min(pad[1],n-1)),(sd,sd)),mode='reflect')
    if h.shape[0]<Hh: h=np.pad(h,((pad[0]-min(pad[0],n-1),pad[1]-min(pad[1],n-1)),(0,0)),mode='edge')
    return h,(y0,y1)
def shade(h,px=7.4):
    gy,gx=np.gradient(h*px); return np.uint8(255*np.clip(.62-(-gx*.45-gy*.9)*.55/np.sqrt(1+gx**2+gy**2),0,1))
if __name__=='__main__':
    LA=(np.cos(np.radians(75)),np.sin(np.radians(75))); LC=(.35,.94)
    for n,(a,c),sm in (('qatlamli','AC',1.6),('qoya','BD',1.8)):
        z=np.load(f'L_{n}.npz');L=z['L'];o={}
        ll,_=one(z,L,c,'LL',LC,sm); ru,_=one(z,L,c,'RU',LC,sm); ul,r1=one(z,L,c,'UL',LC,sm); lr,r2=one(z,L,c,'LR',LC,sm)
        ncc=lambda p,q: np.corrcoef(G(p,4).ravel(),G(q,4).ravel())[0,1]
        print(n,'LL~RU',ncc(ll[80:-60,30:-30],ru[80:-60,30:-30]),'UL~LR',ncc(ul[r1[0]:r2[1],30:-30],lr[r1[0]:r2[1],30:-30]),r1,r2)
        y=np.arange(ul.shape[0],dtype=np.float32); m=np.clip((y-r1[0]-40)/(r2[1]-r1[0]-80),0,1)[:,None]; m=m*m*(3-2*m)
        t1=(lr*(1-m)+ul*m)/np.sqrt((1-m)**2+m**2+2*m*(1-m)*.6)
        if n=='qatlamli': S_=[(ll,W1),(t1,W2),(ru,[[(x-8,y) for x,y in l] for l in W1])]
        else: S_=[(ll,None),(t1,None),(ru,None)]+[(one(z,L,a,q,LA,sm)[0],None) for q in('UL','LR')]
        for t,(h,W) in enumerate(S_):
            if W: g=groove(h.shape,W,t); h=G(h,1.4); b=G(h,8); h=.6*h/h.std()+.7*b/b.std(); h=2.2*np.tanh(h/2.2)*.34*(1-.75*g)+1.7*g
            else:
                A=lambda x,sx,sy:(lambda q:q/q.std())(cv2.GaussianBlur(x,(0,0),sigmaX=sx,sigmaY=sy,borderType=cv2.BORDER_REFLECT)); h=.95*A(h,10,40)+.62*A(h,4.2,17)+.28*A(h,1.8,6); h=h/h.std(); h=np.where(h>0,1.9*np.tanh(h/1.9),2.9*np.tanh(h/2.9))*1.05
            o[f't{t}']=np.rot90(-h[:,::-1]).astype(np.float32)
        np.savez(f'H_{n}.npz',**o); cv2.imwrite(f's_{n}.jpg',np.vstack([shade(h) for h in o.values()]))
