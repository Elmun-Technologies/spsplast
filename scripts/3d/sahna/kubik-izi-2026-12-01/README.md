# Kubik izi — Рояль 2 (t69) va Виндовс (t84) natija rasmlari (2026-12-01)

Egasi: «kubikchalar izli bo'lishi kerak». Egasining terilgan rasmlarida 100×100 kubiklar silliq edi, qolipda esa naqsh bor
(`media-src/ref/kubik-100x100-4yacheyka.png`). Rasm AI bilan qayta chizilmagan — faqat kubik yuzalariga qolip naqshi
perspektivaga moslab qo'yilgan:

1. `pat.py` — qolipning bitta katagi tekislanadi (gomografiya), yorqinlikning yuqori chastotasi = naqsh relyefi (`pat.npy`).
2. `apply.py <kirish> <chiqish> <L-chegara> <kuch>` — sahnadagi och, silliq, to'rtburchak bo'laklar topiladi (rang, tekstura,
   perspektiva bo'yicha maydon), har biriga naqsh gomografiya bilan joylanadi va yorqinlikka ko'paytiriladi
   (`out = base · (1 + k·naqsh)`); kadr chetida kesilgan kubik qo'shni kubik shakli bo'yicha to'ldiriladi.
   Ishlatilgan: Виндовс `168 0.5`, Рояль 2 `175 0.5 square` (suratdagi katak cho‘ziq — naqsh cho‘zilmasin, katak ichida kvadrat). Kirish — asl `r_04.jpg` (git tarixida, 2026-11-26).

Natija: `public/3d/t69/r_04.jpg`, `public/3d/t84/r_04.jpg` → sayt (`models:images`) va PDF (`scripts/pdf/fix17-2026-12-01.py`).
Рояль 2 sahnasidagi kubik kataklari suratning o‘zida cho‘ziq — naqsh kvadrat qoldirilgan, katakning o‘zini to‘g‘rilash uchun yangi surat kerak.
