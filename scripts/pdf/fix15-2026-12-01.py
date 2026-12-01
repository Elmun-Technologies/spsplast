# fix15.py — out14_<VAR>.pdf -> out15_<VAR>.pdf (2026-12-01, egasi): «Национал 3» (№005, 8-bet) nomi = «МИЛЛИОН».
# 8-bet: fix10 qo'ygan sarlavha+yorliq qatlami (/N3…) shu nom bilan yangisiga almashtiriladi; 3-bet «Коллекция 2027» — pages9 dan qayta.
import pikepdf, sys, subprocess
from pikepdf import Name
VAR = sys.argv[1]; NAME = 'МИЛЛИОН'
pdf = pikepdf.open(f'/tmp/pdfw/out14_{VAR}.pdf'); assert len(pdf.pages) == 128
pg = pdf.pages[7]
n3 = [k for k in pg.Resources.XObject.keys() if k.startswith('/N3')]; assert len(n3) == 1, n3
F = '/tmp/pdfw/node_modules/@fontsource/inter/files'
faces = ''.join(f"@font-face{{font-family:Inter;font-weight:{w};src:url({F}/inter-{s}-{w}-normal.woff2) format('woff2');unicode-range:{u}}}" for w in (600, 700) for s, u in (('cyrillic', 'U+0400-04FF'), ('latin', 'U+0000-00FF')))
PW, PH = 793.28, 560.0
open('/tmp/pdfw/n15.html', 'w').write(f'''<!doctype html><meta charset="utf-8"><style>{faces}@page{{size:{PW}px {PH}px;margin:0}}*{{margin:0;padding:0}}
body{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}section{{position:relative;width:{PW}px;height:{PH}px;overflow:hidden}}
.t{{position:absolute;left:34.02px;top:{30 - 0.86378 * 15.33:.3f}px;font:600 15.33px/15.33px Inter;letter-spacing:1.992px;color:#fff;white-space:nowrap}}
.tab{{position:absolute;left:397px;top:519px;height:18px;padding:0 11px 0 11.94px;font:700 6px/18px Inter;letter-spacing:1.32px;color:#fff;white-space:nowrap;background:#8a5a44}}
</style><section><div class="t">{NAME}</div><div class="tab">{NAME}</div></section>''')
subprocess.run(['node', '-e', '''
const {chromium}=require('/home/claude/spsplast/node_modules/playwright');(async()=>{const b=await chromium.launch({executablePath:'/opt/pw-browsers/chromium-1254/chrome-linux64/chrome'});const p=await b.newPage();
await p.goto('file:///tmp/pdfw/n15.html',{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
await p.pdf({path:'/tmp/pdfw/n15.pdf',printBackground:true,preferCSSPageSize:true});await b.close()})()'''], check=True)
ov = pikepdf.open('/tmp/pdfw/n15.pdf')
pg.Resources.XObject[n3[0]] = pdf.copy_foreign(ov.pages[0].as_form_xobject())
p9 = pikepdf.open(f'/tmp/pdfw/p9/pages9_{VAR}.pdf'); assert len(p9.pages) == 22
pdf.pages[2] = p9.pages[2]
pdf.save(f'/tmp/pdfw/out15_{VAR}.pdf', linearize=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)
print('ok', VAR, len(pdf.pages))
