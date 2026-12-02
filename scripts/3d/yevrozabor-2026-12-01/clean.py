import cv2, numpy as np, sys, glob, os
src,dst=sys.argv[1],sys.argv[2]; os.makedirs(dst,exist_ok=True)
W,H=4000,1096; INS=30
for p in sorted(glob.glob(src+'/*.png')):
    n=os.path.basename(p)[:-4]
    if n=='kirpich_rect2_qora': continue
    im=cv2.imread(p)                     # r1d: allaqachon qirqilgan, 4000x1096, soya tasmasi olingan
    if n.endswith('_qora'): im=cv2.imread(p.replace('/r1d/','/r3/').replace('r1d/','r3/'))  # tomchi/aks tozalangan
    if n=='milli_arka_qora': im=cv2.rotate(im,cv2.ROTATE_180)
    if n.endswith('_oq'):
        f=im.astype(np.float32)
        g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32)
        k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(45,45))
        L=cv2.morphologyEx(g,cv2.MORPH_CLOSE,k)
        L=cv2.blur(L,(5,121)); L=cv2.blur(L,(5,121))
        L=cv2.GaussianBlur(L,(0,0),2)
        tgt=np.percentile(L,97)
        f=f*(tgt/np.maximum(L,1))[...,None]
        # gentle local contrast to bring out relief
        f=np.clip(f,0,255).astype(np.uint8)
        lab=cv2.cvtColor(f,cv2.COLOR_BGR2LAB)
        cl=cv2.createCLAHE(clipLimit=1.4,tileGridSize=(16,4)).apply(lab[...,0])
        cl=np.clip((cl.astype(np.float32)-60)*255/(250-60),0,255).astype(np.uint8)
        lab[...,0]=cl
        im=cv2.cvtColor(lab,cv2.COLOR_LAB2BGR)
    cv2.imwrite(f'{dst}/{n}.png',im)
