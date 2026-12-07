# Egasining qolip suratlari → fasad / mahsulot / zabor kataloglari va sayt (2026-12-07)

Egasi (2026-12-06): «qolip suratlari bizniki, maksimal ishlating; o'lchamlar eski katalogdan». Avval bu suratlar
«generatsiya» deb o'tkazib yuborilgan edi — xato. Kirish fayllari repoda emas (zip va chat suratlari):

- `SPS_oq_dekor_va_karniz_21_qolip.zip` — FSD-001…016 (oq ABS), KRN-005/006/007/008/010
- `SPS_Dekor_16_model_32_rasm_tabiiy.zip` — FSD-001…016 × {Oq_ABS, Qora_PP}
- chat suratlari: NL-003, PL-002, PL-004, PL-014, soty qopqoqlari (2), sokol qoliplari SL-001…004 va «Sokol 650×300»,
  gul naqshli dekor (yangi), 5 ta sokol sahnasi

## Qadamlar

1. `cutall.py` / `cut_up.py` — fonsiz kesma. rembg (isnet) och qolipda ichki joylarni «teshib» yuboradi, shuning uchun
   to'rtburchak qoliplarda niqob = eng katta bo'lakning **qavariq qobig'i**; soty qopqoqlari va sokollar — fon rangi
   bo'yicha kalit (`R−G`: pushti-bej fon ≈ 20, och qolip ≈ 3) + teshiklarni to'ldirish.
2. `compose.py` — qolip katalogining studiya kvadrati (2107×2004, `SQ`): fon — asl betdan polinom (`bgfill.poly_bg`,
   barcha betlarda bir xil), ustiga kesmalar + yumshoq soya. FSD: tepada qora PP, pastida oq ABS, **mahsulot asl
   betdan saqlanadi** (pastki bog'langan bo'lak; 32/34-betlarda `CLIP`/`CUT`). 120×40 va 100×50 / 80×40 suratlar
   soat strelkasi bo'yicha 90° buriladi (mahsulot naqshi bilan solishtirilgan), 50×50 burilmaydi.
   Bitta buyumli betlar (`SINGLE`): KRN ×5, NL-003 (41), PL-002 (42), PL-004 (43), PL-014 (49), SL-002 (58), SL-004 (59).
3. `patch_max.py <MAX kirish> <MAX chiqish>` — bet rasmidagi kvadrat va `new/scene_<bet>_<w>x<h>.jpg` sahnalar.
4. Veb nusxa (2026-12-07 kechki, «eng tiniq»): `../compress_catalog.py … --max 2400 --q 90 --recompress` (`--ss 0` qolip, `--ss 2` mahsulot); sozlamalar jadvali — CLAUDE.md «Eng yuqori sifat».
5. `site_imgs.py`, `site2.py` — sayt fayllari (pastga qarang), keyin `npm run photos:import`.

## Sokollar (egasi tasdiqlagan moslik)

| Kod | Qolip | Sahna |
|---|---|---|
| SL-001 75×50 | maydon + 4 kvadrat + valik | hovuzli villa |
| SL-002 75×40 | maydon + 3 kvadrat + valik | oq hi-tech villa |
| SL-003 60×40 | kulrang, ichma-ich ramka | oq uy, yashil hovli |
| SL-004 80×60 | 2 baland maydon + valik | beton + korten |
| Sokol 650×300 | maydon + 1 uzun to'rtburchak | ofis-butik |

Sahnalar: egasi bergan hovli rasmlari asosida **faqat muhit** AI bilan almashtirilgan (Seedream 5.5, image edit);
panel naqshi har birida asl rasm bilan ko'z bilan solishtirilgan (SL-002 birinchi urinishda o'rta panelda 2 kvadrat
chiqdi — qayta qilingan). Saytda `…-scene-3d.webp` («3D vizualizatsiya» yorlig'i bilan) — bu surat emas.
Qolip katalogida sahna ko'zgu qilingan (o'ng pastda «ИЗДЕЛИЕ» oynasi panellarni yopmasin).

Ochiq: «maydon + 2 to'rtburchak, valiksiz» qolip (va uning sahnasi) — kodi aniqlanmagan, hech qayerga qo'yilmagan.

## Sayt

- FSD ×16: `fasad_dekor-<slug>-qolip.webp` — PP + ABS bir kadrda (eski `-qolip-3d` yo'llari `catalog-keep-2026-12-06.txt`).
- KRN / NL / PL / SL-002 / SL-004: `-qolip.webp` shu nom bilan almashtirildi (baza sync kerak emas).
- SL-001, SL-003 qoliplari **qaytarildi**: `catalog-add-2026-11-29…json` dan `retire` yozuvi olindi, yangi faylda `restore`
  (`catalog-sync.ts`: `archived` → `published`).
- Sokol 650×300 va soty qopqoqlari — `media-src/live/` + niqob (`kompozitsiya alfa`, manifestda sha).
- `public/3d/sl-00N/r_04.jpg` va `tayyor-sl-00N-…-fasad.webp` — yangi sahnalar.
- Yangi model `gul-naqshli-dekor` (kodsiz, o'lchami noma'lum — egasi bergach `patch`).
- Zabor katalogi 14–15-betlar (soty qalpoq / parapet): studiya rasmi egasining suratidan.

## Zabor katalogi 19-bet: «Панжара» natijasi (2026-12-07, egasi)

O'ng yarimda qolipning yaqin surati («ФОРМА · ПАНЖАРА») turgan edi — natija (skameyka) yo'q. Endi katalog agentining
`PANJARA-sahna.jpg` (1736×1736) rasmi: tik kadr (o'ng tomon, yon qism ko'rinadi), 2400×3394 ga Lanczos (manba kichik — AI
kattalashtirish ishlatilmagan). Yorliq «СКАМЕЙКА · ПАНЖАРА»: 18-betdagi «СКАМЕЙКА» gliflar bloki ko'chirilgan (shrift bir xil),
keyingi ikki blok Td va fon to'rtburchagi (162 → 186) moslangan.

## Karnizlar — mahsulot katalogi va /ready (2026-12-07, kechki tekshiruv)

Qolip katalogi (35–39) bilan bir manba (`scripts/3d/sahna/karniz-2026-12-07/profil.json`):

```bash
# render papkasi: sk/<KOD>.png, scene_<KOD>.jpg, tileL_<KOD>.png (karniz.html m=cast alpha=1, 2600×2600)
python3 karniz_mahsulot_pdf.py <mahsulot MAX.pdf> <chiqish.pdf> <render papkasi>   # 52–55, 57-betlar
python3 karniz_ready_sayt.py <render papkasi>                                     # /ready: -scene, -scene-sm, -fasad
python3 ../compress_catalog.py <MAX> public/catalog/pdf/sps-katalog-fasad-mahsulot.pdf --max 2400 --q 90 --ss 2 --recompress
```
KRN-009 (56-bet) va qolipi arxivlangan boshqa tayyor karnizlar — qolip surati yo'q, tegilmagan.

## Karniz sahnalari — asl renderga qaytarildi (2026-12-08, egasi)

Egasi: «after renderlarni o'zim bergan edim, o'shalardan qil, hovli generatsiya qilma». O'zimiz qilgan sahnalar olib tashlandi:
```bash
python3 karniz_sahna_qaytar.py <joriy MAX> <karnizdan oldingi MAX> <chiqish> qolip|mahsulot   # 35–39 / 52–55, 57
```
Sayt: `public/3d/krn-*/r_04.jpg`, `*-karniz-scene(-sm)-3d.webp`, `tayyor-*-karniz-tayyor-fasad.webp` — git'dan asl render.
`karniz_pdf.py`, `karniz_mahsulot_pdf.py`, `karniz_ready_sayt.py`, `sayt.py` da `SAHNA = False` (chizma va изделие qoladi).

## Egasining 80 ta fayli: mahsulot rasmi = renderi, suv belgisi olindi (2026-12-08, egasi: «go»)

Egasi `egasi-2026-12-08/` (87 fayl, 7 tasi takror → 80) berdi: karniz mahsulot renderlari, studiya renderlari, penoplast/agraf
kesimlari, fasad renderlari. Kodga moslash fayl nomi bo'yicha EMAS (egasining «35_1» = bizning KRN-005), profil shakli bo'yicha
(`profil.json`) va SIFT taqqoslash bilan:

| Kod | Mahsulot rasmi | Sahna (avvaldan) |
|---|---|---|
| KRN-005 | `06_render_35_1.png` | `23_35_2_dumaloq` |
| KRN-006 | `07_render_50.png` | `21_50` |
| KRN-007 | `03_render_35_3.png` | `22_35_3` |
| KRN-008 | `08_30x120_karniz.jpg` (+ `niqob/KRN-008.png`) | `60_25_taroq` |
| KRN-010 | `09_20x120_karniz.jpg` (+ `niqob/KRN-010.png`) | `60_25_taroq` |
| KRN-004-35 / KRN-009 | `04_render_35_2` / `01_render_25_5` — avval ham shu | `24` / `60` |

```bash
python3 ../../3d/sahna/karniz-2026-12-07/egasi_render.py <egasi papkasi> <render papkasi> KRN-008=…/niqob/KRN-008.png KRN-010=…/niqob/KRN-010.png
# <render papkasi>/sk/ — chizmalar: chizma.py chiqishi (profil.json dan), o'zgarmagan
python3 karniz_pdf.py …; python3 karniz_mahsulot_pdf.py …; python3 karniz_ready_sayt.py <render papkasi>
python3 ../../3d/sahna/karniz-2026-12-07/sayt.py <render papkasi>
```
Qolip katalogi 35–39 (ИЗДЕЛИЕ), mahsulot katalogi 52–55, 57 (chap yarim), sayt `*-karniz-mahsulot-3d.webp` va `/ready`
`tayyor-*-karniz-tayyor-scene(-sm).webp`. Sahna (`SAHNA = False`) tegilmagan.

**Suv belgisi («STONE PROFY SERVISE», telefon, strelkalar)** 15 ta `public/3d/<id>/r_04.jpg` da edi (QR 3D sahifa «Obyektda»
va arxivdagi qolip sahnalari). Egasining toza renderidan xuddi shu kadrga (`suv_belgisiz.py`, 1400 → ~2560 px):
kpl-003 ← 67, krn-002 ← 33, krn-003 ← 34, krn-004_35 ← 24, krn-009 ← 60, krn-012 ← 74, nl-002 ← 38, pl-003 ← 40,
pl-005 ← 31, pl-010 ← 47, pl-011 / pl-013 ← 49. Kadri boshqa bo'lgani uchun to'liq qo'yilgan: krn-011 ← `75_muqarnas_fasadda`,
krn-001 / krn-004_18 ← mahsulot katalogi 48 / 47-bet sahnasi (tik). Qolganlari (fsd, tp, sl, kpl-001…008, pl-002/004/006–009/012/014–016)
— toza. Tayyor mahsulot `-tayyor-scene` (kulrang studiya) va `-tayyor-fasad` rasmlarida suv belgisi yo'q.

Katalogga hali kiritilmagan (kod so'raladi): tishli (dentil) karnizlar 05 / 11 / 84 / 86, penoplast + agraf kesimlari 15–20,
`02_render_35_4`, «riflyoniy» 80 (bizning PL-004 qayta qurilishidan farq qiladi), 25/26/36/39/41/56–58/76/82.

### 2-o'tish (o'sha kun, egasi: «shu qoliplarda hammasi shunaqa bo'lsin» — studiya renderlari 12/13/14)

Mahsulot rasmi endi hamma karnizda egasining **studiya renderi** (och kulrang studiya, krem rang, ankerlar): KRN-005 ← `12_3_karniz`,
KRN-006 ← `14_1_karniz`, KRN-007 ← `13_2_karniz`, KRN-008 ← `08`, KRN-010 ← `09`, KRN-004-35 ← `10_6_karniz` (mahsulot katalogi 51-bet va
`/ready`). Avvalgi 06/07/03 PNG renderlari (pushti, to'q kulrang uchli) almashtirildi. Moslash profil shakli bo'yicha (12_3: tokcha + katta kov +
pastda zinalar; 13_2: kov + pastda dumaloq valik; 14_1: 50 sm, zinali). Niqoblar `niqob/<KOD>.png` (rembg isnet, bir marta) — `egasi_render.py`
ularni o'zi oladi. `karniz_mahsulot_pdf.py`: sarlavha chegarasi faqat yuqori 440 qatordan (oldingi mahsulotning to'q uchi chalg'itardi), mahsulot
tozalash doim sarlavha ostidan boshlanadi. Studiya renderi yo'q: KRN-002/003/004-18/009 (agent renderi qolgan), KRN-011 (muqarnas).

### 3-o'tish (o'sha kun, egasi: «studiya renderini» — o'z foni bilan, kesmasdan)

Studiya renderi endi kesilmaydi: och kulrang fon va yumshoq soya bilan qoladi. `egasi_render.py` JPG manbadan `cast_` (1400 kvadrat,
qolip katalogi ИЗДЕЛИЕ), `sq_` (2000 kvadrat, sayt `-mahsulot-3d` va `/ready` `-tayyor-scene`) va `full_` (mahsulot katalogi chap yarmi —
yumaloq burchakli kartochka) yozadi; kvadratga tepa/past chetdagi qatorni takrorlab to'ldiriladi (fon gradienti uzilmaydi).
`tileL_`/`tile_` (kesma) faqat PNG manba uchun ishlatiladi.
