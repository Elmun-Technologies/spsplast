# 2026-12-01 (egasi): +998 33 338 77 72 kerak emas. Fasad va fasad-mahsulot PDF'larining kontaktlar betida
# shu qator o'chiriladi, pastdagi qatorlar bittaga ko'tariladi, ortiqcha chiziq olinadi, «spsplast.com» -> «spsplast.uz»
# (Instagram qatoridagi «@spsplast.uz» glyflaridan, «@» siz). Matn qatlami ham toza (pdftotext 338 ko'rsatmaydi).
# Ishlatish: python3 fix-telefon-fasad-2026-12-01.py <kirish.pdf> <chiqish.pdf>
import sys, copy, pikepdf
src, dst = sys.argv[1], sys.argv[2]
pdf = pikepdf.open(src)
idx = len(pdf.pages) - 2                     # kontaktlar — oxiridan 2-bet
pg = pdf.pages[idx]
ops = list(pikepdf.parse_content_stream(pg))
lines = [i for i, (o, op) in enumerate(ops) if str(op) == 're' and float(o[2]) == 481 and float(o[3]) == 1]
assert len(lines) == 7, lines
ly = [float(ops[i][0][1]) for i in lines]
blocks = []                                   # (start, end, x, y)
i = 0
while i < len(ops):
    if str(ops[i][1]) == 'BT':
        j = i
        while str(ops[j][1]) != 'ET': j += 1
        tm = next(k for k in range(i, j) if str(ops[k][1]) == 'Tm')
        x, y = float(ops[tm][0][4]), float(ops[tm][0][5])
        if ly[0] < y < ly[-1] + 45: blocks.append([i, j, x, y, tm])
        i = j
    i += 1
rows = sorted({round(b[3], 2) for b in blocks})
assert len(rows) == 7 and len(blocks) == 14, (rows, len(blocks))
R = {r: [b for b in blocks if round(b[3], 2) == r] for r in rows}
drop = set()
for b in R[rows[1]]: drop.update(range(b[0], b[1] + 1))           # 338 qatori
for k in range(2, 7):                                              # qolganlari bittaga yuqoriga
    for b in R[rows[k]]:
        o, op = ops[b[4]]; o = list(o); o[5] = rows[k - 1]; ops[b[4]] = pikepdf.ContentStreamInstruction(o, op)
drop.update({lines[-1], lines[-1] + 1})                            # ortiqcha oxirgi chiziq (re + f)
# sayt qatori: spsplast.com -> Instagram qatori nusxasi «@» siz
site = min(R[rows[6]], key=lambda b: b[2]); ig = min(R[rows[5]], key=lambda b: b[2])
body = ops[ig[0]:ig[1] + 1]
tj = [k for k, (o, op) in enumerate(body) if str(op) in ('Tj', 'TJ')]
td = next(k for k in range(tj[0], len(body)) if str(body[k][1]) == 'Td')
adv = float(body[td][0][0])
new = body[:tj[0]] + body[tj[0] + 1:td] + body[td + 1:]   # «@» Tj va uning Td si; oradagi Tf qoladi
tmk = next(k for k, (o, op) in enumerate(new) if str(op) == 'Tm')
o = list(new[tmk][0]); o[5] = rows[5]; new[tmk] = pikepdf.ContentStreamInstruction(o, new[tmk][1])
# «@» ning Td si olib tashlangani uchun «s» to'g'ridan-to'g'ri Tm nuqtasidan (qator boshi) boshlanadi.
out = []
for k, ins in enumerate(ops):
    if k == site[0]:
        out.extend(new); continue
    if site[0] < k <= site[1] or k in drop: continue
    out.append(ins)
pg.Contents = pdf.make_stream(pikepdf.unparse_content_stream(out))
pdf.save(dst, linearize=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)
print('ok', dst, 'bet', idx + 1)
