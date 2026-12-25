# Fasad / termopanel / fasad dekor — 3D modellar (qolip, mahsulot, terilgan)

`public/3d/<id>/{qolip,mahsulot,terilgan}.glb` — sayt model sahifasidagi "3D ko‘rinish" bloki va QR sahifalar shu
fayllarni ko‘rsatadi. 2026-11-14 dagi tashqi 3D paketda fasad modellarining relyefi suratdan **chamalangan** edi
(naqsh taxminiy, xira). 2026-11-29 dan boshlab 53 ta mahsulot **aniq balandlik xaritasidan** yasaladi.

## Manba

- `hm/<p>.npz` — balandlik xaritasi: `Z` (mm; qatorlar = eni, ustunlar = uzunligi), `L`, `W` (mm).
  Termopanel va profillar (karniz, tyaga, pilyastr, kapitel, sokol) — egasining AutoCAD chizmalari va o‘lchamlaridan,
  fasad dekor (120×40, 100×50, 80×40, 50×50) — egasining STL fayllaridan. Bosma katalogdagi naqsh chizmalari ham
  shu xaritalardan chizilgan.
- `items.json` — `p` (xarita raqami), `code` (= `public/3d/<kod>` papkasi), `dep` (qolip chuqurligi),
  `orient` (xaritaning model o‘qlariga nisbatan holati: `[T]I|FX|FZ|FXZ`; T = transponirlangan).

## Ishga tushirish

```bash
npm run 3d:fasad                 # hammasi (≈5 daqiqa); natija public/3d/<id>/*.glb — bayt-ma-bayt takrorlanadi
npm run 3d:fasad -- TP-008 KRN-005   # faqat shu kodlar
node scripts/gen-3d-photos.mjs   # "Obyektda" tabi: faqat katalog sahnasi (r_04), QR sahifa galereyasi/posteri
```

Kerak: `pip install numpy scipy pillow fast-simplification mapbox_earcut` (Blender kerak emas). Fakturalar: `python3 scripts/3d/fasad/asos.py`.

## Nima qiladi

- **mahsulot** — yaxlit jism, ustki yuzasi = xarita. Profillar (uzunasiga o‘zgarmaydigan kesim) aniq ekstruziya
  qilinadi (bir necha yuz uchburchak, ~10–20 KB); naqshli panellar avval yo‘qotishsiz, keyin kvadrik
  soddalashtiriladi (26 000 uchburchakkacha).
- **qolip** — shu relyefning ko‘zgudagi teskarisi: 3 mm devorli lotok, 15 mm bort, yumaloq burchak, chetida lab.
- **terilgan** — eski sahnadagi joylashuv (devor + tugunlar) saqlanadi, faqat mahsulot to‘ri almashadi.
- Qirralar 40° dan o‘tkir bo‘lsa keskin qoladi, aks holda silliq (burchak normalari).
- Yengil soxta soya (AO) — GLB ichidagi kichik JPEG tekstura (2026-12-25 gacha uchlar rangi edi: katta uchburchaklarda yelpig‘ichsimon dog‘ berardi).
- `items.json` maydonlari: `inv` (xarita qolipdan olingan — relyef teskari), `rot`, `flip`, `choklar`, `kes`, `juft`, `L`/`W` — `togri()` va `build()` ga qarang.
- `qolip.glb` da `quyish` animatsiyasi, `mahsulot.glb` da asos va osma plankalar, `terilgan.glb` da g‘isht devor.
- STL xaritalarida chetdagi qolip devori / etak qoldig‘i olib tashlanadi, asos qalinligi `dep` ga keltiriladi
  (relyefning o‘zi o‘zgarmaydi) — `clean_relief()`.
- Fayl nomlari, o‘lcham va o‘qlar o‘zgarmaydi → sayt kodi, `model3d.generated.ts` va QR sahifalar tegilmaydi.

## Tekshirish

`tests/fasad3d.test.js`: har mahsulotda uchala fayl shu generatordan, tekstura yo‘q, < 1,5 MB; "Obyektda" — faqat
`r_04.jpg`. Ko‘z bilan: `public/` ni lokal serverda ochib `/3d/<id>/index.html` (model-viewer) ni ko‘ring.

## Qamrovdan tashqari

Zabor (`z*`), skameyka (`s*`), dekor (`d*`) va arxivlangan fasad modellari hali eski 3D paketda — ularning aniq
balandlik xaritasi yo‘q. Asl 3D fayl (STL/DWG) kelsa: `hm/<p>.npz` + `items.json` ga qator qo‘shing.
