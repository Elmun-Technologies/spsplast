"""Replace the decor relief on a catalog facade scene with the accurate pattern, keeping the scene's own light:
local edge-preserving mean/contrast of the original panel (median + MAD in rectified wall space) drive a newly shaded relief."""
import numpy as np, cv2, sys, json
from PIL import Image
from scipy.ndimage import gaussian_filter, median_filter, map_coordinates

def wall_height(name, Wp, Ymax, ds, rotate, panel_gap=0.0, yoff=0.0):
    d = np.load(f'hm/{name}.npz'); Z = d['Z'].astype(np.float32); pds = float(d['ds'])
    if rotate: Z = np.rot90(Z, -1)                      # panel mounted with its long side vertical
    ph, pw = Z.shape[0] * pds, Z.shape[1] * pds        # mm
    ny, nx = int(Ymax / ds), int(Wp / ds)
    yy, xx = np.mgrid[0:ny, 0:nx].astype(np.float32)
    X = (xx + 0.5) * ds; Y = (yy + 0.5) * ds
    u = np.mod(X, pw) / pds - 0.5; v = np.mod(Y - yoff, ph) / pds - 0.5
    return map_coordinates(Z, [v, u], order=1, mode='nearest').astype(np.float32)

def shade(Zw, ds, Ldir, steps=48):
    L = np.array(Ldir, float); L /= np.linalg.norm(L)
    gy, gx = np.gradient(Zw, ds)                        # rows = +Y (down), cols = +X
    n = np.stack([-gx, -gy, np.ones_like(Zw)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    lam = np.clip((n * L).sum(-1), 0, None)
    # cast shadows: march toward the light in the wall plane
    hz = np.hypot(L[0], L[1]); tanE = L[2] / hz; dx, dy = L[0] / hz, L[1] / hz
    vis = np.ones_like(Zw); hmax = Zw.max()
    for s in range(1, steps + 1):
        dist = s * ds * 1.5
        sh = np.roll(np.roll(Zw, -int(round(dy * dist / ds)), 0), -int(round(dx * dist / ds)), 1)
        vis = np.minimum(vis, np.clip(1 - (sh - (Zw + dist * tanE)) / 0.6, 0, 1))
        if dist * tanE > hmax: break
    # ambient occlusion (horizon based)
    acc = np.zeros_like(Zw)
    for k in range(8):
        a = 2 * np.pi * k / 8; mx = np.zeros_like(Zw)
        for r in (2, 4, 8, 14):
            sh = np.roll(np.roll(Zw, int(round(np.sin(a) * r / ds)), 0), int(round(np.cos(a) * r / ds)), 1)
            mx = np.maximum(mx, (sh - Zw) / r)
        acc += np.sin(np.arctan(np.clip(mx, 0, None)))
    ao = 1 - acc / 8
    Ls = np.array([0.0, -0.55, 0.83]); sky = np.clip((n * Ls).sum(-1), 0, None)
    return (lam * vis).astype(np.float32), (ao * (0.55 + 0.45 * sky)).astype(np.float32)

def clean_border(I, H, Wp, Ymax, band=22.0, inset=12.0, run_mm=160):
    # old relief bumps that stick out over the frame edge: replace a thin band around the panel border by the
    # median of the same band along the edge (frame mouldings are uniform along the edge in wall space)
    h, w = I.shape[:2]; px = 2.0; m = 40
    T = np.array([[1 / px, 0, -m], [0, 1 / px, -m], [0, 0, 1]])
    Wr, Hr = int((Wp + 2 * m) * px), int((Ymax + m) * px)
    R = cv2.warpPerspective(I, H @ T, (Wr, Hr), flags=cv2.WARP_INVERSE_MAP | cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    C = R.copy(); k = int(run_mm * px) | 1
    yb0, yb1 = int((m - band) * px), int((m + inset) * px)
    C[yb0:yb1] = median_filter(R[yb0:yb1], size=(1, k, 1))
    for xa, xb in ((int((m - band) * px), int((m + inset) * px)), (int((m + Wp - inset) * px), int((m + Wp + band) * px))):
        C[yb0:, xa:xb] = median_filter(R[yb0:, xa:xb], size=(k, 1, 1))
    Mk = np.zeros(R.shape[:2], np.float32); Mk[yb0:yb1] = 1
    Mk[yb0:, int((m - band) * px):int((m + inset) * px)] = 1; Mk[yb0:, int((m + Wp - inset) * px):int((m + Wp + band) * px)] = 1
    Mk[:, :int((m - band) * px)] = 0; Mk[:, int((m + Wp + band) * px):] = 0
    Mk = cv2.GaussianBlur(Mk, (0, 0), 2.0)
    Wb = cv2.warpPerspective(C, H @ T, (w, h), flags=cv2.WARP_INVERSE_MAP * 0 | cv2.INTER_LINEAR) if False else None
    Minv = np.linalg.inv(H @ T)
    Cw = cv2.warpPerspective(C, np.linalg.inv(Minv), (w, h), flags=cv2.INTER_LINEAR)
    Mw = cv2.warpPerspective(Mk, np.linalg.inv(Minv), (w, h), flags=cv2.INTER_LINEAR)
    lum0 = cv2.erode(I.mean(2).astype(np.float32), np.ones((5, 5), np.uint8)); Mw = Mw * np.clip((lum0 - 55) / 25, 0, 1)
    return I * (1 - Mw[..., None]) + Cw * Mw[..., None]

def _warp_back(I, NEW, H, Wp, Ymax, ds, Zw, excl, border, keep_dark, quad_erode, out, SS=4):
    h, w = I.shape[:2]
    # 3) warp back with 4x supersampling over the panel bbox
    corners = np.array([[0, 0, 1], [Wp, 0, 1], [Wp, Ymax, 1], [0, Ymax, 1]], float) @ H.T
    corners = corners[:, :2] / corners[:, 2:]
    x0, y0 = max(int(corners[:, 0].min()) - 4, 0), max(int(corners[:, 1].min()) - 4, 0)
    x1, y1 = min(int(corners[:, 0].max()) + 4, w), min(int(corners[:, 1].max()) + 4, h)
    Tw = np.array([[1 / ds, 0, 0], [0, 1 / ds, 0], [0, 0, 1]])          # wall mm -> NEW px
    Ti = np.array([[SS, 0, -x0 * SS], [0, SS, -y0 * SS], [0, 0, 1]])    # image px -> supersampled bbox px
    M = Ti @ H @ np.linalg.inv(Tw)
    big = cv2.warpPerspective(NEW, M, ((x1 - x0) * SS, (y1 - y0) * SS), flags=cv2.INTER_LINEAR, borderValue=(-1, -1, -1))
    ones = np.ones(Zw.shape, np.float32)
    for (ex0, ey0, ex1, ey1) in (excl or []):      # wall-space rectangles (mm) that must keep the original pixels (occluding parts)
        ones[int(ey0 / ds):int(ey1 / ds), int(ex0 / ds):int(ex1 / ds)] = 0
    msk = cv2.warpPerspective(ones, M, ((x1 - x0) * SS, (y1 - y0) * SS), flags=cv2.INTER_LINEAR)
    small = cv2.resize(big, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    msk = cv2.resize(msk, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    msk = cv2.erode((msk > 0.999).astype(np.float32), np.ones((2 * quad_erode + 1,) * 2, np.uint8))
    msk = cv2.GaussianBlur(msk, (0, 0), 1.0)
    if keep_dark:
        lum0 = I[y0:y1, x0:x1].mean(2); msk = msk * np.clip((cv2.erode(lum0, np.ones((5, 5), np.uint8)) - 55) / 25, 0, 1)
    O = I.copy()
    if border: O = clean_border(O, H, Wp, Ymax)
    reg = O[y0:y1, x0:x1]
    O[y0:y1, x0:x1] = reg * (1 - msk[..., None]) + np.clip(small, 0, 255) * msk[..., None]
    Image.fromarray(np.clip(O + 0.5, 0, 255).astype(np.uint8)).save(out, quality=95, subsampling=0)
    return out

def run(scene, H, Wp, Ymax, name, rotate, Ldir, out, med_mm=60, quad_erode=3, ds=0.5, shade_pts=None, close_mm=18, min_area_mm2=40000, sun_thr=0.5, keep_dark=False, excl=None, border=True, flat=None, yoff=0.0, ss=4):
    I = np.asarray(Image.open(scene).convert('RGB')).astype(np.float32)
    h, w = I.shape[:2]
    # 1) rectify original panel at 1 px/mm
    T1 = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1.]])
    R = cv2.warpPerspective(I, H @ T1, (int(Wp), int(Ymax)), flags=cv2.WARP_INVERSE_MAP | cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    # local statistics on a 4 mm grid (fast); window ~ 70 mm (> one relief period)
    g = 4
    Rs = cv2.resize(R, (R.shape[1] // g, R.shape[0] // g), interpolation=cv2.INTER_AREA)
    gs = max(2, int(round(med_mm / 35)))
    Rf = cv2.resize(R, (R.shape[1] // gs, R.shape[0] // gs), interpolation=cv2.INTER_AREA)
    from scipy.ndimage import percentile_filter
    L2 = Rf.mean(2); win = int(round(med_mm / gs)) | 1
    p97 = percentile_filter(L2, 97, size=win); p50 = percentile_filter(L2, 50, size=win)
    edge = p97 - p50
    lo_, hi_ = np.percentile(edge, 10), np.percentile(edge, 90)
    sun = (edge > lo_ + sun_thr * (hi_ - lo_)).astype(np.float32)
    kk = max(3, int(close_mm / gs) | 1); sun = cv2.morphologyEx(sun, cv2.MORPH_OPEN, np.ones((kk, kk), np.uint8)); sun = cv2.morphologyEx(sun, cv2.MORPH_CLOSE, np.ones((kk, kk), np.uint8))
    # drop small islands of either class (old-relief texture, not real light/shadow)
    from scipy.ndimage import label
    for val in (0, 1):
        lab, n = label(sun == val); sizes = np.bincount(lab.ravel())
        small = sizes < (min_area_mm2 / gs / gs); small[0] = False
        sun[small[lab]] = 1 - val
    if flat:      # evenly lit scene (no sun/shade split): smooth base colour field x shading of the new relief
        win = int(round(flat.get('win_mm', 130) / gs)) | 1
        # pixels that are not wall (excluded occluders / outside the picture) must not bias the smooth base colour: inpaint them
        okI = cv2.warpPerspective(np.ones(I.shape[:2], np.float32), H @ T1, (int(Wp), int(Ymax)), flags=cv2.WARP_INVERSE_MAP | cv2.INTER_NEAREST)
        for (ex0, ey0, ex1, ey1) in (excl or []): okI[int(ey0):int(ey1), int(ex0):int(ex1)] = 0
        bad = cv2.resize((okI < 0.5).astype(np.uint8), (Rf.shape[1], Rf.shape[0]), interpolation=cv2.INTER_NEAREST)
        bad = cv2.dilate(bad, np.ones((3, 3), np.uint8))
        Rf = cv2.inpaint(np.clip(Rf, 0, 255).astype(np.uint8), bad, 12, cv2.INPAINT_TELEA).astype(np.float32)
        Bf = np.stack([percentile_filter(Rf[..., c], flat.get('pct', 55), size=win) for c in range(3)], -1)
        Bf = np.stack([gaussian_filter(Bf[..., c], 40 / gs) for c in range(3)], -1)
        Zw = wall_height(name, Wp, Ymax, ds, rotate, yoff=yoff)
        Ds, Da = shade(Zw, ds, Ldir)
        Lz = np.array(Ldir, float); Lz = Lz[2] / np.linalg.norm(Lz)
        a0 = flat.get('amb0', 0.62)
        sh = a0 + (1 - a0) * np.clip(Ds / Lz, 0, 1.25)
        Da = np.clip(Da / (np.percentile(Da, 95) + 1e-6), 0, 1.05) ** flat.get('ao_pow', 0.8)
        Bu = np.stack([cv2.resize(Bf[..., c], (Zw.shape[1], Zw.shape[0]), interpolation=cv2.INTER_LINEAR) for c in range(3)], -1)
        NEW = Bu * (sh * Da)[..., None] * flat.get('gain', 1.0)
        return _warp_back(I, NEW, H, Wp, Ymax, ds, Zw, excl, border, keep_dark, quad_erode, out, ss)
    # base (ambient-lit facet) colour and sunlit peak colour, smooth fields
    base = np.stack([percentile_filter(Rf[..., c], 45, size=win) for c in range(3)], -1)
    peak = np.stack([percentile_filter(Rf[..., c], 98, size=win) for c in range(3)], -1)
    # smooth illumination fields separately inside sun and shade (normalised convolution) -> no ghost of the old relief
    sg = 150 / gs
    def nconv(F, W):
        w_ = gaussian_filter(W, sg) + 1e-4
        return np.stack([gaussian_filter(F[..., c] * W, sg) / w_ for c in range(3)], -1)
    sunE = cv2.erode(sun, np.ones((5, 5), np.uint8)); shdE = cv2.erode(1 - sun, np.ones((5, 5), np.uint8))
    Bs, Bh = nconv(base, sunE), nconv(base, shdE)
    base = sun[..., None] * Bs + (1 - sun[..., None]) * Bh
    peak = nconv(peak, sunE)
    # 2) new relief shading at ds
    Zw = wall_height(name, Wp, Ymax, ds, rotate, yoff=yoff)
    Ds, Da = shade(Zw, ds, Ldir)
    Dn = np.clip(Ds / (np.percentile(Ds, 99) + 1e-6), 0, 1)
    up = lambda A: cv2.resize(A, (Zw.shape[1], Zw.shape[0]), interpolation=cv2.INTER_LINEAR)
    S = gaussian_filter(up(sun), 3.0 / ds)
    B = np.stack([up(base[..., c]) for c in range(3)], -1); P = np.stack([up(peak[..., c]) for c in range(3)], -1)
    Da = Da / (np.percentile(Da, 95) + 1e-6)
    amb = (0.58 + 0.42 * np.clip(Da, 0, 1.1))[..., None]
    sunterm = np.clip(P - B, 0, None) * (Dn[..., None] * 1.0) - B * 0.18 * (1 - Dn[..., None])
    NEW = B * amb + S[..., None] * sunterm
    return _warp_back(I, NEW, H, Wp, Ymax, ds, Zw, excl, border, keep_dark, quad_erode, out, ss)
if __name__ == '__main__':
    cfg = json.loads(sys.argv[1])
    H = np.array(cfg['H'])
    run(cfg['scene'], H, cfg['Wp'], cfg['Ymax'], cfg['name'], cfg['rotate'], cfg['L'], cfg['out'], cfg.get('med', 60), cfg.get('erode', 3))
