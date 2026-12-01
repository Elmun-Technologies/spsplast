# fix13.py — out12_<VAR>.pdf -> out13_<VAR>.pdf (2026-12-01, egasi): Национал 3 (№005, 8-bet) o'lchamlari:
# A 300×300 · Б 170×170 · В 200×170 («уточняется» o'rniga). Shriftda «×» gilfi yo'q — eski blok olinib, qatlam (Chromium, Inter) qo'yiladi.
import pikepdf, re, sys, subprocess
from pikepdf import Name
VAR = sys.argv[1]
pdf = pikepdf.open(f'/tmp/pdfw/out12_{VAR}.pdf'); assert len(pdf.pages) == 128
BLK = re.compile(r'BT\n/(F\w+) ([\d.]+) Tf\n1 0 0 -1 (-?[\d.]+) (-?[\d.]+) Tm\n(.*?)ET\n', re.S)
def forms(res, d=0):
    for k, v in res.get('/XObject', {}).items():
        if v.get('/Subtype') == '/Form':
            yield v
            if '/Resources' in v and d < 3: yield from forms(v.Resources, d + 1)
t = subprocess.run(['pdftotext', '-f', '8', '-l', '8', f'/tmp/pdfw/out12_{VAR}.pdf', '-'], capture_output=True, text=True).stdout
assert 'НАЦИОНАЛ 3' in t and 'уточняется' in t
pg = pdf.pages[7]; gone = 0
for f in forms(pg.Resources):
    c = f.read_bytes().decode('latin1'); n0 = len(c)
    for m in list(BLK.finditer(c))[::-1]:
        if m.group(2).startswith('8.39') and m.group(3).startswith('34.0156'):
            c = c[:m.start()] + c[m.end():]; gone += 1
    if len(c) != n0: f.write(c.encode('latin1'))
assert gone == 1, gone
F = '/tmp/pdfw/node_modules/@fontsource/inter/files'
faces = ''.join(f"@font-face{{font-family:Inter;font-weight:{w};src:url({F}/inter-{s}-{w}-normal.woff2) format('woff2');unicode-range:{u}}}"
                for w in (500, 700) for s, u in (('cyrillic', 'U+0400-04FF'), ('latin', 'U+0000-00FF')))
PW, PH = 793.28, 560.0; SX, SY = 1.00053792, 0.99888095
FS = 8.39; base = 355.755572 / 0.75 + 0.96875 * FS
row = ' <i>·</i> '.join(f'<b>{l}</b>&nbsp;{v}' for l, v in (('А', '300×300'), ('Б', '170×170'), ('В', '200×170')))
open('/tmp/pdfw/n13.html', 'w').write(f'''<!doctype html><meta charset="utf-8"><style>{faces}@page{{size:{PW}px {PH}px;margin:0}}*{{margin:0;padding:0}}
section{{position:relative;width:{PW}px;height:{PH}px;overflow:hidden}}
.v{{position:absolute;left:34.015625px;top:{base - 0.86378 * FS:.3f}px;font:500 {FS}px/{FS}px Inter;color:#1b1b1d;white-space:nowrap}}
.v b{{font-weight:700;color:#8a5a44}} .v i{{font-style:normal;color:#9a948c;padding:0 3px}}
</style><section><div class="v">{row}</div></section>''')
subprocess.run(['node', '-e', '''
const {chromium}=require('/home/claude/spsplast/node_modules/playwright');(async()=>{const b=await chromium.launch({executablePath:'/opt/pw-browsers/chromium-1254/chrome-linux64/chrome'});const p=await b.newPage();
await p.goto('file:///tmp/pdfw/n13.html',{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
await p.pdf({path:'/tmp/pdfw/n13.pdf',printBackground:true,preferCSSPageSize:true});await b.close()})()'''], check=True)
o = pikepdf.open('/tmp/pdfw/n13.pdf'); fx = pdf.copy_foreign(o.pages[0].as_form_xobject()); nm = pg.add_resource(fx, Name.XObject, prefix='Nd')
pg.contents_add(pdf.make_stream(f'q\n{SX} 0 0 {SY} 0 0 cm\n{nm} Do\nQ\n'.encode()), prepend=False)
pdf.save(f'/tmp/pdfw/out13_{VAR}.pdf', linearize=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)
print('ok', VAR)
