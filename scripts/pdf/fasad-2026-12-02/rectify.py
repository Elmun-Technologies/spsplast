import sys, cv2, numpy as np
from PIL import Image
src, dst, rot = sys.argv[1], sys.argv[2], int(sys.argv[3])
o = np.float32([list(map(float, p.split(','))) for p in sys.argv[4:8]])
im = np.array(Image.open(src).convert('RGB'))
w = (np.linalg.norm(o[1] - o[0]) + np.linalg.norm(o[2] - o[3])) / 2
h = (np.linalg.norm(o[3] - o[0]) + np.linalg.norm(o[2] - o[1])) / 2
W, H = int(round(w)), int(round(h))
M = cv2.getPerspectiveTransform(o, np.float32([[0, 0], [W, 0], [W, H], [0, H]]))
out = cv2.warpPerspective(im, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
if rot: out = np.ascontiguousarray(np.rot90(out, rot))
Image.fromarray(out).save(dst, quality=96)
print(dst, out.shape[1], out.shape[0], round(max(W, H) / min(W, H), 3))
