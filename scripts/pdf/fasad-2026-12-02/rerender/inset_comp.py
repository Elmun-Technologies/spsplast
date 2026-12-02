import numpy as np, cv2, sys
from PIL import Image
def comp(orig, render, out, bg=None, erase_cream=True, region=None, poly=None):
    o = np.asarray(Image.open(orig).convert('RGB')).astype(np.float32)
    r = np.asarray(Image.open(render).convert('RGBA')).astype(np.float32)
    if erase_cream:
        m = ((o[..., 0] > 140) & (o[..., 0] - o[..., 2] > 14)).astype(np.uint8)
        if region is not None:
            x0, y0, x1, y1 = region; mm = np.zeros_like(m); mm[y0:y1, x0:x1] = 1; m &= mm
        m = cv2.dilate(m, np.ones((7, 7), np.uint8))
        if poly is not None: cv2.fillPoly(m, [np.array(poly, np.int32)], 1)
        if bg is not None:
            o[m > 0] = bg
        else:  # inpaint from surroundings (light wall backgrounds)
            o = cv2.inpaint(o.astype(np.uint8), m, 9, cv2.INPAINT_TELEA).astype(np.float32)
    a = r[..., 3:] / 255
    res = o * (1 - a) + r[..., :3] * a
    Image.fromarray(np.clip(res + 0.5, 0, 255).astype(np.uint8)).save(out, quality=95, subsampling=0)
if __name__ == '__main__':
    comp(sys.argv[1], sys.argv[2], sys.argv[3], bg=(17, 17, 17))
