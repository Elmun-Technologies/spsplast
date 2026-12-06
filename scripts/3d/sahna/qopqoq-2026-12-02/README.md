# «Soty» qopqoqlari — 3D render (2026-12-02)

Egasining suratlari (IMG_3941–3944 — ikki qiyali, IMG_3945–3948 — piramida; faqat ma'lumot, saytga/katalogga QO'YILMAYDI) bo'yicha
oq ABS qoliplar. Ustdan ko'rinish (3944, 3948) perspektivadan to'g'rilandi, olti burchak katagi o'lchab chiqildi (qadam, qiyalik, X tizma
pog'onalari, gardish) — `hm.py` shu o'lchovlardan balandlik xaritasi (mm, 0.6 mm/piksel) quradi. **Haqiqiy o'lcham noma'lum**: surat masshtabsiz,
shuning uchun olti burchak uchidan-uchiga 70 mm deb olingan (piramida tanasi ≈ 450 mm, ikki qiyali ≈ 320×640 mm — TAXMINIY, saytda/katalogda
yozilmaydi, «уточняется»). Mutanosiblik: piramida — balandlik ≈ 0.26 asos (qiya ≈ 20°, tepasi X shaklidagi 5 pog'onali tizma); ikki qiyali —
qiya ≈ 24°, uzunasiga tizma bandi (64 mm li segmentlar, pog'onali).

```bash
SAHNA_ASSETS=/tmp/scn python3 hm.py     # $SAHNA_ASSETS/tex/qq_<nom>_{p,m}.bin + .json (p = quyma, m = qolip)
python3 tex.py                          # protsedura g'isht teksturasi (brick_a/n.png)
export PW_CHROMIUM_PATH=/opt/pw-browsers/chromium-1254/chrome-linux64/chrome
R="node scripts/3d/sahna/run.mjs qopqoq.html"
$R out/mold_pir.png "m=mold&k=piramida&az=0&el=89.5&shadow=0&ss=2&cs=0.93&sunaz=225&sunel=44&sun=2.4&env=0.3&hemi=0.35&fill=0.35&exp=0.95" 1500 1500   # qolip (ustdan, shaffof)
$R out/cast_pir.png "m=cast&k=piramida&ss=2&az=25&el=36&sunaz=150&sunel=55&env=0.3&hemi=0.25&sun=3.2&fill=0.25&cs=0.9&sr=5" 1500 1100                 # beton quyma
$R out/sc_pir.jpg "m=scene&ss=1&cx=-0.75&cy=2.45&cz=2.1&tx=0.05&ty=1.85&fov=34&sunaz=135&sunel=42&sm=4096&lawnr=22&lawng=4.4&lawnb=24&exp=1.05&fogn=10&fogf=45" 1500 2120
python3 publish.py                      # media-src/live + clean (kompozitsiya alfa) + katalog rasmlari ($CAPS/cat)
```
`k=ikki_qiya` + `rot=90` — ikkinchi model. Sahna: g'isht ustun (380 mm) + 250 mm devor, ustida qopqoqlar, HDRI bog'; render ~4–10 daqiqa
(swiftshader, CPU). `studio.py` — qolipni katalogdagi to'q studiya fonida burib qo'yadi (yevrozabor katalogidagi qoliplar bilan bir xil fon).
Oq qolip rangi aniq «surat»dagi sut-oq ABS; yaltiroqlik (clearcoat) yengil. AI generatsiya/kattalashtirish yo'q.
