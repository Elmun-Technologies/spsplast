import cv2, numpy as np, json, random
OUT='/tmp/scn/nv/'
def nmap(h, px_mm, k=1.0, out=None):
    h=cv2.GaussianBlur(h.astype(np.float32),(0,0),0.8)
    gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)/8/px_mm*k; gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)/8/px_mm*k
    n=np.dstack([-gx,gy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
    img=((n*0.5+0.5)*255).clip(0,255).astype(np.uint8); cv2.imwrite(OUT+out,img[...,::-1]); return img.shape
def relief(src, box, tile_mm, stripes, R=0.4, amp=0.22, frame=11):
    g=cv2.imread(src,cv2.IMREAD_GRAYSCALE)
    x0,y0,x1,y1=box; c=cv2.fastNlMeansDenoising(g[y0:y1,x0:x1],None,7,7,21).astype(np.float32)
    inner=tile_mm-2*frame; N=int(inner/R); c=cv2.resize(c,(N,N),interpolation=cv2.INTER_CUBIC)
    hp=c-cv2.GaussianBlur(c,(0,0),N/30)
    # chiziqlar bo'ylab cho'zish: haqiqiy plitkada mayda tarang chiziqlar
    sx,sy=(0.6,3.5) if stripes=='v' else (3.5,0.6)
    hp=cv2.GaussianBlur(hp,(0,0),sigmaX=sx,sigmaY=sy); hp/= (hp.std()+1e-6)
    field=-hp*amp-0.35
    M=int(tile_mm/R); h=np.zeros((M,M),np.float32); o=(M-N)//2; h[o:o+N,o:o+N]=field
    yy,xx=np.mgrid[0:M,0:M]; d=np.minimum(np.minimum(xx,M-1-xx),np.minimum(yy,M-1-yy))*R
    t=np.clip((d-frame)/1.2,0,1); h=h*t                     # silliq ramka -> faktura maydoni
    return h-np.clip(1-d/3.0,0,1)*3.0                       # qirra faskasi
print(nmap(relief('q1.png',(235,220,845,840),396,'v'),0.4,out='terr1.png'))
print(nmap(relief('q3.png',(575,195,880,505),196,'h',frame=8),0.4,out='terr3.png'))
CR,GR,LG='#e2dac6','#585650','#a7a39b'
json.dump({'types':[{'name':'A','w':.396,'d':.396,'h':.05,'color':CR,'n':'terr1.png'},{'name':'B','w':.396,'d':.396,'h':.05,'color':GR,'n':'terr1.png'}],
  'a':[.8,0],'b':[0,.8],'tiles':[{'t':0,'x':.2,'z':.2},{'t':1,'x':.6,'z':.2},{'t':1,'x':.2,'z':.6},{'t':0,'x':.6,'z':.6}]},open(OUT+'terr1.json','w'))
rng=random.Random(5); tiles=[]
for j in range(4):
    for i in range(6): tiles.append({'t':rng.choice([0,0,1,2]),'x':.1+.2*i,'z':.1+.2*j})
json.dump({'types':[{'name':'C%d'%k,'w':.196,'d':.196,'h':.05,'color':c,'n':'terr3.png'} for k,c in enumerate([CR,GR,LG])],
  'a':[1.2,0],'b':[0,.8],'tiles':tiles},open(OUT+'terr3.json','w'))
