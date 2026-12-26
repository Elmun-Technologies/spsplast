import pickle,re,collections,json
A=pickle.load(open('lines.pkl','rb')); LET=re.compile(r'[^\W\d_]')
def soft(a,b): return a['dir']==b['dir'] and abs(a['size']-b['size'])<.15 and a['color']==b['color']
def same(a,b): return a['dir']==b['dir'] and a['w']==b['w'] and abs(a['size']-b['size'])<.15 and a['color']==b['color']
def rich(L):
    L=sorted(L,key=lambda g:(g['dir'],round(g['per']),g['x0'])); G=[]
    for g in L:
        if G and G[-1]['dir']==g['dir'] and abs(G[-1]['size']-g['size'])<.1 and (G[-1]['w']!=g['w'] or G[-1].get('rich')) and abs(G[-1]['per']-g['per'])<.35 and -.1<(g['x0']-G[-1]['x1'])/g['size']<.6 and abs(g['ls'])<.03:
            q=G[-1]
            if q['w']>=600 and not q.get('rich'): q['t']='**'+q['t']+'**'
            q['t']+=' '+('**'+g['t']+'**' if g['w']>=600 else g['t']); q['w']=400; q['rich']=1; q['color']=g['color'] if g['w']==400 else q['color']; q['bb']+=g['bb']; q['x1']=g['x1']
        else: G.append(g)
    return G
def join(L):
    L=sorted(L,key=lambda g:(g['dir'],round(g['per']),g['x0'])); G=[]
    for g in L:
        if G and same(G[-1],g) and abs(G[-1]['per']-g['per'])<.35 and 0<g['x0']-G[-1]['x1']<(.45+2.3*max(G[-1]['ls'],g['ls'],0))*g['size'] and max(G[-1]['ls'],g['ls'])>.1:
            q=G[-1]; q['t']+=' '+g['t']; q['c']+=g['c']; q['o']+=g['o']; q['org']+=g['org']; q['bb']+=g['bb']; q['x1']=g['x1']; q['ls']=max(q['ls'],g['ls'])
        else: G.append(g)
    return G
def paras(L,mix=False):
    U=[]
    for g in sorted(join(rich(L) if mix else L),key=lambda g:(g['dir'],g['per'],g['x0'])):
        best=None
        for u in U:
            p=u[-1]; dy=(g['per']-p['per'])/g['size']
            if same(p,g) and .95<dy<(2.15 if len(p['t'])>=18 and g['t'][0].islower() else 1.80) and abs(p['ls']-g['ls'])<.05:
                al=[abs(p['x0']-g['x0'])<1.2,abs(p['x1']-g['x1'])<1.2,abs(p['x0']+p['x1']-g['x0']-g['x1'])<2.4]
                if any(al) and (len(u)<2 or abs(dy-(p['per']-u[-2]['per'])/g['size'])<.18) and LET.search(p['t']) and LET.search(g['t']): best=u
        if best: best.append(g)
        else: U.append([g])
    return U
UN={i:[paras(L,i==3 and n in(6,7)) for n,L in enumerate(A[i])] for i in A}
if __name__=='__main__':
    for i in UN:
        C=collections.OrderedDict()
        for n,P in enumerate(UN[i],1):
            for u in P:
                k='|'.join(g['t'] for g in u)
                if LET.search(k): C.setdefault(k,[]).append(n)
        print('=====',i,len(C)); json.dump(C,open(f'u{i}.json','w'),ensure_ascii=False,indent=0)
        for k,v in C.items():
            if '|' in k: print(v[0],len(v),k)
