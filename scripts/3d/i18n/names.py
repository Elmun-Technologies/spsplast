import re,glob,json,sys
sys.path.insert(0,'/home/claude/w/i18n'); import os; os.chdir('/home/claude/w/i18n')
from res import ru,NAMES,D
R='/home/claude/spsplast/'; M=json.load(open(R+'data/models-2027.json')); M=M if isinstance(M,list) else M['models']
site={}
for x in M:
    n=x['name']
    if n.get('ru'): site[n['ru'].upper()]=(n.get('uz') or '',n.get('en') or n.get('uz') or '')
H=set()
for f in glob.glob(R+'public/3d/*/index.html'): H|=set(re.findall(r'<h1>([^<]*)</h1>',open(f).read()))
H|=set(x.strip() for x in re.findall(r'<span>([^<]*)<small>',open(R+'public/3d/index.html').read()))
CY=re.compile('[а-яёА-ЯЁ]'); out={}; miss=[]
X={'ОНА-БОЛА 1':('ONA-BOLA 1','ONA-BOLA 1'),'ОНА-БОЛА 2':('ONA-BOLA 2','ONA-BOLA 2'),'КОСТОЧКА':('KOSTOCHKA','KOSTOCHKA'),'ФАРОВОН':('FAROVON','FAROVON'),'КАЛИФОРНИЯ':('KALIFORNIYA','KALIFORNIYA'),'КИРПИЧ':('GʻISHT','BRICK'),'4 ТАЛИ ТРАВЕРТИН':('TRAVERTIN, 4 DONA','TRAVERTINE, 4 PCS'),'4 ТАЛИ КАМЕНЬ':('TOSH, 4 DONA','STONE, 4 PCS'),'6 ТАЛИ КАМЕНЬ':('TOSH, 6 DONA','STONE, 6 PCS'),'ПРЯМАЯ':('SILLIQ','SMOOTH'),'ДЕКОР':('DEKOR','DECOR')}
for h in sorted(H):
    if not CY.search(h): continue
    r=X.get(h) or site.get(h)
    if not r:
        t=h.replace('Х','×') if re.search(r'\dХ\d',h) else h; m=re.match(r'^((?:\d+[×Х]?)+(?:×\d+)*) (.+)$',t); m2=re.match(r'^(.+?) ([\d×, ]+)$',t)
        for c in(1,3,4):
            a=(ru(c,t,0),ru(c,t,1))
            if not all(a) and m:
                a=tuple(X.get(m[2],(None,None))[L] or ru(c,m[2],L) for L in(0,1)); a=tuple(m[1]+' '+q if q else None for q in a)
            if not all(a) and m2:
                a=tuple(X.get(m2[1],(None,None))[L] or ru(c,m2[1],L) for L in(0,1)); a=tuple(q+' '+m2[2] if q else None for q in a)
            if all(a): r=a; break
    if r and all(r) and not CY.search(''.join(r)): out[h]=[r[0].upper().replace('‘','ʻ').replace('’','ʼ'),r[1].upper()]
    else: miss.append((h,r))
print(len(H),len(out),miss)
json.dump(out,open('names3d.json','w'),ensure_ascii=False)
