# Ma'lumot savollari (biznesdan javob kutiladi)

> Bu fayl `scripts/extract/build_models_2027.py` tomonidan qayta yoziladi.
> Har bir savol manba fayl va katakka ishora qiladi. Javob kelgacha qiymat `null`; saytda neytral matn chiqadi (`[...]` hech qachon ko'rsatilmaydi).

Jami model: **326** (HANDOFF dastlabki rejasi: 152; 3D katalog bilan to'ldirildi). Bo'limlar: trotuar 133, zabor 22, fasad_dekor 47, skameyka 10, termopanel 12, fasad 7, tayyor_termopanel 12, tayyor_bilayn 5, tayyor_dekor 16, tayyor_karniz 13, tayyor_tyaga 3, tayyor_pilyastra 15, tayyor_kapitel 8, tayyor_tsokol 4, tayyor_tosh 4, tayyor_skameyka 6, tayyor_zabor 9

## Manbalar holati

- Mahsulot ro'yxati, ruscha nomlar, aniq o'lcham va qolip chuqurligi — 3D paketlar (`public/3d`, `data/catalog3d-2027.json`).
- Suratlar: tirik suratlar (`media-src/live/`, eng ustun) → 2026 studiya → 5-varaq DSC → 3D render (fayl nomi `-3d.webp`, saytda "3D vizualizatsiya" belgisi).
- Hali yo'q: uch tilli 2027 PDF katalog (uz/en nomlarning rasmiy varianti, sahifa matnlari).

## Savollar

1. `KPL-007` o'lchami: xlsx 6-varaqda 400×1200, 3D modelda 125×200 — saytda 3D o'lchami. Tasdiqlang.
2. `KPL-008` o'lchami: xlsx 6-varaqda 500×1200, 3D modelda 125×350 — saytda 3D o'lchami. Tasdiqlang.
3. `TP-011` o'lchami: xlsx 6-varaqda 250×500, 3D modelda 200×400 — saytda 3D o'lchami. Tasdiqlang.
4. `Rus 2.2` (eski 3-varaq) 3D katalogda aniq jufti topilmadi, lekin surati bor — saytda `fasad` bo'limida qoldi. 3D katalogdagi qaysi kodga to'g'ri keladi (takror bo'lishi mumkin)?
5. `Rus 2` (eski 3-varaq) 3D katalogda aniq jufti topilmadi, lekin surati bor — saytda `fasad` bo'limida qoldi. 3D katalogdagi qaysi kodga to'g'ri keladi (takror bo'lishi mumkin)?
6. `Rus 3` (eski 3-varaq) 3D katalogda aniq jufti topilmadi, lekin surati bor — saytda `fasad` bo'limida qoldi. 3D katalogdagi qaysi kodga to'g'ri keladi (takror bo'lishi mumkin)?
7. `Zina 30–120 gladkiy` (eski 3-varaq) 3D katalogda aniq jufti topilmadi, lekin surati bor — saytda `fasad_dekor` bo'limida qoldi. 3D katalogdagi qaysi kodga to'g'ri keladi (takror bo'lishi mumkin)?
8. `Sokol` (eski 3-varaq) 3D katalogda aniq jufti topilmadi, lekin surati bor — saytda `fasad_dekor` bo'limida qoldi. 3D katalogdagi qaysi kodga to'g'ri keladi (takror bo'lishi mumkin)?
9. `Kapitel 40 — tepa` (eski 3-varaq) 3D katalogda aniq jufti topilmadi, lekin surati bor — saytda `fasad_dekor` bo'limida qoldi. 3D katalogdagi qaysi kodga to'g'ri keladi (takror bo'lishi mumkin)?
10. Model `Rimskiy kamen` (bet 56) 'olib tashlanadi' deb belgilangan — katalogga kiritilmadi. Tasdiqlang.
11. `Aleya 3` uchun qolip o'lchami/vazni o'qilmadi (manba: Kitobcha №55).
12. `Aleya 3` uchun '1 m², kg (yakuniy)' yo'q — kalkulyator vaznni ko'rsatmaydi.
13. `Magna kubik bilan` uchun '1 m², kg (yakuniy)' yo'q — kalkulyator vaznni ko'rsatmaydi.
14. `Parket yog'och naqshli` uchun '1 m², kg (yakuniy)' yo'q — kalkulyator vaznni ko'rsatmaydi.
15. `Polosa` modeli yangi qo'shilmoqchi, lekin katalog kodi berilmagan (yakuniy jadval, bet —). Kodni biznes bersin.
16. `Kaliforniya` modeli yangi qo'shilmoqchi, lekin katalog kodi berilmagan (yakuniy jadval, bet —). Kodni biznes bersin.
17. `Kaliforniya G` modeli yangi qo'shilmoqchi, lekin katalog kodi berilmagan (yakuniy jadval, bet —). Kodni biznes bersin.
18. `Shashka` modeli yangi qo'shilmoqchi, lekin katalog kodi berilmagan (yakuniy jadval, bet —). Kodni biznes bersin.
19. `Bumerang` modeli yangi qo'shilmoqchi, lekin katalog kodi berilmagan (yakuniy jadval, bet —). Kodni biznes bersin.
20. `Vegas 2 (shershaviy)` modeli yangi qo'shilmoqchi, lekin katalog kodi berilmagan (yakuniy jadval, bet —). Kodni biznes bersin.
21. `Ornament 18×36` modeli yangi qo'shilmoqchi, lekin katalog kodi berilmagan (yakuniy jadval, bet —). Kodni biznes bersin.
22. `Dubay aylana (okrujnost)` modeli yangi qo'shilmoqchi, lekin katalog kodi berilmagan (yakuniy jadval, bet —). Kodni biznes bersin.
23. Tirik surat `media-src/live/rim-1-2-3-qolip.jpg` hech bir model kodiga mos kelmadi — fayl nomini tekshiring.
24. Tirik surat `media-src/live/rim-1-2-3-sahna.jpg` hech bir model kodiga mos kelmadi — fayl nomini tekshiring.
25. Tirik surat `media-src/live/slanets-qolip.jpg` hech bir model kodiga mos kelmadi — fayl nomini tekshiring.
26. Tirik surat `media-src/live/slanets-sahna.jpg` hech bir model kodiga mos kelmadi — fayl nomini tekshiring.
27. Tirik surat `media-src/live/t19-qolip.jpg` hech bir model kodiga mos kelmadi — fayl nomini tekshiring.
28. Tirik surat `media-src/live/t19-sahna.jpg` hech bir model kodiga mos kelmadi — fayl nomini tekshiring.
29. Tirik surat `media-src/live/t47-qolip.jpg` hech bir model kodiga mos kelmadi — fayl nomini tekshiring.
30. Tirik surat `media-src/live/t47-sahna.jpg` hech bir model kodiga mos kelmadi — fayl nomini tekshiring.
31. `Sharqona aylana zabor` (zabor) uchun rasm yo'q: na surat, na 3D render. Sayt `noindex` qiladi va WhatsApp orqali surat so'rashni taklif qiladi.
32. Kontakt handledari zid: eski saytda Telegram @sps_stone va Instagram sps.stone, HANDOFF 1-bo'limda @spsplastuz va @spsplast.uz. Qaysi biri to'g'ri?
33. PDF katalog: sayt hozircha 2026 (uz, 130 model) PDF'ga havola beradi. 2027 uch tilli PDF qachon tayyor bo'ladi va qayerga joylanadi?
34. Bo'lim nomlari RU/EN (hozir: Тротуарная плитка / Paving slabs ...) — yakuniy PDF'dagi rasmiy nomlar bilan almashtirilishi kerak.
35. E-pochta: HANDOFF'da [E-POCHTA] placeholder, eski saytda stoneprofyservise@mail.ru edi. Yangi saytda ko'rsatiladimi?
