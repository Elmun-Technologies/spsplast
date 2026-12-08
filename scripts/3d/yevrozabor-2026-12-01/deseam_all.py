# r1c (to'g'rilangan, 4000x1096) -> r1d: oq qoliplardagi vertikal soya tasmasi olib tashlanadi.
#  shift   — naqsh takrorlanadi: tasma shu qolipning davr bo'yicha siljigan joyidan olinadi (deseam.py)
#  relight — naqsh takrorlanmaydi, lekin relyef tasma ichida ko'rinadi: soya log-domenda olinadi (relight.py)
#  quilt   — tosh bloklar: chok joylashuvi bo'yicha qolipning boshqa joyidan parcha (quilt.py)
import cv2, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deseam
from relight import relight, rowfix
from quilt import quilt
Z = '/home/claude/agent/zb'
PLAN = {
 # takrorlanuvchi siljitish (shift) tasma ichidagi haqiqiy chok joylashuvini kafolatlamaydi — tekis relyefli qoliplarda relight
 # (haqiqiy geometriya saqlanadi, tuzilma korrelyatsiyasi ~0.97) ishlatiladi.
 'milli_labirint_oq': [('relight', 2755, 2965)],
 'naqsh_tor_oq': [('relight', 2680, 3015), ('relight', 2400, 2550)],
 # g'isht qatorlari: relight chuqurchalarda iz qoldirdi -> yo'naltirilgan quilt (manba faqat shu qatorlardan, dy<=12)
 'koltsa_past_oq': [('quiltrow', 2680, 3015), ('quiltrow', 2400, 2575)],
 'reyka_oq': [('relight', 2830, 2980)],
 'milli_orta_oq': [('relight', 2715, 2955)],
 'kamen_mozaika_oq': [('relight', 2800, 2990)],
 'plitnyak_oq': [('relight', 2745, 2995), ('relight', 2440, 2605)],
 'qoya_tosh_oq': [('quilt', 2740, 2960)],
}
os.makedirs(f'{Z}/r1d', exist_ok=True)
only = sys.argv[1:]
for f in sorted(os.listdir(f'{Z}/r1c')):
    n = f[:-4]
    if only and n not in only: continue
    im = cv2.imread(f'{Z}/r1c/{f}')
    p = PLAN.get(n)
    if p == 'shift':
        im = deseam.run(im, n)
    elif p:
        if any(m == 'quiltrow' for m, *_ in p):
            guide = im
            for m, b0, b1 in p: guide = relight(guide, b0, b1, ysig=40, env=41)
            ex = [(b0, b1) for _, b0, b1 in p]
        for m, b0, b1 in p:
            if m == 'quiltrow':
                im, used = quilt(im, guide, b0, b1, T=140, O=40, wi=1.5, excl=[e for e in ex if e != (b0, b1)], dymax=12); print(n, 'quiltrow', used)
            elif m == 'relight': im = relight(im, b0, b1, ysig=40 if n != 'milli_orta_oq' else 50, env=41)
            elif m == 'rowfix': im = rowfix(im, b0, b1)
            elif m == 'quilt':
                im, used = quilt(im, relight(im, b0, b1), b0, b1); print(n, 'quilt', used)
    cv2.imwrite(f'{Z}/r1d/{f}', im); print('ok', n, p)
