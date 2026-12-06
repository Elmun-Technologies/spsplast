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
python3 ../compress_catalog.py SPS_fasad_qoliplar_katalogi_MAX.pdf ../../../public/catalog/pdf/sps-katalog-fasad.pdf --max 2000 --q 82
python3 ../compress_catalog.py SPS_fasad_mahsulot_katalogi_MAX.pdf ../../../public/catalog/pdf/sps-katalog-fasad-mahsulot.pdf --max 2000 --q 82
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
| PL-004 Рифленый 400×1200 h40 (2026-12-06) | IMG_3903–3905 (oq ABS qolip): kenglik 7 teng tasma (57,14 mm); qolipda 2·4·6-tasmalar ~10 mm (9,4/10,4/11,8) ko'tarilgan yassi, orasi tor V-chuqur emas — qiya (~2,5 mm) devorli; ko'tarilgan tasmalar ramkadan ~25 mm oldin tugaydi (tubida kichik pog'ona) | yarim doira kesimli yumaloq rifli (7 ta) | qayta qurildi: p47 (qolip beti, ИЗДЕЛИЕ, profil chizmasi, sahna), mahsulot katalogi p71 (mahsulot, profil, sahna), sayt (`riflyoniy` rasmlari, r_04), 3D `hm/62`. Mahsulot: 4 yassi qirra + 3 yassi kanal, chuqurlik 10 mm (fotodan, taxmin ±1,5), uchlarida 25 mm yopiq belbog' |

- `gen_hm.py` — mahsulot relyefi (0,25 mm/px). `prep.py` — normal (obyekt fazosi) + AO + geometriya (0,5 mm). `dec.html/dec.js` +
  `run.mjs` — three.js (SwiftShader) render: qora PP (och bort), oq ABS, krem mahsulot; kamera har bo'lak uchun asl betdagi
  burchaklardan PnP (`cfg.py`, f≈6000 px) — joylashuv asl dizayn bilan bir xil. `final_sq.py` — studiya foni (asl betdan
  polinom) + yumshoq soya. `front_cfg.py` / `quad_cfg.py` — ИЗДЕЛИЕ va mahsulot katalogi rasmlari (old ko'rinish / burchakdan, PnP).
- Sahnalar (`scene_fix.py`): devor tekisligi gomografiyasi yo'qolish nuqtalaridan (`vp.py`, f≈3090 px), masshtab eski naqsh
  katagidan; eski relyef o'rniga yangi relyef soyasi, sahnaning o'z yorug'ligi saqlanadi (quyosh/soya niqobi + ambient,
  daraxt soyasi chegarasi). Panel cheti — ramka bo'yicha median tozalash. Sayt sahnalari: `site_scene.py` (SIFT moslash).
- `patch_pdfs.py` — MAX PDF'larga rasm almashtirish (q97 4:4:4); `fix_caption.py` — «SPSPLAST.COM» → «SPSPLAST.UZ».
- PL-004 (`gen_hm.py pl004 pl004k`): `long_cfg.py` — uzun bo'lak betdagi to'rtburchakka PnP (f qat'iy, tayanch nuqtasi erkin: sahifa renderi markazdan siljigan kesim — `dec.js` `cfg.aspect`); `pose_cfg.py` — yaw/pitch/roll bo'yicha sayt rasmlari; `scene_fix.py` «flat light» rejimi + `yoff` (panel choki deraza tagida) + `excl` (to'siqlar); `patch_pl004.py` (p47/p71), `site_pl004.py` (sayt webp + r_04). Mahsulot katalogi p71 foni: chap rastr gorizontal davri 576 px (aniq) → eski mahsulot/soya o'rniga yonidagi toza 576 px siljitilgan ustunlar.
- 3D modellar: `scripts/3d/fasad/hm/32.npz` (FSD-008) va `40.npz` (FSD-016) shu relyefdan, `npm run 3d:fasad -- FSD-008 FSD-016`.
- Ishchi papka tuzilishi (repoda emas): `src/L{23,25,30,38}.png` (asl FASAD_QOLIP chap rastrlari), `src/p30_2304x1412.jpg`,
  `src/p38_2400x1470.jpg` (sahnalar), `src/p{30,38}_1400x1400.jpg` (ИЗДЕЛИЕ), `src/M{41,49}.png` (mahsulot katalogi), `r/data/`, `v/`.


## Filyonka (faqat ko'rinish, 2026-12-06)
`gen_hm.py filyonka` — IMG_3931–3934 dagi ramkali panel (tashqi yassi hoshiya, pog'onali + kovak halqa, botiq maydon). O'lcham (600×480) va profil balandligi (~14 mm) O'LCHANMAGAN — taxmin; kataloglarga va saytga QO'SHILMAGAN, faqat `filyonka_preview.jpg`.

## Termopanel: bir dizayn = bir bet (2026-12-06, egasi)

Bir dizaynning ikki o'lchami (30×60 / 25×50, «Гладкий» da 20×40 ham) bitta betga birlashtirildi: sarlavha ostida «30×60 · 25×50 · TP-001 · TP-007»,
har o'lcham uchun spetsifikatsiya qatori, masshtabli ichma-ich eskiz (vektor, o'lchamlari bilan). 12 bet → 8 (qolip 72 → 68, mahsulot 108 → 104),
mundarija, bo'lim betlari («N МОДЕЛЕЙ · СТР.»), muqovadagi «76» va pastki bet raqamlari yangilandi.
Hamma qadamlardan KEYIN (fix.py + patch_pdfs.py + PL-004) ishlatiladi, ya'ni compress_catalog.py dan oldin:
```
python3 termo_merge.py qolip    SPS_fasad_qoliplar_katalogi_MAX.pdf  out_q.pdf donor.pdf   # 72 -> 68 bet
python3 termo_merge.py mahsulot SPS_fasad_mahsulot_katalogi_MAX.pdf  out_m.pdf donor.pdf   # 108 -> 104 bet
python3 verify.py qolip|mahsulot in.pdf out.pdf
```
Faraz (egasi tasdiqlashi kerak): КРУГЛАЯ / 3D / БРИЛЛИАНТ / ЛАБИРИНТ uchun 30×60 qatori = 300×600, 30 мм, 5,5 шт (25×50 faqat shu modellarda bor edi).
КУБА bitta o'lchamli qoldi (3D 25×50 bilan juftligi tasdiqlanmagan). Birlashgan betdagi rasmlar faqat asosiy modeldan.
Skript sahifa sonini qat'iy tekshiradi (72 / 108) — yangi bet qo'shilsa `KIND_CFG['npages']` ni yangilang.
