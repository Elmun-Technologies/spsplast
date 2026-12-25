import numpy as np,cv2
from scipy.optimize import least_squares
def pts(d): return {k:np.float64(v) for k,v in d.items()}
N=None
P={
'A':('src/02_Qatlamli_relyef/Asl_suratlar/IMG_3547.jpeg',{'UL':[(380,133),(538,133),(552,600),(386,600)],'LL':[(388,633),(554,633),(565,1147),(390,1149)],'RU':[(582,372),(735,370),(755,860),(593,860)],'LR':[(594,896),(757,893),(778,1429),(603,1435)]}),
'C':('src/02_Qatlamli_relyef/Asl_suratlar/IMG_3548.jpeg',{'UL':[N,N,(616,521),(360,521)],'LL':[(360,570),(619,570),(636,1402),(357,1402)],'RU':[(662,181),(905,178),(965,935),(685,932)],'LR':[(689,992),(966,990),N,N]}),
'B':('src/03_Qoya_relyefi/Asl_suratlar/IMG_3552.jpeg',{'UL':[(416,99),(592,100),(594,628),(419,628)],'LL':[(421,661),(594,661),(594,1176),(425,1177)],'RU':[(628,379),(797,379),(798,900),(629,902)],'LR':[(631,936),(801,933),(801,1447),(632,1452)]}),
'D':('src/03_Qoya_relyefi/Asl_suratlar/IMG_3553.jpeg',{'UL':[N,N,(634,513),(347,514)],'LL':[(343,571),(633,571),(628,1420),(350,1420)],'RU':[(693,99),(975,105),(981,977),(690,972)],'LR':[(688,1036),(981,1036),N,N]}),
}
def model(ch,r,s):
    o={'UL':(0,0),'LL':(0,ch+r),'RU':(1+r,s),'LR':(1+r,s+ch+r)}
    return {k:np.array([(x,y),(x+1,y),(x+1,y+ch),(x,y+ch)]) for k,(x,y) in o.items()}
def proj(p,X,f):
    R=cv2.Rodrigues(p[:3])[0]; Y=np.c_[X,np.zeros(len(X))]@R.T+p[3:]; return Y[:,:2]/Y[:,2:]*f+[576,768]
def solve(keys):
    def unpack(v): return v[0],v[1],v[2],v[3],{k:v[4+6*i:10+6*i] for i,k in enumerate(keys)}
    def res(v):
        ch,r,s,f,po=unpack(v); M=model(ch,r,s); o=[]
        for k in keys:
            for c,q in P[k][1].items():
                for a,b in zip(M[c],q):
                    if b is not None: o.append(np.clip(proj(po[k],a[None],f)[0]-b,-1e4,1e4))
        return np.r_[np.concatenate(o),(v[3]-1154)/60]
    v=[3.05,.2,1.6,1154]
    for k in keys: v+=[0,0,0,-1.1,-3.3,1154/(170 if k in'AB' else 285)]
    s=least_squares(res,v,loss='soft_l1',f_scale=3,x_scale='jac',max_nfev=3000); ch,r,ss,f,po=unpack(s.x)
    print(keys,'ch %.3f r %.3f s %.3f f %.0f'%(ch,r,ss,f),'rms',np.sqrt((res(s.x)[:-1]**2).mean()))
    H={}
    for k in keys:
        R=cv2.Rodrigues(po[k][:3])[0]; H[k]=np.diag([f,f,1.])@np.c_[R[:,0],R[:,1],po[k][3:]]; H[k]=np.array([[1,0,576],[0,1,768],[0,0,1.]])@H[k]
    return (ch,r,ss),H
if __name__=='__main__':
    out={}
    for n,ks in (('qatlamli','AC'),('qoya','BD')):
        L,H=solve(ks); ch,r,s=L; S=320; W=int((2+r+.7)*S);Hh=int((2*ch+r+s+.7)*S)
        T=np.array([[1/S,0,-.4],[0,1/S,-.4],[0,0,1]]); v=[]
        for k in ks:
            im=cv2.imread(P[k][0]); w=cv2.warpPerspective(im,H[k]@T,(W,Hh),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP); cv2.imwrite(f'r_{k}.png',w)
            d=w.copy()
            for c,q in model(*L).items(): cv2.polylines(d,[np.int32((q+.4)*S)],True,(0,0,255),1)
            v.append(d)
        cv2.imwrite(f'v_{n}.jpg',np.hstack(v)); np.savez(f'L_{n}.npz',L=L,S=S,**{k:H[k] for k in ks})
