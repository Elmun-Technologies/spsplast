# Рокки (t63) — natija sahnasi qolipdan (2026-12-01)

Egasi: oldingi natija rasmida boshqa plitka (Farovonga o'xshash) edi; «qolipdan 3D render qil».

1. `relief.py <repo>` — plitka shakli va terilishi `public/3d/t63/terilgan.glb` dan (bitta shakl, qator qadami 0.2 m,
   siljish 0.1/0.198), relyef — qolip suratidan (`media-src/live/t63-qolip.jpg`: doira belgisi + mayda tosh fakturasi,
   ko'zgu aksi), 6 mm silliq hoshiya + faska → `$SAHNA_ASSETS/nv/rokki.{json,png}`. Ranglar: krem, kulrang, grafit (aralash).
2. Render:
   ```bash
   node scripts/3d/sahna/run.mjs glb.html rokki.jpg "nv=rokki&yaw=12&mix=1&props=potted_plant_01:-1.7:-4.6:1.5:30;outdoor_table_chair_set_01:1.5:-6.0:1:200" 1700 2400
   ```
3. Natija → `public/3d/t63/r_04.jpg` → `npm run models:images`; PDF 102-bet — `scripts/pdf/fix17-2026-12-01.py`.
