import numpy as np, cv2
from PIL import Image
from mk5 import tint
def rm_k(n,band=9):
    from rembg import new_session, remove
    s=new_session('isnet-general-use')
    im=Image.open(f'/home/claude/agent/tyaga26/{n}.jpg').convert('RGB')
    a=np.asarray(remove(im,session=s,only_mask=True)); rgb=np.asarray(im).astype(np.float32)
    r,g,b=rgb[...,0],rgb[...,1],rgb[...,2]
    m=(a>128).astype(np.uint8)
    k,lab,st,_=cv2.connectedComponentsWithStats(m,8); i=1+int(np.argmax(st[1:,4])); m=(lab==i).astype(np.uint8)
    pink=((r-g)>=13)&((r-b)>=22)
    bd=m-cv2.erode(m,np.ones((band,band),np.uint8)); m[(bd>0)&pink]=0
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25)))
    k,lab,st,_=cv2.connectedComponentsWithStats(m,8); i=1+int(np.argmax(st[1:,4])); m=(lab==i).astype(np.uint8)*255
    h,w=m.shape; fl=m.copy(); mm=np.zeros((h+2,w+2),np.uint8); cv2.floodFill(fl,mm,(0,0),255); m=np.maximum(m,cv2.bitwise_not(fl))
    m=cv2.medianBlur(m,9); m=cv2.erode(m,np.ones((3,3),np.uint8)); al=cv2.GaussianBlur(m,(0,0),1.0)
    Image.fromarray(np.dstack([np.asarray(im),al])).save(f'cut5/{n}.png'); print(n)
import sys
for n in sys.argv[1:]: rm_k(n)
if len(sys.argv)>1: sys.exit()
# P02 «30×120 Plaster»: o'ng (tashqi) qolip — to'rtburchak kesma, pastki oqarish kesib tashlanadi
im=Image.open('/home/claude/agent/egasi-2026-12-08/02.jpg').convert('RGB')
f=1587/1200; ox,oy=573,435
x0,y0,x1,y1=[round(v) for v in (ox+71*f,oy+60*f,ox+358*f,oy+1092*f)]
c=np.asarray(im.crop((x0,y0,x1,y1))); a=np.full(c.shape[:2],255,np.uint8)
Image.fromarray(np.dstack([c,a])).save('cut5/P02.png'); tint('cut5/P02.png','cut5/P02m.png')
from PIL import ImageDraw
fs=['cut5/K03.png','cut5/P02m.png','cut4/P06m.png','cut4/P30m.png']
S=Image.new('RGB',(420*4,760),(70,70,70))
for k,fn in enumerate(fs):
    t=Image.open(fn).convert('RGBA'); t=t.crop(t.getbbox()); t.thumbnail((400,740)); S.paste(t,(k*420+10,15),t)
S.save('/tmp/pg/c5b.jpg',quality=88)
