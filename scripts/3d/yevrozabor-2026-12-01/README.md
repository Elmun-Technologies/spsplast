# Yevrozabor qoliplari — asl suratdan rasm va seksiya (2026-12-01)

Bir martalik jarayon (kirish fayllari repoda yo‘q: egasining Drive'idagi DSC00128–00133.JPG, 6000×4000).

1. `rect.py` — har qolipni DSC suratdan perspektiva bo‘yicha to‘g‘rilaydi (burchaklar qo‘lda, 1500 px ko‘rinishda o‘lchangan ×4).
2. `clean.py` — chetini qirqadi, 4000×1096 ga keltiradi; oq qoliplarda tom to‘sinining soya chizig‘ini tekislaydi (yopish + vertikal xira xarita, bo‘lish), yumshoq CLAHE. Milli arka 180° buriladi.
3. `cast.py` (oq) / `blackcast.py` (qora PP, yaltiroq) — qolip suratidan beton quyma ko‘rinishi: vertikal aks (quyma qolipning teskari relyefi, yuqoridan yorug‘likda), beton rangi va g‘ovaklar, qolip bo‘shlig‘i bo‘yicha qirqish. Arka — yoysimon ustki chet (alfa).
4. `scene.py` — 3 seksiyali zabor (ustun + 4 panel, 500 mm), perspektiva, brusçatka yer, osmon gradienti; `scenes.txt` — qaysi panel qayerda (`!` = vertikal aks, `^` = arka). `SS=2 CAM=-1300,1000,-3500 TGT=1500,1150,0 FOC=1.0`.
5. `studio.py` — katalog uchun qolip to‘q studiya fonida (fasad katalog uslubi).

Sayt: `media-src/live/<slug>-qolip.jpg` (oq fonli to‘g‘rilangan surat) + niqob `media-src/clean/zabor-<slug>-mold-a.png`
(«kompozitsiya alfa», sha bilan — `images:bg` qayta yasamaydi) va `<slug>-sahna.jpg`. Katalog: `scripts/pdf/yevrozabor-2026-12-01.py <web|max>`.
Ochiq: qora qolip quymasi chiziqli relyef ko‘rinishida (yaltiroq sirt); «Tosh bloklar» va «Tosh» suratida tom soyasining izi qolgan.
