import numpy as np,cv2
from scipy.optimize import least_squares
F='src/01_Pogonali_panel/Asl_suratlar/IMG_3550.jpeg'
C=[[(222,445,335,447,333,850,215,848),(215,866,333,867,322,1280,205,1282)],[(360,238,474,240,470,640,355,638),(354,656,470,656,465,1064,343,1062)],
[(488,443,602,443,600,850,484,850),(483,866,600,866,598,1292,470,1292)],[(622,238,737,238,735,638,617,638),(616,656,735,656,738,1070,612,1070)],
[(752,445,868,445,870,852,750,852),(750,868,870,868,870,1292,750,1292)],[(885,240,1002,240,1003,638,885,638),(886,656,1003,656,1008,1068,888,1068)]]
def model(ch,r,s):
    o=[]
    for i in range(6):
        for j in range(2):
            x=i*(1+r); y=(0 if i%2 else s)+j*(ch+r); o.append([(x,y),(x+1,y),(x+1,y+ch),(x,y+ch)])
    return np.array(o)
if __name__=='__main__': pass
U=np.array([np.reshape(c,(4,2)) for k in C for c in k],float)
def pr(v):
    R=cv2.Rodrigues(v[4:7])[0]; X=model(*v[:3]).reshape(-1,2); Y=np.c_[X,np.zeros(len(X))]@R.T+v[7:10]; return Y[:,:2]/Y[:,2:]*v[3]+[576,768]
res=lambda v: np.r_[(pr(v)-U.reshape(-1,2)).ravel(),(v[3]-1160)/30]
def main():
  s=least_squares(res,[3.2,.12,1.6,1160,0,0,0,-3,-4.5,9],loss='soft_l1',f_scale=3,x_scale='jac',max_nfev=4000); v=s.x; print('ch %.3f r %.3f s %.3f f %.0f'%tuple(v[:4]),np.sqrt((res(v)**2).mean()))
  R=cv2.Rodrigues(v[4:7])[0]; H=np.array([[v[3],0,576],[0,v[3],768],[0,0,1.]])@np.c_[R[:,0],R[:,1],v[7:10]]
  np.savez('L_panel.npz',L=v[:3],H=H)

if __name__=='__main__': main()
