import pymupdf as fitz,sys,re,os,math,uharfbuzz as hb,collections
from units import S,WN; from group import UN; from res import tr
CAT=int(sys.argv[1]); LG=sys.argv[2]; PG=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 and sys.argv[3]!='all' else None
SRC={1:'ru',2:'uz',3:'ru',4:'ru'}[CAT]; LI={('ru','uz'):0,('ru','en'):1,('uz','ru'):0,('uz','en'):1}[(SRC,LG)]
OT='/usr/share/fonts/opentype/inter/Inter-%s.otf'; FN={w:fitz.Font(fontfile=OT%n) for w,n in WN.items()}; HB={w:hb.Font(hb.Face(open(OT%n,'rb').read())) for w,n in WN.items()}; UP=HB[400].face.upem
import functools
@functools.lru_cache(100000)
def adv(t,w):
    b=hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(HB[w],b,{'kern':True,'liga':False,'calt':False,'ccmp':False}); return tuple(p.x_advance/UP for p in b.glyph_positions)
def width(t,w,z,ls): return sum(adv(t,w))*z+ls*z*max(0,len(t)-1)
def toks(t,w):   # **qalin** -> [(so'z,vazn)]
    o=[];b=False
    for i,p in enumerate(t.split('**')):
        for x in p.split(' '):
            if x: o.append((x,600 if i%2 else w))
    return o
def wrap(t,w,z,ls,W):
    sp=adv(' ',w)[0]*z+ls*z; L=[[]]; x=0
    for wd,ww in toks(t,w):
        a=width(wd,ww,z,ls)
        if L[-1] and x+sp+a>W: L.append([]); x=0
        x+=(sp if L[-1] else 0)+a; L[-1].append((wd,ww))
    return L
RIGHT={'Metall ilgak (agraf)','Yelim','Devor','АССОРТИМЕНТ','НА КАКИЕ СТЕНЫ МОНТИРУЮТСЯ ТЕРМОПАНЕЛИ','СОВРЕМЕННЫЙ СТАНДАРТ ФАСАДНОЙ ОТДЕЛКИ','ПРОИЗВОДСТВО · ТАШКЕНТ@1','САЙТ@3-103'}
CENT={'TERIB KOʻRING','BATAFSIL','НА САЙТЕ','2 боковины + рейки','вид сверху и сбоку','Скамейка@0'}
rep=[]
import segno,cv2,numpy as np
DET=cv2.QRCodeDetector()
def loc(u):
    n=re.sub(r'(spsplast\.uz)/(ru|uz|en)(/|$)',r'\1/%s\3'%LG,u)
    m=re.match(r'https://spsplast\.uz/(3d|q)/',n)
    if m and not (LG=='ru' and m[1]=='3d') and not (LG=='uz' and m[1]=='q'): n+='?l='+LG
    return n
def qrs(p,pn):
    for l in p.get_links():
        u=l.get('uri'); 
        if not u or loc(u)==u: continue
        n=loc(u); r=fitz.Rect(l['from']); Z=600/72; px=p.get_pixmap(matrix=fitz.Matrix(Z,Z),clip=r,alpha=False); a=np.frombuffer(px.samples,np.uint8).reshape(px.h,px.w,3); gr=cv2.cvtColor(a,cv2.COLOR_RGB2GRAY)
        k=.5; ok,pts=DET.detect(cv2.copyMakeBorder(cv2.resize(gr,None,fx=k,fy=k,interpolation=3),20,20,20,20,cv2.BORDER_CONSTANT,value=255))
        if not ok: rep.append((pn+1,'QR topilmadi',u,'')); continue
        q=(pts[0]-20)/k; x0,y0=q.min(0); x1,y1=q.max(0); e=(x1-x0)*.02; sub=gr[max(0,int(y0-e)):int(y1+e)+1,max(0,int(x0-e)):int(x1+e)+1]<110; ys,xs=np.where(sub); ox,oy=max(0,int(x0-e)),max(0,int(y0-e))
        b=fitz.Rect(px.x/Z+(xs.min()+ox)/Z,px.y/Z+(ys.min()+oy)/Z,px.x/Z+(xs.max()+1+ox)/Z,px.y/Z+(ys.max()+1+oy)/Z)
        cs=a[max(0,int(y0-e)):int(y1+e),max(0,int(x0-e)):int(x1+e)].reshape(-1,3); lum=cs.sum(1); bg=tuple(float(v)/255 for v in np.median(cs[lum>np.percentile(lum,70)-1],0)); fg=tuple(float(v)/255 for v in np.median(cs[lum<np.percentile(lum,25)+1],0))
        c=segno.make(n,error='m',boost_error=False); M=[list(x) for x in c.matrix]; N=len(M); m=b.width/N; mh=b.height/N
        sh=p.new_shape(); sh.draw_rect(b+(-.15,-.15,.15,.15)); sh.finish(fill=bg,color=None,width=0); 
        for i,row in enumerate(M):
            j=0
            while j<N:
                if row[j]:
                    j2=j
                    while j2<N and row[j2]: j2+=1
                    sh.draw_rect(fitz.Rect(b.x0+j*m,b.y0+i*mh,b.x0+j2*m+.02,b.y0+(i+1)*mh+.02)); j=j2
                else: j+=1
        sh.finish(fill=fg,color=None,width=0); sh.commit(); l2=dict(l); p.delete_link(l); p.insert_link({'kind':fitz.LINK_URI,'from':r,'uri':n})
def do(doc,pn,out):
    p=doc[pn]; U=UN[CAT][pn]; last=len(UN[CAT])-1
    dr=p.get_drawings(); R=p.rect; area=R.width*R.height
    rects=[(d['rect'],d.get('fill'),d.get('color'),d.get('width')) for d in dr if d['rect'].width>1 or d['rect'].height>1]
    fills=[r for r in rects if r[1] is not None and r[0].width>6 and r[0].height>6 and r[0].width*r[0].height<area*.9]
    rules=[r[0] for r in rects if (r[0].height<1.6 and r[0].width>8) or (r[0].width<1.6 and r[0].height>8)]
    imgs=[fitz.Rect(i['bbox']) for i in p.get_image_info()]
    LN=[(g,u) for u in U for g in u]
    todo=[]; dots={}; code={}
    for u in U:
        k=' '.join(g['t'] for g in u); t=tr(CAT,k,LI)
        if t is None: t='|'.join(tr(CAT,g['t'],LI) for g in u); 
        if t==k or (len(u)>1 and t.replace('|',' ')==k): continue
        todo.append((u,k,t))
    if CAT==3 and pn==4:   # mundarija: nomdan keyingi kod ham siljiydi
        for u,k,t in todo:
            for q,v in LN:
                if re.fullmatch(r'[A-Z]{1,3}-?\d+',q['t']) and abs(q['per']-u[0]['per'])<1 and 0<q['x0']-u[0]['x1']<8: code[id(u)]=q
    for g,u in LN:
        if g['t']=='.':
            for v,k,t in todo:
                e=v[-1]
                if abs(e['per']-g['per'])<1 and -.3<(g['x0']-e['x1'])/e['size']<.35: dots[id(v)]=g; break
    qrs(p,pn)
    if CAT==3 and pn==3:   # xarita — rasm, yorliqlari qayta yoziladi
        ox,oy=1648,125
        for ru_,(x,y,w_,h_) in {'Россия':(154,121,167,65),'Казахстан':(1292,354,242,63),'Кыргызстан':(1393,768,247,67),'Армения':(87,958,238,61),'Таджикистан':(1204,1034,261,67),'Афганистан':(1119,1144,236,63),'Грузия':(170,797,164,63),'Азербайджан':(569,895,267,61),'ТАШКЕНТ':(1076,758,224,76),'Беларусь':(-188,215,200,65)}.items():
            r=fitz.Rect((x+ox)*.24,(y+oy)*.24,(x+w_+ox)*.24,(y+h_+oy)*.24); t=tr(3,ru_,LI); red=ru_=='ТАШКЕНТ'; z=8.6 if red else 7.9; wt=700 if red else 600
            while width(t,wt,z,0)>r.width-5: z-=.1
            p.draw_rect(r,color=None,fill=(.886,.063,.094) if red else (1,1,1),width=0); T=fitz.TextWriter(p.rect); xx=(r.x0+r.x1)/2-width(t,wt,z,0)/2
            for ch,a_ in zip(t,adv(t,wt)): T.append((xx,(r.y0+r.y1)/2+.36*z),ch,font=FN[wt],fontsize=z); xx+=a_*z
            T.write_text(p,color=(1,1,1) if red else (.1,.1,.1))
    if not todo: return
    nl=len(p.get_links())
    for u,k,t in todo:
        for g in u+([dots[id(u)]] if id(u) in dots else [])+([code[id(u)]] if id(u) in code else []):
            y0=min(b[1] for b in g['bb']); y1=max(b[3] for b in g['bb']); h=y1-y0; b0=min(b[0] for b in g['bb']); b1=max(b[2] for b in g['bb'])
            yb=g['per']; yy=yb-.30*g['size']; p.add_redact_annot(fitz.Rect(b0+.05,yy-.06*g['size'],b1-.05,yy+.06*g['size']))
    lk=p.get_links(); p.apply_redactions(images=0,graphics=0,text=0)
    if len(p.get_links())<nl:
        have={(l.get('uri'),tuple(round(v) for v in l['from'])) for l in p.get_links()}
        for l in lk:
            if (l.get('uri'),tuple(round(v) for v in l['from'])) not in have: p.insert_link(l)
    TW=collections.OrderedDict()
    def put(tk,x,y,z,ls,col,al):
        for i,(wd,w) in enumerate(tk):
            if i: x+=adv(' ',w)[0]*z+ls*z
            T=TW.setdefault((col,al),fitz.TextWriter(R))
            for ch,a in zip(wd,adv(wd,w)): T.append((x,y),ch,font=FN[w],fontsize=z); x+=a*z+ls*z
        return x-ls*z
    shp=[]
    for u,k,t in todo:
        g=u[0]; z=g['size']; w=g['w']; ls=max(-.04,round(sum(q['ls'] for q in u)/len(u),3)); ls=0 if abs(ls)<.004 else ls; col=g['color']; al=g['alpha']/255
        x0=min(q['x0'] for q in u); x1=max(q['x1'] for q in u); y=u[0]['per']; ld=(u[-1]['per']-u[0]['per'])/(len(u)-1) if len(u)>1 else z*(1.12 if z>14 else 1.5)
        mid=y-.36*z; al_='l'
        # chip / tugma: matnni o'rab turgan kichik to'rtburchak
        chip=None
        for r,f,c,wd in rects:
            if r.x0<=x0+.5 and r.x1>=x1-.5 and r.y0<mid<r.y1 and z*1.2<r.height<z*4.6 and (r.width<(x1-x0)+z*7 or (CAT==3 and pn==7)) and len(u)==1:
                if chip is None or r.width<chip[0].width: chip=(r,f,c,wd)
        if k in CENT or (k in('НОВИНКА','КОЛЛЕКЦИЯ') and not chip): al_='c'
        if k in RIGHT or f'{k}@{CAT}' in RIGHT or f'{k}@{CAT}-{pn+1}' in RIGHT: al_='r'
        if (CAT==1 and pn==126 and k in('ПРОДАЖИ','ОФИС','INSTAGRAM')) or (CAT==3 and pn==102 and k in('ПРОДАЖИ · WHATSAPP','ПРОДАЖИ','ОФИС','TELEGRAM','INSTAGRAM','САЙТ')) or (CAT==4 and pn==25 and k in('ПРОДАЖИ','ОФИС','INSTAGRAM')): al_='r'
        if CAT==2 and k in('Termopanel','Penoplast asos') and pn==3 and w==600: al_='l'
        cx=(x0+x1)/2
        # to'siqlar: o'ngdagi matn, rasm, vertikal chegara
        n0=y-z; n1=u[-1]['per']+.25*z; lim=R.x1-14
        for q,v in LN:
            if v is u or q is dots.get(id(u)) or q is code.get(id(u)): continue
            if q['per']-.9*q['size']<n1 and q['per']+.2*q['size']>n0 and q['x0']>x1-.5: lim=min(lim,q['x0']-max(3,.7*z))
        tile=lambda r:any(abs(q.x0-r.x1)<1.5 and abs(q.y0-r.y0)<2 and abs(q.width-r.width)<2 for q in imgs) or any(abs(q.x1-r.x0)<1.5 and abs(q.y0-r.y0)<2 and abs(q.width-r.width)<2 for q in imgs)
        for r in [q for q in imgs if not tile(q)]+[f[0] for f in fills]:
            if r.y0<n1-.2*z and r.y1>n0+.2*z:
                if r.x0>x1-1: lim=min(lim,r.x0-max(3,.6*z))
                elif r.x0<=x0+1 and r.x1>=x1-1 and r.width*r.height<area*.85: lim=min(lim,r.x1-max(3,.8*z))
        lim=max(lim,x1)
        below=1e9
        for q,v in LN:
            if v is u: continue
            if q['per']>u[-1]['per']+.5 and q['x0']<max(x1,x0+20) and q['x1']>x0: below=min(below,q['per']-q['size']-u[-1]['per'])
        for r in rules+imgs+[f[0] for f in fills]:
            if r.y0>u[-1]['per'] and r.x0<x1 and r.x1>x0: below=min(below,r.y0-u[-1]['per']-.35*z)
        seg=t.split('|'); par=len(u)>1 and '|' not in t and len(k)>30; note=''
        if chip:
            W=width(t,w,z,ls); r,f,c,wd=chip; pad=max(x0-r.x0,1.5); pr=max(r.x1-x1,1.5)
            if W>r.width-2*min(pad,pr)*.72:
                if f is not None and not (CAT==3 and pn==7):
                    nw=min(W+pad+pr,lim+z*3-r.x0); nr=fitz.Rect(r.x0,r.y0,r.x0+W+pad+pr,r.y1); shp.append((nr,f,c,wd)); r=nr; note='chip+'
                else:
                    while W>r.width-3 and z>g['size']*.7: z*=.98; W=width(t,w,z,ls)
            cy=y; put(toks(t,w),(r.x0+r.x1)/2-W/2,cy,z,ls,col,al); 
            if note: rep.append((pn+1,note,k,t))
            continue
        if par:
            ok=False; best=None
            for f in(1,.97,.94,.91,.88,.85):
                for wk in(1.015,1.05,1.09):
                    W0=min((x1-x0)*wk,lim-x0); L=wrap(t,w,z*f,ls,W0); extra=(len(L)-len(u))*ld
                    if len(L)<=len(u): ok=True; break
                if not ok:
                    W0=min((x1-x0)*1.03,lim-x0); L=wrap(t,w,z*f,ls,W0)
                    if (len(L)-len(u))*ld<below-.1*z: ok=True
                if ok: break
            if f<1 or not ok: rep.append((pn+1,f'par {f} {len(L)}/{len(u)}'+('' if ok else ' SIGMADI'),k[:50],t[:60]))
            z*=f
            for j,l in enumerate(L):
                W=sum(width(a,b,z,ls) for a,b in l)+(len(l)-1)*(adv(' ',w)[0]*z+ls*z); xx={'l':x0,'c':cx-W/2,'r':x1-W}[al_]; xe=put(l,xx,y+j*ld,z,ls,col,al)
        else:
            # bir satr(lar)
            if len(seg)==1 and len(u)>1:   # qisqa sarlavha: asl satrlar soniga bo'lish
                L=wrap(t,w,z,ls,max(x1-x0,1)*1.05); seg=[' '.join(a for a,_ in l) for l in L]
            f=1.; l2=ls; room=(lim-x0) if al_=='l' else (x1-R.x0-10 if al_=='r' else 1e9)
            need=max(width(s,w,z,ls) for s in seg)
            if need>room and ls>.08: l2=max(ls*.45,.06)
            if max(width(s,w,z,l2) for s in seg)>room and len(seg)==1 and len(t)>24 and below>ld*1.02:
                L=wrap(t,w,z,l2,room); 
                if (len(L)-1)*ld<below: seg=[' '.join(a for a,_ in l) for l in L]; l2=ls if max(width(s,w,z,ls) for s in seg)<=room else l2
            while len(t)>2 and max(width(s,w,z*f,l2) for s in seg)>room and f>.72: f-=.01
            if len(seg)>len(u) and (len(seg)-len(u))*ld>below: rep.append((pn+1,f'satr {len(seg)}>{len(u)} past {below:.0f}',k[:50],t[:60]))
            if len(t)>2 and (f<.93 or max(width(s,w,z*f,l2) for s in seg)>room+.5): rep.append((pn+1,f'kichik {f:.2f}',k[:50],t[:60]))
            z*=f
            if len(u)>1 and len(seg)==len(u): ys=[q['per'] for q in u]
            else: ys=[y+j*ld for j in range(len(seg))]
            for s,yy in zip(seg,ys):
                W=width(s,w,z,l2); xx={'l':x0,'c':cx-W/2,'r':x1-W}[al_]; xe=put(toks(s,w),xx,yy,z,l2,col,al)
            y=ys[0]; ld=ys[1]-ys[0] if len(ys)>1 else ld; L=seg
        if id(u) in code:
            d=code[id(u)]; put([(d['t'],d['w'])],xe+d['x0']-u[0]['x1'],d['per'],d['size'],d['ls'],d['color'],d['alpha']/255)
        if id(u) in dots:
            d=dots[id(u)]; yl=(ys[-1] if not par else y+(len(L)-1)*ld); put([('.',d['w'])],xe+max(-.02,min(.05,(d['x0']-u[-1]['x1'])/u[-1]['size']))*z,yl,z,0,d['color'],1)
    for nr,f,c,wd in shp: p.draw_rect(nr,color=None,fill=f,width=0,overlay=True)
    for (col,al),T in TW.items(): T.write_text(p,color=((col>>16&255)/255,(col>>8&255)/255,(col&255)/255),opacity=al if al<1 else 1,overlay=True)
if __name__=='__main__':
    d=fitz.open(S[CAT]); N=len(d); os.makedirs('o',exist_ok=True)
    for n in range(N):
        if PG and n+1 not in PG: continue
        if n==0 or (n==N-1 and CAT!=4): continue
        do(d,n,None)
    if PG: d.select([x-1 for x in PG])
    d.subset_fonts(); fn=f'o/{CAT}_{LG}'+('_t' if PG else '')+'.pdf'; d.save(fn,garbage=3,deflate=True,use_objstms=1); print(fn,round(os.path.getsize(fn)/1e6,2))
    for r in rep: print(*r,sep=' | ')
