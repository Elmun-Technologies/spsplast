import cv2,json,hashlib,numpy as np,sys,os
S='/home/claude/w/sk';os.chdir('/home/claude/spsplast')
L=[('usimlik','s04-skameyka-oyogi-4',152,98),('panjara','s07-skameyka-oyogi-7',143,None),('royal','skameyka-royal',141,112),('komfort','skameyka-komfort',142,116),('modern','skameyka-modern',144,92)]
man=json.load(open('media-src/clean/manifest.json'));sha=lambda p:hashlib.sha1(open(p,'rb').read()).hexdigest()[:16]
def comp(k):
    r=cv2.imread(f'{S}/cut/{k}_t.png',-1);s=min(1,2688/max(r.shape[:2]));r=cv2.resize(r,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);return r[...,:3],r[...,3]
for k,slug,q,sc in L:
    c,a=comp(k);al=a[...,None]/255.;src=f'media-src/live/{slug}-qolip.jpg'
    # chet piksellari oq bilan aralashmasin: rang niqobdan tashqariga ham cho'zilgan holda saqlanadi, fon oq
    m=cv2.dilate(a,np.ones((9,9)))[...,None]>0;b=np.where(m,c,255);cv2.imwrite(src,b.astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,95])
    d=f'skameyka-{slug}-mold-a';cv2.imwrite(f'media-src/clean/{d}.png',a)
    man[d].update(method='kompozitsiya alfa',note=f"2026-12-25: egasining asl surati DSC{q:05d} (6000 px), scripts/3d/skameyka-2026-12-25; images:bg qayta yasamasin",sha=sha(src))
    if sc: cv2.imwrite(f'media-src/live/{slug}-sahna.jpg',cv2.imread(f'{S}/cut/{k}_sc.png'),[cv2.IMWRITE_JPEG_QUALITY,93])
json.dump(man,open('media-src/clean/manifest.json','w'),ensure_ascii=False,indent=1)
