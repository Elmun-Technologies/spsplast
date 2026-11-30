# Natsional 1 (`kristall`): haqiqiy qolip suratidan qolip rasmi va "natija" (2026-11-30)

> **Yangilanish (o'sha kuni):** natija uchun egasi haqiqiy terilgan surat berdi (`media-src/ref/natsional-1/terilgan.png`). Endi sayt va PDF shu suratni ko'rsatadi. Quyidagi 2–3-bosqichlar (relyef va render) faqat tarix uchun qoldirilgan.

Manba: egasining 4 ta surati (`media-src/ref/natsional-1/`). Bir martalik jarayon. Ishchi papka `/tmp/n1` repoda yo'q.

1. **Qolip rasmi.**
   - `quad.py`: tashqi ramka chiziqlari (rembg niqobi + `fitLine`); katta qolip burchaklari qo'lda chamalangan.
   - `warp.py`: perspektiva to'g'rilanadi.
   - `comp.py`: kompozitsiya oq fonda, soya bilan. Niqob = yumaloq to'rtburchak. Chegaradagi och brezent kesiladi. Ranglar neytral.
   - Natija: `media-src/live/kristall-qolip.jpg` va niqob `media-src/clean/trotuar-kristall-mold-a.png` (`kompozitsiya alfa`).
   - PDF'da ham shu rasm: `scripts/pdf/fix9-2026-11-30.py`.
2. **Naqsh.**
   - `rect.py`: qolip tubi to'g'rilanadi (simmetriya bo'yicha aniqlashtirish).
   - Qirralar xaritasi D4 bo'yicha o'rtalashtiriladi. 100×300 uchun D2, ikki katak o'rtacha. 100×100 uchun to'rt katak o'rtacha.
   - Qirralar skelet chiziqqa aylanadi. Balandlik qirradan masofaga qarab olinadi (tekis qirrali "kristall" yuzalar).
   - `relief.py`: normal xarita → `$SAHNA_ASSETS/nv/nat1n_{a,b,c}.png`.
3. **Sahna.**
   - `nv=nat1n` bilan render. Terilishi, ranglari, kamerasi va buyumlari Natsional 2 dagidek (egasi: "terilishi xuddi Natsional 2 dagi"):
     `run.mjs glb.html out/nv_nat1n.jpg "nv=nat1n&yaw=18&cb=1.05&props=potted_plant_01:-1.7:-4.6:1.5:30;outdoor_table_chair_set_01:1.5:-6.0:1:200" 1700 2400`
