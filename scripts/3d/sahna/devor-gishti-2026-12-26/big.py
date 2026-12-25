import numpy as np,cv2
from fit import P
def warp(f,H,S,x0,y0,W,Hh): return cv2.warpPerspective(cv2.imread(f),H@np.array([[1/S,0,x0],[0,1/S,y0],[0,0,1]]),(W,Hh),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP)
if __name__=='__main__':
    a=warp(P['A'][0],np.load('L_qatlamli.npz')['A'],320,-.75,-.75,int(3.75*320),int(9.6*320))
    b=warp(P['B'][0],np.load('L_qoya.npz')['B'],320,-.75,-.75,int(3.75*320),int(9.6*320))
    c=warp('src/01_Pogonali_panel/Asl_suratlar/IMG_3550.jpeg',np.load('L_panel.npz')['H'],250,-1,-.8,int(8.8*250),int(10*250))
    for n,x in zip(('qatlamli','qoya','panel'),(a,b,c)): cv2.imwrite(f'R_{n}.png',x)
    def g(x,st=100):
        x=cv2.convertScaleAbs(x,alpha=1.3,beta=10)
        for i in range(0,x.shape[1],st): cv2.line(x,(i,0),(i,x.shape[0]),(0,200,255),1); cv2.putText(x,str(i),(i+2,16),0,.6,(0,255,0),2)
        for i in range(0,x.shape[0],st): cv2.line(x,(0,i),(x.shape[1],i),(0,200,255),1); cv2.putText(x,str(i),(2,i-3),0,.6,(0,255,0),2)
        return x
    cv2.imwrite('g1.jpg',np.hstack([g(a),g(b)])); cv2.imwrite('g2.jpg',g(c))
