# Kesma cheti: pushti fondan ajratishda qolgan mayda «tishlar» — kontur egri chiziq bo'ylab silliqlanadi (faqat alfa, rangga tegilmaydi)
import numpy as np, cv2, sys
from PIL import Image
from scipy.ndimage import gaussian_filter1d
def smooth(src,dst,sigma=9,shrink=2,SS=4):
    x=np.asarray(Image.open(src).convert('RGBA')); a=x[...,3]
    m=(a>128).astype(np.uint8); cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=max(cs,key=cv2.contourArea).reshape(-1,2).astype(np.float64)
    c=np.stack([gaussian_filter1d(c[:,0],sigma,mode='wrap'),gaussian_filter1d(c[:,1],sigma,mode='wrap')],1)
    big=np.zeros((a.shape[0]*SS,a.shape[1]*SS),np.uint8); cv2.fillPoly(big,[np.round(c*SS+SS/2).astype(np.int32)],255)
    if shrink: big=cv2.erode(big,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*shrink*SS+1,2*shrink*SS+1)))
    al=cv2.resize(big,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_AREA); al=cv2.GaussianBlur(al,(0,0),0.6)
    out=x.copy(); out[...,3]=al; Image.fromarray(out).save(dst); print(dst)
if __name__=='__main__':
    for n in ('K02','K03','K05','K08','K09','K12','K14m'): smooth(f'cut5/{n}.png',f'cut5/{n}.png')
    for n in ('K18m','K36m','K27'): smooth(f'cut4/{n}.png',f'cut5/{n}.png')
