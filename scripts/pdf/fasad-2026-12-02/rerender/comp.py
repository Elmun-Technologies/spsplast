import numpy as np, sys
from PIL import Image, ImageFilter
SQ = (206, 516, 2313, 2520)
COEF = np.array([75.49, -4.85, 3.4, -34.94, -29.4, 6.96])
def background(W, H):
    yy, xx = np.mgrid[0:H, 0:W]; X = xx / W - 0.5; Y = yy / H - 0.5
    v = COEF[0] + COEF[1]*X + COEF[2]*Y + COEF[3]*X*X + COEF[4]*Y*Y + COEF[5]*X*Y
    v = v + np.random.default_rng(7).normal(0, 0.6, v.shape)
    return np.repeat(np.clip(v, 0, 255)[:, :, None], 3, 2)
def compose(rgba, sh_off=(26, 40), sh_blur=40, sh_a=0.55):
    im = rgba.convert('RGBA'); W, H = im.size
    a = np.asarray(im).astype(float); al = a[..., 3:] / 255
    bg = background(W, H)
    s = Image.fromarray((al[..., 0] * 255).astype(np.uint8)); sh = Image.new('L', (W, H), 0)
    sh.paste(s, sh_off); sh = np.asarray(sh.filter(ImageFilter.GaussianBlur(sh_blur))).astype(float) / 255 * sh_a
    out = bg * (1 - sh[..., None]); out = out * (1 - al) + a[..., :3] * al
    return Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8))
if __name__ == '__main__':
    r = Image.open(sys.argv[1]); c = compose(r.resize((2107, 2004), Image.LANCZOS) if r.size != (2107, 2004) else r)
    c.save(sys.argv[2], quality=92)
    if len(sys.argv) > 3:
        o = Image.open(sys.argv[3]).convert('RGB').crop(SQ)
        S = Image.new('RGB', (2107 * 2, 2004)); S.paste(o, (0, 0)); S.paste(c, (2107, 0)); S.resize((2107, 1002)).save(sys.argv[2].replace('.jpg', '_cmp.jpg'), quality=88)
