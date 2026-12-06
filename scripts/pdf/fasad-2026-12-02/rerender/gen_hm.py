"""Product relief heightmaps (mm) of the REAL molds, measured from the owner's photos.
Z[row, col]: row 0 = top edge of the product face (as seen from the front), col 0 = left.  ds = mm/px."""
import numpy as np, sys
ds = 0.25

def fsd002():
    L, W = 1200.0, 400.0; s = W / 6                    # 18 x 6 square cells (measured: 205 px cells, 6 rows)
    Hb, Hd = 7.0, 8.0                                     # leaf edge height, extra crest height (star node = 0)
    x = (np.arange(int(L / ds)) + 0.5) * ds; y = (np.arange(int(W / ds)) + 0.5) * ds
    X, Y = np.meshgrid(x, y)
    c = np.floor(X / s); r = np.floor(Y / s); u = X / s - c; v = Y / s - r
    # mold photo: stars at nodes with i+j even; product is the mirror -> with 18 columns parity unchanged
    main = ((c + r) % 2 == 1)                             # leaf on main diagonal (0,0)-(1,1)
    vv = np.where(main, v, 1 - v)                         # map anti-diagonal cells onto main-diagonal case
    r1 = np.hypot(u - 1, vv); r2 = np.hypot(u, vv - 1)    # distances to the two off-diagonal corners
    leaf = (r1 <= 1) & (r2 <= 1)
    f = np.clip(1 - r1, 0, None) * np.clip(1 - r2, 0, None); fmax = (1 - np.sqrt(0.5)) ** 2
    dome = Hb + Hd * np.sqrt(np.clip(f / fmax, 0, 1))            # smooth lens-shaped dome, no central crease
    ro = np.where(r1 > 1, r1, r2)                         # remnant: distance from the opposite corner (1..sqrt2)
    rem = Hb * np.clip((np.sqrt(2) - ro) / (np.sqrt(2) - 1), 0, 1)
    Z = np.where(leaf, dome, rem)
    return Z, L, W, 45.0

def fsd008():
    L, W = 1200.0, 400.0; h = 40.0; w = 2 * h / np.sqrt(3); dx = 0.75 * w; Hp = 9.0
    x = (np.arange(int(L / ds)) + 0.5) * ds; y = (np.arange(int(W / ds)) + 0.5) * ds
    X, Y = np.meshgrid(x, y)
    Xm = L - X                                            # mold photo coordinates (product = mirror)
    best = np.full(X.shape, 9.0)
    k0 = np.floor((Xm - 28.0) / dx).astype(int)
    for dk in (-1, 0, 1, 2):
        k = k0 + dk; cx = 28.0 + k * dx
        off = np.where(k % 2 == 1, 20.0, 0.0)
        j = np.round((Y - 20.0 - off) / h); cy = 20.0 + off + j * h
        px, py = Xm - cx, Y - cy
        # flat-top hexagon: apothem h/2 ; facet normals at 30, 90, 150 deg
        d = np.maximum.reduce([np.abs(py), np.abs(px * np.sqrt(3) / 2 + py / 2), np.abs(px * np.sqrt(3) / 2 - py / 2)]) / (h / 2)
        best = np.minimum(best, d)
    Z = Hp * np.clip(best, 0, 1)                          # mold photos: raised hex pyramids -> product: hexagonal pyramid pits
    return Z, L, W, 45.0

def fsd016():
    L = W = 500.0; rows = 6; rh = W / rows; J = 7.0; Hmax, Hmin = 18.0, 6.0; draft = 0.30
    splits = {0: [0.55], 1: [0.217, 0.67], 2: [0.458]}
    deep = [['T', 'B'], ['T', 'B', 'T'], ['T', 'B'], ['B', 'T'], ['B', 'T', 'B'], ['B', 'T']]   # mold photo, deep = product high
    x = (np.arange(int(L / ds)) + 0.5) * ds; y = (np.arange(int(W / ds)) + 0.5) * ds
    X, Y = np.meshgrid(x, y); Xm = L - X
    Z = np.zeros(X.shape)
    for r in range(rows):
        y0, y1 = r * rh + J / 2, (r + 1) * rh - J / 2
        edges = [0.0] + [f * L for f in splits[r % 3]] + [L]
        for b in range(len(edges) - 1):
            x0 = edges[b] + J / 2; x1 = edges[b + 1] - J / 2
            sel = (Y >= y0 - 1) & (Y <= y1 + 1) & (Xm >= x0 - 1) & (Xm <= x1 + 1)
            t = np.clip((Y - y0) / (y1 - y0), 0, 1)
            face = np.where(deep[r][b] == 'T', Hmax + (Hmin - Hmax) * t, Hmin + (Hmax - Hmin) * t)
            # drafted side walls: height limited by distance to brick edge (joints only, not the outer mold wall)
            dl = (Xm - x0); dr = (x1 - Xm)
            dt = (Y - y0); db = (y1 - Y)
            dmin = np.minimum.reduce([np.broadcast_to(dl, X.shape), np.broadcast_to(dr, X.shape), np.broadcast_to(dt, X.shape), np.broadcast_to(db, X.shape)])
            hz = np.minimum(face, np.maximum(dmin, 0) / draft * 1.0)
            hz = np.where(dmin < 0, 0, hz)
            Z = np.where(sel, np.maximum(Z, hz), Z)
    return Z, L, W, 45.0

def fsd001():
    import os; d = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../3d/fasad/hm/25.npz')); Z0 = np.minimum(d['Z'].astype(float), 8.0)
    from scipy.ndimage import zoom
    L, W = 1200.0, 400.0; Z = zoom(Z0, (W / ds / Z0.shape[0], L / ds / Z0.shape[1]), order=3)
    return np.clip(Z, 0, 8.0), L, W, 45.0

def pl004():
    """PL-004 «Рифленый» 400x1200, mould depth 40 (IMG_3903-3905): 7 equal flat strips across the width; the mould has
    strips 2,4,6 raised by ~10 mm (measured on the end walls: 9.4 / 10.4 / 11.8 mm) -> product: 4 flat ribs (1,3,5,7)
    and 3 flat channels 10 mm deep, drafted walls (2.5 mm run) with ~1 mm fillets; channels run out through both ends."""
    from scipy.ndimage import gaussian_filter
    L, W = 1200.0, 400.0; s = W / 7; Hc = 10.0; run = 2.5
    y = (np.arange(int(W / ds)) + 0.5) * ds
    k = np.floor(y / s).astype(int); u = y - k * s                 # position inside strip
    d = np.minimum(u, s - u)                                       # distance to the strip edges
    prof = np.where(k % 2 == 0, Hc, Hc * (1 - np.clip(d / run, 0, 1)))
    prof = gaussian_filter(prof, 0.6 / ds)
    prof[(k % 2 == 0) & (d > 2)] = Hc
    # photos 3903/3904: the raised mould strips stop ~25 mm short of the frame (flat ledge at floor level) -> in the product
    # the channels are closed by a full-height cross band of ~25 mm at both ends
    x = (np.arange(int(L / ds)) + 0.5) * ds; e = np.minimum(x, L - x)
    ramp = np.clip((e - 25.0) / run, 0, 1)
    Z = Hc - (Hc - prof)[:, None] * ramp[None, :]
    return Z, L, W, 40.0

def pl004k():
    """750 mm sample piece of PL-004 for the catalog «ИЗДЕЛИЕ» inset (the old inset shows a cut piece, not 1200)."""
    Z, L, W, dep = pl004(); return Z[:, :int(750 / ds)], 750.0, W, dep


def filyonka():
    """PREVIEW ONLY (not in the catalogs / site).  «Филёнка» framed panel (IMG_3931-3934): flat outer rim, stepped + cove moulding
    ring, recessed field with a small inner step.  Size/depths are NOT measured (assumed 600x480, profile height ~14 mm):
    the mould ring is m(d) mm above the rim plane, the cast product is its inverse."""
    from scipy.ndimage import gaussian_filter
    L, W = 600.0, 480.0
    y = (np.arange(int(W / ds)) + 0.5) * ds; x = (np.arange(int(L / ds)) + 0.5) * ds
    d = np.minimum(np.minimum(y[:, None], W - y[:, None]), np.minimum(x[None, :], L - x[None, :]))   # mitred distance from the edge
    d = d.astype(np.float64)
    xs = [0, 24, 26, 44, 46, 74, 90, 94, 118, 134, 137, 300]
    ms = [0, 0, 5, 5, 5.5, 13, 13.4, 13.4, 4.5, 4.0, 7.0, 7.0]
    m = np.interp(d, xs, ms)
    m = gaussian_filter(m, 0.7 / ds)
    return 30.0 - m, L, W, 35.0

if __name__ == '__main__':
    for name in sys.argv[1:]:
        Z, L, W, dep = globals()[name]()
        np.savez_compressed(f'hm/{name}.npz', Z=Z.astype(np.float32), L=L, W=W, dep=dep, ds=ds)
        print(name, Z.shape, float(Z.min()), float(Z.max()))
