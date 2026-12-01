# fix19.py — out18_<VAR>.pdf -> out19_<VAR>.pdf (2026-12-01, egasi: «№1 №2 №3 kabi raqamlash kerak emas»):
# 20-bet №017 Терраццо — sarlavhadagi «№1 · №2 · №3» o'rniga «КОМПЛЕКТ ИЗ 3 ФОРМ» (Национал betlari kabi). Eski sarlavha
# matni (nom, ost yozuv, НОВИНКА, №) full-bet formasidan olinadi, ustiga build8 `full()` dagi bir xil sarlavha tasmasi qatlami
# (raqam 017 fix18 qatlamida qoladi — u keyin chiziladi).
import pikepdf, re, sys, subprocess
from pikepdf import Name
VAR = sys.argv[1]
W = '/tmp/pdfw'
pdf = pikepdf.open(f'{W}/out18_{VAR}.pdf'); assert len(pdf.pages) == 128
IDX = 19
t = subprocess.run(['pdftotext', '-f', str(IDX + 1), '-l', str(IDX + 1), f'{W}/out18_{VAR}.pdf', '-'], capture_output=True, text=True).stdout
assert 'ТЕРРАЦЦО' in t.replace(' ', '') and '№1' in t.replace(' ', ''), t[:120]
pg = pdf.pages[IDX]
fp = [v for k, v in pg.Resources.XObject.items() if k.startswith('/Fp')]; assert len(fp) == 1
c = fp[0].read_bytes().decode('latin1')
c, n = re.subn(r'BT\n/F\w+ (?:15\.3299999|7\.1999998|5\.8600001|8) Tf\n1 0 0 -1 [\d.]+ 123(?:50|63|67) Tm\n.*?ET\n', '', c, flags=re.S)
assert n == 9, n                                      # nom 1 + ost yozuv 6 + НОВИНКА 1 + № 1
fp[0].write(c.encode('latin1'))
F = f'{W}/node_modules/@fontsource/inter/files'
PW, PH = 793.28, 560.0; SX, SY = 1.00053792, 0.99888095; TC = '#2b2d33'
def T(x, base, fs, wt, ls, color, text, cls='t'):
    return f'<div class="{cls}" style="left:{x}px;top:{base - 0.86378 * fs:.3f}px;font:{wt} {fs}px/{fs}px Inter;letter-spacing:{ls}px;color:{color}">{text}</div>'
h = f'<div class="hbg" style="background:{TC}"></div>' + T(34.02, 30, 15.33, 600, 1.992, '#fff', 'ТЕРРАЦЦО')
h += f'<div class="hdr">{T(34.02, 47, 7.2, 700, 1.576, "rgba(255,255,255,.88)", "КОМПЛЕКТ ИЗ 3 ФОРМ", "t sub")}<div class="bdg"></div>{T(0, 47, 5.86, 800, 1.173, TC, "НОВИНКА", "t bdt")}</div>'
h += '<img class="logo" src="logo.png">' + T(304.33, 43, 8, 700, 0, 'rgba(255,255,255,.75)', '№')
faces = ''.join(f"@font-face{{font-family:Inter;font-weight:{wt};src:url({F}/inter-{s}-{wt}-normal.woff2) format('woff2');unicode-range:{u}}}" for wt in (600, 700, 800) for s, u in (('cyrillic', 'U+0400-04FF,U+2116'), ('latin', 'U+0000-00FF,U+00D7,U+00B7')))
open(f'{W}/t19.html', 'w').write(f'''<!doctype html><meta charset="utf-8"><style>{faces}
@page{{size:{PW}px {PH}px;margin:0}}*{{margin:0;padding:0;box-sizing:border-box}}body{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
section{{position:relative;width:{PW}px;height:{PH}px;overflow:hidden}}.t{{position:absolute;white-space:nowrap}}
.hbg{{position:absolute;left:0;top:0;width:397px;height:64px;overflow:hidden}}.hbg::before{{content:"";position:absolute;inset:0;background:url(kirpich.webp) 0 0/45px auto;opacity:.13;filter:invert(1)}}
.bdg{{position:absolute;top:38px;height:12px;width:52px;background:#fff;border-radius:1.9px}}
.logo{{position:absolute;left:256px;top:21.76px;width:37.12px;opacity:.92}}
</style><section>{h}</section>
<script>for(const h of document.querySelectorAll('.hdr')){{const s=h.querySelector('.sub'),b=h.querySelector('.bdg'),t=h.querySelector('.bdt');const x=Math.round((34.02+s.getBoundingClientRect().width+8.2)*100)/100;b.style.left=x+'px';t.style.left=(x+6.53)+'px'}}</script>''')
subprocess.run(['node', '-e', f'''
const {{chromium}}=require('/home/claude/spsplast/node_modules/playwright');(async()=>{{const b=await chromium.launch({{executablePath:'/opt/pw-browsers/chromium-1254/chrome-linux64/chrome'}});const p=await b.newPage();
await p.goto('file://{W}/t19.html',{{waitUntil:'networkidle'}});await p.evaluate(()=>document.fonts.ready);
await p.pdf({{path:'{W}/t19.pdf',printBackground:true,preferCSSPageSize:true}});await b.close()}})()'''], check=True)
ov = pikepdf.open(f'{W}/t19.pdf'); assert len(ov.pages) == 1
fx = pdf.copy_foreign(ov.pages[0].as_form_xobject()); nm = pg.add_resource(fx, Name.XObject, prefix='Th')
cs = list(pg.Contents) if isinstance(pg.Contents, pikepdf.Array) else [pg.Contents]
cs.insert(1, pdf.make_stream(f'q\n{SX} 0 0 {SY} 0 0 cm\n{nm} Do\nQ\n'.encode()))   # Fp dan keyin, 017 raqamidan (Nd) oldin
pg.Contents = pikepdf.Array(cs)
pdf.save(f'{W}/out19_{VAR}.pdf', linearize=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)
print('ok', VAR)
