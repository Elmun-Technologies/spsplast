import cv2,numpy as np,json,hashlib,os
os.chdir('/home/claude/spsplast'); Z='/home/claude/agent/zb'
L=[('milli_arka_qora','milli_arka','yevrozabor-milli-arka'),('milli_orta_oq','milli_orta','yevrozabor-milli-doira'),
   ('milli_labirint_oq','milli_labirint','yevrozabor-milli-labirint'),('naqsh_tor_oq','naqsh_tor','yevrozabor-ornament'),
   ('kirpich_rect_qora','kirpich_rect','yevrozabor-gisht'),('koltsa_past_oq','koltsa_past','yevrozabor-gisht-meandr'),
   ('kamen_mozaika_oq','kamen_mozaika','yevrozabor-tosh'),('plitnyak_oq','plitnyak','yevrozabor-plitnyak'),
   ('qoya_tosh_oq','qoya_tosh','yevrozabor-tosh-bloklar'),('reyka_oq','reyka','z03-yevrozabor-reykalar')]
man=json.load(open('media-src/clean/manifest.json'))
sha=lambda p: hashlib.sha1(open(p,'rb').read()).hexdigest()[:16]
for k,s,slug in L:
    im=cv2.imread(f'{Z}/r3/{k}.png')
    if k=='milli_arka_qora': im=cv2.rotate(im,cv2.ROTATE_180)
    im=cv2.resize(im,(2400,int(2400*im.shape[0]/im.shape[1])),interpolation=cv2.INTER_AREA)
    h,w=im.shape[:2]; pad=int(w*0.06)
    can=np.full((h+2*pad,w+2*pad,3),255,np.uint8); can[pad:pad+h,pad:pad+w]=im
    src=f'media-src/live/{slug}-qolip.jpg'; cv2.imwrite(src,can,[cv2.IMWRITE_JPEG_QUALITY,93])
    if os.path.exists(f'{Z}/sc3/{s}.jpg'):
        cv2.imwrite(f'media-src/live/{slug}-sahna.jpg',cv2.imread(f'{Z}/sc3/{s}.jpg'),[cv2.IMWRITE_JPEG_QUALITY,93])
    dst=f'zabor-{slug}-mold-a'; man[dst]['sha']=sha(src)
json.dump(man,open('media-src/clean/manifest.json','w'),ensure_ascii=False,indent=1)
print('ok')
