# Kamen qolipi (DSC00131) — to'g'rilash ichki tosh maydoni burchaklaridan (2026-12-08). Natija: r1c/kamen_mozaika_oq.png (4000x1096)
# Haqiqiy nisbat ~4.7 (ikki yo'qolish nuqtasidan, f~6100..12700 px — farqi <1%). Pol (cast CROP) -> (66,140)-(3934,1046), boshqa qoliplar bilan bir xil.
import cv2, numpy as np
Z = '/home/claude/agent/zb'
im = cv2.imread('/home/claude/agent/dsc/DSC00131.JPG', cv2.IMREAD_COLOR | cv2.IMREAD_IGNORE_ORIENTATION)
src = np.float32([(801, 611), (4840, 440), (4867, 1328), (802, 1449)])      # TL TR BR BL (tosh maydoni tashqi qirrasi)
S, M = 0.85, 300
H = cv2.getPerspectiveTransform(src, np.float32([(M, M), (M + 4700 * S, M), (M + 4700 * S, M + 1000 * S), (M, M + 1000 * S)]))
sx, sy = 3868 / 4239, 906 / 1106                                              # pol: x 166..4405, y 172..1278 (oraliq tasvirda)
A = np.array([[sx, 0, 66 - 166 * sx], [0, sy, 140 - 172 * sy], [0, 0, 1]])
r = cv2.warpPerspective(im, A @ H, (4000, 1096), flags=cv2.INTER_LANCZOS4)
r[0:44] = r[88:44:-1]                                                         # yuqoridagi qo'shni qolip -> o'z gardishining aksi
cv2.imwrite(f'{Z}/r1c/kamen_mozaika_oq.png', r)
# keyin: deseam_all.py kamen_mozaika_oq && natural.py kamen_mozaika_oq; r3 da gardish dog'lari inpaint va g'isht qatoridagi
# soya qoldig'i 508 px (g'isht davri) siljigan joydan olindi (x 2800-3000); studio.py / cast.py / tex.py; sahna — fence.js mask=2 (CLAUDE.md).
