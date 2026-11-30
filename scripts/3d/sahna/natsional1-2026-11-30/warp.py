import cv2, numpy as np, json
q=json.load(open('quads.json'))
spec={'a1_3263':(1440,1440),'b2_3262':(1220,1720),'c4_3261':(1400,1400)}
P=40
for f,(w,h) in spec.items():
    im=cv2.imread(f+'.jpg'); c=np.float32(q[f])
    dst=np.float32([[P,P],[w-1+P,P],[w-1+P,h-1+P],[P,h-1+P]])
    H=cv2.getPerspectiveTransform(c,dst)
    out=cv2.warpPerspective(im,H,(w+2*P,h+2*P),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    cv2.imwrite(f+'_w.png',out); print(f,out.shape)
a=[cv2.resize(cv2.imread(f+'_w.png'),None,fx=.4,fy=.4) for f in spec]
H=max(x.shape[0] for x in a); a=[cv2.copyMakeBorder(x,0,H-x.shape[0],0,10,cv2.BORDER_CONSTANT,value=(255,255,255)) for x in a]
cv2.imwrite('warped.jpg',cv2.hconcat(a))
