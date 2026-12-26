import pymupdf as fitz,json,collections,numpy as np,pickle,sys
from units import S,WN,AD,runs
NW={'Inter-Regular':400,'Inter400':400,'Inter-Medium':500,'Inter-SemiBold':600,'Inter600':600,'Inter-Bold':700,'Inter700':700,'Inter-ExtraBold':800,'Inter800':800,'Onest-Regular':600}
def fitw(c,o,z,ws=WN):
    x=np.diff(o)/z; best=None
    for w in ws:
        a=np.array([AD[w].get(ord(k),np.nan) for k in c[:-1]]); r=x-a; r=r[~np.isnan(r)]
        if len(r)<2: continue
        t=np.median(r); e=np.sort(np.abs(r-t))[:max(2,int(len(r)*.6))].mean()
        if best is None or e<best[0]-1e-4: best=(e,w,t)
    return best
def merge(L):
    # bir satrdagi bo'laklarni ulash
    G=[]
    for r in sorted(L,key=lambda r:(r['dir'],round(r['per'],0),r['o'][0])):
        q=dict(r); q['fonts']=[r['font']]*len(r['c'])
        for g in G:
            if g['dir']==q['dir'] and abs(g['per']-q['per'])<.35 and abs(g['size']-q['size'])<.15 and g['color']==q['color'] and -.6*q['size']<q['o'][0]-g['end']<.95*q['size'] and (NW.get(g['fonts'][-1])==NW.get(q['font'])):
                g['c']+=q['c']; g['o']=g['o']+q['o']; g['org']=g['org']+q['org']; g['bb']=g['bb']+q['bb']; g['end']=max(g['end'],q['end']); g['fonts']+=q['fonts']; break
        else: G.append(q)
    for g in G:
        k=np.argsort(g['o'],kind='stable'); g['c']=''.join(g['c'][j] for j in k); 
        for f in('o','org','bb','fonts'): g[f]=[g[f][j] for j in k]
    return G
def build(i):
    d=fitz.open(S[i]); P=[merge(L) for L in runs(d,i)]
    vote=collections.defaultdict(lambda:collections.Counter())
    if i==3:
        for L in P:
            for g in L:
                if len(g['c'])<6 or g['fonts'][0] in NW: continue
                b=fitw(g['c'],g['o'],g['size'])
                if b and b[0]<.004:
                    for f in g['fonts']: vote[f][b[1]]+=1
    FW={f:v.most_common(1)[0][0] for f,v in vote.items()}
    for L in P:
        for g in L:
            W=collections.Counter(NW.get(f) or FW.get(f,0) for f in g['fonts']); W.pop(0,None); g['w']=W.most_common(1)[0][0] if W else 600
            if len(W)>1: g['mix']=[NW.get(f) or FW.get(f,0) for f in g['fonts']]
            a=np.array([AD[g['w']].get(ord(k),.6) for k in g['c']]); z=g['size']; r=np.diff(g['o'])/z-a[:-1]; 
            # so'z oralig'i ~.28em: kichik klaster = trek
            if len(r): 
                s=np.sort(r); t=float(np.median(s[:max(1,int(len(s)*.75))]))
            else: t=0.
            txt=g['c'][0]
            for j,v in enumerate(r): txt+=(' ' if v-t>.13 else '')+g['c'][j+1]
            g['t']=txt; g['ls']=round(t,3); g['x0']=g['o'][0]; g['x1']=g['o'][-1]+a[-1]*z
    return P
if __name__=='__main__':
    A={i:build(i) for i in S}; pickle.dump(A,open('lines.pkl','wb'))
    for i in S:
        C=collections.Counter(g['w'] for L in A[i] for g in L); print(i,C,sum('mix' in g for L in A[i] for g in L))
    for n in(1,3,13): 
        for g in A[3][n][:14]: print(n+1,g['t'],g['w'],round(g['size'],2),g['ls'],hex(g['color']),[m for m in g.get('mix',[])][:3])
    for g in A[1][1][:20]+A[1][21]: print(g['t'],g['w'],round(g['size'],2),g['ls'])
