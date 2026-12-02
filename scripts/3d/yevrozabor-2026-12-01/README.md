# Yevrozabor va skameyka qoliplari — asl suratdan rasm va seksiya (2026-12-01 / 12-02)

Bir martalik jarayon (kirish fayllari repoda yo‘q: egasining fotosessiyasi DSC00088–00153.JPG, 6000×4000,
`cv2.IMREAD_IGNORE_ORIENTATION` bilan o‘qiladi; ish papkasi `Z=/home/claude/agent/zb`).

## Yevrozabor (10 qolip)

1. `rect.py` — har qolipni DSC suratdan perspektiva bo‘yicha to‘g‘rilaydi (burchaklar 1500 px ko‘rinishda o‘lchangan ×4) → `r1/`.
   Qirqilgan 4000×1096 nusxa → `r1c/`.
2. **`deseam_all.py`** (2026-12-02, egasi: «qolip bir butun, o‘rtada chok yo‘q») — oq qoliplarda yuqoridan pastgacha
   tushgan vertikal tasma zavod tom ustunining SOYASI edi. `r1c/` → `r1d/`:
   - `relight.py` — soya log-domenda olinadi: plato sathi (yopish) tasma chetlaridan Laplace bilan tiklanadi, farq
     vertikal silliqlanib olib tashlanadi, rang tusi va mayda kontrast ham tenglanadi. Tasma ichidagi HAQIQIY relyef
     saqlanadi (tuzilma korrelyatsiyasi ~0.97). Milli doira/labirint, Ornament, Tosh, Plitnyak, Reykalar.
   - `quilt.py` — tosh bloklar va g‘isht qatorlari: tasma shu qolipning boshqa joyidan (chok joylashuvi yoritilishi
     tuzatilgan yo‘naltiruvchiga mos) parchalardan yig‘iladi va Poisson bilan qo‘yiladi. «Qoya tosh» (bloklar),
     «Kirpich meandr» (`quiltrow`: manba faqat shu qatorlardan, dy ≤ 12 px).
   - `deseam.py` — davr bo‘yicha siljitish/ko‘zgu (sinab ko‘rilgan; chok joylashuvini kafolatlamagani uchun ishlatilmaydi).
3. `natural.py` — `r1d/` → `r3/`: oq qoliplar — neytral oq balans, ekspozitsiya, yengil soya tekislash, keskinlik;
   qora PP — mayda tomchi/chang nuqtalari (top-hat) inpaint, osmon aksi past chastotada tekislanadi.
4. `cast.py` (oq) / `blackcast.py` (qora, `clean.py` → `r2/`) — qolipdan beton quyma ko‘rinishi; qolip bo‘shlig‘i
   `CROP` da qo‘lda tekshirilgan (yuqori/past gardish kirmaydi). `tex.py` — three.js teksturalari
   (`$SAHNA_ASSETS/tex/zb_<nom>_a|n.png`, normal xarita yorug‘lik relyefidan).
5. `fence_batch.sh` + `fence_list.txt` — sahna: `scripts/3d/sahna/fence.html` (three.js, HDRI bog‘, quyosh, soya,
   brusçatka, poydevor tasmasi), 1500×2120 (A4 yarim bet 0.707), birinchi ustun kadrda. `!` = vertikal aks
   (Milli doira: ikki panel aks — to‘liq doira), `arka=1` — yuqori panel yoysimon.
6. `studio.py` — katalog uchun qolip to‘q studiya fonida; `inset.py` — «Panel» kichik oynasi (quyma).
7. `update_live.py` — `media-src/live/<slug>-qolip.jpg` / `-sahna.jpg` + `media-src/clean/manifest.json` sha.

## Skameyka (6 qolip, `skameyka/`)

- `cut.py` — DSC00141 (Royal), 142 (Komfort), 143 (Panjara), 144 (Modern), 152 (Usimlik + Klassik) dan rembg
  (isnet-general-use) kesma; orqadagi yog‘och va devor bo‘laklari rang bo‘yicha chiqariladi, niqob yaxlit.
- `finish.py` — oq ABS neytral oq (sariq aks olinadi), qora PP neytral grafit; katalog studiya paneli; sayt uchun oq
  fonli JPG + alfa niqob («kompozitsiya alfa»).
- `scenes.py` — o‘ng yarim bet: asl DSC surati (Klassik 125, Usimlik 98, Royal 110, Komfort 113, Modern 92;
  Panjara — terilgan skameyka surati yo‘q, qolip surati 146).
- `update_live_sk.py` — sayt fayllari (Klassik S02 rasmi o‘zgarmagan).

Sayt: niqoblar `media-src/clean/<bo‘lim>-<slug>-mold-a.png` («kompozitsiya alfa», sha bilan — `images:bg` qayta yasamaydi).
Katalog: `scripts/pdf/yevrozabor-2026-12-01.py <web|max>` → `public/catalog/pdf/sps-yevrozabor-qoliplari.pdf`
(yevrozabor + skameyka; eski `sps-katalog-skameyka.pdf` → 301).
AI generatsiya/«tiniqlashtirish» ishlatilmagan — faqat SPS suratlari va ulardan olingan renderlar.
