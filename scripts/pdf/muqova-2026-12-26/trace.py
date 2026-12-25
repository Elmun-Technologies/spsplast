import numpy as np,potrace,cv2,json,cairosvg
from PIL import Image
im=np.array(Image.open('/home/claude/spsplast/public/images/brand/logo-ink.webp').convert('RGBA')).astype(np.float32); A=im[...,3]/255; R=((im[...,0]>150)&(im[...,1]<110)).astype(np.float32)
pad=20; f=6; up=lambda x: cv2.GaussianBlur(cv2.resize(np.pad(x,pad),None,fx=f,fy=f,interpolation=cv2.INTER_CUBIC),(0,0),4)
r=up(A*R); b=up(A*(1-R)); H,Wd=r.shape; cut=(pad+290)*f
def path(m):
    bm=potrace.Bitmap(~m); d=''
    for c in bm.trace(turdsize=100,alphamax=1.1,opttolerance=.8):
        s=c.start_point; d+=f'M{s.x:.1f} {s.y:.1f}'
        for k in c.segments: d+=(f'L{k.c.x:.1f} {k.c.y:.1f}L{k.end_point.x:.1f} {k.end_point.y:.1f}' if k.is_corner else f'C{k.c1.x:.1f} {k.c1.y:.1f} {k.c2.x:.1f} {k.c2.y:.1f} {k.end_point.x:.1f} {k.end_point.y:.1f}')
        d+='Z'
    return d
y=np.arange(H)[:,None]; T=lambda m:path(m)
o=dict(black=T((b>.5)&(y<cut)),red=T((r>.5)&(y<cut)),text=T((b>.5)&(y>=cut)),size=[Wd,H]); ys,xs=np.where(((b>.5)|(r>.5))&(y<cut)); o['mark']=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]; ys,xs=np.where((b>.5)|(r>.5)); o['all']=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
json.dump(o,open('logo.json','w')); print(o['mark'],o['all'],{k:len(o[k]) for k in('black','red','text')})
cairosvg.svg2png(bytestring=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {Wd} {H}"><rect width="{Wd}" height="{H}" fill="#fff"/><path d="{o["black"]}{o["text"]}" fill="#17181b" fill-rule="evenodd"/><path d="{o["red"]}" fill="#e1262d" fill-rule="evenodd"/></svg>'.encode(),write_to='logo_t.png',output_width=1400)
