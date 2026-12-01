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
5. Qolip katalogi: Декор 1/2/8 (FSD-001/002/008) va Декор 2 50×50 (FSD-016) betlarida 3D render o'rniga egasining
   haqiqiy qolip surati (perspektiva to'g'rilangan, `decor.py`); orqa muqovadagi «Chaos Corona …» render yozuvi olinadi.

## Ishlatish
```bash
python3 heic2jpg.py <heic papka> <jpg papka>                       # egasining iPhone suratlari (pillow-heif)
python3 rectify.py jpg/IMG_3915.jpg m_fsd001.jpg 1 954,202 2150,215 2293,3779 845,3850
python3 rectify.py jpg/IMG_3912.jpg m_fsd002.jpg 1 777,142 2129,128 2306,3880 695,3903
python3 rectify.py jpg/IMG_3917.jpg m_fsd008.jpg 0 265,817 3887,913 3892,2191 281,2323
python3 rectify.py jpg/IMG_3926.jpg m_fsd016.jpg 0 463,1045 2701,1052 2756,3352 410,3350
# donor.pdf: Chromium'da `font-family: Inter` (tizim OTF) bilan lotin+kirill alifbosi, 400–800 og'irlik
python3 ../fix-telefon-fasad-2026-12-01.py FASAD_QOLIP.pdf q0.pdf    # 338 qatori (agar hali olinmagan bo'lsa)
python3 fix.py qolip q0.pdf SPS_fasad_qoliplar_katalogi_MAX.pdf donor.pdf <m_fsd*.jpg papkasi>
python3 fix.py mahsulot <mahsulot_MAX.pdf> SPS_fasad_mahsulot_katalogi_MAX.pdf donor.pdf
python3 ../compress_catalog.py SPS_fasad_qoliplar_katalogi_MAX.pdf ../../../public/catalog/pdf/sps-katalog-fasad.pdf --max 1900 --q 80
python3 ../compress_catalog.py SPS_fasad_mahsulot_katalogi_MAX.pdf ../../../public/catalog/pdf/sps-katalog-fasad-mahsulot.pdf --max 1800 --q 80
```
Kirish PDF'lari (124–193 MB) va suratlar repoda yo'q. Suratlar: egasining Drive papkasi (55 ta HEIC, 2026-12-01).
