import numpy as np, sys
from PIL import Image, ImageFilter
from bgfill import poly_bg
def square(render_png, Lorig, sh_off=(26, 40), sh_blur=40, sh_a=0.55):
    im = Image.open(render_png).convert('RGBA'); W, H = im.size
    a = np.asarray(im).astype(float); al = a[..., 3:] / 255
    bg, _ = poly_bg(Lorig)
    s = Image.fromarray((al[..., 0] * 255).astype(np.uint8)); sh = Image.new('L', (W, H), 0)
    sh.paste(s, sh_off); sh = np.asarray(sh.filter(ImageFilter.GaussianBlur(sh_blur))).astype(float) / 255 * sh_a
    out = bg * (1 - sh[..., None]); out = out * (1 - al) + a[..., :3] * al
    return Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8))
if __name__ == '__main__':
    square(sys.argv[1], sys.argv[2]).save(sys.argv[3])
