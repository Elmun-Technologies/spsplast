import numpy as np,cv2
G=lambda a,s: cv2.GaussianBlur(a,(0,0),s,borderType=cv2.BORDER_REFLECT)
def tone(n,med,flat,sat=.25,clean=0,gam=1.):
    im=cv2.imread(f'R_{n}.png'); m=cv2.imread(f'm_{n}.png',0); a=m.astype(np.float32)/255
    lab=cv2.cvtColor(im.astype(np.float32)/255,cv2.COLOR_BGR2LAB); L=lab[...,0]
    M=(m>250).astype(np.float32)
    if clean:   # chang, tirnalish va suv izi: tekis tubdagi mayda och/to'q nuqtalar mahalliy medianaga tortiladi
        l8=np.uint8(np.clip(L*2.55,0,255)); med_=cv2.medianBlur(l8,31).astype(np.float32)/2.55; ref=cv2.GaussianBlur(med_,(0,0),4)
        # qirra yaqinida (katak devori, chok) tegilmaydi
        g=np.hypot(cv2.Sobel(med_,cv2.CV_32F,1,0,ksize=3),cv2.Sobel(med_,cv2.CV_32F,0,1,ksize=3)); keep=np.clip(1-G((G(g,3)>5).astype(np.float32),5)*2.2,0,1)
        d=L-ref; L=L-keep*clean*np.where(d>0,d-np.minimum(d,1.2),d+np.minimum(-d,2.5))
    if n=='panel':   # 12 katak tubi — silliq plastik: suv dog'i va chaqnash olinadi, mayin yorug'lik o'tishi qoladi
        import fit6; z=np.load('L_panel.npz')['L']; tg=np.median(L[M>0])
        for q in fit6.model(*z):
            x0,y0=(q[0]+[1,.8])*250; x1,y1=(q[2]+[1,.8])*250; w=np.zeros_like(L); w[int(y0+30):int(y1-30),int(x0+26):int(x1-26)]=1; w=G(w,9); w=np.clip((w-.12)/.76,0,1)
            yy,xx=np.mgrid[0:L.shape[0],0:L.shape[1]]; b=slice(int(y0),int(y1)),slice(int(x0),int(x1)); Lb=L[b]; m2=G(Lb,14); u=(yy[b]-y0)/(y1-y0); v=(xx[b]-x0)/(x1-x0)
            pl=tg+1.5+3.2*(u-.5)+1.2*np.cos((v-.5)*3)-.6; new=pl+.16*np.clip(m2-np.median(m2),-9,9)+.45*np.clip(Lb-m2,-4,4); L[b]=Lb*(1-w[b])+new*w[b]
    low=lambda s: G(L*M,s)/np.maximum(G(M,s),1e-3)
    B=low(170); t=np.median(B[M>0]); L=L-flat*(B-t); 
    if clean: B=low(60); L=L-.55*np.maximum(B-np.median(B[M>0])-3,0)
    L=np.where(L>58,58+(L-58)*.45,L); k=np.median(L[M>0]); L=np.clip(L*(med/k)**gam,0,100)
    lab[...,0]=L; lab[...,1]*=sat; lab[...,2]=lab[...,2]*sat-.6
    o=np.clip(cv2.cvtColor(lab,cv2.COLOR_LAB2BGR)*255,0,255)
    # chetdagi begona rang: 3 px ichkaridan olinadi
    e=cv2.erode(m,np.ones((9,9),np.uint8)); inp=cv2.inpaint(np.uint8(o),np.uint8((e<250)&(m>0))*255,4,cv2.INPAINT_TELEA) if 0 else o
    ys,xs=np.where(m>0); p=20; s=np.s_[ys.min()-p if ys.min()>p else 0:ys.max()+p,max(xs.min()-p,0):xs.max()+p]
    a=G(cv2.erode(m,np.ones((3,3),np.uint8)).astype(np.float32),.8); r=np.dstack([np.uint8(inp),np.uint8(a)])[s]; cv2.imwrite(f'q_{n}.png',r); return r
def on(r,bg,h=1500):
    f=h/r.shape[0]; x=cv2.resize(r,None,fx=f,fy=f,interpolation=cv2.INTER_AREA).astype(np.float32); a=x[...,3:]/255; return np.uint8(x[...,:3]*a+np.float32(bg)*(1-a))
if __name__=='__main__':
    R=[tone('qatlamli',30,.75),tone('qoya',30,.75),tone('panel',29,.85,clean=.85)]
    cv2.imwrite('t.jpg',np.hstack([on(r,(238,236,234)) for r in R]),[1,92])
