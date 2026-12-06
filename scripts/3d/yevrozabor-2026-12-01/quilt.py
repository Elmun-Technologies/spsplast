# Tosh qoliplari uchun soya tasmasini qolipning o'z teksturasidan to'ldirish (yo'naltirilgan "quilting").
# Har bir bo'lak (tasma bo'yicha vertikal plitka) uchun qolipning boshqa joyidan shunday parcha tanlanadi:
#  - tasma chetlaridagi (soyasiz) relyefga mos kelsin;
#  - tasma ichidagi chok/chiziqlar joylashuviga (yoritilishi tuzatilgan suratdan olingan yo'naltiruvchi) mos kelsin;
#  - oldingi bo'lak bilan ustma-ust qismi uzluksiz bo'lsin.
# Keyin yig'ilgan tasma Poisson bilan qo'yiladi — yorug'lik chetlarga moslanadi.
import cv2, numpy as np

def bandpass(g, a=1.5, b=18):
    x = cv2.GaussianBlur(g, (0, 0), a) - cv2.GaussianBlur(g, (0, 0), b)
    return x / (np.std(x) + 1e-6)

def quilt(img, guide_img, b0, b1, T=140, O=40, Mg=48, F=20, wi=0.6, excl=(), seed=0, avoid=60, dymax=None):
    h, w = img.shape[:2]
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    gg = cv2.cvtColor(guide_img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    S = bandpass(g)                  # manba: mayda relyef
    Sc = bandpass(g, 4, 30)          # manba: choklar (yirik tuzilma)
    Gc = bandpass(gg, 4, 30)         # maqsad yo'naltiruvchisi (tasma ichida — yoritilishi tuzatilgan surat)
    E = cv2.blur(np.abs(S), (31, 31))  # mayda relyef energiyasi
    x0, x1 = b0 - Mg, b1 + Mg; tw = x1 - x0
    strip = np.zeros((h, tw, 3), np.float32); wsum = np.zeros((h, tw), np.float32)
    placed = np.zeros((h, tw), np.float32)       # joylangan bo'laklarning S qiymati
    have = np.zeros((h, tw), np.float32)
    ys = list(range(0, h - T, T - O)) + [h - T]
    used = []
    for y0 in ys:
        side = np.zeros((T, tw), np.float32); side[:, :Mg] = 1.0; side[:, -Mg:] = 1.0
        tmpl0 = S[y0:y0 + T, x0:x1] * side                       # chetlar: haqiqiy mayda relyef
        tmpl1 = Gc[y0:y0 + T, x0:x1].copy()                      # butun parcha: choklar joylashuvi
        m1 = np.full((T, tw), wi, np.float32)
        tmpl2 = placed[y0:y0 + T].copy(); m2 = have[y0:y0 + T] * 1.5
        tE = float(np.median(E[y0:y0 + T, x0:x0 + Mg])) * 0.5 + float(np.median(E[y0:y0 + T, x1 - Mg:x1])) * 0.5
        tmpl = np.dstack([tmpl0, tmpl1, tmpl2]); msk = np.dstack([side, m1, m2])
        src = np.dstack([S, Sc, S])
        R = cv2.matchTemplate(src, tmpl, cv2.TM_SQDIFF, mask=msk)   # (h-T+1, w-tw+1)
        # tasma/istisno bilan kesishadigan va juda yaqin joylarni man qilish
        bad = np.zeros(R.shape[1], bool)
        for e0, e1 in list(excl) + [(b0, b1)]:
            bad[max(0, e0 - tw - 20):min(R.shape[1], e1 + 20)] = True
        bad[max(0, x0 - avoid):x0 + avoid] = True
        bad[:20] = True; bad[-20:] = True
        R[:, bad] = np.inf
        if dymax is None: R[:min(20, R.shape[0]), :] = np.inf
        if dymax is not None:
            keep = np.zeros(R.shape[0], bool); keep[max(0, y0 - dymax):y0 + dymax + 1] = True; R[~keep, :] = np.inf
        # ichki qism silliq (teksturasiz) bo'lmasin: energiya atrofdagidan past bo'lsa jarima
        Ein = cv2.boxFilter(E, -1, (tw - 2 * Mg, T), anchor=(0, 0), normalize=True, borderType=cv2.BORDER_REPLICATE)
        Ein = cv2.copyMakeBorder(Ein, 0, 0, 0, 0, cv2.BORDER_REPLICATE)[:R.shape[0], Mg:Mg + R.shape[1]]
        pen = np.clip(tE * 0.9 - Ein, 0, None) / (tE + 1e-6)
        R = R * (1 + 4 * pen)
        sy, sx = np.unravel_index(np.argmin(R), R.shape)
        used.append((y0, int(sy), int(sx)))
        patch = img[sy:sy + T, sx:sx + tw].astype(np.float32)
        wt = np.ones(T, np.float32)
        if y0 > 0: wt[:O] = np.linspace(0, 1, O)
        if y0 + T < h: wt[-O:] = np.minimum(wt[-O:], np.linspace(1, 0, O))
        if y0 == 0: wt[:] = np.maximum(wt, 0) ;
        strip[y0:y0 + T] += patch * wt[:, None, None]; wsum[y0:y0 + T] += wt[:, None]
        placed[y0:y0 + T] = np.where(have[y0:y0 + T] > 0, placed[y0:y0 + T], S[sy:sy + T, sx:sx + tw])
        placed[y0:y0 + T] = S[sy:sy + T, sx:sx + tw] * 1.0
        have[y0:y0 + T] = 1
    strip = (strip / np.maximum(wsum, 1e-6)[..., None]).clip(0, 255).astype(np.uint8)
    full = img.copy(); full[:, x0:x1] = strip
    mask = np.zeros((h, w), np.uint8); mask[2:h - 2, b0 - F:b1 + F] = 255
    out = cv2.seamlessClone(full, img, mask, ((b0 - F + b1 + F) // 2, h // 2), cv2.NORMAL_CLONE)
    return out, used
