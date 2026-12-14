# Yevrozabor + skameyka katalogi: «Готовые скамейки и урны» bo'limi (2026-12-14, egasi: 20 skameyka + 4 urna, tayyor mahsulot).
# Rasmlar — egasining «SPS_24_unikal_model_HD» arxivi (w/<KOD>.jpg). Narx yozilmaydi. Mavjud katalog uslubi: A4 yotiq, Inter.
import subprocess, os
W = os.path.dirname(os.path.abspath(__file__)) + '/w'
F = '/home/claude/sk/sps-katalog/assets/fonts'
COLB = '#5E4C3E'
S = [
 ('S-001', 'Трапециевидные опоры со сквозным проёмом, сиденье из деревянных реек.'),
 ('S-002', 'Овальная кольцевая опора из бетона с крошкой, сиденье из реек.'),
 ('S-003', 'Литые боковины с подлокотниками, сиденье и спинка из реек.'),
 ('S-004', 'Боковины с растительным орнаментом, изогнутое сиденье со спинкой.'),
 ('S-005', 'Боковина и спинка в одной отливке, сиденье и спинка из реек.'),
 ('S-006', 'Боковины с подлокотником и проёмом, сиденье со спинкой.'),
 ('S-007', 'Боковины-рамы со сквозным проёмом, скамейка без спинки.'),
 ('S-008', 'Боковины в форме волюты, сиденье и спинка из реек.'),
 ('S-009', 'Бетонный блок со встроенной урной, сиденье и спинка из реек.'),
 ('S-010', 'Опоры из тёмного бетона, спинка на металлической раме.'),
 ('S-011', 'Опоры из тёмного бетона с крошкой, длинное сиденье без спинки.'),
 ('S-012', 'Блок со скруглёнными торцами и встроенной урной, сиденье из реек.'),
 ('S-013', 'Дуговая скамейка: изогнутое бетонное основание, радиальные рейки.'),
 ('S-014', 'Модульная скамейка с центральным вазоном для растений.'),
 ('S-015', 'Бетонные опоры, длинное сиденье с короткой спинкой.'),
 ('S-016', 'Наклонные треугольные боковины, сиденье и спинка из реек.'),
 ('S-017', 'Бетонный блок, спинка на металлической раме.'),
 ('S-018', 'Прямоугольный бетонный блок, сиденье из реек без спинки.'),
 ('S-019', 'Шестигранная скамейка-пуф, сиденье из реек.'),
 ('S-020', 'Арочное бетонное основание, сиденье и спинка из реек.'),
]
U = [
 ('U-001', 'Цилиндр с металлическим поясом, металлическая вставка.'),
 ('U-002', 'Цилиндр, металлическая вставка.'),
 ('U-003', 'Квадратная урна из двух блоков с металлическим поясом.'),
 ('U-004', 'Урна со скошенными гранями, металлическая вставка.'),
]
FACES = ''.join(f"@font-face{{font-family:InterT;font-weight:{w};src:url(file://{F}/Inter-{n}.ttf)}}"
                for w, n in ((400, 'Regular'), (500, 'Medium'), (600, 'SemiBold'), (700, 'Bold'), (800, 'ExtraBold')))
CSS = FACES + '''@page{size:297mm 210mm;margin:0}*{margin:0;padding:0;box-sizing:border-box}
html,body{font-family:InterT,sans-serif;-webkit-font-smoothing:antialiased;color:#17171a}
.pg{position:relative;width:297mm;height:210mm;overflow:hidden;page-break-after:always;background:#ECE7E1}
.hd{height:24mm;background:''' + COLB + ''';color:#fff;padding:6.6mm 13mm 0;position:relative}
.hd h2{font-size:16pt;font-weight:800;letter-spacing:.12em}.hd p{font-size:6.4pt;letter-spacing:.22em;margin-top:2mm;opacity:.9;font-weight:600}
.hd img{position:absolute;right:13mm;top:7mm;height:10mm}
.g{position:absolute;left:13mm;right:13mm;top:31mm;display:grid;grid-template-columns:repeat(3,1fr);gap:6mm 7mm}
.c .im{background:#fff;height:58mm;display:flex;align-items:center;justify-content:center;box-shadow:0 .8mm 2.4mm rgba(0,0,0,.12)}
.c .im img{max-width:100%;max-height:100%;display:block}
.c b{display:block;font-size:9.4pt;font-weight:800;letter-spacing:.08em;margin-top:2.6mm}
.c b i{font-style:normal;font-weight:600;font-size:6pt;letter-spacing:.22em;color:#8c7a6a;margin-left:2mm}
.c p{font-size:7.4pt;line-height:1.45;color:#4a4744;margin-top:1.2mm;height:11mm}
.g4{grid-template-columns:repeat(4,1fr);top:112mm}.g4 .c .im{height:62mm}
.g2{top:31mm}.note{border-top:.25mm solid #b9b2a8;padding-top:3mm}.note p{height:auto;font-size:7.6pt}
.note b{font-size:7pt;letter-spacing:.24em;color:''' + COLB + '''}
.pn{position:absolute;right:13mm;bottom:5mm;font-size:5.4pt;letter-spacing:.2em;color:#8c8781}
'''
HD = f'<div class="hd"><h2>ГОТОВЫЕ СКАМЕЙКИ И УРНЫ</h2><p>РАЗДЕЛ 3 · БЕТОН И ДЕРЕВО · ПРОИЗВОДСТВО SPS</p><img src="logo-white.png"></div>'


def cell(k, d, kind):
    return f'<div class="c"><div class="im"><img src="{k}.jpg"></div><b>{k}<i>{kind}</i></b><p>{d}</p></div>'


def pages(pn0):
    out = []
    for i in range(3):
        cs = ''.join(cell(k, d, 'СКАМЕЙКА') for k, d in S[i * 6:(i + 1) * 6])
        out.append(f'<section class="pg">{HD}<div class="g">{cs}</div><div class="pn">{pn0 + i:03d}</div></section>')
    top = ''.join(cell(k, d, 'СКАМЕЙКА') for k, d in S[18:])
    top += ('<div class="c note"><b>ЗАКАЗ</b><p>Назовите код изделия (например, S-009 или U-003) и количество — '
            'менеджер сообщит цену и срок. Цены в каталоге не указаны.</p></div>')
    bot = ''.join(cell(k, d, 'УРНА') for k, d in U)
    out.append(f'<section class="pg">{HD}<div class="g g2">{top}</div><div class="g g4">{bot}</div><div class="pn">{pn0 + 3:03d}</div></section>')
    return out


if __name__ == '__main__':
    html = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(pages(22))}</body></html>'
    open(f'{W}/sk.html', 'w').write(html)
    js = f"""import {{ chromium }} from '/home/claude/spsplast/node_modules/playwright/index.mjs';
const b=await chromium.launch({{executablePath:'/opt/pw-browsers/chromium-1254/chrome-linux64/chrome'}});const p=await b.newPage();
await p.goto('file://{W}/sk.html',{{waitUntil:'networkidle'}});await p.evaluate(()=>document.fonts.ready);
await p.pdf({{path:'{W}/sk.pdf',width:'297mm',height:'210mm',printBackground:true,preferCSSPageSize:true}});await b.close();"""
    open(f'{W}/topdf.mjs', 'w').write(js)
    subprocess.run(['node', f'{W}/topdf.mjs'], check=True)
    print('ok')
