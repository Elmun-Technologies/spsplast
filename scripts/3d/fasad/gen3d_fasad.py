#!/usr/bin/env python3
"""Fasad / termopanel / fasad dekor 3D modellari: qolip.glb, mahsulot.glb, terilgan.glb.

Manba — aniq balandlik xaritasi (egasining STL fayllari va AutoCAD profillaridan olingan,
hm/<p>.npz: Z[mm] qatorlar = eni, ustunlar = uzunligi). Eski (2026-11-14) modellar suratdan
chamalangan edi — relyefi taxminiy. Bu skript ularni shu xaritadan qayta yasaydi:
  mahsulot — yaxlit jism (ustki yuzasi Z);
  qolip    — shu relyefning teskarisi: 3 mm devorli lotok, 15 mm bort, yumaloq burchak;
  terilgan — eski sahnadagi joylashuv (devor + tugunlar) saqlanadi, faqat mahsulot to'ri almashadi.
Fayl nomlari o'zgarmaydi -> sayt kodi va QR sahifalar o'zgarmaydi.

  python3 gen3d_fasad.py <items.json> <hm papka> <public/3d> <chiqish papka> [KOD ...]
"""
import json, os, struct, sys
import numpy as np
from scipy import ndimage
import fast_simplification

MM = 0.001
BORT, DEVOR, RADIUS, LAB_W, LAB_H = 15.0, 3.0, 12.0, 3.0, 6.0   # qolip: bort, devor qalinligi, burchak, chet labi
CREASE = np.cos(np.radians(40))


# ---------- GLB o'qish / yozish ----------
CT = {5120: ('b', 1), 5121: ('B', 1), 5122: ('h', 2), 5123: ('H', 2), 5125: ('I', 4), 5126: ('f', 4)}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def glb_read(path):
    b = open(path, 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    j = json.loads(b[20:20 + n])
    o = 20 + n
    m = struct.unpack('<I', b[o:o + 4])[0]
    return j, b[o + 8:o + 8 + m]


def acc(j, bn, i):
    a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]
    ch, sz = CT[a['componentType']]; nc = NC[a['type']]
    off = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', sz * nc)
    out = np.empty((a['count'], nc), np.dtype('<' + ch))
    for k in range(nc):
        out[:, k] = np.ndarray((a['count'],), '<' + ch, bn, off + k * sz, (st,))
    return out


def glb_write(path, meshes, nodes, mats):
    """meshes: [{name,pos,nrm,idx,mat}], nodes: [{name,mesh,translation?,rotation?,scale?}], mats: [dict glTF material]."""
    views, accs, blob = [], [], bytearray()

    def add(arr, target, typ, ct, mm=False):
        while len(blob) % 4: blob.append(0)
        raw = arr.tobytes(); views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': len(raw), 'target': target}); blob.extend(raw)
        a = {'bufferView': len(views) - 1, 'componentType': ct, 'count': len(arr), 'type': typ}
        if mm: a['min'] = [float(x) for x in arr.min(0)]; a['max'] = [float(x) for x in arr.max(0)]
        accs.append(a); return len(accs) - 1

    gm = []
    for m in meshes:
        att = {'POSITION': add(m['pos'].astype('<f4'), 34962, 'VEC3', 5126, True)}
        if m.get('nrm') is not None: att['NORMAL'] = add(m['nrm'].astype('<f4'), 34962, 'VEC3', 5126)
        if m.get('col') is not None:
            att['COLOR_0'] = add(m['col'], 34962, 'VEC4', 5121); accs[-1]['normalized'] = True
        idx = m['idx'].reshape(-1)
        ii = add(idx.astype('<u2'), 34963, 'SCALAR', 5123) if len(m['pos']) < 65536 else add(idx.astype('<u4'), 34963, 'SCALAR', 5125)
        gm.append({'name': m['name'], 'primitives': [{'attributes': att, 'indices': ii, 'material': m['mat']}]})
    while len(blob) % 4: blob.append(0)
    j = {'asset': {'version': '2.0', 'generator': 'SPS gen3d_fasad'}, 'scene': 0, 'scenes': [{'nodes': list(range(len(nodes)))}],
         'nodes': nodes, 'meshes': gm, 'materials': mats, 'accessors': accs, 'bufferViews': views, 'buffers': [{'byteLength': len(blob)}]}
    js = json.dumps(j, separators=(',', ':')).encode()
    js += b' ' * (-len(js) % 4)
    with open(path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(blob)))
        f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack('<II', len(blob), 0x004E4942)); f.write(blob)


def mat_copy(m):
    p = m.get('pbrMetallicRoughness', {})
    o = {'name': m.get('name', 'M'), 'pbrMetallicRoughness': {'baseColorFactor': p.get('baseColorFactor', [.8, .8, .8, 1]),
                                                              'metallicFactor': p.get('metallicFactor', 0), 'roughnessFactor': p.get('roughnessFactor', .6)}}
    if m.get('doubleSided'): o['doubleSided'] = True
    return o


# ---------- to'r ----------
def solid(top, bot, xs, zs, mask=None):
    """Ikki balandlik maydoni (ust, ost) orasidagi yopiq jism. top/bot: (R,C) mm; xs (C), zs (R) — notekis ham bo'lishi mumkin;
    mask: (R-1,C-1) kataklar."""
    R, C = top.shape
    X, Zc = np.meshgrid(xs, zs)
    v = np.concatenate([np.stack([X, top, Zc], -1).reshape(-1, 3), np.stack([X, bot, Zc], -1).reshape(-1, 3)])
    N = R * C; idx = np.arange(N).reshape(R, C)
    if mask is None: mask = np.ones((R - 1, C - 1), bool)
    A, B, Cc, D = idx[:-1, :-1], idx[:-1, 1:], idx[1:, :-1], idx[1:, 1:]
    a, b, c, d = A[mask], B[mask], Cc[mask], D[mask]
    F = [np.stack([a, c, b], 1), np.stack([b, c, d], 1), np.stack([a, b, c], 1) + N, np.stack([b, d, c], 1) + N]
    pad = np.pad(mask, 1)
    e = mask & ~pad[:-2, 1:-1]; a, b = A[e], B[e]; F += [np.stack([a, b, b + N], 1), np.stack([a, b + N, a + N], 1)]          # -z cheti
    e = mask & ~pad[2:, 1:-1]; c, d = Cc[e], D[e]; F += [np.stack([c, d + N, d], 1), np.stack([c, c + N, d + N], 1)]          # +z
    e = mask & ~pad[1:-1, :-2]; a, c = A[e], Cc[e]; F += [np.stack([a, c + N, c], 1), np.stack([a, a + N, c + N], 1)]         # -x
    e = mask & ~pad[1:-1, 2:]; b, d = B[e], D[e]; F += [np.stack([b, d, d + N], 1), np.stack([b, d + N, b + N], 1)]           # +x
    f = np.concatenate(F)
    used = np.unique(f); re = np.full(len(v), -1); re[used] = np.arange(len(used))
    return v[used], re[f]


def axis(n, d):
    return (np.arange(n) - (n - 1) / 2) * d


def rdp_lines(Lines, pos, tol=0.02):
    """Vektor qiymatli RDP: qatorlar (n, m) ichidan chiziqli interpolyatsiya bilan tiklanmaydiganlarini qoldiradi."""
    n = len(Lines); keep = np.zeros(n, bool); keep[0] = keep[-1] = True; st = [(0, n - 1)]
    while st:
        i, j = st.pop()
        if j - i < 2: continue
        t = ((pos[i + 1:j] - pos[i]) / (pos[j] - pos[i]))[:, None]
        dev = np.abs(Lines[i + 1:j] - (Lines[i] * (1 - t) + Lines[j] * t)).max(1)
        k = int(dev.argmax())
        if dev[k] > tol:
            k += i + 1; keep[k] = True; st += [(i, k), (k, j)]
    return np.flatnonzero(keep)


def thin(top, bot, xs, zs, extra=None):
    """Profil (ekstruziya) uchun: ortiqcha qator va ustunlarni olib tashlaydi — shakl aniq saqlanadi."""
    S = [top, bot] + ([extra] if extra is not None else [])
    r = rdp_lines(np.concatenate(S, 1), zs)
    c = rdp_lines(np.concatenate([a.T for a in S], 1), xs)
    return top[np.ix_(r, c)], bot[np.ix_(r, c)], xs[c], zs[r]


def simplify(v, f, n, lossless_only=False):
    """Avval yo'qotishsiz (tekis yuzalar aniq saqlanadi), yetmasa — kvadrik soddalashtirish bilan n yoqqacha."""
    if len(f) <= n and not lossless_only: return v, f
    p, t = fast_simplification.simplify(v, f.astype(np.int32), lossless=True)
    for agg in (() if lossless_only else (4, 7, 9)):
        if len(t) <= n * 1.15: break
        p, t = fast_simplification.simplify(v, f.astype(np.int32), target_count=int(n), agg=agg)
    t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
    return np.asarray(p, np.float64), np.asarray(t, np.int64)


def shade(v, f, crease=CREASE):
    """Burchak normalari: qo'shni yoqlar 40° dan kam farq qilsa silliq, aks holda qirra o'tkir qoladi.
    Juda g'adir-budur yuzada (uchlar soni yoqlardan 1.3 barobar ko'p) burchak 75° ga kengaytiriladi — fayl ixcham bo'ladi."""
    e1 = v[f[:, 1]] - v[f[:, 0]]; e2 = v[f[:, 2]] - v[f[:, 0]]
    fn = np.cross(e1, e2); ar = np.linalg.norm(fn, axis=1); ok = ar > 1e-12
    f, fn, ar = f[ok], fn[ok], ar[ok]; un = fn / ar[:, None]
    cor_v = f.reshape(-1); cor_f = np.repeat(np.arange(len(f)), 3)
    order = np.argsort(cor_v, kind='stable'); sv = cor_v[order]; sf = cor_f[order]
    st = np.flatnonzero(np.r_[True, sv[1:] != sv[:-1], True])
    cn = np.zeros((len(cor_v), 3))
    deg = np.diff(st)
    for dg in np.unique(deg):                      # bir xil darajali uchlar birga (vektorlashgan)
        g = st[:-1][deg == dg]
        F = sf[g[:, None] + np.arange(dg)]         # (n, dg) yoqlar
        U = un[F]; W = fn[F]                       # birlik va maydon-vaznli normallar
        M = np.einsum('nik,njk->nij', U, U) > crease
        S = np.einsum('nij,njk->nik', M.astype(float), W)
        cn[order[g[:, None] + np.arange(dg)]] = S
    cn /= np.maximum(np.linalg.norm(cn, axis=1, keepdims=True), 1e-12)
    key = np.concatenate([cor_v[:, None].astype(np.int64), np.round(cn * 50).astype(np.int64)], 1)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    if crease == CREASE and len(first) > 1.3 * len(f): return shade(v, f, np.cos(np.radians(75)))
    return v[cor_v[first]], cn[first], inv.reshape(-1, 3), cor_v[first]


def sd_rrect(X, Zc, hx, hz, r):
    qx = np.abs(X) - (hx - r); qz = np.abs(Zc) - (hz - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qz, 0)) + np.minimum(np.maximum(qx, qz), 0) - r


def ao_field(T, dx, dz):
    """Soxta soya (ambient occlusion): atrofidan past (botiq) joylar biroz to'qroq — relyef ko'zga aniq ko'rinadi."""
    c1 = ndimage.gaussian_filter(T, (5 / dz, 5 / dx), mode='nearest') - T
    c2 = ndimage.gaussian_filter(T, (20 / dz, 20 / dx), mode='nearest') - T
    return 1 - 0.30 * np.clip(c1 / 4, 0, 1) - 0.22 * np.clip(c2 / 15, 0, 1)


def vcolor(v, T, A, dx, dz):
    """Uchlar rangi (RGBA u8): ustki yuzadagi uchlar uchun AO, qolganlari oq."""
    R, C = T.shape
    cc = v[:, 0] / dx + (C - 1) / 2; rr = v[:, 2] / dz + (R - 1) / 2
    t = ndimage.map_coordinates(T, [rr, cc], order=1, mode='nearest'); a = ndimage.map_coordinates(A, [rr, cc], order=1, mode='nearest')
    g = np.where(np.abs(v[:, 1] - t) < 0.8, a, 1.0)
    col = np.empty((len(v), 4), np.uint8); col[:, :3] = np.round(g * 255)[:, None]; col[:, 3] = 255
    return col


def product_mesh(Z, dx, dz, n, flat):
    R, C = Z.shape; top, bot, xs, zs = Z, np.zeros_like(Z), axis(C, dx), axis(R, dz)
    if flat: top, bot, xs, zs = thin(top, bot, xs, zs)
    T, A = Z, ao_field(Z, dx, dz)
    v, f = solid(top, bot, xs, zs)
    v, f = simplify(v, f, n, lossless_only=flat)
    return v, f, vcolor(v, T, A, dx, dz)


def mold_mesh(Z, dx, dz, n, flat):
    Z = Z[:, ::-1]                                  # qolip — mahsulotning ko'zgudagi aksi
    mx, mz = int(round(BORT / dx)), int(round(BORT / dz))
    Zp = np.pad(Z, ((mz, mz), (mx, mx)))
    R, C = Zp.shape
    top = -Zp; T, A = top, ao_field(top, dx, dz)
    k = (2 * max(1, int(round(DEVOR / dz))) + 1, 2 * max(1, int(round(DEVOR / dx))) + 1)
    bot = -ndimage.grey_dilation(Zp, size=k) - DEVOR
    xs, zs = axis(C, dx), axis(R, dz)
    X, Zc = np.meshgrid(xs, zs); hx, hz = xs[-1], zs[-1]
    sd = sd_rrect(X, Zc, hx, hz, RADIUS)
    bot = np.where(sd > -LAB_W, np.minimum(bot, -LAB_H), bot)
    if flat:
        top, bot, xs, zs = thin(top, bot, xs, zs, np.clip(sd, -2.5, 2.5))
        X, Zc = np.meshgrid(xs, zs)
    sc = sd_rrect((X[:-1, :-1] + X[1:, 1:]) / 2, (Zc[:-1, :-1] + Zc[1:, 1:]) / 2, hx, hz, RADIUS)
    v, f = solid(top, bot, xs, zs, sc < 0)
    v, f = simplify(v, f, n, lossless_only=flat)
    return v, f, vcolor(v, T, A, dx, dz)


def clean_relief(Z, dep):
    """STL dan olingan xarita: chetdagi qolip devori / etak qoldig'ini (chet halqasi ichkaridan keskin farq qilsa)
    olib tashlaydi va asos qalinligini qolip chuqurligiga (dep) keltiradi. Relyefning o'zi o'zgarmaydi."""
    def ring(b):
        return np.r_[Z[b, b:Z.shape[1] - b], Z[-1 - b, b:Z.shape[1] - b], Z[b:Z.shape[0] - b, b], Z[b:Z.shape[0] - b, -1 - b]].mean()
    m = [ring(b) for b in range(16)]; band = 0
    if abs(m[0] - m[3]) > 3:
        band = next((b for b in range(13) if abs(m[b] - m[b + 1]) <= 1.5 and abs(m[b + 1] - m[b + 2]) <= 1.5), 12) + 1
        Z = np.pad(Z[band:-band, band:-band], band, mode='edge')
    if Z.min() < 6: Z = Z + max(dep - Z.max(), 6 - Z.min())
    return Z, band


# ---------- eski model bilan moslash ----------
def old_raster(P, shape):
    R, C = shape
    x = P[:, 0]; z = P[:, 2]
    c = np.clip(((x - x.min()) / (np.ptp(x) + 1e-9) * (C - 1)).round().astype(int), 0, C - 1)
    r = np.clip(((z - z.min()) / (np.ptp(z) + 1e-9) * (R - 1)).round().astype(int), 0, R - 1)
    H = np.full(shape, -1e9); np.maximum.at(H, (r, c), P[:, 1])
    bad = H < -1e8
    if bad.any():
        H = np.where(bad, ndimage.grey_dilation(np.where(bad, -1e9, H), size=5), H); H[H < -1e8] = P[:, 1].min()
    return H


def resize(A, shape):
    return ndimage.zoom(A, (shape[0] / A.shape[0], shape[1] / A.shape[1]), order=1)


def orient(Z, L, W, P, fixed=None):
    """Z ni modelning o'qlariga moslab qaytaradi (x = ustun, z = qator). -> Z', (L', W'), izoh.
    fixed (items.json dagi "orient": [T]I|FX|FZ|FXZ) berilsa — shu ishlatiladi; aks holda mavjud modelga qarab tanlanadi
    (faqat birinchi marta, eski zich to'rli modellar bilan ishonchli)."""
    ox, oz = np.ptp(P[:, 0]) / MM, np.ptp(P[:, 2]) / MM
    same = abs(ox - L) <= abs(ox - W) if abs(L - W) > 2 else True
    if fixed: same = not fixed.startswith('T')
    base = Z if same else Z.T
    cand = {'I': base, 'FX': base[:, ::-1], 'FZ': base[::-1], 'FXZ': base[::-1, ::-1]}
    if fixed: return cand[fixed.lstrip('T')], (L, W) if same else (W, L), fixed
    sh = (48, max(8, int(48 * ox / max(oz, 1)))) if ox >= oz else (max(8, int(48 * oz / max(ox, 1))), 48)
    O = old_raster(P, sh); O = (O - O.mean()) / (O.std() + 1e-9)
    sc = {}
    for k, A in cand.items():
        a = resize(A.astype(float), sh); a = (a - a.mean()) / (a.std() + 1e-9); sc[k] = float((a * O).mean())
    best = max(sc, key=sc.get)
    pick = best if sc[best] - sc['I'] > 0.12 else 'I'
    A = cand[pick]
    return A, (L, W) if same else (W, L), f"{'T' if not same else ''}{pick} " + ' '.join(f'{k}={v:.2f}' for k, v in sc.items())


def build(it, hm_dir, pub, out, n_prod=None, n_mold=None):
    code = it['code']; pid = code.lower(); src = f'{pub}/{pid}'
    d = np.load(f"{hm_dir}/{it['p']}.npz"); Z = d['Z'].astype(float); L, W = float(d['L']), float(d['W'])
    jm, bm = glb_read(f'{src}/mahsulot.glb'); pm = jm['meshes'][0]['primitives'][0]
    P = acc(jm, bm, pm['attributes']['POSITION']).astype(float)
    if code.startswith('FSD'):
        Z, nb = clean_relief(Z, float(str(it.get('dep', '45')).split()[0].replace(',', '.')))
    Zo, (Lo, Wo), note = orient(Z, L, W, P, it.get('orient'))
    R, C = Zo.shape; dx, dz = Lo / (C - 1), Wo / (R - 1)
    while R * C > 420000:                           # juda zich to'r — uzunlik bo'yicha siyraklashtirish
        if dx <= dz: Zo = Zo[:, ::2]
        else: Zo = Zo[::2]
        R, C = Zo.shape; dx, dz = Lo / (C - 1), Wo / (R - 1)
    flat = float(np.ptp(Zo, axis=1).max()) < 0.2 or float(np.ptp(Zo, axis=0).max()) < 0.2
    n_prod = n_prod or (9000 if flat else 26000); n_mold = n_mold or (14000 if flat else 34000)
    os.makedirs(f'{out}/{pid}', exist_ok=True)

    # mahsulot
    v, f, col = product_mesh(Zo, dx, dz, n_prod, flat)
    y0 = float(P[:, 1].min())
    v = v * MM; v[:, 1] += y0
    pv, pn, pf, src_i = shade(v, f); pc = col[src_i]
    mats = [mat_copy(jm['materials'][pm['material']])]
    glb_write(f'{out}/{pid}/mahsulot.glb', [{'name': 'Mahsulot', 'pos': pv, 'nrm': pn, 'col': pc, 'idx': pf, 'mat': 0}],
              [{'name': 'Mahsulot', 'mesh': 0, 'translation': [0, -y0, 0]}], mats)

    # terilgan: eski joylashuv, yangi to'r
    jt, bt = glb_read(f'{src}/terilgan.glb')
    counts = [sum(acc(jt, bt, p['attributes']['POSITION']).shape[0] for p in m['primitives']) for m in jt['meshes']]
    panel = int(np.argmax(counts))
    tm, tmat = [], [mat_copy(m) for m in jt['materials']]
    for i, m in enumerate(jt['meshes']):
        pr = m['primitives'][0]
        if i == panel:
            tm.append({'name': 'Mahsulot', 'pos': pv, 'nrm': pn, 'col': pc, 'idx': pf, 'mat': pr.get('material', 0)})
        else:
            tm.append({'name': m.get('name', 'Devor'), 'pos': acc(jt, bt, pr['attributes']['POSITION']),
                       'nrm': acc(jt, bt, pr['attributes']['NORMAL']) if 'NORMAL' in pr['attributes'] else None,
                       'idx': acc(jt, bt, pr['indices']).astype(np.int64), 'mat': pr.get('material', 0)})
    tn = [{k: n[k] for k in ('name', 'mesh', 'translation', 'rotation', 'scale', 'matrix') if k in n} for n in jt['nodes']]
    glb_write(f'{out}/{pid}/terilgan.glb', tm, tn, tmat)

    # qolip
    jq, _ = glb_read(f'{src}/qolip.glb')
    v, f, col = mold_mesh(Zo, dx, dz, n_mold, flat)
    v = v * MM
    qv, qn, qf, src_i = shade(v, f); qc = col[src_i]
    glb_write(f'{out}/{pid}/qolip.glb', [{'name': 'Qolip', 'pos': qv, 'nrm': qn, 'col': qc, 'idx': qf, 'mat': 0}],
              [{'name': 'Qolip', 'mesh': 0, 'translation': [0, -float(qv[:, 1].min()), 0]}],
              [mat_copy(jq['materials'][jq['meshes'][0]['primitives'][0]['material']])])
    sz = [os.path.getsize(f'{out}/{pid}/{n}.glb') // 1024 for n in ('qolip', 'mahsulot', 'terilgan')]
    print(f"{code:8s} {Lo:.0f}x{Wo:.0f} h{Zo.max():.0f} to'r {R}x{C} | mahsulot {len(pf)} yoq, qolip {len(qf)} yoq | KB {sz} | {note}", flush=True)


if __name__ == '__main__':
    items, hm_dir, pub, out = sys.argv[1:5]; only = set(a.upper() for a in sys.argv[5:])
    for it in json.load(open(items)):
        if only and it['code'].upper() not in only: continue
        if not os.path.isdir(f"{pub}/{it['code'].lower()}"): continue
        build(it, hm_dir, pub, out)
