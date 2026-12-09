# Qolip toretsi suratidan qayta chizilgan profil (katalog chizgisi uslubida). Nuqtalar: (devordan chiqish, balanddan pastga) surat pikselida.
from PIL import Image, ImageDraw, ImageFont
import numpy as np, math
def qarc(x0,y0,x1,y1,n=30,convex=True):
    # (x0,y0) -> (x1,y1) chorak ellips
    out=[]
    for t in np.linspace(0,math.pi/2,n):
        if convex: out.append((x0+(x1-x0)*math.sin(t), y1-(y1-y0)*math.cos(t)))
        else:      out.append((x1-(x1-x0)*math.cos(t), y0+(y1-y0)*math.sin(t)))
    return out
def draw(P,Hmm,Wmm,size=(560,760),wl=None,hl=None):
    P=np.array(P,float); x0,y0=P.min(0); x1,y1=P.max(0)
    SS=3; W,H=size[0]*SS,size[1]*SS
    im=Image.new('RGB',(W,H),(242,238,231)); d=ImageDraw.Draw(im)
    hpx=520*SS; wpx=hpx*Wmm/Hmm; ox=(W-wpx)/2+20*SS; oy=90*SS
    pts=[(ox+(x-x0)/(x1-x0)*wpx, oy+(y-y0)/(y1-y0)*hpx) for x,y in P]
    d.polygon(pts,fill=(43,37,35))
    f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20*SS); g=(120,115,110)
    d.line((ox-40*SS,oy,ox-40*SS,oy+hpx),fill=g,width=2*SS)
    for yy in (oy,oy+hpx): d.line((ox-52*SS,yy,ox-28*SS,yy),fill=g,width=2*SS)
    t=Image.new('RGBA',(90*SS,30*SS),(0,0,0,0)); ImageDraw.Draw(t).text((0,0),str(hl or Hmm),fill=(90,85,80),font=f); t=t.rotate(90,expand=True); im.paste(t,(int(ox-78*SS),int(oy+hpx/2-30*SS)),t)
    by=oy+hpx+40*SS; d.line((ox,by,ox+wpx,by),fill=g,width=2*SS)
    for xx in (ox,ox+wpx): d.line((xx,by-12*SS,xx,by+12*SS),fill=g,width=2*SS)
    d.text((ox+wpx/2-16*SS,by+14*SS),str(wl or Wmm),fill=(90,85,80),font=f)
    return im.resize(size,Image.LANCZOS)
# KRN-004 18x120 (K11, IMG_3597 kesmasi 960x1568; devor x=305)
K4=[(305,330),(770,333),(782,350),(778,405)]+[(762,430),(735,475),(690,560),(645,655),(607,750),(582,840),(569,920),(566,975),(590,990),(604,1020),(604,1052),(590,1080),(567,1094),(567,1122),(598,1140),(606,1152),(606,1295),(560,1340),(305,1350)]
# KRN-002 (IMG_3628 kesmasi 1248x2240; devor x=380). Suratda keng tomoni pastda -> karnizda tepada: y ni ag'daramiz
R=[(380,528),(572,526),(578,572),(610,576),(615,610),(650,615),(655,650),(700,660),(712,700),(672,735),(678,1105),(735,1150),(740,1240),(800,1290),(805,1335)]+qarc(805,1335,985,1650,convex=True)[1:]+[(985,1795),(380,1800)]
K2=[(x,2400-y) for x,y in R]
if __name__=='__main__':
    sk=Image.open('/home/claude/agent/drv3/sheet/sketch.jpg')
    def old(i): return sk.crop((i*252,22,i*252+240,246)).resize((560,523),Image.LANCZOS)
    ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26)
    S=Image.new('RGB',(3*580+20,2*860+10),(255,255,255)); d=ImageDraw.Draw(S)
    rows=[('2) KRN-004 · 18×120',old(0),'/tmp/t3597.jpg',draw(K4,180,65)),('4) KRN-002 · 18×120',old(3),'/tmp/t3628.jpg',draw(K2,180,55))]
    for r,(t,o,p,n) in enumerate(rows):
        y=r*860+10; ph=Image.open(p); ph.thumbnail((560,760))
        for k,(lab,img) in enumerate(((t+' — ESKI chizgi',o),('qolip toretsi',ph),('YANGI chizgi (qolipdan)',n))):
            d.text((k*580+20,y),lab,fill=(170,30,30),font=ft); S.paste(img,(k*580+20,y+45))
    S.save('/home/claude/outputs/krn_chizgi.jpg',quality=90)

# KPL baza/kapitel (blok-valik-blok turi: K05/K12, IMG_3578 kesmasi; devor x=720 -> chapga ag'darilgan)
KPL=[(720-x,y) for x,y in [(720, 150), (140, 150), (125, 170), (125, 440), (140, 455), (210, 465), (216, 482), (226, 540), (260, 600), (320, 640), (385, 655), (385, 845), (360, 860), (300, 875), (272, 910), (266, 950), (274, 990), (300, 1020), (360, 1035), (385, 1042), (385, 1195), (400, 1210), (720, 1212)]]

# KPL-008 kapitel bo'lagi (IMG_3573 kesmasi 700x1156; devor x=210)
KPL8=[(x-210,y) for x,y in [(210, 45), (595, 45), (612, 62), (615, 150), (600, 170), (575, 185), (560, 215), (535, 250), (505, 292), (482, 315), (478, 345), (488, 365), (470, 395), (430, 430), (395, 480), (375, 540), (365, 610), (365, 690), (372, 706), (420, 735), (438, 760), (440, 800), (430, 825), (405, 836), (398, 852), (393, 880), (370, 920), (340, 945), (303, 958), (300, 1020), (290, 1030), (210, 1030)]]
