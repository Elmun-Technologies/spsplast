# PL-016: zavoddagi haqiqiy qolip (IMG_3919, kulrang PP, ichki ko'rinish — chapda 3 pog'ona). Plakatdagi oq-oq surat xira edi.
# 1) perspektiva to'g'rilanadi (to'rtburchak, 30×120 + bort), 2) kulrang -> sutrang: keng yaltiroq aks (past chastota) tekislanadi,
# relyef chiziqlari (yuqori chastota nisbati) saqlanadi, mayda tirnalishlar bilateral filtr bilan yumshatiladi. AI emas.
import numpy as np, cv2
from PIL import Image
CREAM=np.load('cut4/cream.npy').astype(np.float32)
x=np.asarray(Image.open('cut5/i3919.png').convert('RGBA')); a=x[...,3]
cs,_=cv2.findContours((a>128).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=cv2.convexHull(max(cs,key=cv2.contourArea)); e=0.01
while True:
    q=cv2.approxPolyDP(c,e*cv2.arcLength(c,True),True)
    if len(q)<=4: break
    e+=0.005
q=q.reshape(-1,2).astype(np.float32); q=q[np.argsort(q[:,1])]; top=q[:2][np.argsort(q[:2,0])]; bot=q[2:][np.argsort(q[2:,0])]
W,H=620,2000
M=cv2.getPerspectiveTransform(np.array([top[0],top[1],bot[1],bot[0]],np.float32),np.array([[0,0],[W,0],[W,H],[0,H]],np.float32))
rgb=cv2.warpPerspective(x[...,:3],M,(W,H),flags=cv2.INTER_LANCZOS4).astype(np.float32)
L=rgb.mean(2); low=cv2.GaussianBlur(L,(0,0),70.,borderType=cv2.BORDER_REFLECT); k=(L/np.maximum(low,1)).astype(np.float32)
k=cv2.bilateralFilter(k,9,0.05,6); k=np.clip(k,0.5,1.2)**1.15*0.97
out=np.clip(CREAM[None,None,:]*np.clip(k,0,1.08)[...,None],0,255).astype(np.uint8)
bl=cv2.GaussianBlur(out,(0,0),1.5); out=cv2.addWeighted(out,1.4,bl,-0.4,0)
al=np.zeros((H,W),np.uint8); cv2.rectangle(al,(10,10),(W-11,H-11),255,-1); al=cv2.GaussianBlur(al,(0,0),6); al=np.clip((al.astype(np.float32)-110)*6,0,255).astype(np.uint8)  # yumaloq burchak
Image.fromarray(np.dstack([out,al])).save('cut5/i3919c.png'); print('ok')
