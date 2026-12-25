"""«FASAD MAHSULOT» katalogi: chap paneldagi mahsulot rasmi hamma betda bir xil studiya oynasida,
9–11-bet devorlari suv belgisiz, 29/38-bet sahnasi asl renderdan. Kirishlar $FM da (repoda emas): im/, K*.png, R.json.
python3 scripts/pdf/fasad-mahsulot-2026-12-25.py <kirish.pdf> <chiqish.pdf>"""
import sys, os, re, io, json, glob, zlib
import cv2, numpy as np, pikepdf
from pikepdf import Name
FM = os.environ.get('FM', '/home/claude/w/fm'); ROOT = os.path.abspath(os.path.dirname(__file__) + '/../..')
C27 = ROOT + '/public/catalog/2027/'
SRC, DST = sys.argv[1:3]
R = json.load(open(FM + '/R.json')); TX = open(FM + '/t.txt').read().split('\f')
PAGE_BG = (228, 234, 238)  # BGR
# eski mahsulot rasmi va soyasi to'liq shu oyna ichida qoladi — g'isht naqshli fon o'zgarmaydi
BOX = (138, 326, 1565, 1665); RAD = 30

def code_map():
    d = json.load(open(ROOT + '/data/models-2027.json'))['models']; out = {}
    for p in range(15, 94):
        c = re.findall(r'\b((?:TP|BP|FSD|KRN|NL|PL|KPL|SL)-\d+)\b', TX[p - 1].replace(' ', '')) or re.findall(r'((?:TP|BP|FSD|KRN|NL|PL|KPL|SL)-\d{3})', TX[p - 1].replace(' ', ''))
        if not c or not any(x[2:4] == [1703, 2400] for x in R[str(p)]): continue
        ms = [m for m in d if m['section'].startswith('tayyor') and m.get('code') == c[0]]
        out[p] = (c[0], ms)
    return out

# --- g'isht naqshli fon: pastdagi toza polosadan panjara vektori bo'yicha qayta teriladi (eski rasm va soyasi qolmaydi)
def lattice(z):
    """toza polosadan panjara vektori (dx,dy), dy>0 kichik; kasr aniqlikda"""
    g=z.mean(2);g=g-cv2.GaussianBlur(g,(0,0),25);h,w=g.shape;F=np.fft.rfft2(g,(2*h,2*w));ac=np.fft.irfft2(abs(F)**2,(2*h,2*w));o=np.fft.rfft2(np.ones_like(g),(2*h,2*w));nn=np.fft.irfft2(abs(o)**2,(2*h,2*w));ac=ac/np.maximum(nn,1);ac/=ac[0,0]
    c=[]
    for dy in range(60,min(430,h-60)):
        r=np.r_[ac[dy,-860:],ac[dy,:861]];j=int(r.argmax());c.append((float(r[j]),dy,j-860))
    m=max(c)[0];dy,dx=[(d,x) for v,d,x in c if v>m-.03][0];
    lo=[(v,d,x) for v,d,x in c if abs(d-dy)<=4];v,dy,dx=max(lo)
    # kasr
    def pk(a,b,cc): return .5*(a-cc)/(a-2*b+cc+1e-9)
    fy=dy+pk(ac[dy-1,dx],ac[dy,dx],ac[dy+1,dx]);fx=dx+pk(ac[dy,dx-1],ac[dy,dx],ac[dy,(dx+1)])
    # gorizontal davr
    r=ac[0,60:1500];px=int(r.argmax())+60;fpx=px+pk(ac[0,px-1],ac[0,px],ac[0,px+1])
    return v,fx,fy,fpx,float(r.max())
def rebuild(im,y0=260,y1=1822,src=1822,end=2396):
    f=im.astype(np.float32);v,dx,dy,px,rp=lattice(f[src:end]);H,W=im.shape[:2];yy,xx=np.mgrid[y0:y1,0:W].astype(np.float32)
    n=np.ceil((src+2-yy)/dy);sy=yy+n*dy;sx=xx+n*dx;P=px
    k=np.where(sx<0,np.ceil(-sx/P),np.where(sx>W-1,-np.ceil((sx-W+1)/P),0));sx=sx+k*P
    o=cv2.remap(f,sx.astype(np.float32),sy.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);out=f.copy();out[y0:y1]=o
    return out,(round(v,3),round(dx,2),round(dy,2),round(px,2),round(rp,3))

def clean_bg(im):
    o, i = rebuild(im)
    return (o, i) if i[0] >= .82 else rebuild(im, y1=1738, src=1738)

def rounded(bg, q):
    x0, y0, x1, y1 = BOX; w, h = x1 - x0, y1 - y0
    S = 4; m = np.zeros((h * S, w * S), np.uint8); r = RAD * S
    cv2.rectangle(m, (r, 0), (w * S - r, h * S), 255, -1); cv2.rectangle(m, (0, r), (w * S, h * S - r), 255, -1)
    for cx in (r, w * S - r - 1):
        for cy in (r, h * S - r - 1): cv2.circle(m, (cx, cy), r, 255, -1)
    a = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
    o = bg.astype(np.float32); o[y0:y1, x0:x1] = q * a + o[y0:y1, x0:x1] * (1 - a)
    return np.clip(o + .5, 0, 255).astype(np.uint8)

# tosh konturi (betdagi panel rasmida, 100/640 siljish bilan): tepasi bir xil, pastki cheti har birida o'zicha
TOP_E = [(56, 322), (1402, 45), (1439, 62), (1447, 392)]
BOT_E = {95: [(1080, 478), (800, 546), (450, 630), (131, 711)], 96: [(1300, 428), (1100, 476), (900, 518), (800, 544), (650, 574), (560, 603), (350, 654), (131, 711)],
         97: [(1030, 496), (900, 524), (720, 560), (480, 626), (131, 711)]}

def stone(im, p):
    """F23–F25: tosh o'z rasmidan aniq kontur bilan kesilib, shu studiya oynasiga qo'yiladi."""
    sys.path.insert(0, ROOT + '/scripts/extract'); import studiya_2026_12_25 as ST; ST.SRC = os.environ.get('ASL', '/tmp/asl/public/catalog/2027')  # git archive 17bc880 public/catalog/2027
    bg, _ = clean_bg(im); x0, y0, x1, y1 = BOX; f = im.astype(np.float32); H, W = im.shape[:2]
    # ustki chetdagi eski yozuv izi: chet bo'ylab rectifikatsiya, yozuv oralig'i ikki yonidagi toza profildan
    ax, ay, bx, by = 156, 962, 1502, 685; L = 1346; hh = 46; ux, uy = (bx - ax) / L, (by - ay) / L
    u, v = np.meshgrid(np.arange(L, dtype=np.float32), np.arange(hh, dtype=np.float32)); mx = ax + u * ux; my = ay + u * uy + v + 1
    st = cv2.remap(f, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR); l, r = 575, 905
    pl, pr = np.median(st[:, l - 150:l], 1), np.median(st[:, r:r + 150], 1); t = np.linspace(0, 1, r - l)[None, :, None]
    fill = pl[:, None] * (1 - t) + pr[:, None] * t; w = np.clip((hh - 8 - np.arange(hh)) / 10, 0, 1)[:, None, None] * np.clip(np.minimum(np.arange(r - l), np.arange(r - l)[::-1]) / 25, 0, 1)[None, :, None]
    fill += np.random.default_rng(1).normal(0, 1.2, fill.shape[:2])[..., None]; new = st[:, l:r] * (1 - w) + fill * w
    for k in range(r - l):
        c = int(round(ax + (l + k) * ux)); y = int(round(ay + (l + k) * uy)) + 1; f[y:y + hh, c] = new[:, k]
    S = 4; k = np.zeros((780 * S, 1520 * S), np.uint8); cv2.fillPoly(k, [np.int32(np.float32(TOP_E + BOT_E[p]) * S)], 255)
    k = cv2.resize(k, (1520, 780), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; a = np.zeros((H, W), np.float32); a[640:1420, 100:1620] = k
    z = .9; cx, cy = 100 + 752, 640 + 380; M = np.float32([[z, 0, (x1 - x0) / 2 - z * cx], [0, z, (y1 - y0) / 2 - z * cy]]); wh = (x1 - x0, y1 - y0)
    a3 = a[..., None]; q = cv2.warpAffine(f * a3, M, wh, flags=cv2.INTER_AREA); a = cv2.warpAffine(a, M, wh, flags=cv2.INTER_AREA)[..., None]
    sb = cv2.resize(ST.studio(1600).astype(np.float32), wh); s1 = cv2.GaussianBlur(np.roll(a[..., 0], (12, 5), (0, 1)), (0, 0), 7); s2 = cv2.GaussianBlur(np.roll(a[..., 0], (34, 14), (0, 1)), (0, 0), 26)
    return rounded(bg, q + sb * (1 - .16 * s1 - .24 * s2)[..., None] * (1 - a))

def studio(im, slug):
    bg, _ = clean_bg(im); x0, y0, x1, y1 = BOX; w, h = x1 - x0, y1 - y0
    s = cv2.imread(C27 + f'tayyor-{slug}-scene.webp'); assert s is not None, slug
    H, W = s.shape[:2]; k = max(w / W, h / H); q = cv2.resize(s, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
    oy, ox = (q.shape[0] - h) // 2, (q.shape[1] - w) // 2; q = q[oy:oy + h, ox:ox + w]
    return rounded(bg, q)

def put(pdf, objid, im, q=93):
    x = pdf.get_object((objid, 0)); ok, b = cv2.imencode('.jpg', im, [1, q, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444, cv2.IMWRITE_JPEG_OPTIMIZE, 1])
    x.write(b.tobytes(), filter=Name.DCTDecode); x.Width, x.Height = im.shape[1], im.shape[0]; x.ColorSpace = Name.DeviceRGB; x.BitsPerComponent = 8
    for k in ('/SMask', '/Decode', '/DecodeParms', '/Intent'):
        if k in x: del x[k]

def main():
    pdf = pikepdf.open(SRC)
    for p, (c, ms) in code_map().items():
        o = [x for x in R[str(p)] if x[2:4] == [1703, 2400]][0]; im = cv2.imread(f'{FM}/im/{p:03d}_{o[1]}.png')
        sl = pick(p, c, ms); r = studio(im, sl); put(pdf, o[1], r); print(p, c, sl)
    for i, o in enumerate((928, 929, 931, 932, 934, 935)):
        k = cv2.imread(f'{FM}/K{i}.png', -1).astype(np.float32); a = k[..., 3:] / 255
        put(pdf, o, np.clip(k[..., :3] * a + np.float32(PAGE_BG) * (1 - a), 0, 255).astype(np.uint8), 94)
    for p in (95, 96, 97):
        o = [x for x in R[str(p)] if x[2:4] == [1703, 2400]][0]; put(pdf, o[1], stone(cv2.imread(f'{FM}/im/{p:03d}_{o[1]}.png'), p))
    put(pdf, 1520, cv2.imread(f'{FM}/im/027_1513.png'), 92)
    kpl007(pdf); logo_bg(pdf)
    pdf.save(DST, object_stream_mode=pikepdf.ObjectStreamMode.generate, compress_streams=True)
    print(os.path.getsize(DST) / 1e6)

def kpl007(pdf):
    """86-bet: o'lcham 400×1200 emas, 125×200 (egasi, sayt) — glif bloki 81-betdan (bir xil shrift obyektlari)."""
    a, b = pdf.pages[80], pdf.pages[85]
    ta, tb = (x.Contents.read_bytes().decode('latin1') for x in (a, b)); rx = re.compile(r'BT\n/F28 11\.6899996 Tf\n1 0 0 -1 221\.82813 (\d+) Tm.*?ET', re.S)
    ma, mb = rx.search(ta), rx.search(tb); blk = ma.group(0).replace(f' {ma.group(1)} Tm', f' {mb.group(1)} Tm')
    for fnt in set(re.findall(r'/(F\d+) ', blk)): assert a.Resources.Font['/' + fnt].objgen == b.Resources.Font['/' + fnt].objgen, fnt
    b.Contents = pdf.make_stream(tb.replace(mb.group(0), blk).encode('latin1'))

def logo_bg(pdf):
    """Kirish betlaridagi kichik logoning foni bet rangidan sal farq qilardi."""
    im = cv2.imread(glob.glob(FM + '/im/*_195.png')[0]).astype(np.float32); k = np.float32(PAGE_BG) / im[1, 1]
    put(pdf, 195, np.clip(im * k + .5, 0, 255).astype(np.uint8), 96)

def pick(p, c, ms):
    t = TX[p - 1]; sz = set(re.sub(r'\D', 'x', a) for a in re.findall(r'(\d{2,4}\D\d{3,4})\s', t))
    if len(ms) > 1:
        for m in ms:
            s = m['tiles'][0]['size'] if m['tiles'] else ''
            if re.sub(r'\D+', 'x', s) in sz: ms = [m]; break
    img = ms[0]; s = re.search(r'tayyor-(.+?)-scene', json.dumps(img)); return s.group(1)

if __name__ == '__main__': main()
