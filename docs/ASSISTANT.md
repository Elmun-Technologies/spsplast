# AI yordamchi (matn + ovoz)

Har sahifadagi yashil tugma (pastda, o'ngda) SPS yordamchisini ochadi. Mijoz yozadi yoki mikrofonni bosib gapiradi,
yordamchi o'zbek, rus yoki ingliz tilida javob beradi. Ovozda gaplashsa — ovoz bilan ham, matn bilan ham.

## Qanday ishlaydi

- Agent ElevenLabs hisobida: «SPS sayt yordamchisi (spsplast.uz)», `agent_6601mamr8w7ketj9h5j0n9pcjpgf`.
- Kod: `src/components/assistant/` (tugma, oyna, suhbat), `src/lib/assistant/` (sozlama, katalog qidiruvi).
- Agentning yo'riqnomasi nusxasi: `scripts/assistant/prompt.md`. O'zgartirsangiz — ElevenLabs'da ham o'zgartiring.
- Uch vositasi brauzerda bajariladi: `mahsulot_qidir` (saytdagi katalog — o'lchamlar faqat shu yerdan),
  `sahifa_och` (sahifa tugmasi), `zayafka_formasi` (to'ldirilgan forma; mijoz o'zi tekshirib yuboradi → odatdagi `/api/leads`).
- Narx aytmaydi; bilmagan narsasini menejerga yo'naltiradi.

## Cheklov va xarajat

- ElevenLabs tarifidan to'lanadi. Sinovda 1 daqiqa ovoz ~400 kredit bo'ldi (Starter: oyiga 40 000 kredit).
  Matnli savol ancha arzon. Kredit tugasa oyna «hozir javob bera olmadi» deb WhatsApp va qo'ng'iroq tugmalarini ko'rsatadi.
- Kuniga 100 suhbat, bir vaqtda 5 ta, bitta suhbat 8 daqiqagacha. Qimmat «burst» rejimi o'chiq.
- Faqat `spsplast.uz` (va sinov uchun `localhost`) dan ulanadi. API kalit saytda yo'q va kerak emas.
- Ovoz yozilmaydi, suhbat matni 90 kun saqlanadi (`/privacy` da yozilgan — o'zgartirsangiz ikkalasini ham).

## Kundalik ish

- Suhbatlarni o'qish: elevenlabs.io → Agents → SPS sayt yordamchisi → Conversations.
- Zavod raqami, telefon yoki davlatlar o'zgarsa: admin → Sozlamalar **va** agent yo'riqnomasi (u saytdan avtomatik olmaydi).
- O'chirish: Coolify env `NEXT_PUBLIC_ASSISTANT=off` + Redeploy.
- `@elevenlabs/client` yangilansa: `public/vendor/elevenlabs/<versiya>/` fayllarini paketdan qayta nusxalang va
  `VOICE_ASSETS` ni o'zgartiring (test tekshiradi).
