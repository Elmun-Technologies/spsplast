# fix18.py — out17_<VAR>.pdf -> out18_<VAR>.pdf (2026-12-01, egasi: «Алтай — 2027 novinkasi, boshiga qo'yish kerak»).
# 4-bet: yangi №001 Алтай (to'liq bet, build8 dagi `full()` uslubi: grafit sarlavha, qolip surati, eskiz 200×100 h 40,
# jadval, sayt QR, egasining terilgan rasmi) + osma «НОВИНКА 2027» belgisi (Антара betidagi qatlam nusxasi).
# Keyingi barcha model va bet raqamlari +1 (Вегас 2 = №120, 128 bet). Терраццо betida yangi raqam glifi shriftda
# yo'q — eski matn olinadi, raqamlar qatlam bilan. «Коллекция 2027» (3-bet) — pages9 (NV boshida АЛТАЙ, 17 katak).
# Kirish: /tmp/pdfw (out17, logo.png, kirpich.webp, Inter woff2), altay_mold.png (sayt kesmasi, alfa bo'yicha qirqilgan),
# altay_<VAR>.jpg (egasining terilgan rasmi), qr_altay.png (spsplast.uz/ru/catalog/paving/altay), p9/pages9_<VAR>.pdf.
import pikepdf, re, sys, subprocess
from pikepdf import Name
VAR = sys.argv[1]
W = '/tmp/pdfw'
SRC = f'{W}/out17_{VAR}.pdf'
pdf = pikepdf.open(SRC); assert len(pdf.pages) == 127
BLK = re.compile(r'BT\n/(F\w+) ([\d.]+) Tf\n1 0 0 -1 (-?[\d.]+) (-?[\d.]+) Tm\n(.*?)ET\n', re.S)
def cmap(font):
    m = {}
    if '/ToUnicode' not in font: return m
    tu = font.ToUnicode.read_bytes().decode('latin1')
    for blk in re.findall(r'beginbfchar(.*?)endbfchar', tu, re.S):
        for a, b in re.findall(r'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>', blk):
            try: m[a.upper()] = bytes.fromhex(b).decode('utf-16-be')
            except Exception: pass
    for blk in re.findall(r'beginbfrange(.*?)endbfrange', tu, re.S):
        for a, b, c in re.findall(r'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>', blk):
            for i in range(int(a, 16), int(b, 16) + 1): m[f'{i:0{len(a)}X}'] = chr(int(c, 16) + i - int(a, 16))
    return m
def widths(font):
    D = font.DescendantFonts[0]; Wd = list(D.get('/W', [])); out = {}; i = 0
    while i < len(Wd):
        a = int(Wd[i]); b = Wd[i + 1]
        if isinstance(b, pikepdf.Array):
            for j, w in enumerate(b): out[a + j] = float(w)
            i += 2
        else:
            for g in range(a, int(b) + 1): out[g] = float(Wd[i + 2])
            i += 3
    return out, float(D.get('/DW', 1000))
def forms(res, d=0):
    for k, v in res.get('/XObject', {}).items():
        if v.get('/Subtype') == '/Form':
            yield v
            if '/Resources' in v and d < 3: yield from forms(v.Resources, d + 1)
def gl(body): return re.findall(r'<([0-9A-F]{4})>', body)
MISS = []
def renum(idx, fs, old, new):
    """idx-betdagi fs o'lchamli 3 xonali `old` raqamni `new` ga almashtiradi (o'ngga tekislangan); glif yo'q bo'lsa — o'chiradi, MISS ga."""
    hits = 0
    for f in forms(pdf.pages[idx].Resources):
        if '/Resources' not in f or '/Font' not in f.Resources: continue
        c = f.read_bytes().decode('latin1'); changed = False
        for m in list(BLK.finditer(c))[::-1]:
            fn, fss, x, y, body = m.groups()
            if fss != fs: continue
            font = f.Resources.Font.get('/' + fn)
            if font is None or '/DescendantFonts' not in font: continue
            cm = cmap(font); g = gl(body)
            if len(g) != 3 or ''.join(cm.get(x_, '?') for x_ in g) != old: continue
            rev = {v: k for k, v in cm.items()}
            if not all(ch in rev for ch in new):
                MISS.append((idx, fs, new)); hits += 1
                c = c[:m.start()] + c[m.end():]; changed = True; continue
            Wg, DW = widths(font); fsv = float(fss); adv = lambda gg: Wg.get(int(gg, 16), DW) * fsv / 1000
            td = [float(v) for v in re.findall(r'(-?[\d.]+) 0 Td', body)]; ls = td[0] - adv(g[0])
            ng = [rev[ch] for ch in new]
            ow = sum(adv(a) for a in g) + 2 * ls; nw = sum(adv(a) for a in ng) + 2 * ls
            s = f'BT\n/{fn} {fss} Tf\n1 0 0 -1 {float(x) + ow - nw:.5f} {y} Tm\n<{ng[0]}> Tj\n'
            for i in range(1, 3): s += f'{adv(ng[i - 1]) + ls:.7f} 0 Td <{ng[i]}> Tj\n'
            c = c[:m.start()] + s + 'ET\n' + c[m.end():]; changed = True; hits += 1
        if changed: f.write(c.encode('latin1'))
    assert hits == 1, (idx + 1, fs, old, new, hits)

F = f'{W}/node_modules/@fontsource/inter/files'
PW, PH = 793.28, 560.0; SX, SY = 1.00053792, 0.99888095
INK, LAB, HLAB = '#17171a', '#8c8781', '#5d5a56'
def T(x, base, fs, wt, ls, color, text, cls='t', extra=''):
    return f'<div class="{cls}" style="left:{x}px;top:{base - 0.86378 * fs:.3f}px;font:{wt} {fs}px/{fs}px Inter;letter-spacing:{ls}px;color:{color};{extra}">{text}</div>'
def line(x, y, w, op): return f'<div class="ln" style="left:{x}px;top:{y}px;width:{w}px;opacity:{op}"></div>'
def dims(x0, y0, w, h, wl, hl, color):
    yb = y0 + h; yl, xl = yb + 12.02, x0 - 12.02
    s = f'<g stroke="{color}" stroke-width=".42"><path d="M{x0} {yb+.94}V{yb+14.66}M{x0+w} {yb+.94}V{yb+14.66}M{x0-1.89} {yl}H{x0+w+1.89}"/>'
    s += f'<path d="M{x0-.94} {y0}H{x0-14.66}M{x0-.94} {y0+h}H{x0-14.66}M{xl} {y0-1.89}V{y0+h+1.89}"/></g>'
    s += f'<g stroke="{color}" stroke-width="1.06"><path d="M{x0-1.89} {yl+1.89}L{x0+1.89} {yl-1.89}M{x0+w-1.89} {yl+1.89}L{x0+w+1.89} {yl-1.89}M{xl-1.89} {y0+1.89}L{xl+1.89} {y0-1.89}M{xl-1.89} {y0+h+1.89}L{xl+1.89} {y0+h-1.89}"/></g>'
    s += f'<g fill="{color}" font-family="Inter" font-weight="700" font-size="6.5" text-anchor="middle"><text x="{x0+w/2}" y="{yb+20.51}">{wl}</text><text transform="translate({x0-14.85} {y0+h/2}) rotate(-90)">{hl}</text></g>'
    return s
TC, BG = '#2b2d33', '#efede8'
# Eskiz: bitta plitka 200×100 (Паркет betidagi to'rtburchak eskiz uslubi)
w, h = 72, 36; x0, y0 = 59.24, 506.26 - h
sk = f'<rect x="{x0-4.83}" y="{y0-4.83}" width="{w+9.66}" height="{h+9.66}" stroke="{INK}" stroke-width=".49"/><rect x="{x0}" y="{y0}" width="{w}" height="{h}" stroke="{INK}" stroke-width=".98"/>'
sk += f'<path d="M{x0+w/2} {y0+3}V{y0+h-3}M{x0+3} {y0+h/2}H{x0+w-3}" stroke="{INK}" stroke-width=".3" stroke-dasharray="5 1.6 1 1.6" opacity=".4"/>'
sk += dims(x0, y0, w, h, '200', '100', TC)
m = '<img class="mold" src="altay_mold.png">'
m += T(34.02, 430, 5.46, 600, 1.088, LAB, 'ЭСКИЗ · РАЗМЕР ПЛИТКИ, ММ')
m += f'<svg class="sk" viewBox="0 0 397 560" width="397" height="560" fill="none">{sk}</svg>' + T(35.14, 538, 5.46, 600, 0.214, HLAB, 'h 40')
X, XL, WL, y = 161.09, 161, 206, 443
m += line(XL, y, WL, .1608) + line(XL, y + 18, WL, .102) + line(XL, y + 38, WL, .1608)
m += T(X, y + 13, 5.46, 600, 1.088, LAB, 'РАЗМЕР, ММ') + T(296.77, y + 13, 5.46, 600, 1.088, LAB, 'НА 1 М²')
m += T(X, y + 29, 8.39, 600, -.01, INK, '200×100×40') + T(296.77, y + 29, 8.39, 600, -.01, INK, '6 форм')
m += T(X, y + 50, 5.46, 600, 1.088, LAB, 'В ОДНОЙ ФОРМЕ') + T(X, y + 63, 8.26, 600, 0, INK, '9 шт')
m += T(X, y + 75, 5.46, 600, 1.088, LAB, 'МАТЕРИАЛ') + T(X, y + 88, 8.26, 600, 0, INK, 'Полипропилен')
m += '<img class="qr" src="qr_altay.png">'
t = f'<div class="lbg" style="background:{BG}"></div><div class="hbg" style="background:{TC}"></div>'
t += T(34.02, 30, 15.33, 600, 1.992, '#fff', 'АЛТАЙ')
t += f'<div class="hdr">{T(34.02, 47, 7.2, 700, 1.576, "rgba(255,255,255,.88)", "20×10 · 9 ЯЧЕЕК", "t sub")}<div class="bdg"></div>{T(0, 47, 5.86, 800, 1.173, TC, "НОВИНКА", "t bdt")}</div>'
t += '<img class="logo" src="logo.png">' + T(304.33, 43, 8, 700, 0, 'rgba(255,255,255,.75)', '№') + f'<div class="t num" style="top:{43 - 0.86378 * 26.66:.3f}px">001</div>'
t += m + T(351.7, 551, 6, 400, 1.2, '#b3ada5', '004')
t += f'<img class="scene" src="altay_{VAR}.jpg"><div class="tab" style="background:{TC}">АЛТАЙ</div>'
faces = ''.join(f"@font-face{{font-family:Inter;font-weight:{wt};src:url({F}/inter-{s}-{wt}-normal.woff2) format('woff2');unicode-range:{u}}}" for wt in (400, 600, 700, 800) for s, u in (('cyrillic', 'U+0400-04FF,U+2116'), ('latin', 'U+0000-00FF,U+00D7,U+00B7,U+00B2,U+00D8')))
open(f'{W}/alt18.html', 'w').write(f'''<!doctype html><html lang="ru"><meta charset="utf-8"><style>{faces}
@page{{size:{PW}px {PH}px;margin:0}}*{{margin:0;padding:0;box-sizing:border-box}}
body{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
section{{position:relative;width:{PW}px;height:{PH}px;page-break-after:always;overflow:hidden}}
.t{{position:absolute;white-space:nowrap}}.ln{{position:absolute;height:1px;background:{INK}}}
.sk{{position:absolute;left:0;top:0}}
.bdg{{position:absolute;top:38px;height:12px;width:52px;background:#fff;border-radius:1.9px}}
.tab{{position:absolute;left:397px;top:519px;height:18px;padding:0 11px 0 11.94px;font:700 6px/18px Inter;letter-spacing:1.32px;color:#fff;white-space:nowrap}}
.lbg{{position:absolute;left:0;top:0;width:397px;height:100%}}.lbg::before{{content:"";position:absolute;inset:0;background:url(kirpich.webp) 0 0/45px auto;opacity:.035}}
.hbg{{position:absolute;left:0;top:0;width:397px;height:64px;overflow:hidden}}.hbg::before{{content:"";position:absolute;inset:0;background:url(kirpich.webp) 0 0/45px auto;opacity:.13;filter:invert(1)}}
.logo{{position:absolute;left:256px;top:21.76px;width:37.12px;opacity:.92}}
.num{{right:{PW - 371.12 - 0.536}px;font:800 26.66px/26.66px Inter;letter-spacing:-.536px;color:#fff}}
.mold{{position:absolute;left:34px;top:150px;width:329px;filter:drop-shadow(0 11px 10px rgba(20,22,26,.30)) drop-shadow(0 2px 2.5px rgba(20,22,26,.22))}}
.qr{{position:absolute;left:326.6px;top:499.3px;width:40px;height:40px;image-rendering:pixelated}}
.scene{{position:absolute;left:397px;top:0;width:{PW - 397}px;height:100%;object-fit:cover}}
.nb{{position:absolute;white-space:nowrap}}
</style><body><section>{t}</section>
<section><div class="nb" style="right:{PW - 371.12 - 0.536}px;top:{43 - 0.86378 * 26.66:.3f}px;font:800 26.66px/26.66px Inter;letter-spacing:-.536px;color:#fff">017</div>
<div class="nb" style="left:351.7px;top:{551 - 0.86378 * 6:.3f}px;font:400 6px/6px Inter;letter-spacing:1.2px;color:#b3ada5">020</div></section>
<script>for(const h of document.querySelectorAll('.hdr')){{const s=h.querySelector('.sub'),b=h.querySelector('.bdg'),t=h.querySelector('.bdt');const x=Math.round((34.02+s.getBoundingClientRect().width+8.2)*100)/100;b.style.left=x+'px';t.style.left=(x+6.53)+'px'}}</script></body></html>''')
subprocess.run(['node', '-e', f'''
const {{chromium}}=require('/home/claude/spsplast/node_modules/playwright');(async()=>{{const b=await chromium.launch({{executablePath:'/opt/pw-browsers/chromium-1254/chrome-linux64/chrome'}});const p=await b.newPage();
await p.goto('file://{W}/alt18.html',{{waitUntil:'networkidle'}});await p.evaluate(()=>document.fonts.ready);
await p.pdf({{path:'{W}/alt18_{VAR}.pdf',printBackground:true,preferCSSPageSize:true}});await b.close()}})()'''], check=True)
ov = pikepdf.open(f'{W}/alt18_{VAR}.pdf'); assert len(ov.pages) == 2, len(ov.pages)

# 1) Raqamlar +1 (avval, indekslar o'zgarmasidan): eski idx q — model q-2 (≤18) yoki q-3 (≥20), bet raqami q+1; 19 = «Каталог» kirish beti
for q in range(3, 123):
    if q == 19: continue
    model = q - 2 if q <= 18 else q - 3
    renum(q, '26.66', f'{model:03d}', f'{model + 1:03d}')
    renum(q, '6', f'{q + 1:03d}', f'{q + 2:03d}')
assert sorted(MISS) == [(18, '26.66', '017'), (18, '6', '020')], MISS     # Терраццо: glif yo'q -> qatlam
pg = pdf.pages[18]
fx = pdf.copy_foreign(ov.pages[1].as_form_xobject()); nm = pg.add_resource(fx, Name.XObject, prefix='Nd')
pg.contents_add(pdf.make_stream(f'q\n{SX} 0 0 {SY} 0 0 cm\n{nm} Do\nQ\n'.encode()), prepend=False)
# 2) Yangi 4-bet: Алтай №001 + osma «НОВИНКА 2027» belgisi (Антара beti, idx 3 dagi qatlam)
ant = pdf.pages[3]
pc = b''.join(s.read_bytes() for s in (ant.Contents if isinstance(ant.Contents, pikepdf.Array) else [ant.Contents])).decode('latin1')
mb = re.search(r'q\n(0\.99888 0 0 0\.99888 [\d.]+ 0 cm)\n(/[\w-]+) Do\nQ\n', pc); assert mb, 'novinka belgisi'
badge = ant.Resources.XObject[mb.group(2)]
newp = pikepdf.Page(pdf.make_indirect(pikepdf.Dictionary(Type=Name.Page, MediaBox=list(ant.MediaBox), Resources=pikepdf.Dictionary(), Contents=pdf.make_stream(b''))))
pdf.pages.insert(3, newp); newp = pdf.pages[3]
fa = pdf.copy_foreign(ov.pages[0].as_form_xobject()); na = newp.add_resource(fa, Name.XObject, prefix='Al')
nbg = newp.add_resource(badge, Name.XObject, prefix='Nnm')
newp.Contents = pdf.make_stream(f'q\n{SX} 0 0 {SY} 0 0 cm\n{na} Do\nQ\nq\n{mb.group(1)}\n{nbg} Do\nQ\n'.encode())
assert len(pdf.pages) == 128
# 3) «Коллекция 2027» — 17 katak (АЛТАЙ birinchi)
p9 = pikepdf.open(f'{W}/p9/pages9_{VAR}.pdf'); assert len(p9.pages) == 23
pdf.pages[2] = p9.pages[2]
pdf.save(f'{W}/out18_{VAR}.pdf', linearize=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)
print('ok', VAR, len(pdf.pages))
