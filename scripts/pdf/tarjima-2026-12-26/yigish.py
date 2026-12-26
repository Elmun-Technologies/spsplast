import pikepdf,os,swap
from swap import put,link
import re,sys
sys.path.insert(0,'/home/claude/w/i18n')
from units import S as SRC
from pikepdf import Name,Array,Dictionary
def loc(u,LG):
    n=re.sub(r'(spsplast\.uz)/(ru|uz|en)(/|$)',r'\1/%s\3'%LG,u); m=re.match(r'https://spsplast\.uz/(3d|q)/',n)
    return n+'?l='+LG if m and not (LG=='ru' and m[1]=='3d') and not (LG=='uz' and m[1]=='q') else n
def annots(d,src,LG):
    idx={p.obj.objgen:k for k,p in enumerate(src.pages)}
    for k,(p,q) in enumerate(zip(d.pages,src.pages)):
        L=[]
        for a in q.obj.get('/Annots',[]):
            D=Dictionary(Type=Name.Annot,Subtype=Name.Link,Rect=Array([float(v) for v in a.Rect]),Border=Array([0,0,0]))
            if '/A' in a and '/URI' in a.A: D.A=Dictionary(S=Name.URI,URI=loc(str(a.A.URI),LG))
            else:
                t=a.get('/Dest') if '/Dest' in a else a.A.D
                if not isinstance(t,Array): raise SystemExit(f'dest {t}')
                D.Dest=Array([d.pages[idx[t[0].objgen]].obj,Name.Fit])
            L.append(D)
        if L: p.obj.Annots=d.make_indirect(Array(L))
        elif '/Annots' in p.obj: del p.obj['/Annots']
OUT={'Muqova':('Обложка','Cover'),'Kompaniya haqida':('О компании','About us'),'Devorlar':('Стены','Walls'),'Montaj':('Монтаж','Installation'),'Yoʻriqnoma':('Как пользоваться','Guide'),'Termopanel':('Термопанель','Thermal panel'),'Bilayn':('Билайн','Beeline'),'Fasad dekori':('Фасадный декор','Facade decor'),'Karniz':('Карниз','Cornice'),'Tyaga':('Тяга','Moulding'),'Pilyastra va nalichnik':('Пилястра и наличник','Pilaster and trim'),'Kapitel va baza':('Капитель и база','Capital and base'),'Sokol':('Цоколь','Plinth'),'Aloqa':('Контакты','Contacts')}
I='/home/claude/w/i18n/o/'; O='/home/claude/w/i18n/final/'; os.makedirs(O,exist_ok=True)
TI={(1,'uz'):'Trotuar plitkasi qoliplari',(1,'en'):'Paving stone molds',(2,'ru'):'Формы для фасада',(2,'en'):'Facade molds',(3,'uz'):'Tayyor fasad elementlari',(3,'en'):'Finished facade elements',(4,'uz'):'Yevropanjara va skameyka qoliplari',(4,'en'):'Concrete fence and bench molds'}
for (i,l),t in TI.items():
    d=pikepdf.open(f'{I}{i}_{l}.pdf'); N=len(d.pages); src=pikepdf.open(SRC[i]); annots(d,src,l); put(d,d.pages[0],f'fin/front{i}_light_{l}.pdf','light')
    if i!=4: put(d,d.pages[-1],f'fin/back{i}_light_{l}.pdf','light'); link(d,d.pages[-1])
    if '/Outlines' in d.Root:
        with d.open_outline() as ol:
            for it in ol.root: it.title=OUT[it.title][l=='en']
    d.docinfo['/Title']='SPS Plast — '+t; d.Root.Lang=l; d.remove_unreferenced_resources(); f=f'{O}{i}_{l}.pdf'; d.save(f,object_stream_mode=pikepdf.ObjectStreamMode.generate); print(i,l,N,round(os.path.getsize(f)/1e6,1),sum(len(p.obj.get('/Annots',[])) for p in d.pages))
