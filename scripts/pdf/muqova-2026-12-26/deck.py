import art,base64,cv2,subprocess,sys,os
from playwright.sync_api import sync_playwright
Q=int(sys.argv[1]) if len(sys.argv)>1 else 90
def u(p,w):
    x=cv2.imread(p); h=round(x.shape[0]*w/x.shape[1]); x=cv2.resize(x,(w,h),interpolation=cv2.INTER_AREA) if x.shape[1]>w else x; return 'data:image/jpeg;base64,'+base64.b64encode(cv2.imencode('.jpg',x,[1,Q])[1]).decode()
F=lambda n:[f'art/{"Af" if n=="A" else n}{i}.png' for i in(1,2,3,4)]
TX={'A':('Relyef','Muqova qolipdan chiqqandek','Har katalogda SPSning bitta naqshi boʻrtib turadi: Palma, guldor dekor, qirrali dekor va «Soty» qopqogʻi. Matn tekis tasmada, hammasida bir joyda.','Bosmada: naqsh ustiga lak yoki boʻrttirma. Sovgʻa nusxasining muqovasini SPS oʻzi plastikdan qoliplab chiqarishi ham mumkin.'),
'B':('Bitta SPS','Toʻrtta katalog yonma-yon tursa, belgi chiqadi','Harflar ichida shu katalogning oʻz sahnasi. Alohida turganda ham, birga turganda ham ishlaydi.','Shart: toʻrttalasi bir xil oʻlchamda bosiladi. Hozir bruschatka A5, qolganlari A4.'),
'C':('Buyum','Bitta soʻz va bitta mahsulot','Ulkan soʻz, ustida haqiqiy qolip yoki SPS bezagidagi deraza. Uzoqdan oʻqiladi.','Eng oson bosiladi. Shu muqovalar Instagram uchun ham tayyor rasm.'),
'D':('1:1','Chizma haqiqiy oʻlchamda, cheti chizgʻich','Yulduz qolipi, guldor dekor, karniz kesimi va skameyka chizigʻi 1:1 da. Usta muqovaning oʻzi bilan oʻlchay oladi.','Bosmaxona betni kichraytirmasdan, aniq oʻlchamda bosishi shart.')}
CSS=art.FONT+'''*{box-sizing:border-box;margin:0}@page{size:1920px 1280px;margin:0}body{font-family:Onest;color:#17181b;-webkit-print-color-adjust:exact}.p{width:1920px;height:1280px;position:relative;overflow:hidden;page-break-after:always;background:#fff}.p>*{position:absolute}
h1{font-weight:600;font-size:92px;line-height:1;letter-spacing:-.04em}h2{font-weight:600;font-size:44px;line-height:1.12;letter-spacing:-.03em}p{font-size:26px;line-height:1.45;color:#3b3e43}img{display:block;object-fit:cover}table{border-collapse:collapse;font-size:28px}td,th{text-align:left;padding:26px 28px 26px 0;border-bottom:2px solid #e3e3e1;vertical-align:top}th{font-weight:500;color:#6b6e73;font-size:24px}'''
P=[]
g=''.join(f'<div style="left:{80+(k%2)*890}px;top:{200+(k//2)*520}px;width:870px;height:500px;overflow:hidden;border-radius:10px"><img src="{u(f"m/{n}1.png",1500)}" style="width:870px;height:500px;object-position:50% 78%"></div><div style="left:{104+(k%2)*890}px;top:{220+(k//2)*520}px;background:#fff;border-radius:8px;padding:8px 16px;font-weight:600;font-size:26px">{n}. {TX[n][0]}</div>' for k,n in enumerate('ABCD'))
P.append(f'<div class=p><h1 style="left:80px;top:72px;font-size:80px">Muqova uchun toʻrt yoʻnalish</h1>{g}</div>')
for n in 'ABCD':
    a,b,c,d=TX[n]; f=F(n); seam=n=='B'
    P.append(f'<div class=p><img src="{u(f"m/{n}1.png",2016)}" style="left:0;top:0;width:1920px;height:1280px"></div>')
    fl=''.join(f'<img src="{u(q,1100)}" style="position:absolute;left:{(k%2)*(560+(0 if seam else 20))}px;top:{(k//2)*(396+(0 if seam else 20))}px;width:560px;height:396px">' for k,q in enumerate(f))
    P.append(f'<div class=p><h1 style="left:80px;top:200px">{a}</h1><h2 style="left:80px;top:330px;width:540px">{b}</h2><p style="left:80px;top:{510 if n!="C" else 470}px;width:540px">{c}</p><p style="left:80px;top:{780 if n!="C" else 720}px;width:540px;color:#17181b;font-weight:500">{d}</p><div style="left:{700 if not seam else 720}px;top:200px;width:1140px;height:812px">{fl}</div></div>')
    P.append(f'<div class=p><img src="{u(f"m/{n}2.png",2016)}" style="left:0;top:0;width:1920px;height:1280px"></div>')
    if n=='A': P.append(f'<div class=p><img src="{u("m/A3.png",2016)}" style="left:0;top:0;width:1920px;height:1280px"></div>')
rows=[('A. Relyef','Yuqori','Oʻrta','Lak yoki boʻrttirma bilan qimmatroq','Asosiy tanlov'),('B. Bitta SPS','Yuqori','Oʻrta','Oʻlcham bir xil boʻlishi shart','Toʻplam qilib berilganda'),('C. Buyum','Oʻrta','Past','Oddiy bosma yetadi','Koʻrgazma va reklama'),('D. 1:1','Oʻrta','Past','Oʻlcham aniq bosilishi kerak','Ustalar uchun')]
P.append('<div class=p><h1 style="left:80px;top:96px;font-size:80px">Tavsiya: Relyef</h1><p style="left:80px;top:208px;width:1200px">Mahsulotning oʻzini koʻrsatadi va toʻrttala katalogni bitta oila qiladi.</p><table style="left:80px;top:330px;width:1760px"><tr><th style="width:300px">Variant</th><th style="width:220px">Taʼsiri</th><th style="width:240px">Murakkabligi</th><th style="width:560px">Bosmada</th><th>Qayerga mos</th></tr>'+''.join('<tr>'+''.join(f'<td style="{"font-weight:600" if k==0 else ""}">{c}</td>' for k,c in enumerate(r))+'</tr>' for r in rows)+'</table></div>')
open('deck.html','w').write(f'<!doctype html><meta charset=utf-8><style>{CSS}</style>'+''.join(P))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'); g=b.new_page(); g.goto('file:///home/claude/w/cov/deck.html'); g.evaluate('document.fonts.ready'); g.pdf(path='deck.pdf',width='1920px',height="1280px",print_background=True,prefer_css_page_size=True)
print(len(P),os.path.getsize('deck.pdf')/1e6)
