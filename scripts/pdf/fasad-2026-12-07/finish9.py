# build9 dan keyin: bet raqamlari, mundarija (4-bet) qayta teriladi.  python3 finish9.py <kirish> <chiqish>
import sys, re, json, asyncio, pikepdf
sys.path.insert(0,'/home/claude/wt-fasad/scripts/pdf/fasad-2026-12-02')
import ptxt, glyphs
src,out=sys.argv[1:3]
pdf=pikepdf.open(src); lib=glyphs.Lib(pdf); N=len(pdf.pages); toc=[]
for pn in range(5,N+1):
    pg=pdf.pages[pn-1]; bl,ops=ptxt.blocks(pg,pg.Resources)
    num=[b for b in bl if b['fs'] and abs(b['fs']-7.16)<.05 and re.fullmatch(r'\d{3}',b['text'])]
    if num and num[0]['text']!=f'{pn:03d}':
        pg.obj.Contents=pdf.make_stream(pg.Contents.read_bytes())
        bl,ops=ptxt.blocks(pg,pg.Resources); b=[b for b in bl if abs((b['fs'] or 0)-7.16)<.05 and re.fullmatch(r'\d{3}',b['text'])][0]
        glyphs.write_ops(pdf,pg,glyphs.replace_in_block(list(ops),b,pg.Resources,lib,b['text'],f'{pn:03d}'))
    if len(bl)>1 and re.search(r'(TP|BP|FSD|KRN|NL|PL|KPL|SL)-\d{3}|^F\d\d$',bl[1]['text']):
        line=bl[1]['text']; code=re.search(r'((?:TP|BP|FSD|KRN|NL|PL|KPL|SL)-\d{3}|F\d\d)',line).group(1)
        toc.append((bl[0]['text'],code,pn))
print(len(toc),toc[:3],toc[-3:])
SEC=[('TP','ТЕРМОПАНЕЛИ','#bb4f29'),('BP','БИЛАЙН','#91593f'),('FSD','ФАСАДНЫЙ ДЕКОР','#282c35'),('KRN','КАРНИЗЫ','#2d5980'),('NL','ТЯГИ','#2d5980'),('PL','ПИЛЯСТРЫ И НАЛИЧНИКИ','#91593f'),('KPL','КАПИТЕЛИ И БАЗЫ','#4c7146'),('SL','ЦОКОЛЬ','#a33b38'),('F','ФАСАДНЫЙ КАМЕНЬ','#7e6851')]
def pref(c): return re.match(r'[A-Z]+',c).group(0)
html=['''<!doctype html><meta charset=utf-8><style>
@font-face{font-family:Int;src:url(file:///usr/share/fonts/opentype/inter/Inter-Regular.otf);font-weight:400}
@font-face{font-family:Int;src:url(file:///usr/share/fonts/opentype/inter/Inter-SemiBold.otf);font-weight:600}
@font-face{font-family:Int;src:url(file:///usr/share/fonts/opentype/inter/Inter-ExtraBold.otf);font-weight:800}
@page{size:1123px 794px;margin:0} html,body{margin:0} body{width:1123px;height:794px;background:#eeebe4;font-family:Int;color:#242223;position:relative;overflow:hidden}
.k{position:absolute;left:64px;top:70px;font-size:8px;font-weight:600;letter-spacing:.34em;color:#c32b42}
h1{position:absolute;left:62px;top:84px;margin:0;font-size:46px;font-weight:800;letter-spacing:-.01em} h1 i{color:#c32b42;font-style:normal}
.c{position:absolute;left:64px;top:180px;width:995px;height:452px;column-count:4;column-gap:30px;column-fill:auto}
.s{display:flex;align-items:center;gap:9px;border-bottom:1.4px solid #242223;padding:13px 0 6px;font-size:9.4px;font-weight:800;letter-spacing:.09em;break-after:avoid;break-inside:avoid}
.s:first-child{padding-top:0} .s b{width:13px;height:13px;display:block} .s span{margin-left:auto;font-size:6.5px;font-weight:600;color:#8d877f}
.r{display:flex;align-items:baseline;border-bottom:.8px solid #d6d1c8;height:16.4px;line-height:16.4px;font-size:6.6px;letter-spacing:.11em;break-inside:avoid;white-space:nowrap}
.r b{font-weight:600} .r u{text-decoration:none;color:#8d877f;margin-left:4px} .r span{margin-left:auto;font-weight:600;color:#6f6a63}
</style><div class=k>СОДЕРЖАНИЕ</div><h1>%d формы<i>.</i></h1><div class=c>''' % len(toc)]
for p,name,col in SEC:
    rows=[t for t in toc if pref(t[1])==p]
    if not rows: continue
    html.append(f'<div class=s><b style="background:{col}"></b>{name}<span>{len(rows)}</span></div>')
    for t,c,pn in rows: html.append(f'<div class=r><b>{t}</b><u>{c}</u><span>{pn:03d}</span></div>')
html.append('</div>'); open('/tmp/toc9.html','w').write('\n'.join(html))
from playwright.async_api import async_playwright
async def go():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=await b.new_page(); await pg.goto('file:///tmp/toc9.html')
        await pg.pdf(path='/tmp/toc9.pdf',width='1123px',height='794px',print_background=True); await b.close()
asyncio.run(go())
t=pikepdf.open('/tmp/toc9.pdf'); assert len(t.pages)==1,len(t.pages)
mb=pdf.pages[3].MediaBox; del pdf.pages[3]; pdf.pages.insert(3,t.pages[0]); pdf.pages[3].MediaBox=mb
pdf.save(out); print('ok',out,len(pdf.pages))
