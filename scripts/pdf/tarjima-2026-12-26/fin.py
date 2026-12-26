import subprocess,re,cv2,pikepdf,zxingcpp
from tr_uz import E; from tr_ru import D
F='/home/claude/w/i18n/final/'; SQ={re.sub(r'\s','',k) for k,v in E.items() if len(k)>4 and k not in v}
for f in('2_ru','2_en'):
    t=subprocess.run(['pdftotext','-layout',F+f+'.pdf','-'],capture_output=True,text=True).stdout.split('\f')
    pat=r'\S*[а-яА-ЯёЁ]\S*' if f[0]!='2' else r"\S*[ʻʼ]\S*|\b(?:va|uchun|bilan|dona|qolip|MATERIALI|ASOSI|MM\b(?=.*Q))\b"
    bad=[(k+1,x) for k,p in enumerate(t) for x in re.findall(pat,p)]
    if f=='2_ru': bad+=[(k+1,x) for k,p in enumerate(t) for x in re.findall(r'\b[A-Za-z]{4,}\b',p) if x not in('Stone','Profy','Servise','SPSPLAST','spsplast','spsplastuz')]
    d=pikepdf.open(F+f+'.pdf'); ok=n=0; er=[]
    for k,p in enumerate(d.pages):
        U=[str(a.A.URI) for a in p.obj.get('/Annots',[]) if '/A' in a and '/URI' in a.A]
        if not U: continue
        subprocess.run(['pdftoppm','-r','200','-gray','-singlefile','-f',str(k+1),F+f+'.pdf','/tmp/q'],stderr=subprocess.DEVNULL); r=[b.text for b in zxingcpp.read_barcodes(cv2.imread('/tmp/q.pgm',0))]
        for u in U:
            n+=1
            if u in r: ok+=1
            else: er.append((k+1,u,r))
    print(f,'begona matn:',bad[:6],'QR',ok,'/',n,er[:3],flush=True)
