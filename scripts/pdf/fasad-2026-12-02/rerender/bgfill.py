import numpy as np, cv2
from PIL import Image
from scipy.ndimage import gaussian_filter, binary_dilation
SQ = (206, 516, 2313, 2520)
def orig_bg(Lpath):
    a = np.asarray(Image.open(Lpath).convert('L')).astype(float)[SQ[1]:SQ[3], SQ[0]:SQ[2]]
    H, W = a.shape; yy, xx = np.mgrid[0:H, 0:W]; X = xx / W - 0.5; Y = yy / H - 0.5
    C = [75.49, -4.85, 3.4, -34.94, -29.4, 6.96]; q = C[0]+C[1]*X+C[2]*Y+C[3]*X*X+C[4]*Y*Y+C[5]*X*Y
    obj = np.abs(a - q) > 10
    obj = binary_dilation(obj, iterations=6)
    small = cv2.resize(obj.astype(np.uint8), (W // 8, H // 8), interpolation=cv2.INTER_NEAREST).astype(bool)
    small = binary_dilation(small, iterations=14)           # + shadows (~110 px)
    m = cv2.resize(small.astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST) == 0
    v = np.where(m, a, 0.0); w = m.astype(float)
    out = np.zeros_like(a); filled = np.zeros_like(a, bool)
    for s in (60, 120, 240, 480):
        num = gaussian_filter(v, s); den = gaussian_filter(w, s)
        est = num / np.maximum(den, 1e-6)
        sel = (~filled) & (den > 0.05)
        out[sel] = est[sel]; filled |= sel
    out = np.where(m, gaussian_filter(a * m, 3) / np.maximum(gaussian_filter(m.astype(float), 3), 1e-6), out)
    out = gaussian_filter(out, 25)                            # smooth seam; background is a soft studio gradient
    out = out + np.random.default_rng(7).normal(0, 0.7, out.shape)
    return np.repeat(np.clip(out, 0, 255)[..., None], 3, 2), m
if __name__ == '__main__':
    import sys
    b, m = orig_bg(sys.argv[1]); Image.fromarray(b.astype(np.uint8)).resize((700, 666)).save(sys.argv[2])
def poly_bg(Lpath, deg=4):
    a = np.asarray(Image.open(Lpath).convert('L')).astype(float)[SQ[1]:SQ[3], SQ[0]:SQ[2]]
    _, m = orig_bg(Lpath)
    H, W = a.shape; yy, xx = np.mgrid[0:H, 0:W]; X = (xx / W - 0.5) * 2; Y = (yy / H - 0.5) * 2
    terms = [X ** i * Y ** j for i in range(deg + 1) for j in range(deg + 1 - i)]
    A = np.stack([t[m][::7] for t in terms], 1); c, *_ = np.linalg.lstsq(A, a[m][::7], rcond=None)
    out = sum(ci * t for ci, t in zip(c, terms))
    res = np.abs(a[m] - out[m]).mean()
    out = out + np.random.default_rng(7).normal(0, 0.7, out.shape)
    return np.repeat(np.clip(out, 0, 255)[..., None], 3, 2), res
