import cv2, numpy as np, sys, json
# usage: scene.py out.jpg panel1.png panel2.png panel3.png panel4.png  (top->bottom); prefix '!' = flip vertical, '~' = flip horizontal
out=sys.argv[1]; specs=sys.argv[2:6]
import os
SS=int(os.environ.get('SS','2')); OW,OH=1800,2540; W,H=OW*SS,OH*SS
rng=np.random.default_rng(7)
def load(s):
    fv=s.startswith('!'); s=s.lstrip('!')
    im=cv2.imread(s,cv2.IMREAD_UNCHANGED)
    if fv: im=cv2.flip(im,0)
    if im.shape[2]==3: im=np.dstack([im,np.full(im.shape[:2],255,np.uint8)])
    return im
ARKA=specs[0].startswith('^'); specs=[x.lstrip('^') for x in specs]
panels=[load(s) for s in specs]
def concrete(w,h,seed,tone=(166,172,176)):
    r=np.random.default_rng(seed)
    n=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(np.float32),(0,0),1.0)*0.03
    b=cv2.resize(cv2.GaussianBlur(r.normal(0,1,(h//10+1,w//10+1)).astype(np.float32),(0,0),4),(w,h))*0.045
    p=cv2.GaussianBlur((r.random((h,w))<0.0012).astype(np.float32),(0,0),1.2)*-1.6
    l=1+n+b+p*0.5
    t=np.clip(l[...,None]*np.array(tone,np.float32),0,255).astype(np.uint8)
    return np.dstack([t,np.full((h,w),255,np.uint8)])
# camera
cam=np.array([float(v) for v in os.environ.get('CAM','-1500,1250,-4300').split(',')]); tgt=np.array([float(v) for v in os.environ.get('TGT','1700,1000,0').split(',')])
f=(tgt-cam); f/=np.linalg.norm(f); up=np.array([0,1.,0]); r=np.cross(up,f); r/=np.linalg.norm(r); u=np.cross(f,r)
FOC=W*float(os.environ.get('FOC','0.95'))
def proj(P):
    d=np.array(P,float)-cam; x=d@r; y=d@u; z=d@f
    return np.array([W/2+FOC*x/z, H*0.50-FOC*y/z])
canvas=np.zeros((H,W,3),np.float32)
# background: sky gradient + ground
hz=proj([2300,0,60000])[1]
yy=np.arange(H)[:,None].astype(np.float32)
sky_top=np.array([233,222,206],np.float32); sky_bot=np.array([246,242,236],np.float32)  # BGR pale
t=np.clip(yy/max(hz,1),0,1)
bg=sky_top*(1-t)+sky_bot*t
g0=np.array([200,206,210],np.float32); g1=np.array([178,184,188],np.float32)
tg=np.clip((yy-hz)/(H-hz),0,1)
ground=g0*(1-tg)+g1*tg
canvas[:]=np.where(yy<hz,bg,ground)[:, :1] if False else 0
canvas[:]=np.where((yy<hz)[...,None], bg[:,None,:]*np.ones((1,W,1)), ground[:,None,:]*np.ones((1,W,1)))
def quad(tex,P3,shade=1.0):
    _quad(tex,P3,shade)
def _quad(tex,P3,shade=1.0):
    pts=np.float32([proj(p) for p in P3])
    h,w=tex.shape[:2]
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),pts)
    x0,y0=np.floor(pts.min(0)).astype(int); x1,y1=np.ceil(pts.max(0)).astype(int)
    x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,W),min(y1,H)
    if x1<=x0 or y1<=y0: return
    T=np.array([[1,0,-x0],[0,1,-y0],[0,0,1]],np.float64)@M
    wp=cv2.warpPerspective(tex,T,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
    a=wp[...,3:4].astype(np.float32)/255
    reg=canvas[y0:y1,x0:x1]
    reg[:]=reg*(1-a)+wp[...,:3].astype(np.float32)*shade*a
def shadowpoly(P3,strength,blur):
    pts=np.int32([proj(p) for p in P3])
    m=np.zeros((H,W),np.float32); cv2.fillPoly(m,[pts],1.0)
    m=cv2.GaussianBlur(m,(0,0),blur)
    canvas[:]=canvas*(1-strength*m[...,None])
# paving ground texture (brick bond 200x100)
def paving():
    tw,th=4000,4000  # covers 8000x8000mm at 2mm/px
    t=concrete(tw,th,99,(178,184,190))[...,:3].astype(np.float32)
    rr=np.random.default_rng(5)
    for j in range(0,th,50):
        cv2.line(t,(0,j),(tw,j),(146,152,158),2)
        off=0 if (j//50)%2==0 else 50
        for i in range(-off,tw,100): cv2.line(t,(i,j),(i,j+50),(146,152,158),2)
    t=cv2.GaussianBlur(t,(0,0),0.8)
    return np.dstack([np.clip(t,0,255).astype(np.uint8),np.full((th,tw),255,np.uint8)])
pv=paving()
for gx in range(-3000,13000,4000):
    for gz in range(-3450,15000,4000):
        _quad(pv[:2000,:2000],[[gx,0,gz+4000],[gx+4000,0,gz+4000],[gx+4000,0,gz],[gx,0,gz]],1.0)
# haze toward horizon
hzf=np.exp(-np.clip(yy-hz,0,None)/(H*0.10))[...,None]*0.75
canvas[:]=np.where((yy>=hz)[...,None],canvas*(1-hzf)+sky_bot*hzf,canvas)
SP=2120; PW=120; PH=2250; PD=120; NS=int(os.environ.get('NS','3'))
# ground shadow (light from front-left-top -> shadow falls behind/right; mostly contact)
shadowpoly([[-150,0,-40],[SP*NS+150,0,-40],[SP*NS+700,0,900],[-100,0,900]],0.32,18*SS)
shadowpoly([[-100,0,-120],[SP*NS+100,0,-120],[SP*NS+100,0,140],[-100,0,140]],0.35,6*SS)
order=[]
# panels for each section
for s in range(NS):
    xa=s*SP+PW/2; xb=xa+SP-PW
    for i,tex in enumerate(panels):
        yb=1500-i*500; yt=yb+(633 if (i==0 and ARKA) else 500)
        quad(tex,[[xa-20,yt,-25],[xb+20,yt,-25],[xb+20,yb,-25],[xa-20,yb,-25]],1.0)
    # panel seam shadows (subtle) between rows
    for i in range(1,4):
        yv=2000-i*500
        shadowpoly([[xa,yv+6,-26],[xb,yv+6,-26],[xb,yv-10,-26],[xa,yv-10,-26]],0.28,1.5*SS)
    # AO next to posts
    shadowpoly([[xa,2000,-26],[xa+70,2000,-26],[xa+70,0,-26],[xa,0,-26]],0.22,14*SS)
    shadowpoly([[xb-70,2000,-26],[xb,2000,-26],[xb,0,-26],[xb-70,0,-26]],0.10,14*SS)
for k in range(NS):
    xp=k*SP+PW/2
    shadowpoly([[xp,2000,-27],[xp+260,2000,-27],[xp+200,0,-27],[xp,0,-27]],0.30,10*SS)
# posts (front face, right side face visible? camera left -> left side faces visible)
for k in range(NS+1):
    xc=k*SP; x0,x1=xc-PW/2,xc+PW/2; z0,z1=-PD/2,PD/2
    tf=concrete(260,int(260*PH/PW),11+k); ts=concrete(260,int(260*PH/PD),21+k)
    quad(ts,[[x0,PH,z1],[x0,PH,z0],[x0,0,z0],[x0,0,z1]],0.80)   # left side face
    quad(tf,[[x0,PH,z0],[x1,PH,z0],[x1,0,z0],[x0,0,z0]],1.0)    # front face
    # front groove line
    g=np.zeros((400,40,4),np.uint8); g[...,:3]=(120,126,130); g[...,3]=120
    quad(g,[[xc-8,PH-80,z0-0.5],[xc+8,PH-80,z0-0.5],[xc+8,80,z0-0.5],[xc-8,80,z0-0.5]],1.0)
    # cap
    cw=90; ch=70
    tc=concrete(200,60,31+k,(178,184,188))
    quad(tc,[[xc-cw,PH+ch,z0-30],[xc+cw,PH+ch,z0-30],[xc+cw,PH,z0-30],[xc-cw,PH,z0-30]],1.02)
    quad(tc,[[xc-cw,PH+ch,z1+30],[xc-cw,PH+ch,z0-30],[xc-cw,PH,z0-30],[xc-cw,PH,z1+30]],0.82)
    tt=concrete(200,200,41+k,(190,196,200))
    quad(tt,[[xc-cw,PH+ch,z1+30],[xc+cw,PH+ch,z1+30],[xc+cw,PH+ch,z0-30],[xc-cw,PH+ch,z0-30]],1.08)
    shadowpoly([[x0,PH,z0-1],[x1,PH,z0-1],[x1,PH-60,z0-1],[x0,PH-60,z0-1]],0.25,4*SS)
res=cv2.resize(np.clip(canvas,0,255).astype(np.uint8),(OW,OH),interpolation=cv2.INTER_AREA)
# gentle vignette
yy,xx=np.mgrid[0:OH,0:OW].astype(np.float32)
v=1-0.10*(((xx-OW/2)/(OW/2))**2+((yy-OH/2)/(OH/2))**2)
res=np.clip(res*v[...,None],0,255).astype(np.uint8)
cv2.imwrite(out,res,[cv2.IMWRITE_JPEG_QUALITY,93])
