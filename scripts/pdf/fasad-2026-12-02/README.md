# Fasad kataloglari tuzatish (2026-12-02)

Ikki bosma katalog: «Формы для фасадного декора» (72 bet) va «FASAD MAHSULOT» (108 bet).

## Nima qilinadi (`fix.py`)
1. Har model betidan «№ 0NN» (raqam + «№» formasi) olinadi, logo (chap yarim rastrda) raqam turgan o'ng chetga
   suriladi — sarlavha lentasining naqshi (davri avtomatik topiladi) bilan eski joy tozalanadi.
2. «spsplast.com» → «spsplast.uz», «Номер модели указан» → «Код модели указан» — glif darajasida: Chromium Type3
   shriftlarining o'z gliflari, yetmagan harf (u, z, К) `donor.pdf` dan (o'sha Inter OTF, glif proseduralari bayt-bayt bir xil).
3. QR: hammasi `https://spsplast.uz/...` (3D sahifalar yo'li saqlanadi); vaqtinchalik `spsplast.2.29.137.243.sslip.io`
   QR'lari → sayt sahifalari (3D katalog, kontakt, hamkorlar, tayyor mahsulotlar, bosh sahifa).
4. Mundarija: qizil model raqamlari olinadi, nom + kod chapga suriladi (klip to'rtburchagi ham kengaytiriladi).
5. Orqa muqovadagi «Chaos Corona …» render yozuvi olinadi. Mahsulot katalogidagi QR osti yozuvi «SPSPLAST.COM» (katta harf,
   80 bet) ham «SPSPLAST.UZ» ga (birinchi o'tishda faqat kichik harfli juftlik bor edi).
6. Dekor betlari — `rerender/` (pastda). Egasining telefon suratlari endi betga qo'yilmaydi (egasi: «faqat namuna edi»).

## Ishlatish
```bash
python3 heic2jpg.py <heic papka> <jpg papka>                       # egasining iPhone suratlari (pillow-heif)
python3 rectify.py jpg/IMG_3917.jpg m_fsd008.jpg 0 265,817 3887,913 3892,2191 281,2323   # faqat o'lchash uchun
python3 rectify.py jpg/IMG_3926.jpg m_fsd016.jpg 0 463,1045 2701,1052 2756,3352 410,3350   # (betga qo'yilmaydi)
# donor.pdf: Chromium'da `font-family: Inter` (tizim OTF) bilan lotin+kirill alifbosi, 400–800 og'irlik
python3 ../fix-telefon-fasad-2026-12-01.py FASAD_QOLIP.pdf q0.pdf    # 338 qatori (agar hali olinmagan bo'lsa)
python3 fix.py qolip q0.pdf q1.pdf donor.pdf
python3 rerender/patch_pdfs.py qolip q1.pdf SPS_fasad_qoliplar_katalogi_MAX.pdf <assets>   # pastga qarang
python3 fix.py mahsulot <mahsulot_MAX.pdf> m1.pdf donor.pdf
python3 rerender/patch_pdfs.py mahsulot m1.pdf SPS_fasad_mahsulot_katalogi_MAX.pdf <assets>
python3 ../compress_catalog.py SPS_fasad_qoliplar_katalogi_MAX.pdf ../../../public/catalog/pdf/sps-katalog-fasad.pdf --max 1900 --q 80
python3 ../compress_catalog.py SPS_fasad_mahsulot_katalogi_MAX.pdf ../../../public/catalog/pdf/sps-katalog-fasad-mahsulot.pdf --max 1800 --q 80
```
Kirish PDF'lari (124–193 MB) va suratlar repoda yo'q. Suratlar: egasining Drive papkasi (55 ta HEIC, 2026-12-01).

## Dekor qoliplari: aniq qayta render (`rerender/`, 2026-12-02, 2-o'tish)

Egasining 55 ta surati (Drive, IMG_3893–3948) **namuna** sifatida ishlatildi: naqsh o'lchandi, geometriya qayta qurildi,
qolip va mahsulot katalogdagi uslubda render qilindi (AI generatsiya / AI upscale yo'q).

| Model | Haqiqiy qolip (suratlardan) | Katalogda edi | Qaror |
|---|---|---|---|
| FSD-001 Декор 1 | IMG_3893–97, 3902, 3913–15 | dizayner renderi (egasining STL) — ko'zgu aksi suratga mos | asl render qaytarildi (p23), sahna/kichik rasm to'g'ri |
| FSD-002 Декор 2 | IMG_3906–12: 18×6 katak (66,7 mm), diagonal barg (qolipda bo'rtiq) checkerboard, tugunlarda 4 burchakli yulduz | STL renderi xuddi shunday | asl render qaytarildi (p25), sahna/kichik rasm to'g'ri |
| FSD-008 Декор 8 | IMG_3898–3901, 3916–17: yassi tepa olti burchak, h 40 mm (10 qator), ustun qadami 34,6 mm (≈34,6 ustun), qolipda bo'rtiq piramida → mahsulotda olti burchakli piramida chuqurcha, ~9 mm | cho'zinchoq oval «gumbaz», ~23 ustun | qayta qurildi: qolip beti (p30), ИЗДЕЛИЕ, sahna; mahsulot katalogi p41; sayt |
| FSD-016 Декор 2 50×50 | IMG_3926–27: 6 qator × 83,3 mm, qatorlar 2·3·2·2·3·2 g'isht (bo'linish 0,45 / 0,33+0,78 / 0,54 — mahsulot ko'rinishida), har g'isht yuzi pona (bir uzun cheti ~18 mm, ikkinchisi ~6 mm), choklar 7 mm, devorlar qiya | 2·3 almashadigan qatorlar, bir xil faska | qayta qurildi: p38, ИЗДЕЛИЕ, sahna; mahsulot katalogi p49; sayt |

- `gen_hm.py` — mahsulot relyefi (0,25 mm/px). `prep.py` — normal (obyekt fazosi) + AO + geometriya (0,5 mm). `dec.html/dec.js` +
  `run.mjs` — three.js (SwiftShader) render: qora PP (och bort), oq ABS, krem mahsulot; kamera har bo'lak uchun asl betdagi
  burchaklardan PnP (`cfg.py`, f≈6000 px) — joylashuv asl dizayn bilan bir xil. `final_sq.py` — studiya foni (asl betdan
  polinom) + yumshoq soya. `front_cfg.py` / `quad_cfg.py` — ИЗДЕЛИЕ va mahsulot katalogi rasmlari (old ko'rinish / burchakdan, PnP).
- Sahnalar (`scene_fix.py`): devor tekisligi gomografiyasi yo'qolish nuqtalaridan (`vp.py`, f≈3090 px), masshtab eski naqsh
  katagidan; eski relyef o'rniga yangi relyef soyasi, sahnaning o'z yorug'ligi saqlanadi (quyosh/soya niqobi + ambient,
  daraxt soyasi chegarasi). Panel cheti — ramka bo'yicha median tozalash. Sayt sahnalari: `site_scene.py` (SIFT moslash).
- `patch_pdfs.py` — MAX PDF'larga rasm almashtirish (q97 4:4:4); `fix_caption.py` — «SPSPLAST.COM» → «SPSPLAST.UZ».
- 3D modellar: `scripts/3d/fasad/hm/32.npz` (FSD-008) va `40.npz` (FSD-016) shu relyefdan, `npm run 3d:fasad -- FSD-008 FSD-016`.
- Ishchi papka tuzilishi (repoda emas): `src/L{23,25,30,38}.png` (asl FASAD_QOLIP chap rastrlari), `src/p30_2304x1412.jpg`,
  `src/p38_2400x1470.jpg` (sahnalar), `src/p{30,38}_1400x1400.jpg` (ИЗДЕЛИЕ), `src/M{41,49}.png` (mahsulot katalogi), `r/data/`, `v/`.
