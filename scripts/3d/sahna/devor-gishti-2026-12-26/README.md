# Devor g'ishti qoliplari — haqiqiy surat va qolipdan olingan natija (2026-12-26)

Manba: egasining `Devor_gishti_3_qolip.zip` arxividagi 10 ta surat (IMG_3544–3553). Arxivdagi 3D modellar va renderlar taxminiy — ishlatilmaydi.

1. `fit.py`, `fit6.py` — katak burchaklaridan perspektiva (4 g'ishtli va 12 g'ishtli qolip) → `big.py` to'g'rilangan surat.
2. `cut.py` (kontur) → `tone.py` (neytral grafit, chaqnash va suv dog'i olinadi) → qolip kesmasi. AI yo'q.
3. `relief.py`, `relief2.py` — g'isht yuzasi relyefi yaqin suratdagi soyadan (quyma = qolipning teskarisi va ko'zgu aksi);
   qatlamli g'ishtdagi egri izlar suratdan qo'lda chizilgan (`W1`, `W2`).
4. `cast.py` (quyma) — bpy, Cycles.
   **Natija (devor)** — egasining asl fasad renderi ichida (egasi: «derazada bizni tyaga va karnizlarimiz bo'lsin, 3D model emas»):
   deraza, karniz, nalichnik, pilyastr va osmon — `public/3d/{pl-009,pl-002,nl-001}/r_04.jpg` piksellari o'zgarmagan, faqat devor yuzasi almashtirilgan.
   `cams.py` → `cams.json` (o'sha renderlarning kamerasi, xato ~1–3 px) → `wallcam.py <nom> <png> 0 0 72 '{"cam":"pl-009","pct":100,…}'`
   (g'isht devor o'sha kameradan) → `comp.py` + `masks.py` (devor konturi va karniz soyalari shu renderlardan o'lchangan).
   Juftlik: qatlamli — pl-009, qoya — pl-002, panel — nl-001 (strelkasiz nusxa: git `c125d1a1`).
5. `install.py` → `media-src/live` + niqob; `pages.py` → katalogga «Devor gʻishti» bo'limi (81–84-betlar).

O'lchamlar noma'lum: renderda g'isht eni 65 mm deb olingan (nisbat suratdan) — hech qayerda yozilmaydi.
«Chuqur silliq g'isht» (`chuqur-silliq-gisht`) ning haqiqiy surati yo'q — saytda eski 3D rasm qolgan, katalogga qo'yilmagan.
