import cv2,numpy as np
def ncb(f,m,s):
    w=cv2.GaussianBlur(m,(0,0),s);return cv2.GaussianBlur(f*m[...,None],(0,0),s)/np.maximum(w,1e-4)[...,None],w
def band(im,classes,boxes,s1,s2,edge,rep=2):
    f=im.astype(np.float32);H,W=f.shape[:2];B=np.zeros((H,W),np.float32)
    for x0,y0,x1,y1 in boxes: B[int(y0*H):int(y1*H),int(x0*W):int(x1*W)]=1
    B=cv2.GaussianBlur(B,(0,0),10)
    for m in classes:
        m=m.astype(np.uint8);d=cv2.distanceTransform(m,cv2.DIST_L2,5);mi=(d>1.5).astype(np.float32);A=np.clip((d-edge*.4)/(edge*.6),0,1)*B
        for _ in range(rep):
            a,_=ncb(f,mi,s1);b,_=ncb(f,mi,s2);f-=(a-b)*A[...,None]
    return np.clip(f+.5,0,255).astype(np.uint8)
def cc(m,mn):
    n,l,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8),connectivity=4);k=np.zeros(n,bool);k[1:]=st[1:,4]>=mn;return k[l]
# 119 Dubay
i=cv2.imread('C119.jpg');g=cv2.cvtColor(cv2.GaussianBlur(i,(0,0),1.2),6).astype(int);hsv=cv2.cvtColor(i,cv2.COLOR_BGR2HSV)
gr=(hsv[...,0]>30)&(hsv[...,0]<90)&(hsv[...,1]>70);gr=cv2.morphologyEx(gr.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((15,15)))>0
br=(g>58)&(g<150)&~gr;cr=(g>=172)&~gr
o=band(i,[cc(br,300),cc(cr,300)],[(0,.32,.42,.48),(.72,.28,1,.5),(0,.68,.25,.92),(.45,.7,1,.9),(.28,.8,.66,.97)],2.2,26,9,3);cv2.imwrite('N119.jpg',o,[1,94])
i=cv2.imread('C77.jpg');g=cv2.cvtColor(cv2.GaussianBlur(i,(0,0),1),6).astype(int)
o2=band(i,[cc(g>165,300)],[(0,.32,.42,.48),(.7,.28,1,.5),(0,.7,.25,.92),(.45,.7,1,.9)],1.6,24,5,3);cv2.imwrite('N77.jpg',o2,[1,94])
i=cv2.imread('C42.jpg');g=cv2.cvtColor(cv2.GaussianBlur(i,(0,0),1.2),6).astype(int)
v=np.hstack([cv2.resize(cv2.imread(a),(960,1352))[430:1352] for a in('C119.jpg','N119.jpg')]);cv2.imwrite('c1.jpg',v)
v=np.hstack([cv2.resize(cv2.imread(a),(960,1352))[430:1352] for a in('C77.jpg','N77.jpg')]);cv2.imwrite('c2.jpg',v)
cv2.imwrite('c3.jpg',cv2.convertScaleAbs(i[0:900,0:620],alpha=1.5))
# 42 Magna: skameyka yog'ochi va yostiqdagi yozuv — katta mediana (tekislik qirralari saqlanadi)
i=cv2.imread('C42.jpg');f=i.astype(np.float32);H,W=i.shape[:2];lab=cv2.cvtColor(cv2.GaussianBlur(i,(0,0),2),cv2.COLOR_BGR2LAB).astype(int)
h=np.zeros((H,W),np.uint8);cv2.fillPoly(h,[np.int32([(0,0),(505,0),(505,250),(490,310),(425,310),(415,205),(20,630),(100,900),(0,940)])],255)
bench=((lab[...,0]<92)&(h>0));red=((lab[...,1]>150)&(h>0));m=((bench|red)*255).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5)))
med=cv2.medianBlur(i,45).astype(np.float32);sm=cv2.GaussianBlur(f,(0,0),.9);D=sm-med
A=cv2.GaussianBlur((cv2.erode(m,np.ones((7,7)))>0).astype(np.float32),(0,0),2)
k=np.clip((16-np.abs(D).max(2))/6,0,1);k=cv2.GaussianBlur(k,(0,0),1.5)*A
o=np.clip(f-D*k[...,None]+.5,0,255).astype(np.uint8);cv2.imwrite('N42.jpg',o,[1,94])
cv2.imwrite('c3.jpg',np.hstack([cv2.convertScaleAbs(x[0:900,0:620],alpha=1.5) for x in(i,o)]))
