# «Relyef» muqovasi: old (1–4) va orqa (1–3) bet, 307x220 mm PDF (har tomonda 5 mm zaxira). python3 cover_pdf.py <max|light>
import sys,io,base64,cv2,numpy as np,segno
from playwright.sync_api import sync_playwright
import art,spine as SP
from tone import tone
V=sys.argv[1]; LG=sys.argv[2] if len(sys.argv)>2 else ''; Q={'max':(12,95),'light':(6,88)}[V]; f64=art.f64
FONT=''.join(f"@font-face{{font-family:On;font-weight:{w};src:url(data:font/ttf;base64,{f64(f'fin/on{w}-{s}.ttf')});unicode-range:{r}}}" for w in(500,600) for s,r in(('cyrillic','U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116'),('latin','U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+2000-206F')))
INK,RED=art.INK,art.RED; FG={1:'#fff',2:'#fff',3:INK,4:INK}; AC={1:'#ff4a50',2:'#fff',3:RED,4:'#fff'}
BT={1:'Формы для тротуарной плитки, фасада и&nbsp;декора&nbsp;— с&nbsp;завода в&nbsp;Ташкенте',2:'Fasad qoliplari — Toshkentdagi zavoddan',3:'Фасадные элементы с&nbsp;завода в&nbsp;Ташкенте'}
TL={'uz':{1:'Trotuar<br>plitkasi<br>qoliplari',3:'Tayyor<br>fasad<br>elementlari',4:'Yevropanjara<br>va skameyka<br>qoliplari'},'ru':{2:'Формы<br>для фасада'},'en':{1:'Paving<br>stone<br>molds',2:'Facade<br>molds',3:'Finished<br>facade<br>elements',4:'Concrete fence<br>and bench<br>molds'}}
BL={'uz':{1:'Trotuar plitkasi, fasad va&nbsp;dekor qoliplari&nbsp;— Toshkentdagi zavoddan',3:'Fasad elementlari&nbsp;— Toshkentdagi zavoddan'},'ru':{2:'Формы для фасада с&nbsp;завода в&nbsp;Ташкенте'},'en':{1:'Molds for paving stones, facades and decor, from the&nbsp;factory in&nbsp;Tashkent',2:'Facade molds from the&nbsp;factory in&nbsp;Tashkent',3:'Facade elements from the&nbsp;factory in&nbsp;Tashkent'}}
TT=lambda i:TL[LG][i] if LG else art.T[i][0]; BB=lambda i:BL[LG][i] if LG else BT[i]
def rel(i,back):
    a=tone(f'fin/R{i}.png',i); pm=a.shape[1]/307; x0,x1=((0,201) if back else (106,307)); c=a[:,round(x0*pm):round(x1*pm)]; w=round((x1-x0)*Q[0]); c=cv2.resize(c,(w,round(220*Q[0])),interpolation=cv2.INTER_AREA) if w<c.shape[1] else c
    return base64.b64encode(cv2.imencode('.jpg',c,[1,Q[1],cv2.IMWRITE_JPEG_SAMPLING_FACTOR,0x111111 if V=='max' else 0x221111])[1]).decode()
def qr(i):
    q=segno.make('https://spsplast.uz',error='m'); n=q.symbol_size(border=0)[0]; d=''.join(f'M{x} {y}h1v1h-1z' for y,r in enumerate(q.matrix) for x,v in enumerate(r) if v); box=i in(1,2); p=2.4 if box else 0
    return f'<div style="{"background:#fff;" if box else ""}padding:{p}mm;width:{24+2*p}mm;height:{24+2*p}mm"><svg viewBox="0 0 {n} {n}" shape-rendering="crispEdges" style="display:block;width:24mm;height:24mm"><path d="{d}" fill="{INK}"/></svg></div>'
def html(i,back):
    bg=SP.SB['A'][i]; fg=FG[i]; X=5+(196 if back else 0)+10; lg=art.logo(142,fg,AC[i],st='width:37.5mm;display:block')
    b=f'<img src="data:image/jpeg;base64,{rel(i,back)}" style="left:{0 if back else 106}mm;top:0;width:201mm;height:220mm">'
    b+=f'<div style="left:{X}mm;top:15.5mm">{lg}</div>'
    if not back:
        b+=f'<div style="left:{X}mm;bottom:26.5mm;color:{fg};font-weight:600;font-size:{14.75 if i==2 and LG!='ru' else 11.5}mm;line-height:1.02;letter-spacing:-.035em;white-space:nowrap">{TT(i)}</div><div style="left:{X}mm;bottom:15mm;color:{fg};font-weight:500;font-size:4.25mm">spsplast.uz</div>'
    else:
        b+=f'<div style="left:{X}mm;top:62mm;width:80mm;color:{fg};font-weight:600;font-size:6.6mm;line-height:1.2;letter-spacing:-.02em">{BB(i)}</div><div style="left:{X}mm;bottom:15mm;color:{fg};font-weight:500;font-size:4.25mm;line-height:1.5"><span style="font-weight:600;white-space:nowrap">+998 98 300 77 72</span><br>spsplast.uz<br>@spsplastuz</div><div style="right:15mm;bottom:15mm">{qr(i)}</div>'
    return f'<!doctype html><meta charset=utf-8><style>{FONT}@page{{size:307mm 220mm;margin:0}}*{{box-sizing:border-box;margin:0}}html,body{{width:307mm;height:220mm;overflow:hidden}}body{{position:relative;font-family:On;-webkit-print-color-adjust:exact}}body>*{{position:absolute}}#bg{{inset:0;background:{bg}}}</style><div id=bg></div>{b}'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'); g=b.new_page()
    for i in(1,2,3,4):
        for k in(0,1):
            if (k and i==4) or (LG and i not in TL[LG]): continue
            g.set_content(html(i,k)); g.evaluate('document.fonts.ready'); g.wait_for_timeout(300); o=f"fin/{'back' if k else 'front'}{i}_{V}{'_'+LG if LG else ''}.pdf"; g.pdf(path=o,width='307mm',height='220mm',print_background=True,prefer_css_page_size=True)
