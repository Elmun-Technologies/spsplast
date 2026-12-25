"""Qolip suratini kesish: kontur egri/tekis chiziqlarga moslanadi (chet silliq), rang neytral grafit, yaltirash yumshatiladi. AI yo'q."""
import numpy as np,cv2
G=lambda a,s: cv2.GaussianBlur(a,(0,0),s,borderType=cv2.BORDER_REFLECT)
# (x,y,radius) soat yo'nalishida; yon chiziqqa [bulge] = o'rtasining tashqariga chiqishi
O={'qatlamli':[(93,64,58),(624,64,58),(630,590,10),(1036,592,58),(1042,2886,62),(506,2886,58),(502,2345,8),(92,2345,58)],
'qoya':[(102,76,50),(622,82,50),(626,605,10),(1016,610,50),(1024,2870,58),(494,2872,58),(492,2330,8),(92,2330,58)],
'panel':[(460,93,50),(845,90,50),(880,556,38),(1000,556,38),(1035,88,50),(1432,86,50),(1463,553,38),(1590,553,38),(1622,86,50),(2020,86,45),(2032,2074,36),(1764,2076,25),(1732,2546,40),(1335,2548,60),(1290,2082,40),(1172,2082,40),(1142,2548,60),(735,2548,60),(697,2072,40),(580,2070,40),(552,2545,60),(145,2537,40),(155,553,45),(418,553,30)]}
BUL={('panel',9):33,('panel',21):35}
def side(gr,p,q,b,win):
    p,q=np.float64(p),np.float64(q); d=q-p; L=np.hypot(*d); d/=L; nrm=np.array([d[1],-d[0]])   # tashqariga
    n=max(int(L/6),12); t=np.linspace(.06,.94,n) if L<700 else np.linspace(.03,.97,n); base=p+np.outer(t,d*L)+np.outer(4*t*(1-t)*b,nrm)
    o=np.arange(-win,win+.5,.5); X=base[:,None]+o[None,:,None]*nrm; v=cv2.remap(gr,np.float32(X[...,0]),np.float32(X[...,1]),cv2.INTER_LINEAR)
    e=np.abs(np.gradient(G(v,1.2) if 0 else v,axis=1)); e=cv2.GaussianBlur(np.float32(e),(9,5),0)*np.exp(-(o/ (win*.8))**2)[None]; pos=o[e.argmax(1)]; w=e.max(1)
    deg=1 if L<700 else 4; m=np.ones(n,bool)
    for _ in range(6):
        c=np.polyfit(t[m],pos[m],deg,w=np.sqrt(w[m]+1e-3)); r=np.abs(np.polyval(c,t)-pos); m=r<max(1.5,np.median(r[m])*2.2)
        if m.sum()<deg+3: m=np.ones(n,bool); break
    T=np.linspace(-.05,1.05,int(L/2)); return p+np.outer(T,d*L)+np.outer(4*T*(1-T)*b+np.polyval(c,np.clip(T,0,1)),nrm),(m.mean(),c[-1])
def outline(n,win=11):
    im=cv2.imread(f'R_{n}.png'); gr=G(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32),1.2); V=O[n]; N=len(V)
    S=[side(gr,V[i][:2],V[(i+1)%N][:2],BUL.get((n,i),0),18 if (n,i) in BUL else win) for i in range(N)]; out=[]
    def isect(a,b):
        # yaqin uchlarida chiziq kesishuvi
        a0,a1=a[-max(8,len(a)//12)],a[-1]; b0,b1=b[max(8,len(b)//12)-1],b[0]; A=np.array([a1-a0,-(b1-b0)]).T; s=np.linalg.solve(A,b0-a0); return a0+(a1-a0)*s[0]
    C=[isect(S[i-1][0],S[i][0]) for i in range(N)]
    for i in range(N):
        a,b=S[i-1][0],S[i][0]; r=V[i][2]; c=C[i]; ra=np.linalg.norm(a-c,axis=1); rb=np.linalg.norm(b-c,axis=1)
        ia=[j for j in range(len(a)) if ra[j]>=r and j<len(a)*.75 or (ra[j]>=r and j<ra.argmin())]; ib=[j for j in range(len(b)) if rb[j]>=r and j>rb.argmin()]
        A,B=a[ia[-1]],b[ib[0]]; t=np.linspace(0,1,24)[:,None]; k=.8; out.append((A,B,c,ia[-1],ib[0]))
    P=[]
    for i in range(N):
        A,B,c,_,ib=out[i]; t=np.linspace(0,1,24)[:,None]; q=(1-t)**3*A+3*(1-t)**2*t*(A+(c-A)*.56)+3*(1-t)*t*t*(B+(c-B)*.56)+t**3*B; P.append(q); nxt=out[(i+1)%N][3]; P.append(S[i][0][ib:nxt])
    return im,np.vstack(P),[s[1] for s in S]
if __name__=='__main__':
    v=[]
    for n in O:
        im,p,inf=outline(n); print(n,[f'{a:.2f}/{b:+.1f}' for a,b in inf]); m=np.zeros(im.shape[:2],np.uint8); cv2.fillPoly(m,[np.int32(p*16)],255,cv2.LINE_AA,4); np.save(f'o_{n}.npy',p); cv2.imwrite(f'm_{n}.png',m)
        d=cv2.convertScaleAbs(im,alpha=1.3,beta=20); cv2.polylines(d,[np.int32(p*16)],True,(0,0,255),2,cv2.LINE_AA,4); v.append(cv2.resize(d,None,fx=1500/d.shape[0],fy=1500/d.shape[0],interpolation=cv2.INTER_AREA))
    cv2.imwrite('o.jpg',np.hstack(v))
