# Terratsso №1 / №3 — natija sahnasi (2026-11-30)

Egasining terilgan surati faqat №2 da bor edi. №1 (400×400) va №3 (200×200) uchun:

1. `relief.py` — qolip suratidan (`media-src/live/terratsso-{1,3}-qolip.jpg`, yacheyka ichi) faktura: shovqin
   tozalanadi, faqat mayda relyef qoladi, chiziqlar bo'ylab cho'ziladi (№1 tik, №3 yotiq), ~11 mm silliq ramka +
   qirra faskasi → normal xarita `$SAHNA_ASSETS/nv/terr{1,3}.png` + tartib `terr{1,3}.json`.
   Ranglar №2 ning haqiqiy suratidan: krem `#e2dac6`, grafit `#585650`, kulrang `#a7a39b` (№3 — tasodifiy aralash).
   Skript `q1.png` / `q3.png` ni joriy papkadan o'qiydi (qolip suratlarining PNG nusxasi).
2. Render:
   ```bash
   node scripts/3d/sahna/run.mjs glb.html terr1.jpg "nv=terr1&yaw=20&cb=1.05&props=potted_plant_01:-1.7:-4.6:1.5:30;outdoor_table_chair_set_01:1.5:-6.0:1:200" 1700 2400
   node scripts/3d/sahna/run.mjs glb.html terr3.jpg "nv=terr3&yaw=14&cb=1.05&props=potted_plant_02:-1.6:-4.4:1.4:0;planter_box_01:1.7:-5.4:1.3:20&hdr=garden_nook&vaz=-50" 1700 2400
   ```
   `$SAHNA_ASSETS/tex/` da `conc_a/conc_n/lawn_a/lawn_n.png` bo'lishi shart.
3. Natija → `media-src/live/terratsso-{1,3}-sahna.jpg` → `npm run models:build && npm run models:images`.
