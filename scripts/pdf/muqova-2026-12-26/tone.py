import cv2,numpy as np,spine as SP
# yassi (tekis) yuzaning shu yorug'likdagi qiymati (BGR) — panel rangi bilan bir xil chiqishi uchun
FL={1:(.03331,.03171,.03113),2:(.03636,.03041,.6361),3:(.63714,.72544,.77472),4:(.36432,.3796,.37418)}; GM={1:1.45,2:1.,3:1.15,4:1.1}
def tone(p,i):
    a=cv2.imread(p,-1)[...,:3].astype(np.float32)/65535; bg=SP.SB['A'][i]; c=np.array([int(bg[k:k+2],16) for k in(5,3,1)],np.float32)/255; lin=np.where(c>.04,((c+.055)/1.055)**2.4,c/12.92)
    f=np.array(FL[i],np.float32); a=a*(lin/f); G=GM[i]; a=lin*np.power(np.maximum(a/lin,1e-4),G) if G!=1 else a
    a=np.where(a>.7,.7+(1-.7)*np.tanh((a-.7)/.3),a); s=np.where(a>.0031308,1.055*np.clip(a,0,1)**(1/2.4)-.055,a*12.92); return np.uint8(np.clip(s*255+.5,0,255))
if __name__=='__main__':
    v=[tone(f'fin/r{i}.png',i) for i in(1,2,3,4)]; cv2.imwrite('w.jpg',np.vstack([np.hstack(v[:2]),np.hstack(v[2:])]))
