import re
from tr_ru import D,NAMES; from tr_uz import E
CYR=re.compile('[а-яёА-ЯЁ]'); LAT=re.compile(r'[A-Za-zʻʼ]')
LET={'А':'A','Б':'B','В':'C','Г':'D','Д':'E'}
def ru(cat,t,L):   # L: 0 uz, 1 en
    if not CYR.search(t): 
        return re.sub(r'(\d),(\d)',r'\1.\2',t) if L and re.search(r'\d,\d',t) and not re.search('[A-Za-z]{3}',t) else t
    if t in D: return D[t][L]
    if t in NAMES[cat]: return NAMES[cat][t][L]
    if t in LET: return LET[t]
    c=(lambda x:x.replace(',','.')) if L else (lambda x:x)
    m=re.fullmatch(r'([\d .,+]+) (шт|г|мм|ММ)',t)
    if m: return c(m[1])+' '+{'шт':('dona','pcs'),'г':('g','g'),'мм':('mm','mm'),'ММ':('MM','MM')}[m[2]][L]
    m=re.fullmatch(r'(\d+) (ячейк\w+|ячеек|ЯЧЕЕК|ЯЧЕЙКИ)',t)
    if m: up=m[2].isupper(); r=m[1]+' '+('katak','cells')[L]; return r.upper() if up else r
    m=re.fullmatch(r'(\d+) МОДЕЛ\w+',t)
    if m: return m[1]+(' MODEL',' MODELS')[L]
    m=re.fullmatch(r'СТР\. ([\d–]+)',t)
    if m: return (m[1]+'-BETLAR','PP. '+m[1])[L]
    m=re.fullmatch(r'РАЗДЕЛ (\d+)',t)
    if m: return (m[1]+'-BOʻLIM','SECTION '+m[1])[L]
    m=re.fullmatch(r'([\d,×]+) (.+)',t)
    if m:
        if re.fullmatch(r'Х ?\d',m[2]): return c(m[1])+' × '+m[2][1:].strip()
        r=ru(cat,m[2],L); 
        if r: return c(m[1])+' '+r
    m=re.fullmatch(r'([\d,×]+) ?Х ?(\d)',t)
    if m: return c(m[1])+' × '+m[2]
    if t.startswith('· '):
        r=ru(cat,t[2:],L); return r and '· '+r
    if ' · ' in t:
        P=[ru(cat,x,L) for x in t.split(' · ')]
        if all(P): return ' · '.join(P)
    for m in re.finditer(r'\. (?=[А-ЯЁ])',t):
        a,b=D.get(t[:m.start()+1]),D.get(t[m.end():])
        if a and b: return a[L]+' '+b[L]
    return None
SQ={re.sub(r'\s','',k):k for k in E}
def uz(t,L):       # L: 0 ru, 1 en
    t=t.replace('\ue09f','×').replace('- betlar','-betlar'); t=re.sub(r'(\d)mm$',r'\1 mm',t)
    if t not in E and re.sub(r'\s','',t) in SQ: t=SQ[re.sub(r'\s','',t)]
    if t in E: return E[t][L]
    if not LAT.search(t): return re.sub(r'(\d),(\d)',r'\1.\2',t) if L and re.fullmatch(r'[\d, .:M]+',t) else t
    if re.fullmatch(r'M ?1 ?: ?[\d ,.]+',t): return t.replace(',','.') if L else t.replace('M','М')
    if re.search(r'spsplast|@|WHATSAPP|TELEGRAM|SPSPLAST',t): return t
    m=re.fullmatch(r'([\d .,]+) (dona|mm|MM)',t)
    if m: return (m[1].replace(',','.') if L else m[1])+' '+{'dona':('шт','pcs'),'mm':('мм','mm'),'MM':('ММ','MM')}[m[2]][L]
    m=re.fullmatch(r'([\d–]+)-betlar',t)
    if m: return ('Стр. ','Pages ')[L]+m[1]
    if ' · ' in t:
        P=[uz(x,L) for x in t.split(' · ')]
        if all(P): return ' · '.join(P)
    return None
def tr(cat,src,L):
    return uz(src,L) if cat==2 else ru(cat,src,L)
if __name__=='__main__':
    from group import UN
    miss={}
    for c in UN:
        for n,P in enumerate(UN[c],1):
            if n==1 or (n==len(UN[c]) and c!=4): continue
            for u in P:
                k=' '.join(g['t'] for g in u); 
                for L in(0,1):
                    if tr(c,k,L) is None and not (len(u)>1 and all(tr(c,g['t'],L) for g in u)): miss.setdefault((c,k),[]).append(n)
    for (c,k),v in miss.items(): print(c,v[0],len(v)//2,repr(k))
    print(len(miss))
