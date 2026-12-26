# Kataloglar tarjimasi (2026-12-26): 4 katalog × uz / ru / en

Manba til — egasi tasdiqlagan nusxa (trotuar, tayyor fasad, zabor-skameyka — ruscha; fasad qoliplari — o'zbekcha). Tarjima
telefon nusxasidan yasaladi: rasm, chizma, o'lcham, bet raqami o'zgarmaydi, faqat matn almashadi. Ish papkasi repoda emas (`/home/claude/w/i18n`).

1. `mk.py` (`units.py`) — har betdagi matn satrlari: shrift og'irligi (glif kengligidan, Type 3 shriftda ham), o'lcham, trek, rang → `lines.pkl`.
2. `group.py` — satrlar → xatboshilar; `res.py` — tarjima: `tr_ru.py` (RU → UZ/EN), `tr_uz.py` (2-katalog, UZ → RU/EN), raqam + birlik qoidalari.
   `python3 res.py` tarjimasiz qolgan matnni chiqaradi — 0 bo'lishi shart. Model nomlari saytdagidek (menejer va mijoz bir xil nom ko'rsin).
3. `build.py <1..4> <til> [betlar]` — PyMuPDF: eski matn olinadi (rasm va vektorga tegmaydi), Inter bilan qayta teriladi; sig'masa
   trek → satr → o'lcham kichrayadi, yorliq fon to'rtburchagi kengayadi; QR'lar shu tildagi manzil bilan qayta chiziladi; xarita yorliqlari qayta yoziladi.
4. `../muqova-2026-12-26/cover_pdf.py light <til>` + `yigish.py` — muqovalar, havolalar (asl nusxadan, til bilan), mundarija nomlari.
5. `ovl.py` — ustma-ust tushgan matn; `fin.py` — manba tilida qolib ketgan matn va hamma QR (zxing) tekshiruvi. Keyin har betni ko'z bilan ko'ring.

Asl katalog o'zgarsa: 1 → 5 qayta yuriladi, `src/lib/catalogPdf.ts` dagi `V` oshiriladi. Bosma nusxa tarjimada yo'q — kerak bo'lsa
`units.py` dagi manbani sayt / MAX nusxaga almashtirib, `bosma_vylet.py` dan o'tkazing.
