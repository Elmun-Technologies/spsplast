# 2026-12-07 (egasi): «Кирпич» va «Кирпич меандр» — bitta qolip (qora va oq surati) edi → bitta bet («Кирпич», oq surat);
# material hamma joyda faqat PP; model kodlari (Z03, S02, S04, S07) yozilmaydi; «Панжара» o'ng tomonida natija (skameyka).
# Yevrozabor va skameyka qoliplari katalogi (2026-12-02): fasad qolip katalogi uslubida, A4 yotiq. VAR = max | web
# 2026-12-02, egasi: alohida skameyka katalogi yo'q — skameyka qoliplari shu katalogda (6 model, zavoddagi asl suratlar).
import sys, os, subprocess, qrcode, cv2
VAR=sys.argv[1]; Z='/home/claude/agent/zb'; D=f'{Z}/cat/{VAR}'; os.makedirs(D,exist_ok=True)
SITE='spsplast.uz'; COL='#3E535C'; COLB='#5E4C3E'
K='/home/claude/agent/skw'
EXPORT='Россия · Казахстан · Беларусь · Кыргызстан · Таджикистан · Азербайджан · Армения · Грузия · Афганистан'
# key, RU name, uz/latin label for chip, slug, scheme(highlight rows top->bottom), material, code
M=[
 ('milli_arka_qora','Милли арка','milli_arka','yevrozabor-milli-arka','A000','Полипропилен (PP)',''),
 ('milli_orta_oq','Милли круг','milli_orta','yevrozabor-milli-doira','0110','Полипропилен (PP)',''),
 ('milli_labirint_oq','Милли лабиринт','milli_labirint','yevrozabor-milli-labirint','1111','Полипропилен (PP)',''),
 ('naqsh_tor_oq','Орнамент','naqsh_tor','yevrozabor-ornament','1111','Полипропилен (PP)',''),
 ('koltsa_past_oq','Кирпич','koltsa_past','yevrozabor-gisht-meandr','1111','Полипропилен (PP)',''),
 ('kamen_mozaika_oq','Камень','kamen_mozaika','yevrozabor-tosh','1111','Полипропилен (PP)',''),
 ('plitnyak_oq','Плитняк','plitnyak','yevrozabor-plitnyak','1111','Полипропилен (PP)',''),
 ('reyka_oq','Рейки','reyka','z03-yevrozabor-reykalar','1111','Полипропилен (PP)',''),
 ('qoya_tosh_oq','Каменные блоки','qoya_tosh','yevrozabor-tosh-bloklar','1111','Полипропилен (PP)',''),
]
# skameyka: key, RU nomi, slug, kod, tavsif (bosma skameyka katalogidan), o'lcham (sayt ma'lumoti; yo'q bo'lsa — qator chiqmaydi)
B=[
 ('klassik','Классик','s02-skameyka-oyogi-2','','Акантовый орнамент в двойной рамке, розетки на ножках и на спинке. Под волнообразное сиденье.','760×800'),
 ('usimlik','Усимлик','s04-skameyka-oyogi-4','','Плотная растительная вязь по всей боковине, двойной кант по контуру. Под волнообразное сиденье.','780×800'),
 ('panjara','Панжара','s07-skameyka-oyogi-7','','Ромбическая решётка в центре, завитки и волюты на ножках и на спинке.','730×800'),
 ('royal','Роял','skameyka-royal','','Высокая спинка и подлокотник в одной отливке. Крупный лиственный орнамент, жемчужный пояс по краю.',None),
 ('komfort','Комфорт','skameyka-komfort','','Боковина с подлокотником и сквозным проёмом. Орнамент по всему контуру ножек и спинки.',None),
 ('modern','Модерн','skameyka-modern','','Z-образная боковина без передней ножки. Национальный орнамент по контуру, гладкое поле в центре.',None),
]
# 2026-12-02: kolpaklar (Soty) — scripts/3d/sahna/qopqoq-2026-12-02; rasmlar $KQ/{studio,inset,sc}/<key>.jpg
KQ='/home/claude/agent/caps/cat'
C=[
 ('soty_pir','Колпак «Соты»','soty_pir','soty-ustun-qopqogi','КОЛПАК НА СТОЛБ · ЧЕТЫРЁХСКАТНЫЙ','Бетонный колпак на столб','Четыре ската с шестигранным рисунком «соты», по центру гребень в виде X. Крепится на кирпичный или бетонный столб.'),
 ('soty_gab','Парапет «Соты»','soty_gab','soty-ikki-qiyali-qopqoq','КОЛПАК НА ЗАБОР · ДВУСКАТНЫЙ','Бетонный двускатный парапет','Конёк вдоль длинной оси, на обоих скатах рисунок «соты», торцы скруглены. Для верха стены забора и ограждений.'),
]
def img(src,dst,w,q):
    im=cv2.imread(src); h=int(im.shape[0]*w/im.shape[1]) if im.shape[1]>w else im.shape[0]
    if im.shape[1]>w: im=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)
    cv2.imwrite(dst,im,[cv2.IMWRITE_JPEG_QUALITY,q]); return os.path.basename(dst)
SW,TW,IW,Q=(2400,1600,900,95) if VAR=='max' else (1400,1100,600,86)
def qr(url,dst):
    q=qrcode.QRCode(border=0,box_size=12,error_correction=qrcode.constants.ERROR_CORRECT_M); q.add_data(url); q.make()
    q.make_image(fill_color='#17171a',back_color='white').save(dst)
for k,n,s,slug,*_ in M:
    img(f'{Z}/sc3/{s}.jpg',f'{D}/sc-{s}.jpg',SW,Q); img(f'{Z}/studio/{k}.jpg',f'{D}/st-{k}.jpg',TW,Q)
    img(f'{Z}/inset/{k}.jpg',f'{D}/in-{k}.jpg',IW,Q); qr(f'https://{SITE}/ru/catalog/fence/{slug}',f'{D}/qr-{s}.png')
    c=cv2.imread(f'{Z}/cast/{k}.png',cv2.IMREAD_UNCHANGED)
    if c.shape[2]==4:
        bg=c[...,:3].astype(float)*0+ [232,236,238]; a=c[...,3:]/255; c=(c[...,:3]*a+bg*(1-a)).astype('uint8')
    cv2.imwrite(f'{D}/ov-{s}.jpg',cv2.resize(c,(1400 if VAR=='max' else 800,int((1400 if VAR=='max' else 800)*c.shape[0]/c.shape[1])),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,Q])
for k,n,s,slug,*_ in C:
    img(f'{KQ}/sc/{k}.jpg',f'{D}/csc-{k}.jpg',SW,Q); img(f'{KQ}/studio/{k}.jpg',f'{D}/cst-{k}.jpg',TW,Q)
    img(f'{KQ}/inset/{k}.jpg',f'{D}/cin-{k}.jpg',IW,Q); qr(f'https://{SITE}/ru/catalog/fence/{slug}',f'{D}/cqr-{k}.png')
for k,n,slug,*_ in B:
    img(f'{K}/sc/{k}.jpg',f'{D}/bsc-{k}.jpg',SW,Q); img(f'{K}/studio/{k}.jpg',f'{D}/bst-{k}.jpg',TW,Q)
    qr(f'https://{SITE}/ru/catalog/bench/{slug}',f'{D}/bqr-{k}.png')
for f in ['logo-white.png','logo.png','qwa.png','qtg.png','qsite.png']:
    subprocess.run(['cp',f'/tmp/pdfw/p9/max/{f}',D])
img(f'/tmp/pdfw/p9/max/factory.jpg',f'{D}/factory.jpg',2400 if VAR=='max' else 1400,Q)
_d=cv2.imread('/home/claude/agent/dsc/DSC00128.JPG',cv2.IMREAD_COLOR|cv2.IMREAD_IGNORE_ORIENTATION)[150:3850,500:5000]; cv2.imwrite(f'{D}/dsc128.jpg',cv2.resize(_d,(3000 if VAR=='max' else 1500,int((3000 if VAR=='max' else 1500)*_d.shape[0]/_d.shape[1])),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,Q])
def scheme(h):
    # section sketch: 2 posts + 4 panels; highlighted rows filled
    rows=''
    for i,c in enumerate(h):
        y=10+i*20; fill='#3E535C' if c in '1A' else '#ffffff'
        if c=='A' and i==0:
            rows+=f'<path d="M14 {y+20} L14 {y+4} Q50 {y-6} 86 {y+4} L86 {y+20} Z" fill="{fill}" stroke="#17171a" stroke-width=".6"/>'
        else: rows+=f'<rect x="14" y="{y}" width="72" height="20" fill="{fill}" stroke="#17171a" stroke-width=".6"/>'
    return f'''<svg viewBox="0 0 100 104" class="sch"><rect x="8" y="4" width="6" height="88" fill="#c9c3ba" stroke="#17171a" stroke-width=".6"/>
<rect x="86" y="4" width="6" height="88" fill="#c9c3ba" stroke="#17171a" stroke-width=".6"/>{rows}
<line x1="14" y1="98" x2="86" y2="98" stroke="#17171a" stroke-width=".4"/><text x="50" y="103" font-size="4.6" text-anchor="middle">1900</text>
<line x1="96" y1="10" x2="96" y2="90" stroke="#17171a" stroke-width=".4"/><text x="98" y="52" font-size="4.2" transform="rotate(90 98 52)" text-anchor="middle">4 × 500</text></svg>'''
def cap_svg(kind):
    st='stroke="#17171a" stroke-width=".6"'; fl='fill="#E9E5DE"'; fd='fill="#cfc9bf"'
    if kind=='soty_pir':
        top=f'<rect x="12" y="6" width="52" height="52" {fl} {st}/><rect x="19" y="13" width="38" height="38" fill="none" {st}/><path d="M19 13 L57 51 M57 13 L19 51" {st} fill="none"/><path d="M32 32 L38 26 L44 32 L38 38 Z" {fd} {st}/>'
        side=f'<path d="M12 90 L12 84 L64 84 L64 90 Z" {fd} {st}/><path d="M17 84 L33 66 L43 66 L59 84 Z" {fl} {st}/>'
        return f'<svg viewBox="0 0 100 104" class="sch">{top}<g transform="translate(0,0)">{side}</g><text x="38" y="100" font-size="4.4" text-anchor="middle">вид сверху и сбоку</text></svg>'
    top=f'<rect x="8" y="14" width="84" height="34" rx="4" {fl} {st}/><line x1="8" y1="31" x2="92" y2="31" {st}/><rect x="13" y="19" width="74" height="24" rx="3" fill="none" {st}/>'
    side=f'<path d="M12 82 L12 76 L88 76 L88 82 Z" {fd} {st}/><path d="M18 76 L50 60 L82 76 Z" {fl} {st}/>'
    return f'<svg viewBox="0 0 100 104" class="sch">{top}{side}<text x="50" y="98" font-size="4.4" text-anchor="middle">вид сверху и сбоку</text></svg>'
def bench_svg(small=False):
    # skameyka: ikki boковина (ajratilgan) + reykalar — sxema
    col='#5E4C3E'
    side=lambda x: f'<path d="M{x} 20 L{x+6} 20 L{x+8} 52 L{x+20} 52 L{x+22} 80 L{x+16} 80 L{x+14} 60 L{x+4} 60 L{x+2} 80 L{x-4} 80 L{x} 52 Z" fill="{col}" stroke="#17171a" stroke-width=".6"/>'
    sl=''.join(f'<rect x="12" y="{y}" width="76" height="3.2" rx=".6" fill="#d9b48a" stroke="#17171a" stroke-width=".35"/>' for y in (22,27,32,37,49,54))
    return f'<svg viewBox="0 0 100 92" class="sch">{sl}{side(14)}{side(72)}<text x="50" y="90" font-size="5" text-anchor="middle">2 боковины + рейки</text></svg>'
FD='/tmp/pdfw/node_modules/@fontsource/inter/files'
FACES=''.join(f"@font-face{{font-family:InterC;font-weight:{w};src:url(file://{FD}/inter-{sub}-{w}-normal.woff2) format('woff2');unicode-range:{ur}}}"
 for w in (400,500,600,700,800) for sub,ur in (('latin','U+0000-00FF,U+2013-2014,U+2018-201D,U+2022,U+2116,U+2192,U+00D7'),('cyrillic','U+0400-045F')))
CSS=FACES+'''@page{size:297mm 210mm;margin:0}*{margin:0;padding:0;box-sizing:border-box}
html,body{font-family:InterC,sans-serif;-webkit-font-smoothing:antialiased;color:#17171a}
.pg{position:relative;width:297mm;height:210mm;overflow:hidden;page-break-after:always;background:#ECE7E1}
.kick{font-size:6.4pt;letter-spacing:.34em;color:#E5262A;font-weight:700}
.fh{font-size:34pt;line-height:1.02;font-weight:800;letter-spacing:-.02em;margin:5mm 0 6mm}.fh i{font-style:normal;color:#E5262A}
.fp{font-size:9pt;line-height:1.6;color:#4a4744}
.L{position:absolute;left:0;top:0;width:148.5mm;height:210mm}.R{position:absolute;left:148.5mm;top:0;width:148.5mm;height:210mm;overflow:hidden}
.R>img.bg{width:100%;height:100%;object-fit:cover;display:block}
.hd{height:27mm;background:'''+COL+''';color:#fff;padding:7.5mm 11mm 0 13mm;position:relative}
.hd h2{font-size:17pt;font-weight:800;letter-spacing:.12em}.hd p{font-size:6.6pt;letter-spacing:.2em;margin-top:2.2mm;opacity:.9;font-weight:600}
.hd img{position:absolute;right:11mm;top:8mm;height:11mm}.hd .cd{position:absolute;right:36mm;top:8.4mm;font-size:22pt;font-weight:800;letter-spacing:-.01em}
.st{position:absolute;left:13mm;top:35mm;width:122.5mm;height:114.8mm;display:block;box-shadow:0 1.5mm 4mm rgba(0,0,0,.18)}
.dv{position:absolute;left:13mm;right:13.5mm;top:156.5mm;border-top:.25mm solid #b9b2a8}
.sk{position:absolute;left:13mm;top:161mm;width:40mm;height:40mm;background:#F6F3EF;padding:2.4mm}
.sk span{font-size:5pt;color:#8c8781}.sch{width:35mm;height:33mm;display:block;margin-top:.6mm}.sch text{font-family:InterC;fill:#17171a}
.sp{position:absolute;left:60mm;top:163mm;width:52mm}.sp div{border-top:.25mm solid #b9b2a8;padding:1.6mm 0 2.6mm}
.sp span{display:block;font-size:5pt;letter-spacing:.24em;color:#6f6a64;font-weight:700}.sp b{display:block;font-size:9.2pt;font-weight:500;margin-top:1.4mm}
.sp .two{display:flex;gap:7mm}.qr{position:absolute;left:118mm;top:178mm;width:17mm}.qr img{width:17mm;display:block}
.qr span{display:block;font-size:4.2pt;letter-spacing:.12em;color:#6f6a64;margin-top:1.2mm;text-align:center}
.pn{position:absolute;left:131mm;bottom:5mm;font-size:5.4pt;letter-spacing:.2em;color:#8c8781}
.chip{position:absolute;left:0;bottom:12mm;background:'''+COL+''';color:#fff;font-size:6.6pt;letter-spacing:.24em;font-weight:700;padding:2.3mm 5mm 2.3mm 6mm}
.ins{position:absolute;right:9mm;bottom:9mm;width:44mm;background:#fff;padding:1.3mm}.ins img{width:100%;display:block}
.ins span{position:absolute;left:1.3mm;top:1.3mm;background:'''+COL+''';color:#fff;font-size:4.4pt;letter-spacing:.2em;font-weight:700;padding:.9mm 1.8mm}
.cv{background:#1d1f22;color:#fff}.cv .L{padding:15mm 14mm}.cv .logo{height:15mm}
.cv h1{font-size:66pt;line-height:.92;font-weight:800;letter-spacing:-.03em;margin:4mm 0 6mm}
.cv .k2{font-size:7pt;letter-spacing:.32em;color:#E5262A;font-weight:700;margin-top:30mm}
.cv p.l{font-size:9.6pt;line-height:1.55;color:#c9c5bf;width:110mm}
.facts{position:absolute;left:14mm;right:14mm;bottom:30mm;display:flex;gap:9mm}
.facts b{display:block;font-size:21pt;line-height:1;font-weight:800;white-space:nowrap}.facts em{font-style:normal;font-size:7.6pt;color:#E5262A;margin-left:1.2mm;font-weight:700}
.facts span{display:block;margin-top:2mm;font-size:5pt;letter-spacing:.26em;color:#a9a5a0;font-weight:600}
.ex{position:absolute;left:14mm;right:14mm;bottom:14mm;border-top:.25mm solid #45454b;padding-top:3mm;font-size:6.4pt;color:#d9d6d1;font-weight:600}
.ex span{display:block;font-size:5pt;letter-spacing:.3em;color:#E5262A;font-weight:700;margin-bottom:1.6mm}
.site{position:absolute;right:9mm;top:9mm;font-size:7pt;font-weight:700;letter-spacing:.14em;color:#fff;text-shadow:0 0 3mm rgba(0,0,0,.4)}
.ab .L{padding:16mm 14mm}.ab .R{background:#202226;color:#fff}.ab .R img{width:100%;height:118mm;object-fit:cover;display:block}
.stats{display:flex;gap:9mm;margin-top:10mm}.stats b{display:block;font-size:24pt;line-height:1;font-weight:800;white-space:nowrap}
.stats em{font-style:normal;font-size:8pt;color:#E5262A;margin-left:1.2mm;font-weight:700}.stats span{display:block;margin-top:2mm;font-size:5pt;letter-spacing:.24em;color:#8c8781;font-weight:600}
.ab .R .t{padding:8mm 10mm}.ab .R .t b{display:block;font-size:11pt;margin:2mm 0 2mm}.ab .R .t p{font-size:7.6pt;line-height:1.55;color:#bdb9b3}
.cl{margin-top:9mm}.cl div{display:flex;border-top:.25mm solid #cfc8bf;padding:2.4mm 0;font-size:8.4pt}.cl i{font-style:normal;color:#E5262A;font-weight:700;width:9mm;font-size:7pt;padding-top:.5mm}
.ov{padding:14mm 13mm}.ov .h{display:flex;justify-content:space-between;align-items:flex-end}
.ovg{display:grid;grid-template-columns:1fr 1fr;gap:3.2mm 8mm;margin-top:6mm}.ovg div{position:relative}.ovg img{width:100%;height:24.5mm;object-fit:cover;display:block;box-shadow:0 .8mm 2mm rgba(0,0,0,.15)}
.ovn{border-top:.25mm solid #b9b2a8;padding-top:3mm}.ovn p{font-size:8pt;line-height:1.5;color:#4a4744;margin-top:1.6mm}
.ovg b{display:block;font-size:8pt;font-weight:700;letter-spacing:.06em;margin-top:1.4mm}.ovg span{font-size:6pt;color:#8c8781;margin-left:2mm;letter-spacing:.1em;font-weight:600}
.en .L{padding:15mm 14mm}.en .R{background:#1d1f22;color:#fff;padding:15mm 13mm}
.olist div{border-top:.25mm solid #cfc8bf;padding:3mm 0 3.4mm;display:grid;grid-template-columns:10mm 1fr}.olist i{font-style:normal;color:#E5262A;font-weight:700;font-size:7pt}
.olist b{font-size:7.4pt;letter-spacing:.18em}.olist p{grid-column:2;font-size:8pt;line-height:1.5;color:#4a4744;margin-top:1.2mm}
.note{margin-top:5mm;font-size:7pt;color:#6f6a64;line-height:1.5}
.en .R .big{font-size:24pt;font-weight:800;margin-top:6mm}.en .R .sm{font-size:5.6pt;letter-spacing:.26em;color:#a9a5a0;margin-top:2mm;font-weight:600}
.ctl{margin-top:9mm}.ctl div{border-top:.25mm solid #45454b;padding:2.6mm 0;display:flex;justify-content:space-between;font-size:9pt}.ctl span{font-size:5.4pt;letter-spacing:.24em;color:#a9a5a0;padding-top:1mm}
.qrs{display:flex;gap:7mm;margin-top:9mm}.qrs div{width:24mm;text-align:center}.qrs img{width:24mm;background:#fff;padding:1.6mm;display:block}
.qrs span{display:block;font-size:5pt;letter-spacing:.24em;color:#E5262A;font-weight:700;margin-top:2mm}.qrs b{display:block;font-size:6.6pt;font-weight:600;margin-top:1mm}
.addr{position:absolute;left:13mm;bottom:14mm;font-size:8.4pt;line-height:1.5}.addr span{display:block;font-size:5pt;letter-spacing:.26em;color:#E5262A;font-weight:700;margin-bottom:1.4mm}

.cvR img.t{position:absolute;left:0;top:0;width:100%;height:126mm;object-fit:cover}
.cvR img.b{position:absolute;left:0;top:127.5mm;width:100%;height:82.5mm;object-fit:cover;object-position:50% 62%}
.cvc{position:absolute;left:0;background:#E5262A;color:#fff;font-size:6.4pt;letter-spacing:.26em;font-weight:700;padding:2.1mm 5mm 2.1mm 6mm}
.cvc.c1{top:112mm}.cvc.c2{top:196mm}
.bp .hd,.bp .chip{background:'''+COLB+'''}
.bp .sp{top:160mm;width:54mm}.bp .sp div{padding:1.2mm 0 1.7mm}.bp .sp b{font-size:8.2pt;margin-top:1mm}.bp .sp b.d{font-size:7pt;line-height:1.4;font-weight:500}
.ovb .L{padding:16mm 14mm}.ovb .R{background:#1d1f22;padding:11mm 9mm}
.bsk{width:62mm;margin-top:7mm;background:#F6F3EF;padding:3mm}.bsk .sch{width:100%;height:auto}
.bgrid{display:grid;grid-template-columns:1fr 1fr;gap:4mm 4mm;height:100%}.bgrid div{position:relative}
.bgrid img{width:100%;height:54mm;object-fit:cover;display:block}
.bgrid b{position:absolute;left:0;bottom:0;background:'''+COLB+''';color:#fff;font-size:6pt;letter-spacing:.22em;padding:1.4mm 3mm;font-weight:700}
.bgrid span{position:absolute;right:2mm;top:1.6mm;color:#fff;font-size:8pt;font-weight:800;opacity:.85}
.ovb .pn{left:131mm}
'''
pages=[]
# muqova: o'ngda zabor seksiyasi (yuqori) + haqiqiy skameyka surati (past)
pages.append(f"""<section class="pg cv"><div class="L"><img class="logo" src="logo-white.png"><div class="k2">ФОРМЫ ДЛЯ ЕВРОЗАБОРОВ, КОЛПАКОВ И САДОВЫХ СКАМЕЕК</div><h1>КАТАЛОГ</h1>
<p class="l">Пластиковые формы для бетонных панелей еврозабора и боковин садовых скамеек — напрямую с завода в Ташкенте. Все формы в каталоге сфотографированы на нашем производстве.</p>
<div class="facts"><div><b>20<em>лет</em></b><span>ОПЫТА</span></div><div><b>18 000<em>м²</em></b><span>В МЕСЯЦ</span></div><div><b>740+</b><span>ОБЪЕКТОВ</span></div><div><b>9<em>стран</em></b><span>ЭКСПОРТ</span></div></div>
<div class="ex"><span>ЭКСПОРТ</span>{EXPORT}</div></div><div class="R cvR"><img class="t" src="sc-milli_arka.jpg"><img class="b" src="bsc-klassik.jpg"><div class="site">{SITE}</div>
<div class="cvc c1">ЕВРОЗАБОРЫ</div><div class="cvc c2">САДОВЫЕ СКАМЕЙКИ</div></div></section>""")
pages.append(f"""<section class="pg ab"><div class="L"><div class="kick">О КОМПАНИИ</div><h2 class="fh">Завод<br>в Ташкенте<i>.</i></h2>
<p class="fp">Stone Profy Servise (SPS) 20 лет производит пластиковые формы для тротуарной плитки, фасадного декора, еврозаборов и малых архитектурных форм. Собственное производство из полипропилена (PP): вы покупаете у завода, без посредников.</p>
<div class="stats"><div><b>20<em>лет</em></b><span>ОПЫТА</span></div><div><b>18 000<em>м²</em></b><span>В МЕСЯЦ</span></div><div><b>740+</b><span>ОБЪЕКТОВ</span></div><div><b>9<em>стран</em></b><span>ЭКСПОРТ</span></div></div>
<div class="cl"><div><i>01</i>Формы из полипропилена (PP)</div><div><i>02</i>Еврозабор: панель 500 мм по высоте, толщина 50 мм, секция — 4 панели</div><div><i>03</i>Панели разных форм можно сочетать в одной секции</div><div><i>04</i>Колпаки на столбы и парапеты для верха стены забора</div><div><i>05</i>Скамейка: две бетонные боковины и деревянные рейки</div></div></div>
<div class="R"><img src="dsc128.jpg"><div class="t"><div class="kick">НА НАШЕМ ЗАВОДЕ</div><b>Формы на фото — с производства SPS</b><p>Все формы в каталоге сфотографированы на нашем заводе. Изображения забора построены по рельефу этих форм; скамейки — фотографии готовых изделий из наших форм.</p>
<div class="kick" style="margin-top:6mm">ЭКСПОРТ В 9 СТРАН</div><p style="margin-top:1.6mm">{EXPORT}</p></div></div></section>""")
cells=''.join(f'<div><img src="ov-{s}.jpg"><b>{n.upper()}</b></div>' for k,n,s,*_ in M)
if len(M)%2: cells+='<div class="ovn"><b>СЕКЦИЯ — 4 ПАНЕЛИ</b><p>Панели разных форм можно сочетать в одной секции: сверху арка или орнамент, ниже — камень или кирпич.</p></div>'
pages.append(f"""<section class="pg ov"><div class="h"><div><div class="kick">РАЗДЕЛ 1 · МОДЕЛЬНЫЙ РЯД</div><h2 class="fh" style="margin-bottom:0">Формы для еврозаборов<i>.</i></h2></div>
<p class="fp" style="width:95mm">Бетонные панели 500 мм с рельефом. Ниже — вид готовой панели из каждой формы.</p></div><div class="ovg">{cells}</div></section>""")
pn=4
for i,(k,n,s,slug,h,mat,code) in enumerate(M):
    cd=f'<div class="cd">{code}</div>' if code else ''
    pages.append(f"""<section class="pg"><div class="L"><div class="hd"><h2>{n.upper()}</h2><p>ЕВРОЗАБОР · ПАНЕЛЬ 500×1900</p>{cd}<img src="logo-white.png"></div>
<img class="st" src="st-{k}.jpg"><div class="dv"></div><div class="sk"><span>Секция, мм</span>{scheme(h)}</div>
<div class="sp"><div class="two"><div><span>РАЗМЕР, ММ</span><b>500×1900</b></div><div><span>ТОЛЩИНА</span><b>50 мм</b></div></div>
<div><span>ИЗДЕЛИЕ</span><b>Бетонная панель еврозабора</b></div><div><span>МАТЕРИАЛ ФОРМЫ</span><b>{mat}</b></div></div>
<div class="qr"><img src="qr-{s}.png"><span>НА САЙТЕ</span></div><div class="pn">{pn:03d}</div></div>
<div class="R"><img class="bg" src="sc-{s}.jpg"><div class="chip">ЕВРОЗАБОР · {n.upper()}</div><div class="ins"><img src="in-{k}.jpg"><span>ПАНЕЛЬ</span></div></div></section>""")
    pn+=1
for k,n,s_,slug,tag,prod,desc in C:
    pages.append(f"""<section class="pg"><div class="L"><div class="hd"><h2>{n.upper()}</h2><p>{tag}</p><img src="logo-white.png"></div>
<img class="st" src="cst-{k}.jpg"><div class="dv"></div><div class="sk"><span>Эскиз</span>{cap_svg(k)}</div>
<div class="sp"><div class="two"><div><span>РАЗМЕР, ММ</span><b>уточняется</b></div><div><span>ФОРМА</span><b>PP</b></div></div>
<div><span>ИЗДЕЛИЕ</span><b>{prod}</b></div><div><span>ОПИСАНИЕ</span><b style="font-size:7pt;line-height:1.4;font-weight:500">{desc}</b></div></div>
<div class="qr"><img src="cqr-{k}.png"><span>НА САЙТЕ</span></div><div class="pn">{pn:03d}</div></div>
<div class="R"><img class="bg" src="csc-{k}.jpg"><div class="chip">{tag.split(' · ')[0]} · {n.upper()}</div><div class="ins"><img src="cin-{k}.jpg"><span>ИЗДЕЛИЕ</span></div></div></section>""")
    pn+=1
bc=''.join(f'<div><img src="bst-{k}.jpg"><b>{n.upper()}</b>{f"<span>{c}</span>" if c else ""}</div>' for k,n,slug,c,*_ in B)
pages.append(f"""<section class="pg ovb"><div class="L"><div class="kick">РАЗДЕЛ 2 · МОДЕЛЬНЫЙ РЯД</div><h2 class="fh">Формы для садовых<br>скамеек<i>.</i></h2>
<p class="fp">Форма отливает боковину скамейки из бетона. Скамейка собирается из двух одинаковых боковин и деревянных реек сиденья и спинки — рейки крепятся к боковинам болтами.</p>
<div class="bsk">{bench_svg()}</div>
<div class="cl" style="margin-top:6mm"><div><i>01</i>Две боковины на одну скамейку</div><div><i>02</i>Белый бетон — рельеф формы переходит на изделие без потерь</div><div><i>03</i>Длину скамейки задают рейки</div></div><div class="pn">{pn:03d}</div></div>
<div class="R"><div class="bgrid">{bc}</div></div></section>""")
pn+=1
for k,n,slug,code,desc,size in B:
    cd=f'<div class="cd">{code}</div>' if code else ''
    sz=(f'<div class="two"><div><span>РАЗМЕР ФОРМЫ, ММ</span><b>{size}</b></div><div><span>ГЛУБИНА</span><b>60 мм</b></div></div>') if size else ''
    pages.append(f"""<section class="pg bp"><div class="L"><div class="hd"><h2>{n.upper()}</h2><p>САДОВАЯ СКАМЕЙКА · БОКОВИНА</p>{cd}<img src="logo-white.png"></div>
<img class="st" src="bst-{k}.jpg"><div class="dv"></div><div class="sk"><span>Скамейка</span>{bench_svg(True)}</div>
<div class="sp">{sz}<div><span>ОПИСАНИЕ</span><b class="d">{desc}</b></div><div class="two"><div><span>ИЗДЕЛИЕ</span><b>Боковина · 2 шт.</b></div><div><span>ФОРМА</span><b>PP</b></div></div></div>
<div class="qr"><img src="bqr-{k}.png"><span>НА САЙТЕ</span></div><div class="pn">{pn:03d}</div></div>
<div class="R"><img class="bg" src="bsc-{k}.jpg"><div class="chip">СКАМЕЙКА · {n.upper()}</div></div></section>""")
    pn+=1
pages.append(f"""<section class="pg en"><div class="L"><div class="kick">ЗАКАЗ</div><h2 class="fh">Как заказать<br>формы<i>.</i></h2><div class="olist">
<div><i>01</i><b>ВЫБЕРИТЕ МОДЕЛЬ</b><p>В каталоге или на сайте {SITE}. Название модели указано на каждой странице.</p></div>
<div><i>02</i><b>ОСТАВЬТЕ ЗАЯВКУ</b><p>Позвоните или напишите в Telegram / WhatsApp. Назовите модели, длину забора или количество скамеек — менеджер рассчитает количество форм и стоимость.</p></div>
<div><i>03</i><b>ОТГРУЗКА С ЗАВОДА</b><p>Формы комплектуются и отгружаются со склада в Ташкенте.</p></div>
<div><i>04</i><b>ДОСТАВКА</b><p>По Узбекистану и в страны СНГ — с инвойсом и упаковочным листом.</p></div></div>
<p class="note">Цены в каталоге не указаны: стоимость зависит от модели, материала формы и объёма заказа.</p></div>
<div class="R"><img src="logo-white.png" style="height:13mm"><div class="kick" style="margin-top:9mm">КОНТАКТЫ</div><div class="big">+998 98 300 77 72</div><div class="sm">ОТДЕЛ ПРОДАЖ · ЗВОНОК И WHATSAPP</div>
<div class="ctl"><div><b>+998 33 888 77 72</b><span>ПРОДАЖИ</span></div><div><b>+998 78 777 00 07</b><span>ОФИС</span></div><div><b>@spsplast.uz</b><span>INSTAGRAM</span></div></div>
<div class="qrs"><div><img src="qwa.png"><span>WHATSAPP</span></div><div><img src="qtg.png"><span>TELEGRAM</span></div><div><img src="qsite.png"><span>САЙТ</span><b>{SITE}</b></div></div>
<div class="addr"><span>АДРЕС ЗАВОДА</span>Ташкент, Учтепинский район, ул. Халка йули, 7A<br>Пн–Сб · 09:00–18:00</div></div></section>""")
html=f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(pages)}</body></html>'
open(f'{D}/cat.html','w').write(html)
js=f"""import {{ chromium }} from '/home/claude/spsplast/node_modules/playwright/index.mjs';
const b=await chromium.launch({{executablePath:'/opt/pw-browsers/chromium-1254/chrome-linux64/chrome'}});const p=await b.newPage();
await p.goto('file://{D}/cat.html',{{waitUntil:'networkidle'}});await p.evaluate(()=>document.fonts.ready);
await p.pdf({{path:'{D}/yevrozabor_{VAR}.pdf',width:'297mm',height:'210mm',printBackground:true,preferCSSPageSize:true}});await b.close();"""
open(f'{D}/topdf.mjs','w').write(js); subprocess.run(['node',f'{D}/topdf.mjs'],check=True)
print('ok',len(pages))
