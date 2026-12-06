# Skameyka: o'ng yarim bet uchun haqiqiy suratlar (DSC, 0.707 tik kesim), faqat yengil ekspozitsiya/oq balans
import cv2, numpy as np
J = {'klassik': (125, 0.55), 'usimlik': (98, 0.6), 'royal': (110, 0.55), 'komfort': (113, 0.6), 'modern': (92, 0.5), 'panjara': (146, 0.5)}
for n, (d, cy) in J.items():
    im = cv2.imread(f'/home/claude/agent/dsc/DSC{d:05d}.JPG').astype(np.float32)
    H, W = im.shape[:2]
    if W / H > 0.707:   # yotiq bo'lsa — eni kesiladi
        nw = int(H * 0.707); x0 = (W - nw) // 2; im = im[:, x0:x0 + nw]
    else:
        nh = int(W / 0.707); y0 = int(np.clip(cy * H - nh / 2, 0, H - nh)); im = im[y0:y0 + nh]
    g = im.mean(2); sel = (g > np.percentile(g, 40)) & (g < np.percentile(g, 98))
    wb = im[sel].mean(0); im = im * (1 + ((wb.mean() / wb) - 1) * 0.5)[None, None, :]
    im = im * (205 / np.percentile(im.mean(2), 95))
    im = cv2.resize(np.clip(im, 0, 255).astype(np.uint8), (2400, int(2400 / 0.707)), interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'sc/{n}.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 94]); print(n, im.shape)
