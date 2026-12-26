import pymupdf as fitz,sys
def rows(p):
    o=[]
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            s=[x for x in l['spans'] if x['text'].strip()]
            if s: z=s[0]['size']; y=s[0]['origin'][1]; o.append((fitz.Rect(min(x['bbox'][0] for x in s),y-.7*z,max(x['bbox'][2] for x in s),y+.05*z) if abs(l['dir'][0])>.5 else fitz.Rect(l['bbox']),''.join(x['text'] for x in s).strip(),round(z,1)))
    return o
for a,b in(('1_uz',1),('1_en',1),('2_ru',2),('2_en',2),('3_uz',3),('3_en',3),('4_uz',4),('4_en',4)):
    from units import S
    d=fitz.open(f'final/{a}.pdf'); e=fitz.open(S[b]); n=0
    for k in range(len(d)):
        def ov(R): return [(x[1][:32],y[1][:32]) for i,x in enumerate(R) for y in R[i+1:] if (x[0]&y[0]).width>1.2 and (x[0]&y[0]).height>.25*min(x[0].height,y[0].height) and not (x[0]&y[0]).is_empty]
        o=ov(rows(d[k])); q=len(ov(rows(e[k])))
        if len(o)>q: print(a,k+1,o[:4]); n+=1
        for r,t,z in rows(d[k]):
            if r.x1>d[k].rect.x1-4: print(a,k+1,'CHET',t[:40])
    print(a,'muammoli bet',n)
