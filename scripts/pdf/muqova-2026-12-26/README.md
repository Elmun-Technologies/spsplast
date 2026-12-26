# Katalog muqovasi — «Relyef» (2026-12-26, egasi A variantini tanladi)

Yakuniy tartib (sessiya papkasida, chiqishlar repoda emas):
1. `hmapf.py` — relyef xaritalari (307×220 mm, 5 mm zaxira): yelpig'ich, gul (FSD xaritasi `hm/28`), qirrali (`hm/35` — tekisliklar `facet_planes.npz`), olti burchak.
2. `cover3d.py <i> <png> 48 12` — tepadan ortografik Cycles render (12 px/mm ≈ 305 dpi, ~7 daqiqa).
3. `tone.py` — tekis yuza rangi panel rangiga tenglashtiriladi.
4. `cover_pdf.py max|light` — old (1–4) va orqa (1–3) bet: vektor matn (statik Onest — variable shrift Type 3 bo'lib tushadi), QR → spsplast.uz.
5. `swap.py site|light|print` — 12 ta PDF'da birinchi (va 1–3 da oxirgi) betni almashtiradi; bosmada kesish belgilari bilan.

Rad etilgan variantlar (B Bitta SPS, C Buyum, D 1:1) va maketlar: `trace.py` (logo) → `hmap.py` → `art.py`, `spine.py`, `flatA.py` → `shots.sh` / `mock.py` → `deck.py`.
Yangi katalog qo'shilsa: `spine.py` da rang, `art.py` da nom, `hmapf.py` da relyef.
