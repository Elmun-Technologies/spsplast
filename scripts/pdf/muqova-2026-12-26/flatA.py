import cv2,numpy as np,spine as SP
HM=np.load('a/hm.npz')
for i in(1,2,3,4):
    h=cv2.resize(HM[f'p{i}'],(2376,1680),interpolation=cv2.INTER_CUBIC)*.9; h=cv2.GaussianBlur(h,(0,0),4.5) if i==3 else h; gx=cv2.Sobel(h,5,1,0,ksize=3); gy=cv2.Sobel(h,5,0,1,ksize=3); n=1/np.sqrt(1+gx**2+gy**2); L=np.array([-.72,-.5,.62]); L/=np.linalg.norm(L); s=np.clip((-gx*L[0]-gy*L[1]+L[2])*n,0,None)/L[2]
    ao=np.clip(1+(h-cv2.GaussianBlur(h,(0,0),26))*.07,.6,1.12); v=(.36+.64*s)*ao; bg=SP.SB['A'][i]; c=np.array([int(bg[k:k+2],16) for k in(5,3,1)],np.float32)/255; lin=c**2.2*np.clip(v,0,2.2)[...,None]
    if i==1: hv=np.array([-.72,-.5,1.62]); hv/=np.linalg.norm(hv); lin=lin+(np.clip((-gx*hv[0]-gy*hv[1]+hv[2])*n,0,1)**26*.05*np.clip(1-n*n,0,.2)*5)[...,None]
    o=np.clip(lin,0,1)**(1/2.2)*255; t=cv2.imread(f'art/A{i}.png',-1).astype(np.float32); a=t[...,3:]/255; o=t[...,:3]*a+o*(1-a); cv2.imwrite(f'art/Af{i}.png',np.uint8(np.clip(o,0,255)))
