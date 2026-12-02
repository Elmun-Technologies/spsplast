# Map the catalog-scene homography onto the larger site scene (same render, different crop/scale) by feature matching,
# then rerun the relief transplant there.
import numpy as np, cv2, json, sys
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_fix import run
cat, site, cfgp, out = sys.argv[1:5]; kw = json.loads(sys.argv[5])
a = cv2.imread(cat, 0); b = cv2.imread(site, 0)
sift = cv2.SIFT_create(6000)
ka, da = sift.detectAndCompute(a, None); kb, db = sift.detectAndCompute(b, None)
mt = cv2.BFMatcher().knnMatch(da, db, k=2); good = [m for m, n in mt if m.distance < 0.7 * n.distance]
pa = np.float32([ka[m.queryIdx].pt for m in good]); pb = np.float32([kb[m.trainIdx].pt for m in good])
A, inl = cv2.findHomography(pa, pb, cv2.RANSAC, 2.0); print('matches', len(good), 'inliers', int(inl.sum())); print(np.round(A, 4))
c = json.load(open(cfgp)); H = A @ np.array(c['H'])
# panel bottom: walk down the panel centre line until the dark sill
img = cv2.imread(site).astype(np.float32).mean(2); Ymax = None
for Y in range(1500, 6000, 5):
    v = H @ [c['Wp'] / 2, Y, 1]; x, y = v[:2] / v[2]
    if y >= img.shape[0] - 1: Ymax = Y; break
    if img[int(y), int(x)] < 70: Ymax = Y + 60; break
print('Ymax', Ymax)
kw['keep_dark'] = True
run(site, H, c['Wp'], Ymax, c['name'], c['rotate'], c['L'], out, **kw)
