# 2026-12-09: egasining 2-tekshiruvi — qolgan qoliplar (K03, K14, u13, u19, K09/K12/K08 kapitel) + sutrang tus
import numpy as np, cv2, sys
from PIL import Image
CREAM=np.load('cut4/cream.npy')
def rm_k(n):
    from rembg import new_session, remove
    global _s
    try: _s
    except NameError: _s=new_session('isnet-general-use')
    im=Image.open(f'/home/claude/agent/tyaga26/{n}.jpg').convert('RGB')
    a=np.asarray(remove(im,session=_s,only_mask=True)); rgb=np.asarray(im).astype(np.float32)
    r,g,b=rgb[...,0],rgb[...,1],rgb[...,2]; L=rgb.mean(2)
    m=(a>128).astype(np.uint8)
    pink=((r-g)>=10.5)&(L<=228)&((r-b)>=12)
    band=m-cv2.erode(m,np.ones((31,31),np.uint8))
    m[(band>0)&pink]=0
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    k,lab,st,_=cv2.connectedComponentsWithStats(m,8); i=1+int(np.argmax(st[1:,4])); m=(lab==i).astype(np.uint8)*255
    h,w=m.shape; fl=m.copy(); mm=np.zeros((h+2,w+2),np.uint8); cv2.floodFill(fl,mm,(0,0),255); m=np.maximum(m,cv2.bitwise_not(fl))
    m=cv2.erode(m,np.ones((3,3),np.uint8)); al=cv2.GaussianBlur(m,(0,0),1.0)
    Image.fromarray(np.dstack([np.asarray(im),al])).save(f'cut5/{n}.png'); print(n,round((m>0).mean(),3))
def tint(src,dst,mode='white'):
    x=np.asarray(Image.open(src).convert('RGBA')).astype(np.float32); rgb=x[...,:3]; a=x[...,3]
    L=rgb.mean(2); s=a>250
    if mode=='white':   # oq ABS -> sutrang: kanal ko'paytiruvchisi (K18 -> K18m bilan bir xil)
        out=rgb*np.array([1.0,0.975,0.915],np.float32)
    else:               # kulrang PP -> sutrang: yoritilgan tekis yuz = cream, soyalar nisbati saqlanadi
        ref=np.percentile(L[s],70); k=L/ref
        k=np.where(k>1,1+(k-1)*0.35,k**0.75)        # yaltiroq akslar yumshatiladi, soyalar biroz ochiladi
        out=CREAM[None,None,:]*np.clip(k,0,1.12)[...,None]
    Image.fromarray(np.dstack([np.clip(out,0,255),a]).astype(np.uint8)).save(dst); print(dst)
if __name__=='__main__':
    for n in ('K03','K01'): rm_k(n)
    import subprocess
    tint('cut3/u13.png','cut5/u13m.png'); tint('cut3/u19.png','cut5/u19m.png','gray')
