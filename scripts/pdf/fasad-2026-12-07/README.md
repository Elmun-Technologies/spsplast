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

## Termopanel / bilayn / dekor — egasining studiya renderlari; karniz, tyaga, kapitel sahnalarida strelka (2026-12-08)

Egasi o'lcham guruhlari bo'yicha mahsulot renderlarini berdi (30×60, 25×50, 50×50, 120×40 bilayn, 100×50 / 80×40 dekor,
nalichnik, pilyastr; old ko'rinish PNG'lari va obyekt sahnalari). Kodga moslash naqsh bo'yicha (fayl nomidagi raqamlar
egasining o'ziniki va o'zaro mos emas: dekor «4.png» = uchburchak = FSD-005).

```bash
python3 egasi_studiya.py <egasi papkasi> sayt                          # *-mahsulot-3d.webp, /ready tayyor-*-tayyor-scene(-sm).webp
python3 egasi_studiya.py <egasi papkasi> qolip    <MAX> <chiqish>      # ИЗДЕЛИЕ 1400×1400 (TP 11–18, FSD 19–34)
python3 egasi_studiya.py <egasi papkasi> mahsulot <MAX> <chiqish>      # chap yarim betdagi mahsulot (TP 15–22, BP 24–27, FSD 30–45)
python3 strelka.py qolip|mahsulot <kirish> <chiqish>                   # vektor strelka (qolip 35–41, 52–57; mahsulot 47–63, 81–88)
python3 strelka.py sayt <strelkasiz mahsulot MAX>                       # r_04.jpg, -scene(-sm)-3d.webp, /ready -fasad.webp (SIFT bilan o'sha joy)
```

- Studiya renderi yo'q — tegilmagan: TP-011 (20×40), BP-005 (30×120), FSD-008, FSD-013 (faqat oq fonli old/yon ko'rinish).
- Mahsulot katalogida eski mahsulot fon palitrasi bo'yicha topiladi (karnizdagi «davr bilan solishtirish» bir tekis
  30×60 «Гладкий» panelda pastki yarmini qoldirib ketardi).
- Obyekt sahnalari (33 ta): 27 tasi saytdagi va katalogdagi sahna bilan aynan bir xil (piksel farqi 0) — demak egasining
  o'zi. Yangi: bilayn BP-001/002/003/004 — `public/3d/bp-00N/r_04.jpg` dagi suv belgili («STONE PROFY SERVISE», telefon)
  sahna egasining toza renderi bilan almashtirildi (`suv_belgisiz.py`: 29→bp-001, 27→bp-002, 28→bp-003, 26→bp-004).
  BP-005 r_04 hali suv belgili (toza render yo'q).
- Strelka (egasi: «karnizlar rasmda qayerda ishlatilgani bilinmay qolyapti — kichkina bilinar-bilinmas strelka»): qizil
  #d7262e ingichka chiziq + oq hoshiya, uchi mahsulot profilida (`TIP`, ko'z bilan tekshirilgan). PDF'da vektor (sahna
  rasmi qayta kodlanmaydi); saytga rasmga chiziladi. `SAYT_SKIP` / `SAYT_TIP` — r_04 katalogdagidan boshqa render bo'lgan holatlar.
  Sahna rasmi almashsa TIP ni qayta tanlang; skriptni ikki marta yurgizmang (strelka ikki marta chiziladi — PDF'da tekshiriladi).
- Pilyastr (11 render) va nalichnik (6 render) hali qo'yilmagan — katalogdagi pilyastr shakllari (ramkali, 5–6 kanalli) bilan
  aniq mos kelmaydi, kod egasidan so'raladi.

## Egasining 2-tekshiruvi (2026-12-09)

`mk5.py` (sutrang tus), `mk5b.py` (zavod suratlari: rembg + to'rtburchak qobiq), `mk5c.py` (K-suratlar toza chet bilan, P02), `mk5d.py`
(kapitel uzunligi — `relen`, juft qolip, P07) → `cut5/`; `compose.py` (`MOLDS_ONLY=1`, kerakli betlar) → `patch_2tekshiruv.py <MAX> <chiqish> <dir>`
(kvadratlar + KPL-001 sahnasi/strelkasi) → veb nusxa, BOSMA. Sayt: `site_imgs.py` oxiri (`K2026`), `kpl001_sahna_sayt.py <MAX>`.
Moslik jadvali va ochiq savollar — CLAUDE.md («Fasad qolip katalogi: karniz oilasi»).

## Eski mahsulot katalogidagi HAMMA kod qolipi bilan (2026-12-09, egasi: «hammasi bo'lishi shart qoliplari bilan»)

Qolip katalogi 68 → **89 bet**: +21 kod (BP-001…005, KRN-001, 002, 003, 004 18×120, 004 35×120, 009, 011, 012, NL-002, PL-003, 005, 010,
011, 013, KPL-003, 008) va 10 ta mavjud bet tuzatildi (NL-001, NL-003, PL-009, 012, 014, 015, KPL-001, 004, 005, 006).

```bash
python3 build9.py <qolip MAX 68 bet> <mahsulot MAX> /tmp/b9_full.pdf      # yangi betlar + tuzatishlar + tartib (qpdf)
python3 finish9.py /tmp/b9_full.pdf <chiqish MAX>                          # bet raqamlari + mundarija (HTML → Chromium)
python3 ../compress_catalog.py <MAX> /tmp/w.pdf --max 2400 --q 90 --ss 0 --recompress && qpdf --linearize /tmp/w.pdf …/sps-katalog-fasad.pdf   # 94 MB
```
- **Yangi bet = o'xshash betning nusxasi** (`addpage.dup`): chap rastrga yangi qolip kvadrati; chizma, sahna (matritsasi va strelkasi bilan),
  «ИЗДЕЛИЕ» (mahsulot rastridan kvadrat kesma) — mahsulot katalogining shu kod betidan; QR `https://spsplast.uz/3d/<kod>/`; matn glif
  darajasida (`glyphs.replace_in_block`; yetmagan harf — mahsulot PDF'i donor). Rasmlar betdagi o'rni bo'yicha emas, `cm` matritsasi
  bo'yicha topiladi (518.75 = chizma, 744 px = QR, 421.875 = изделие) — mahsulot betlarida tartib har xil.
- **Qolip manbasi** — qoida: har qolip betga qo'yishdan oldin eski katalogdagi mahsulot bilan RELYEFMA-RELYEF solishtiriladi; mos surat
  bo'lmasa — mahsulot profilidan Blender renderi (`blender_qolip.py`; egasi 2026-12-09: «nimani topolmasang render qil», «izdeliyaga tushsa bo'ldi»).
  Suratdan: BP-001/004 ← u19 (bitta qolip, egasi), BP-002 ← K17, BP-003 ← K19, BP-005 ← K25, KRN-004 18×120 ← K11, KRN-009 ← K21, PL-003 ← «Taroq 1».
  Blender: KRN-001, 002, 003, 004 35×120, 011, 012, NL-001, 002, 003, PL-005, 009, 010, 011, 012, 013, 014, 015, KPL-003, 004, 005, 008.
  **Rad etilgan mosliklar** (qayta qo'ymang): K10 ≠ KRN-001, K23 (tishli karniz) ≠ KRN-011 (muqarnas), K24 ≠ KRN-009/004, K19/K04 ≠ KRN-003,
  K20 ≠ BP-001, K34 ≠ NL-001, 3567–3569 ≠ KRN-004, 3637–3642 ≠ KRN-009, 3570 ≠ KPL-008; 3665–3671 — zina qoliplari (bu katalogga kirmaydi).
- **Chizmalar qolip toretsidan qayta chizildi** (`sketch_new.py` nuqtalari → `chizma.draw`): NL-002, NL-003, KRN-002, KRN-003 (tepadagi
  «shoxcha»siz), KRN-004 18×120, KPL-008, KPL baza (001/003/004/005/006 — eski chizgi hamma KPL'da bir xil shablon edi). Mahsulot katalogi
  va sayt 3D modellari (`scripts/3d/fasad/hm`) hali eski chizgida.
  → **Mahsulot katalogi ham tenglashtirildi** (`sync9.py`): shu chizmalar 47, 49, 50, 62, 63, 81, 82, 84, 85, 87, 88-betlarda; KPL-008 o'lchami
  125×350, NL-002 qalinligi 50 mm, 81-bet KPL-001 sahnasi = qolip katalogidagi (nalichnik + strelka). Sayt 3D (`hm`) hali eski.
- Ariqchalar soni mahsulot rasmidan: PL-011 — 5, PL-012 — 5, PL-013 — 6. Kanalli / ramkali pilyastr qolipi ikki bo'lakli (uzun + qisqa tepa).
- Taxminiy / tasdiqlanmagan: NL-002 chuqurligi 50 mm (suratdan; eski katalogda 80), KPL-008 o'lchami 125×350 (mahsulot katalogida
  xato «500×1200»), KRN-011 qolipi (naqsh mahsulot rasmiga qarab qurilgan), mundarijada «73 формы».
- **Diqqat — strelka belgisi:** `finish9.py` / `glyphs.write_ops` kontent oqimini qayta yozadi va `% sps-strelka` izohi yo'qoladi (strelkaning o'zi
  qoladi; oqim «bir qatorda bitta operator» ko'rinishiga o'tadi). 89 betlik faylda strelkani topish: `q\n1 J\n1 j\n1 1 1 RG\n … \nf\nQ\n`.

## Qolip renderi — namuna rakursida (2026-12-10, egasi: «qoliplarni shunaqa qo'y», Pinterest/Politrimax namunalari)

17 ta karniz / tyaga / pilyastr / kapitel qolipi (KRN-001, 002, 003, 005, 007, 009, 010, 011, 012, NL-002, 003, PL-002, 005, 014, 016, KPL-007, 008)
qayta yasaldi. Avvalgi `blender_qolip.py` (profil ekstruziyasi + gardish) «izdeliya»ga o'xshab qolgan edi; undan oldingi botiq «tray» (ichi tepadan) rad etildi.
Qoida (egasi): **tik turgan uzun kesim, old tomondan, chap-oldindan past rakurs; katta chiqish TEPADA; qolipligi bilinsin** (ichi bo'sh yupqa devor + orqada gardish).
- Profil: `qolip_profil_chiqar.py` — qolip katalogi (89 bet) profil panelidan (qora kesim) z(x) ni oladi; STL (`scripts/3d/fasad/hm`) bilan 4 qolipda 1–2 mm ichida mos
  (KRN-005/007/010, PL-002/014). **NL-003 va PL-016 da STL bilan chizma mos emas** (chizma olindi); **KRN-011 pog'onali profil, muqarnas EMAS**; KPL-007 da juft (kapitel+baza) yo'q, bitta kesim.
- Render: `qolip_shell.py` (Blender, Cycles CPU, ~70 s/dona), sozlamalar fayl boshida.
  **Tasdiqlangan rakurs (2026-12-11, egasi «2-variant»)**: `CAMDIR=0.42,-0.86,0.34 KEY=20 FILL=45 TOP=90 WORLD=0.12` — chap uchi (profil kesimi) ochiq ko'rinadi,
  yorug'lik ustdan, pog'onalar aniq. Avvalgi `CAMDIR=0.80,-0.58,0.22` (yon tomondan) rad etildi: «izlari bilinmayapti». Material sutrang ABS (0.80,0.74,0.60).
- Betga: `qolip_bet_qoyish.py <kirish MAX/BOSMA> <chiqish>` (compose.py `place()` — soya/fon; BOSMA'da raster `/P` Form ichida). 89-bet raqamlari: KRN-001 41, 003 42, 002 43, 005 45, 007 46, 009 49, 010 50, 011 51, 012 52, NL-003 54, 002 55, PL-002 56, 005 60, PL-014 67, 016 70, KPL-007 76, KPL-008 78.
- Sayt: faqat mavjud `-qolip.webp` (KRN-005/007/010, NL-003, PL-002/014/016, KPL-007) yangilandi (fayl nomi o'zgarmagan → baza sync kerak emas). Retire qilingan 9 kod (KRN-001/002/003/009/011/012, NL-002, PL-005, KPL-008) sayti hali qaytarilmagan.
- Dekor (FSD-001…016): STL relyefdan Blender'da botiq qolip (qora PP + sutrang ABS) — `render_fsd.py`; egasiga ko'rsatildi, hali PDF/saytga qo'yilmagan.
