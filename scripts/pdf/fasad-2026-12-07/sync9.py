# 2026-12-09: (1) qolip katalogi 51-bet KRN-011 chizmasi (pog'onali), (2) mahsulot katalogida tuzatilgan chizmalar, KPL-008 o'lchami, KPL-001 sahnasi
#   python3 sync9.py <qolip MAX 89 bet> <mahsulot MAX> <qolip chiqish> <mahsulot chiqish>
import sys, re, pikepdf
import build9 as B
from build9 import glyphs, ptxt
q=pikepdf.open(sys.argv[1]); p=pikepdf.open(sys.argv[2])
def own(pg): pg.obj.Resources=pikepdf.Dictionary(pg.Resources); pg.Resources.XObject=pikepdf.Dictionary(pg.Resources.XObject)
pg=q.pages[50]; own(pg); B.put_panel(q,pg,B.SKETCH('KRN-011'))
for pn,code in ((47,'KRN-004-18'),(49,'KRN-003'),(50,'KRN-002'),(62,'NL-003'),(63,'NL-002'),(81,'KPL-001'),(82,'KPL-003'),(84,'KPL-004'),(85,'KPL-005'),(87,'KPL-006'),(88,'KPL-008')):
    pg=p.pages[pn-1]; own(pg); bl,_=B.blocks(pg); t=[b['text'] for b in bl]; D=int(t[t.index('ТОЛЩИНА')+1].split()[0]); B.put_panel(p,pg,B.SKETCH(code,D)); print('chizma',pn,code,D)
lib=glyphs.Lib(p); pg=p.pages[87]; pg.obj.Contents=p.make_stream(pg.Contents.read_bytes())
B.setb(p,pg,lib,lambda b:b['text']=='500'+B.X9+'1200','125'+B.X9+'350')
pg=p.pages[62]; pg.obj.Contents=p.make_stream(pg.Contents.read_bytes()); bl,_=B.blocks(pg); t=[b['text'] for b in bl]; old=t[t.index('ТОЛЩИНА')+1]
B.setb(p,pg,lib,lambda b:b['text']==old and b['tm'][4]>280,'50 мм')
# KPL-001 sahnasi: qolip katalogi 71-betdan
src=q.pages[70]; dst=p.pages[80]; own(dst); scs,sit=B.cms(src); sr=B.role(sit); dcs,dit=B.cms(dst); dr=B.role(dit)
dst.Resources.XObject[dr['scene']['k']]=p.copy_foreign(src.Resources.XObject[sr['scene']['k']])
arrow=re.search(rb'% sps-strelka\n.*? f Q\n',scs,flags=re.S); dcs=re.sub(rb'% sps-strelka\n.*? f Q\n',b'',dcs,flags=re.S)
dst.obj.Contents=p.make_stream(dcs); dcs,dit=B.cms(dst); m=B.role(dit)['scene']['m']; sm=sr['scene']['m']
end=dcs.find(b'Do\nQ\n',m.start())+5
dcs=dcs[:m.start()]+scs[sm.start():sm.start(5)]+dr['scene']['k'].encode()+b' Do\nQ\n'+(arrow.group(0) if arrow else b'')+dcs[end:]
dst.obj.Contents=p.make_stream(dcs)
q.save(sys.argv[3]); p.save(sys.argv[4]); print('ok')
