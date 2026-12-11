# Kapitel-baza: bir xil profil, har xil uzunlik. K12 (550) suratidan o'rta (bir tekis) qismi perspektivaga mos qisqartiriladi -> 450 (KPL-005), 350 (KPL-004).
# KPL-007: juft qolip (K08 kapitel + K09 baza) bitta kadrda. P07: «15×120 Nalichnik» tashqi qolipi.
import numpy as np, cv2
from PIL import Image
from mk5 import tint
def quad(a):
    cs,_=cv2.findContours((a>128).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=cv2.convexHull(max(cs,key=cv2.contourArea))
    e=0.01
    while True:
        q=cv2.approxPolyDP(c,e*cv2.arcLength(c,True),True)
        if len(q)<=4: break
        e+=0.005
    q=q.reshape(-1,2).astype(np.float32); assert len(q)==4,len(q)
    q=q[np.argsort(-q[:,1])]; near=q[:2][np.argsort(q[:2,0])]; far=q[2:][np.argsort(q[2:,0])]
    NL,NR,FR,FL=near[0],near[1],far[1],far[0]
    pts=max(cs,key=cv2.contourArea).reshape(-1,2).astype(np.float32)
    def side(A,B):          # kontur nuqtalaridan A-B tomonga yaqinlari (o'rta 15-85%) -> aniq chiziq
        d=B-A; n=np.array([-d[1],d[0]])/np.linalg.norm(d); t=((pts-A)@d)/(d@d); dist=np.abs((pts-A)@n)
        sel=pts[(t>0.15)&(t<0.85)&(dist<14)]
        vx,vy,x0,y0=cv2.fitLine(sel,cv2.DIST_HUBER,0,0.01,0.01).ravel(); return np.array([x0,y0]),np.array([vx,vy])
    def isect(p,u,a,b):
        M=np.array([u,-(b-a)]).T; t=np.linalg.solve(M,a-p); return p+t[0]*u
    pl,ul=side(NL,FL); pr,ur=side(NR,FR)
    return np.array([isect(pl,ul,NL,NR),isect(pr,ur,NL,NR),isect(pr,ur,FL,FR),isect(pl,ul,FL,FR)],np.float32)
def relen(src,dst,s,y1=0.50,y2=0.72,W=400.,L=1000.):
    im=np.asarray(Image.open(src).convert('RGBA')); h,w=im.shape[:2]; pad=400
    big=np.zeros((h+2*pad,w+2*pad,4),np.uint8); big[pad:pad+h,pad:pad+w]=im
    Q=quad(big[...,3]); R=np.array([[0,0],[W,0],[W,L],[0,L]],np.float32)
    H=cv2.getPerspectiveTransform(R,Q); Hi=np.linalg.inv(H)
    yy,xx=np.mgrid[0:big.shape[0],0:big.shape[1]].astype(np.float32)
    def ap(M,x,y):
        d=M[2,0]*x+M[2,1]*y+M[2,2]; return (M[0,0]*x+M[0,1]*y+M[0,2])/d,(M[1,0]*x+M[1,1]*y+M[1,2])/d,d
    rx,ry,d=ap(Hi,xx,yy)
    a,b=y1*L,y2*L; nb=a+(b-a)*s          # yangi o'rta qism oxiri
    sy=np.where(ry<a,ry,np.where(ry<nb,a+(ry-a)/s,ry+(b-nb)))
    px,py,d2=ap(H,rx,sy)
    ok=(d>1e-6)
    out=cv2.remap(big,np.where(ok,px,-1).astype(np.float32),np.where(ok,py,-1).astype(np.float32),cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
    o=Image.fromarray(out); o=o.crop(o.getbbox()); o.save(dst); print(dst,o.size,Q.round().tolist())

def S2s(S,m): return (S-1+m)/m
relen('cut5/K12.png','cut5/K12_450.png',S2s(450/550,0.5),0.35,0.85)
relen('cut5/K12.png','cut5/K12_350.png',S2s(350/550,0.5),0.35,0.85)
# juft: K08 + K09
def fit(p,box):
    c=Image.open(p).convert('RGBA'); c=c.crop(c.getbbox()); k=min(box/c.width,box/c.height); return c.resize((round(c.width*k),round(c.height*k)),Image.LANCZOS)
a=fit('cut5/K08.png',1080); b=fit('cut5/K09.png',1120)
C=Image.new('RGBA',(1850,1950),(0,0,0,0)); C.alpha_composite(a,(0,0)); C.alpha_composite(b,(1850-b.width,1950-b.height)); C.crop(C.getbbox()).save('cut5/KPL007.png')
# P07
im=Image.open('/home/claude/agent/egasi-2026-12-08/07.jpg').convert('RGB'); f=1562/1300; ox,oy=737,460
pts=np.array([(62,38),(243,62),(271,1170),(96,1170)],np.float32)*f+np.array([ox,oy],np.float32)
SS=4; m=np.zeros((im.height*SS,im.width*SS),np.uint8); cv2.fillConvexPoly(m,(pts*SS).astype(np.int32),255); m=cv2.resize(m,im.size,interpolation=cv2.INTER_AREA)
o=Image.fromarray(np.dstack([np.asarray(im),m])); o=o.crop(o.getbbox()); o.save('cut5/P07.png'); tint('cut5/P07.png','cut5/P07m.png')
from PIL import ImageDraw
fs=['cut5/K12.png','cut5/K12_450.png','cut5/K12_350.png','cut5/KPL007.png','cut5/P07m.png']
Sh=Image.new('RGB',(520*5,760),(70,70,70))
for k,fn in enumerate(fs):
    t=Image.open(fn).convert('RGBA'); t=t.crop(t.getbbox()); t.thumbnail((500,740)); Sh.paste(t,(k*520+10,15),t)
Sh.save('/tmp/pg/c5d.jpg',quality=88)
