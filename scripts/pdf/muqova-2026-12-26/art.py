import json,base64,sys,math,io,numpy as np,cv2,potrace
from PIL import Image
from playwright.sync_api import sync_playwright
RP='/home/claude/spsplast/'; C27=RP+'public/catalog/2027/'
K=8; W,H=2376,1680   # 297x210 mm, 8 px/mm
f64=lambda p:base64.b64encode(open(p,'rb').read()).decode()
FONT=''.join(f"@font-face{{font-family:Onest;src:url(data:font/woff2;base64,{f64(RP+'public/fonts/onest-%s-wght-normal.woff2'%s)}) format('woff2');font-weight:100 900;unicode-range:{r}}}" for s,r in(('cyrillic','U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116'),('latin','U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD')))
INK,RED,CREAM,CEM='#17181b','#d8242b','#ece5d8','#a9aaa7'
# toza geometrik belgi (logo-ink.webp bo'yicha o'lchangan, 1400 birlik)
SP="M162 30H540L470 125H175.5A26.5 26.5 0 0 0 175.5 178H743.5A26.5 26.5 0 0 0 743.5 125H528L600 30H759.5A121.5 121.5 0 0 1 759.5 273H552L546 283L545 303A122 122 0 0 1 423 425H28L107 326H405A25.5 25.5 0 0 0 405 275H162A122.5 122.5 0 0 1 162 30Z"
S2="M966 30H1346L1275 125H983.5A26.5 26.5 0 0 0 983.5 178H1231A123.5 123.5 0 0 1 1231 425H540C567 396 588 366 598 326H1218A25.5 25.5 0 0 0 1218 275H966C937 272 916 258 907 236C926 205 936 180 936 150C936 118 925 88 903 63C914 46 934 33 966 30Z"
L=json.load(open('logo.json')); k0=1400/L['size'][0]
TXT=f'<g transform="scale({k0})"><path d="{L["text"]}" fill-rule="evenodd"/></g>'
def logo(w,c1,c2,full=True,st=''):
    h=(850 if full else 398); return f'<svg viewBox="26 28 1346 {h-28 if full else 398}" style="width:{w}px;{st}"><path d="{SP}" fill="{c1}"/><path d="{S2}" fill="{c2}"/>{"<g fill=%r>%s</g>"%(c1,TXT) if full else ""}</svg>'
def uri(p,w=None,q=92,crop=None,alpha=False):
    im=Image.open(p); im=im.convert('RGBA' if alpha else 'RGB')
    if crop: im=im.crop(crop)
    if w and im.width>w: im=im.resize((w,round(im.height*w/im.width)),3)
    b=io.BytesIO(); im.save(b,'WEBP' if alpha else 'JPEG',quality=q); return f"data:image/{'webp' if alpha else 'jpeg'};base64,"+base64.b64encode(b.getvalue()).decode()
T={1:('Формы для<br>тротуарной<br>плитки','Полипропиленовые формы','Bruschatka'),2:('Fasad<br>qoliplari','Dekor, karniz, pilyastra, termopanel va gʻisht','Fasad'),3:('Готовые<br>фасадные<br>элементы','Термопанели, декор, карнизы, пилястры','Фасад'),4:('Формы для<br>еврозаборов<br>и скамеек','Полипропиленовые формы','Забор')}
page=lambda bg,body,css='':f"<!doctype html><meta charset=utf-8><style>{FONT}*{{box-sizing:border-box;margin:0}}body{{width:{W}px;height:{H}px;overflow:hidden;background:{bg};font-family:Onest;position:relative;-webkit-font-smoothing:antialiased}}.a{{position:absolute}}{css}</style>{body}"
# ---------- A) RELYEF: faqat matn qatlami (shaffof), 101 mm tekis chap tasma
def A(i):
    ink={1:'#fff',2:'#fff',3:INK,4:INK}[i]; ac={1:'#ff4a50',2:'#fff',3:RED,4:'#fff'}[i]; X=80
    return page('transparent',f'''<div class=a style="left:{X}px;top:{X+4}px">{logo(300,ink,ac)}</div>
<div class=a style="left:{X}px;bottom:{X+92}px;color:{ink};font-weight:600;font-size:{92 if i!=2 else 118}px;line-height:1.02;letter-spacing:-.035em">{T[i][0]}</div>
<div class=a style="left:{X}px;bottom:{X}px;color:{ink};font-weight:500;font-size:34px;letter-spacing:-.005em">spsplast.uz</div>''')
# ---------- B) BITTA SPS: to'rt muqova yonma-yon = belgi
SC=4560/1326; BX=(2*W-4560)/2-28*SC; BY=H-227.5*SC
SCN={1:(C27+'trotuar-71-mumtoz-scene.webp',None),2:(RP+'public/3d/fsd-010/r_04.jpg',None),3:(RP+'public/3d/pl-009/r_04.jpg',None),4:(C27+'skameyka-skameyka-royal-scene.webp',None)}
BB={1:INK,2:CREAM,3:CEM,4:RED}
def B(i):
    ox=0 if i in(1,3) else W; oy=0 if i in(1,2) else H; top=i in(1,2); fg={1:'#fff',2:INK,3:INK,4:'#fff'}[i]
    tr=f'translate({BX-ox},{BY-oy}) scale({SC})'; al='left:112px;text-align:left' if i in(1,3) else 'right:112px;text-align:right'
    p=SCN[i]; im=uri(p[0],2600,90,p[1]); y=0 if not top else H-760
    return page(BB[i],f'''<svg class=a width={W} height={H} style="left:0;top:0"><defs><clipPath id=c><path transform="{tr}" d="{SP}"/><path transform="{tr}" d="{S2}"/></clipPath></defs>
<g clip-path="url(#c)"><image href="{im}" x="0" y="{y}" width="{W}" height="760" preserveAspectRatio="xMidYMid slice"/></g></svg>
<div class=a style="{al};{'top:104px' if top else 'bottom:180px'};color:{fg};font-weight:600;font-size:150px;line-height:1;letter-spacing:-.04em">{T[i][0]}</div>
<div class=a style="{al};{'top:%dpx'%(104+150*(T[i][0].count('<br>')+1)+36) if top else 'bottom:104px'};color:{fg};font-weight:500;font-size:40px">spsplast.uz</div>
<div class=a style="{'right' if i in(1,3) else 'left'}:112px;{'top:112px' if top else 'bottom:112px'}">{logo(230,fg,{1:RED,2:RED,3:RED,4:'#fff'}[i])}</div>''')
# ---------- C) BUYUM: rang + ulkan so'z + ulkan buyum
CC={1:('ПЛИТКА',CEM,INK,C27+'trotuar-71-mumtoz-mold-a.webp',(1170,230,1200),0,INK,520),2:('FASAD',RED,'#fff',C27+'fasad_dekor-fsd-010-100x50-dekor-2-qolip.webp',(560,40,1680),0,'#fff',690),3:('ФАСАД',INK,CREAM,'deraza.png',(1130,70,1070),0,'#fff',660),4:('ЗАБОР',CREAM,RED,C27+'skameyka-skameyka-royal-mold-a.webp',(930,90,1480),0,INK,640)}
def Cc(i):
    w,bg,fc,p,(x,y,s),r,ink,fs=CC[i]; im=uri(p,None,95,alpha=True); ac='#fff' if i==2 else RED
    return page(bg,f'''<div class=a style="left:-14px;top:50%;transform:translateY(-56%);color:{fc};font-weight:800;font-size:{fs}px;line-height:.8;letter-spacing:-.065em;white-space:nowrap">{w}</div>
<img class=a src="{im}" style="left:{x}px;top:{y}px;width:{s}px;transform:rotate({r}deg);filter:drop-shadow(0 46px 44px rgba(0,0,0,.42)) drop-shadow(0 8px 10px rgba(0,0,0,.35))">
<div class=a style="left:88px;top:88px">{logo(270,ink,ac)}</div>
<div class=a style="left:88px;bottom:88px;color:{ink};font-weight:600;font-size:64px;line-height:1.08;letter-spacing:-.025em">{T[i][0]}</div>''')
# ---------- D) 1:1: haqiqiy o'lchamdagi chizma + muqova cheti — chizg'ich
def ruler(c):
    s=''; 
    for m in range(0,298):
        l=56 if m%10==0 else 40 if m%5==0 else 24; s+=f'M{m*K} {H}v-{l}'
    for m in range(0,211):
        l=56 if m%10==0 else 40 if m%5==0 else 24; s+=f'M{W} {H-m*K}h-{l}'
    t=''.join(f'<text x="{c_*80+10}" y="{H-66}">{c_}</text>' for c_ in range(1,29))+''.join(f'<text x="{W-66}" y="{H-c_*80-10}" text-anchor="end">{c_}</text>' for c_ in range(2,21))
    return f'<path d="{s}" stroke="{c}" stroke-width="2.6" fill="none"/><g fill="{c}" font-family="Onest" font-size="25" font-weight="500">{t}</g>'
def star():
    o='';R=160*K; cx,cy=1560,900
    for a in range(6):
        for q in(1,.80,.60,.40):
            v=[]; t=math.radians(60*a-90); u1,u2=t-math.pi/6,t+math.pi/6; s=R/math.sqrt(3); P=[(0,0),(s*math.cos(u1),s*math.sin(u1)),(R*math.cos(t),R*math.sin(t)),(s*math.cos(u2),s*math.sin(u2))]; g=(R/2*math.cos(t),R/2*math.sin(t))
            q_=q*.965; o+='M'+'L'.join(f'{cx+g[0]+(x-g[0])*q_:.1f} {cy+g[1]+(y-g[1])*q_:.1f}' for x,y in P)+'Z'
    return o
def petals():
    o='';dx,dy=240*K,200*K; c=(1480,860); pts=[(c[0]+(i+(j%2)*.5)*dx,c[1]+j*dy) for j in(-1,0,1) for i in(-2,-1,0,1,2)]
    for a in range(len(pts)):
        for b in range(a):
            p,q=pts[a],pts[b]; d=math.dist(p,q)
            if 1<d<250*K:
                for r in(.96,1.5,3.2): o+=f'M{p[0]:.0f} {p[1]:.0f}A{d*r:.0f} {d*r:.0f} 0 0 0 {q[0]:.0f} {q[1]:.0f}A{d*r:.0f} {d*r:.0f} 0 0 0 {p[0]:.0f} {p[1]:.0f}Z'
                o+=f'M{p[0]:.0f} {p[1]:.0f}L{q[0]:.0f} {q[1]:.0f}'
    return o
def profil():
    p=json.load(open(RP+'scripts/3d/sahna/karniz-2026-12-07/profil.json'))['KRN-010']; pt=np.array(p['pts'],float); print('KRN-010',p['W'],p['D']); x0,y0=1010,1540-int(p['W']*K) if p['W']*K<1500 else 40
    P=[(x0+d*K,1580-y*K*(1500/(p['W']*K) if p['W']*K>1500 else 1)) for y,d in pt]; o='M'+f'{x0} {P[0][1]:.1f}'+''.join(f'L{x:.1f} {y:.1f}' for x,y in P)+f'L{x0} {P[-1][1]:.1f}Z'
    ex=''.join(f'M{x:.1f} {y:.1f}L{W} {y-(W-x)*.10:.1f}' for x,y in P); return o,ex
def bench(ox=265,oy=400):
    im=Image.open(C27+'skameyka-s02-skameyka-oyogi-2-qolip.webp').convert('RGBA'); a=(np.array(im)[...,3]>127); ys,xs=np.where(a); mm=800/(ys.max()-ys.min()); q=2.; s=mm*q
    A=cv2.warpAffine(a.astype(np.uint8)*255,np.float32([[s,0,-xs.min()*s+60],[0,s,-ys.min()*s+60]]),(int(1350*s)+120,int(1320*s)+120)); A=(cv2.GaussianBlur(A,(0,0),7)>127).astype(np.uint8); D=cv2.GaussianBlur(cv2.distanceTransform(A,cv2.DIST_L2,5),(0,0),5)/q; o=''
    for t in(3,38,43,56,62,74,86,98,110):
        for c in cv2.findContours((D>t).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0]:
            p=c[:,0].astype(float); n=len(p)
            if n<200: continue
            k=cv2.getGaussianKernel(121,20)[:,0]; p=np.stack([np.convolve(np.r_[p[-60:,j],p[:,j],p[:60,j]],k,'valid') for j in(0,1)],1)[::6]; p=(p-60)/q; o+='M'+'L'.join(f'{(x-ox)*K:.1f} {(y-oy)*K:.1f}' for x,y in p)+'Z'
    return o
DB={1:(INK,'#fff'),2:(RED,'#fff'),3:(CREAM,INK),4:(CEM,INK)}
DT={1:'Юлдуз, 320×320 мм',2:'Guldor dekor, 1200×400 mm',3:'Карниз, 200×1200 мм',4:'Скамейка «Классик», 760×800 мм'}
def Dd(i):
    bg,c=DB[i]; sw=4.2; ac=RED if i in(1,3) else c
    if i==1: g=f'<path d="{star()}"/>'
    if i==2: g=f'<path d="{petals()}"/>'
    if i==3: o,ex=profil(); g=f'<path d="{ex}" stroke-width="2.6"/><path d="{o}" fill="url(#h)"/>'
    if i==4: g=f'<path d="{bench()}"/>'
    return page(bg,f'''<svg class=a width={W} height={H} style="left:0;top:0"><defs><pattern id=h width=22 height=22 patternUnits=userSpaceOnUse patternTransform="rotate(45)"><rect width=22 height=22 fill="{bg}"/><path d="M0 0V22" stroke="{c}" stroke-width=3 /></pattern><linearGradient id=f x1=0 x2=1><stop offset=.34 stop-color="{bg}"/><stop offset=.43 stop-color="{bg}" stop-opacity=0 /></linearGradient></defs>
<g fill=none stroke="{c}" stroke-width="{sw}" stroke-linejoin=round>{g}</g><rect width="{W}" height="{H}" fill="url(#f)"/><rect y="{H-108}" width="{W}" height=108 fill="{bg}"/><rect x="{W-108}" width=108 height="{H}" fill="{bg}"/>{ruler(c)}</svg>
<div class=a style="left:88px;top:88px">{logo(270,c,RED if i!=2 else '#fff')}</div>
<div class=a style="left:82px;top:560px;color:{ac};font-weight:600;font-size:300px;letter-spacing:-.07em;line-height:.8">1:1</div>
<div class=a style="left:88px;top:850px;color:{c};font-weight:500;font-size:31px;line-height:1.35">{'Haqiqiy oʻlchamda' if i==2 else 'В натуральную величину'}<br>{DT[i]}</div>
<div class=a style="left:88px;bottom:176px;color:{c};font-weight:600;font-size:84px;line-height:1.03;letter-spacing:-.035em">{T[i][0]}</div>''')
if __name__=='__main__':
    sel=sys.argv[1] if len(sys.argv)>1 else 'ABCD'; import os; os.makedirs('art',exist_ok=True)
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'); g=b.new_page(viewport=dict(width=W,height=H))
        for n,f in dict(A=A,B=B,C=Cc,D=Dd).items():
            if n in sel:
                for i in(1,2,3,4): open(f'art/{n}{i}.html','w').write(f(i)); g.goto(f'file:///home/claude/w/cov/art/{n}{i}.html'); g.evaluate('document.fonts.ready'); g.wait_for_timeout(150); g.screenshot(path=f'art/{n}{i}.png',omit_background=(n=='A'))
