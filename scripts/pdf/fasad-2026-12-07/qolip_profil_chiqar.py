import subprocess, json, numpy as np
from PIL import Image
from scipy import ndimage as ndi
PDF='/home/claude/outputs/SPS_fasad_qoliplar_katalogi_MAX.pdf'
# code: (page, W, D, ori, L)
C0={'KRN-001':(41,180,70,'v',1200),'KRN-003':(42,180,60,'v',1200),'KRN-002':(43,180,55,'v',1200),'KRN-009':(49,250,75,'v',1200),
   'KRN-011':(51,450,115,'v',1200),'KRN-012':(52,180,65,'v',1200),'NL-002':(55,150,50,'v',1200),'PL-005':(60,300,60,'h',1200),'KPL-008':(78,125,85,'v',350)}
C=dict(C0); C.update({'KRN-005':(45,350,125,'v',1200),'KRN-007':(46,350,115,'v',1200),'KRN-010':(50,200,70,'v',1200),'NL-003':(54,150,60,'v',1200),
 'PL-002':(56,400,40,'h',1200),'PL-014':(67,400,40,'h',1200),'PL-016':(70,300,60,'h',1200),'KPL-007':(76,125,65,'v',400)})
out={}; dbg=[]
for code,(pg,W,D,ori,L) in C.items():
    subprocess.run(['pdftoppm','-r','300','-f',str(pg),'-l',str(pg),'-gray','-png',PDF,f'sk{pg}'],check=True)
    import glob; f=glob.glob(f'sk{pg}-*.png')[0]; im=np.asarray(Image.open(f).convert('L')).astype(float)
    S=3.0; x0,x1,y0,y1=int(40*S),int(225*S),int(612*S),int(796*S)
    box=im[y0:y1,x0:x1]; m=box<100
    m=ndi.binary_opening(m,iterations=3)
    lab,n=ndi.label(m); sizes=ndi.sum(m,lab,range(1,n+1)); k=1+int(np.argmax(sizes)); mm=lab==k
    ys,xs=np.where(mm); bx0,bx1,by0,by1=xs.min(),xs.max(),ys.min(),ys.max()
    sub=mm[by0:by1+1,bx0:bx1+1]
    if ori=='v':   # rows = width, z = filled px in row (from left)
        zpx=sub.sum(1).astype(float); wpx=sub.shape[0]; dpx=sub.shape[1]
        zw=np.interp(np.linspace(0,wpx-1,int(W)+1),np.arange(wpx),zpx)*D/dpx
    else:          # cols = width, z = filled px in column
        zpx=sub.sum(0).astype(float); wpx=sub.shape[1]; dpx=sub.shape[0]
        zw=np.interp(np.linspace(0,wpx-1,int(W)+1),np.arange(wpx),zpx)*D/dpx
    out[code]=dict(zw=[round(float(z),2) for z in zw],W=W,L=L)
    print(code,'bbox px',sub.shape,'ratio',round(sub.shape[0]/sub.shape[1],2),'expected',round(W/D,2) if ori=='v' else round(D/W,3),'zmax',round(zw.max(),1),'zmin',round(zw.min(),1))
    dbg.append(Image.fromarray((sub*255).astype('uint8')))
json.dump(out,open('neg_prof2.json','w'))
H=260; sheet=Image.new('L',(sum(int(d.width*H/d.height) if d.height>d.width else int(d.width*H/d.height) for d in dbg)+10*len(dbg),H),128)
x=0
for d in dbg:
    d=d.resize((max(1,min(400,int(d.width*H/d.height))),H)); sheet.paste(d,(x,0)); x+=d.width+10
sheet.save('prof_dbg2.png')
