import cv2,numpy as np,hashlib,json,sys
W='/home/claude/w/dg/'; R='/home/claude/spsplast/media-src/'
M=json.load(open(R+'clean/manifest.json'))
for n,s in (('qoya','qoya-relyefli-gisht'),('qatlamli','qatlamli-relyefli-gisht'),('panel','pogonali-gisht-paneli')):
    for k,f,j in (('qolip',f'q_{n}.png','mold-a'),('plitka',f'K_{n}.png','tile-a')):
        x=cv2.imread(W+f,-1); ys,xs=np.where(x[...,3]>4); p=24; x=x[max(ys.min()-p,0):ys.max()+p,max(xs.min()-p,0):xs.max()+p]; h=max(x.shape[:2])
        if h>2200: x=cv2.resize(x,None,fx=2200/h,fy=2200/h,interpolation=cv2.INTER_AREA)
        a=x[...,3:].astype(np.float32)/255; c=x[...,:3].astype(np.float32)
        # chet piksellari ostiga eng yaqin ichki rang (hoshiya bo'lmasin)
        inn=(x[...,3]>250).astype(np.uint8); d,l=cv2.distanceTransformWithLabels(1-inn,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); yy,xx=np.where(inn); lut=np.zeros((l.max()+1,3),np.float32); lut[l[yy,xx]]=c[yy,xx]; fill=lut[l]; near=d<14; c=np.where((inn>0)[...,None],c,np.where(near[...,None],fill,np.float32((235,235,235))))
        o=R+f'live/{s}-{k}.jpg'; cv2.imwrite(o,np.uint8(np.clip(c,0,255)),[1,95,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,0x111111]); cv2.imwrite(R+f'clean/fasad-{s}-{j}.png',x[...,3])
        note={'qolip':'2026-12-26: egasining haqiqiy surati (Devor_gishti_3_qolip), perspektiva to‘g‘rilangan, kontur chizilgan','plitka':'2026-12-26: relyefi qolip suratidan olingan quyma (scripts/3d/sahna/devor-gishti-2026-12-26); alfa = render'}[k]
        M[f'fasad-{s}-{j}']={'src':f'media-src/live/{s}-{k}.jpg','status':'ok','method':'kompozitsiya alfa','cover':round(float((x[...,3]>128).mean()),4),'edge':0.0,'note':note+'; images:bg qayta yasamasin','sha':hashlib.sha1(open(o,'rb').read()).hexdigest()[:16]}
    im=cv2.imread(W+f'W_{n}.png'); cv2.imwrite(R+f'live/{s}-sahna.jpg',im,[1,95,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,0x111111])
json.dump(M,open(R+'clean/manifest.json','w'),ensure_ascii=False,indent=1)
