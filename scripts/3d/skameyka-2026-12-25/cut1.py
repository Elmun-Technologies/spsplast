import cv2,numpy as np,sys,time
from rembg import new_session,remove
from PIL import Image
m=sys.argv[1];s=new_session(m)
R={'royal':('141',None),'komfort':('142',None),'panjara':('143',None),'modern':('144',None),'usimlik':('152',(0,.05,.5,1)),'klassik':('152',(.47,.05,.98,1))}
for k,(n,b) in R.items():
    i=cv2.imread(f'dsc/{n}.jpg');h,w=i.shape[:2]
    if b: i=i[int(b[1]*h):int(b[3]*h),int(b[0]*w):int(b[2]*w)]
    cv2.imwrite(f'cut/{k}_src.png',i);t=time.time()
    a=np.array(remove(Image.fromarray(i[...,::-1]),session=s,only_mask=True));cv2.imwrite(f'cut/{k}_{m}.png',a);print(k,i.shape,a.shape,round(time.time()-t),flush=True)
