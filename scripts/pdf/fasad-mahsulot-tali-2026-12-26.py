"""2026-12-26 (egasi): «4 ТАЛИ» — o‘zbekcha so‘z edi; 5, 95, 96, 97-betlarda ruscha «… 4 ШТ / 6 ШТ».  Ma’lumot uchun nusxa (kirish fayllari repoda emas)."""
import pikepdf,re,sys,io,subprocess
from fontTools.ttLib import TTFont
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont as RT
import glob
SRC,DST=sys.argv[1:3]
for w in (500,600,700): pdfmetrics.registerFont(RT(f'I{w}',f'/tmp/inter{w}.ttf'))
q=pikepdf.open(SRC)
def cmap(font):
    m={}
    if '/ToUnicode' not in font: return m
    s=font.ToUnicode.read_bytes().decode('latin1')
    for b in re.findall(r'beginbfchar(.*?)endbfchar',s,re.S):
        for a,c in re.findall(r'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>',b): m[int(a,16)]=bytes.fromhex(c).decode('utf-16-be')
    for b in re.findall(r'beginbfrange(.*?)endbfrange',s,re.S):
        for a,e,c in re.findall(r'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>',b):
            for i in range(int(a,16),int(e,16)+1): m[i]=chr(int(c,16)+i-int(a,16))
    return m
def blocks(obj,res):
    """BT…ET bloklari: matni, Tm, CTM, rang bilan"""
    ins=list(pikepdf.parse_content_stream(obj));ctm=pikepdf.Matrix();st=[];col=None;cm={};out=[];cur=None
    for i,(ops,op) in enumerate(ins):
        o=str(op)
        if o=='q': st.append((ctm,col))
        elif o=='Q': ctm,col=st.pop()
        elif o=='cm': ctm=pikepdf.Matrix(*[float(x) for x in ops])@ctm
        elif o in('rg','g','k','sc','scn'): col=(o,[float(x) for x in ops if not isinstance(x,pikepdf.Name)])
        elif o=='BT': cur=dict(i0=i,t='',adv=0)
        elif cur is not None:
            if o=='Tf':
                fn=str(ops[0]);cur['f']=fn;cur.setdefault('fs',float(ops[1]))
                if fn not in cm: cm[fn]=cmap(res.Font[fn])
            elif o=='Tm': cur['m']=pikepdf.Matrix(*[float(x) for x in ops])@ctm
            elif o=='Td': cur['adv']+=float(ops[0]);cur.setdefault('ad',[]).append(float(ops[0]))
            elif o=='Tj': cur['t']+=''.join(cm[cur['f']].get(b,'?') for b in bytes(ops[0]))
            elif o=='ET': cur['i1']=i;cur['col']=col;out.append(cur);cur=None
    return ins,out
MAP={'4ТАЛИТРАВЕРТИН':'ТРАВЕРТИН 4 ШТ','4ТАЛИКАМЕНЬ':'КАМЕНЬ 4 ШТ','6ТАЛИКАМЕНЬ':'КАМЕНЬ 6 ШТ'}
for n in (5,95,96,97):
    pg=q.pages[n-1];targets=[(pg.obj,pg.Resources,pikepdf.Matrix())]
    ins,bl=blocks(pg,pg.Resources);W,H=[float(v) for v in pg.mediabox[2:]];buf=io.BytesIO();c=canvas.Canvas(buf,(W,H));kill=[];hit=0
    for b in bl:
        k=b['t'].replace(' ','').replace('\xa0','')
        if 'ТАЛИ' not in k: continue
        new=next((k.replace(a,v) for a,v in MAP.items() if a in k),None);assert new,(n,b['t'])
        new=re.sub(r'·(F2\d)',r' · \1',new);new=re.sub(r'ШТ(F2\d)',r'ШТ \1',new)
        m=b['m'];sx=(m.a**2+m.b**2)**.5;fs=b['fs']*abs(m.d);r,g,bb=(b['col'][1]*3)[:3] if b['col'] and len(b['col'][1])==1 else (b['col'][1] if b['col'] else (1,1,1))
        # og'irlik va harf oralig'i: eski matn kengligiga qarab
        old=re.sub(r'\s+',' ',b['t']).strip();wt=700 if n>5 else 600
        natural=pdfmetrics.stringWidth(old[:-1],f'I{wt}',fs);ls=(b['adv']*sx-natural)/max(1,len(old)-1)
        print(n,repr(b['t']),'->',new,'fs',round(fs,2),'ls',round(ls,3),(round(m.e,1),round(m.f,1)),(r,g,bb))
        t=c.beginText(m.e,m.f);t.setFont(f'I{wt}',fs);t.setCharSpace(ls);t.setFillColorRGB(r,g,bb);t.textOut(new);c.drawText(t);kill.append((b['i0'],b['i1']));hit+=1
    c.showPage();c.save();assert hit,n
    dead=set(j for a,z in kill for j in range(a,z+1))
    keep=[]
    for j,(ops,op) in enumerate(ins):
        if j in dead: continue
        keep.append((ops,op))
    pg.Contents=q.make_stream(pikepdf.unparse_content_stream(keep));ov=pikepdf.open(io.BytesIO(buf.getvalue()));pg.add_overlay(ov.pages[0])
q.save(DST,object_stream_mode=pikepdf.ObjectStreamMode.generate,compress_streams=True)
