# muqova (va orqa) betni almashtirish. swap.py site|light|print
import sys,os,pikepdf
from pikepdf import Name,Array,Dictionary
MM=72/25.4; C='/home/claude/spsplast/public/catalog/pdf/'; D='/home/claude/dr/'; O='/home/claude/w/cov/out/'
S={1:'sps-qoliplar-katalogi.pdf',2:'sps-fasad-dekori-qoliplari.pdf',3:'sps-katalog-fasad-mahsulot.pdf',4:'sps-yevrozabor-qoliplari.pdf'}
L={1:'1. SPS Bruschatka qoliplari katalogi.pdf',2:'2. SPS Fasad qoliplari katalogi.pdf',3:'3. SPS Tayyor fasad katalogi.pdf',4:'4. SPS Skameyka va zabor qoliplari katalogi.pdf'}
P={1:'1. Bruschatka qoliplari BOSMA.pdf',2:'2. Fasad qoliplari BOSMA.pdf',3:'3. Tayyor fasad BOSMA.pdf',4:'4. Skameyka va zabor qoliplari BOSMA.pdf'}
def put(d,pg,cov,mode):
    src=pikepdf.open(cov); assert len(src.pages)==1; f=d.copy_foreign(src.pages[0].as_form_xobject()); T=[float(v) for v in pg.trimbox]; M=[float(v) for v in pg.mediabox]; w,h=T[2]-T[0],T[3]-T[1]
    sx,sy=w/(297*MM),h/(210*MM); bw,bh=float(f.BBox[2]),float(f.BBox[3]); px,py=307*MM/bw,220*MM/bh; tx,ty=T[0]-5*MM*sx,T[1]-5*MM*sy
    c=(3*MM if mode=='print' else 0); K=[T[0]-c,T[1]-c,w+2*c,h+2*c] if mode=='print' else [M[0],M[1],M[2]-M[0],M[3]-M[1]]
    if mode=='print': assert 5*MM*sx>=3*MM
    ops=f'q {K[0]:.4f} {K[1]:.4f} {K[2]:.4f} {K[3]:.4f} re W n {sx*px:.6f} 0 0 {sy*py:.6f} {tx:.4f} {ty:.4f} cm /C Do Q\n'
    if mode=='print':
        o=T[0]; m=o-3*MM; g=2.; X2,Y2=M[2],M[3]; ops+='q 0.25 w 1 1 1 1 K\n'
        for x in(T[0],T[2]): ops+=f'{x:.4f} 0 m {x:.4f} {m-g:.4f} l S {x:.4f} {Y2-m+g:.4f} m {x:.4f} {Y2:.4f} l S\n'
        for y in(T[1],T[3]): ops+=f'0 {y:.4f} m {m-g:.4f} {y:.4f} l S {X2-m+g:.4f} {y:.4f} m {X2:.4f} {y:.4f} l S\n'
        ops+='Q\n'
    pg.obj.Contents=d.make_stream(ops.encode()); pg.obj.Resources=Dictionary(XObject=Dictionary(C=f))
    for k in('/Annots','/Group'):
        if k in pg.obj: del pg.obj[k]
def link(d,pg):   # orqa muqovadagi sayt/QR bosiladigan bo'lsin (telefon nusxasi)
    T=[float(v) for v in pg.trimbox]; s=(T[2]-T[0])/297; x0=T[0]+206*s; x1=T[2]-8*s; pg.obj.Annots=d.make_indirect(Array([Dictionary(Type=Name.Annot,Subtype=Name.Link,Rect=Array([x0,T[1]+8*s,x1,T[1]+42*s]),Border=Array([0,0,0]),A=Dictionary(S=Name.URI,URI='https://spsplast.uz'))]))
if __name__=='__main__':
    mode=sys.argv[1]; os.makedirs(O+mode,exist_ok=True)
    for i in(1,2,3,4):
        n={'site':S,'light':L,'print':P}[mode][i]; q={'site':C,'light':D,'print':D+'bosma/'}[mode]
        q=(sys.argv[2] if len(sys.argv)>2 and mode=='print' and i==2 else q+n); d=pikepdf.open(q); N=len(d.pages); v='light' if mode=='light' else 'max'
        put(d,d.pages[0],f'fin/front{i}_{v}.pdf',mode)
        if i!=4:
            put(d,d.pages[-1],f'fin/back{i}_{v}.pdf',mode)
            if mode!='print': link(d,d.pages[-1])
        d.docinfo['/Title']={1:'SPS Plast — Формы для тротуарной плитки',2:'SPS Plast — Fasad qoliplari',3:'SPS Plast — Готовые фасадные элементы',4:'SPS Plast — Формы для еврозаборов и скамеек'}[i]
        d.remove_unreferenced_resources(); d.save(O+mode+'/'+n,object_stream_mode=pikepdf.ObjectStreamMode.generate); assert len(pikepdf.open(O+mode+'/'+n).pages)==N; print(mode,i,N,round(os.path.getsize(q)/1e6,2),'->',round(os.path.getsize(O+mode+'/'+n)/1e6,2))
