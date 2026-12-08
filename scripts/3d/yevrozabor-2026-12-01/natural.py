import cv2,numpy as np,sys,glob,os
# Tabiiy qolip surati: r1d (to'g'rilangan, soya tasmasi olingan — deseam_all.py) -> oq balans, ekspozitsiya, yengil soya tekislash, keskinlik. CLAHE yo'q.
os.makedirs('r3',exist_ok=True)
def blackfix(im):
    u8=np.clip(im,0,255).astype(np.uint8); g=cv2.cvtColor(u8,cv2.COLOR_BGR2GRAY)
    # 1) mayda nuqtalar (tomchi/chang): top-hat, kichik va ixcham komponentlar -> inpaint
    m=np.zeros_like(g)
    for img,thr in ((g,40),(255-g,38)):
        th=cv2.morphologyEx(img,cv2.MORPH_TOPHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11)))
        b=(th>thr).astype(np.uint8)
        n,lab,st,_=cv2.connectedComponentsWithStats(b,8)
        ok=(st[:,cv2.CC_STAT_AREA]<=90)&(st[:,cv2.CC_STAT_WIDTH]<=13)&(st[:,cv2.CC_STAT_HEIGHT]<=13)&(st[:,cv2.CC_STAT_AREA]>=0.3*st[:,cv2.CC_STAT_WIDTH]*st[:,cv2.CC_STAT_HEIGHT]); ok[0]=False
        m|=ok[lab].astype(np.uint8)
    m=cv2.dilate(m*255,np.ones((3,3),np.uint8))
    u8=cv2.inpaint(u8,m,3,cv2.INPAINT_TELEA)
    f=u8.astype(np.float32)
    # 2) past chastotali aks: yuza sathi (ochilish -> katta xiralash) median darajaga 70% yaqinlashtiriladi
    g=f.mean(2); k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(31,31))
    B=cv2.GaussianBlur(cv2.morphologyEx(g,cv2.MORPH_OPEN,k),(0,0),90)
    tgt=np.median(B); gain=(tgt/np.maximum(B,1))**0.85
    return f*gain[...,None]

W,H=4000,1096; INS=30
for p in sorted(glob.glob('r1d/*.png')):
    if len(sys.argv)>1 and os.path.basename(p)[:-4] not in sys.argv[1:]: continue
    n=os.path.basename(p)[:-4]
    if n=='kirpich_rect2_qora': continue
    im=cv2.imread(p); h,w=im.shape[:2]
    im=im.astype(np.float32)   # r1d allaqachon qirqilgan va 4000x1096
    if n.endswith('_oq'):
        g=im.mean(2)
        k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(45,45))
        L=cv2.morphologyEx(g,cv2.MORPH_CLOSE,k)
        L=cv2.blur(L,(5,121)); L=cv2.blur(L,(5,121)); L=cv2.GaussianBlur(L,(0,0),2)
        tgt=np.percentile(L,97)
        gain=(tgt/np.maximum(L,1))**0.85     # yengil: soya chizig'i asosan yo'qoladi, relyef soyasi qoladi
        im=im*gain[...,None]
        # neytral oq balans (plato bo'yicha)
        m=g>np.percentile(g,60); wb=im[m].mean(0); im=im*(wb.mean()/wb)[None,None,:]
        # ekspozitsiya: plato ~ 238
        im=im*(238/np.percentile(im.mean(2),90))
    else:
        # qora PP: osmon aksi (yorug' dog'lar) yumshatiladi, suv tomchisi/chang nuqtalari olinadi
        im=blackfix(im)
        im=im*1.12+6
    im=np.clip(im,0,255)
    if n.endswith('_oq'):
        bl=cv2.GaussianBlur(im,(0,0),18); im=np.clip(im+(im-bl)*0.45,0,255)
    bl=cv2.GaussianBlur(im,(0,0),1.6); im=np.clip(im+(im-bl)*0.6,0,255)
    cv2.imwrite(f'r3/{n}.png',im.astype(np.uint8))
