import pymupdf as fitz,json,collections,numpy as np
from fontTools.ttLib import TTFont
D0='/home/claude/dr/'; S={1:D0+'1. SPS Bruschatka qoliplari katalogi.pdf',2:D0+'2. SPS Fasad qoliplari katalogi.pdf',3:D0+'3. SPS Tayyor fasad katalogi.pdf',4:D0+'4. SPS Skameyka va zabor qoliplari katalogi.pdf'}
WN={400:'Regular',500:'Medium',600:'SemiBold',700:'Bold',800:'ExtraBold'}; AD={}
for w,n in WN.items():
    f=TTFont(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf'); cm=f.getBestCmap(); u=f['head'].unitsPerEm; hm=f['hmtx']; AD[w]={c:hm[g][0]/u for c,g in cm.items()}
def spans(p):
    # MuPDF matn qatlami ba'zi betda satrlarni tashlab yuboradi (2-katalog 80-bet) — iz (texttrace) dan olinadi
    st=sum(len(t.strip()) for t in p.get_text().split()); tr=sum(1 for s in p.get_texttrace() for c in s['chars'] if c[0]>32)
    if tr>st+12:
        for s in p.get_texttrace():
            ch=[dict(c=chr(c[0]),origin=c[2],bbox=c[3]) for c in s['chars'] if c[0]>32 and not 0xe000<=c[0]<=0xf8ff]
            r,g,b=(s['color']*3)[:3] if len(s['color'])==1 else s['color'][:3]
            if ch: yield dict(dir=s['dir']),dict(font=s['font'],size=s['size'],color=(round(r*255)<<16)|(round(g*255)<<8)|round(b*255),alpha=round(s.get('opacity',1)*255)),ch
        return
    for b in p.get_text('rawdict',flags=fitz.TEXT_PRESERVE_WHITESPACE)['blocks']:
        for l in b.get('lines',[]):
            for s in l['spans']:
                ch=[c for c in s['chars'] if c['c'].strip()]
                if ch: yield l,s,ch
def runs(d,i):
    out=[]
    for n,p in enumerate(d):
        L=[]
        for l,s,ch in spans(p):
            dx,dy=l['dir']; o=[(c['origin'][0]*dx+c['origin'][1]*dy) for c in ch]; q=ch[0]['origin']; per=-q[0]*dy+q[1]*dx
            end=max(c['bbox'][2]*dx+c['bbox'][3]*dy if dx>=0 else 0 for c in ch) if abs(dx)>.5 else max(o)+s['size']*.5
            L.append(dict(c=''.join(c['c'] for c in ch),o=o,per=per,dir=(round(dx,3),round(dy,3)),font=s['font'],size=s['size'],color=s['color'],alpha=s['alpha'],org=[list(c['origin']) for c in ch],bb=[list(c['bbox']) for c in ch],end=end))
        out.append(L)
    return out
if __name__=='__main__':
    for i in S:
        d=fitz.open(S[i]); R=runs(d,i); A=collections.defaultdict(lambda:collections.defaultdict(list)); Z=collections.defaultdict(list)
        for P in R:
            for r in P:
                if len(r['c'])<5: continue
                x=np.diff(r['o']); 
                for w in WN:
                    a=np.array([AD[w].get(ord(c),np.nan) for c in r['c'][:-1]]); ok=~np.isnan(a)
                    if ok.sum()<4: continue
                    # so'z oralig'i: katta qoldiq -> tashlanadi
                    X=np.c_[a[ok],np.ones(ok.sum())]; y=x[ok]; k=np.ones(len(y),bool)
                    for _ in range(4):
                        c,*_r=np.linalg.lstsq(X[k],y[k],rcond=None); e=np.abs(X@c-y); k=e<=max(np.median(e)*3,.02*r['size'])
                    A[r['font']][w].append((np.median(e)/r['size'],len(y))); 
                    if w==600: Z[r['font']].append((r['size'],c[0],c[1]/r['size']))
        for f in A:
            m={w:round(float(np.average([a for a,_ in v],weights=[b for _,b in v]))*1e3,2) for w,v in A[f].items()}; b=min(m,key=m.get); q=np.array(Z[f]); print(i,f,len(q),b,m,'size/true',np.round(np.median(q[:,0]/q[:,1]),2))
