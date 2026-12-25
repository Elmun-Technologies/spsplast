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
import io, json, os, struct, sys
import numpy as np
from PIL import Image
from scipy import ndimage
import fast_simplification
import mapbox_earcut as earcut

MM = 0.001
BORT, DEVOR, RADIUS, LAB_W, LAB_H = 15.0, 3.0, 12.0, 3.0, 9.0   # qolip: bort, devor qalinligi, burchak, chet labi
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


def glb_write(path, meshes, nodes, mats, images=(), anims=(), variants=()):
    """meshes: [{name,pos,nrm,idx,mat,uv?,col?,vmats?}]; nodes: glTF tugunlari; mats: glTF materiallar.
    images: bytes (JPEG, GLB ichiga) yoki str (umumiy tashqi fayl URI) — i-rasm = i-tekstura.
    anims: [{name, channels:[(tugun, 'translation'|'rotation'|'scale', vaqtlar, qiymatlar)]}].
    variants: nomlar (KHR_materials_variants); mesh['vmats'] = har variant uchun material raqami."""
    views, accs, blob = [], [], bytearray()

    def raw_view(raw, target=None):
        while len(blob) % 4: blob.append(0)
        v = {'buffer': 0, 'byteOffset': len(blob), 'byteLength': len(raw)}
        if target: v['target'] = target
        views.append(v); blob.extend(raw); return len(views) - 1

    def add(arr, target, typ, ct, mm=False):
        a = {'bufferView': raw_view(arr.tobytes(), target), 'componentType': ct, 'count': len(arr), 'type': typ}
        if mm:
            q = arr.reshape(len(arr), -1); a['min'] = [float(x) for x in q.min(0)]; a['max'] = [float(x) for x in q.max(0)]
        accs.append(a); return len(accs) - 1

    gm, ext = [], set()
    for m in meshes:
        att = {'POSITION': add(m['pos'].astype('<f4'), 34962, 'VEC3', 5126, True)}
        if m.get('nrm') is not None: att['NORMAL'] = add(m['nrm'].astype('<f4'), 34962, 'VEC3', 5126)
        if m.get('uv') is not None: att['TEXCOORD_0'] = add(m['uv'].astype('<f4'), 34962, 'VEC2', 5126)
        if m.get('col') is not None:
            att['COLOR_0'] = add(m['col'], 34962, 'VEC4', 5121); accs[-1]['normalized'] = True
        idx = m['idx'].reshape(-1)
        ii = add(idx.astype('<u2'), 34963, 'SCALAR', 5123) if len(m['pos']) < 65536 else add(idx.astype('<u4'), 34963, 'SCALAR', 5125)
        pr = {'attributes': att, 'indices': ii, 'material': m['mat']}
        if m.get('vmats'):
            ext.add('KHR_materials_variants')
            pr['extensions'] = {'KHR_materials_variants': {'mappings': [{'material': k, 'variants': [n]} for n, k in enumerate(m['vmats'])]}}
        gm.append({'name': m['name'], 'primitives': [pr]})
    j = {'asset': {'version': '2.0', 'generator': 'SPS gen3d_fasad'}, 'scene': 0, 'scenes': [{'nodes': list(range(len(nodes)))}],
         'nodes': nodes, 'meshes': gm, 'materials': mats}
    if images:
        j['images'] = [{'uri': im} if isinstance(im, str) else {'bufferView': raw_view(im), 'mimeType': 'image/jpeg'} for im in images]
        j['samplers'] = [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 10497, 'wrapT': 10497}]
        j['textures'] = [{'source': n, 'sampler': 0} for n in range(len(images))]
    if anims:
        j['animations'] = []
        for a in anims:
            sm, ch = [], []
            for node, path_, t, v in a['channels']:
                v = np.asarray(v, '<f4')
                sm.append({'input': add(np.asarray(t, '<f4'), None, 'SCALAR', 5126, True), 'output': add(v, None, 'VEC4' if v.shape[1] == 4 else 'VEC3', 5126), 'interpolation': 'LINEAR'})
                ch.append({'sampler': len(sm) - 1, 'target': {'node': node, 'path': path_}})
            j['animations'].append({'name': a['name'], 'samplers': sm, 'channels': ch})
    if variants: j['extensions'] = {'KHR_materials_variants': {'variants': [{'name': n} for n in variants]}}
    if ext: j['extensionsUsed'] = sorted(ext)
    while len(blob) % 4: blob.append(0)
    j.update({'accessors': accs, 'bufferViews': views, 'buffers': [{'byteLength': len(blob)}]})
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


def ao_tex(A, dx, dz):
    """AO maydoni → JPEG tekstura (uchlar rangi emas: katta uchburchaklarda rang yelpig'ichdek yoyilib, soxta soya berardi).
    Birinchi 8 qator — sof oq: pastga qaragan yuzalar shu joyni oladi."""
    k = max(1, int(np.ceil(1.0 / min(dx, dz)))) if min(dx, dz) < 1 else 1
    a = A[::k, ::k]; m = max(a.shape)
    im = Image.fromarray(np.round(np.clip(a, 0, 1) * 255).astype(np.uint8))
    s = min(1.0, 1024 / m)
    im = im.resize((max(8, round(a.shape[1] * s)), max(8, round(a.shape[0] * s))), Image.LANCZOS)
    w, h = im.size; cv = Image.new('L', (w, h + 8), 255); cv.paste(im, (0, 8))
    b = io.BytesIO(); cv.save(b, 'JPEG', quality=88); return b.getvalue(), h


def ao_uv(pos_mm, nrm, L, W, h):
    u = np.clip(pos_mm[:, 0] / L + .5, 0, 1); v = np.clip(pos_mm[:, 2] / W + .5, 0, 1)
    v = (8.5 + v * (h - 1)) / (h + 8)
    down = nrm[:, 1] < -.3
    return np.stack([np.where(down, .5, u), np.where(down, 3 / (h + 8), v)], 1)


def product_mesh(Z, dx, dz, n, flat):
    R, C = Z.shape; top, bot, xs, zs = Z, np.zeros_like(Z), axis(C, dx), axis(R, dz)
    if flat: top, bot, xs, zs = thin(top, bot, xs, zs)
    T, A = Z, ao_field(Z, dx, dz)
    v, f = solid(top, bot, xs, zs)
    v, f = simplify(v, f, n, lossless_only=flat)
    return v, f, A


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
    # burchak: katak zinapoyasi emas, haqiqiy yoy — chetdagi uchlar yumaloq konturga suriladi
    d = sd_rrect(v[:, 0], v[:, 2], hx, hz, RADIUS); e = 1e-3; b = d > -1.5 * max(dx, dz)
    cor = b & (np.abs(v[:, 0]) > hx - RADIUS) & (np.abs(v[:, 2]) > hz - RADIUS)
    gx = (sd_rrect(v[:, 0] + e, v[:, 2], hx, hz, RADIUS) - d) / e; gz = (sd_rrect(v[:, 0], v[:, 2] + e, hx, hz, RADIUS) - d) / e
    v[cor, 0] -= (d * gx)[cor]; v[cor, 2] -= (d * gz)[cor]
    return v, f, A


def clean_relief(Z, dep, kes=False):
    """STL dan olingan xarita: chetdagi qolip devori / etak qoldig'ini (chet halqasi ichkaridan keskin farq qilsa)
    olib tashlaydi va asos qalinligini qolip chuqurligiga (dep) keltiradi. Relyefning o'zi o'zgarmaydi."""
    def ring(b):
        return np.r_[Z[b, b:Z.shape[1] - b], Z[-1 - b, b:Z.shape[1] - b], Z[b:Z.shape[0] - b, b], Z[b:Z.shape[0] - b, -1 - b]].mean()
    m = [ring(b) for b in range(16)]; band = 0
    if abs(m[0] - m[3]) > 3:
        band = next((b for b in range(13) if abs(m[b] - m[b + 1]) <= 1.5 and abs(m[b + 1] - m[b + 2]) <= 1.5), 12) + 1
        Z = Z[band:-band, band:-band]
        if not kes: Z = np.pad(Z, band, mode='edge')      # kes: qiya yuzali naqshda takrorlangan chet soxta hoshiya berardi — kesib tashlanadi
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


def togri(Z, it):
    """items.json: inv — STL qolipdan olingan (relyef teskari), rot — 90° lar soni, flip — ko'zgu, choklar=[ustun, qator] — plitka
    choklari to'r qadamidan tor bo'lib uzilib qolgan. 2026-12-25: egasining studiya renderi bilan solishtirib aniqlangan (README)."""
    if it.get('inv'): Z = Z.max() + Z.min() - Z
    if it.get('rot'): Z = np.rot90(Z, it['rot'])
    if it.get('flip'): Z = Z[:, ::-1]
    if it.get('choklar'):
        nc, nr = it['choklar']; B = ndimage.median_filter(Z, 9, mode='nearest'); Z = Z.copy(); R, C = Z.shape
        for k in range(1, nc): c = round(k * (C - 1) / nc); Z[:, c - 1:c + 2] = B[:, c - 1:c + 2] - np.array([1.2, 4, 1.2])
        for k in range(1, nr): q = round(k * (R - 1) / nr); Z[q - 1:q + 2] = np.minimum(Z[q - 1:q + 2], B[q - 1:q + 2] - np.array([[1.2], [4], [1.2]]))
    return np.ascontiguousarray(Z)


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


# ---------- detallar: asos (penoplast / bazalt), osma plankalar, quyish animatsiyasi ----------
KREM = [0.74, 0.61, 0.39, 1]            # quyma (travertin) — egasining studiya renderlaridagi krem, chiziqli rang
ASOS = 25.0                              # termopanel orqasidagi asos qatlami, mm (renderdagi nisbat; o'lcham sifatida yozilmaydi)
TEX = '../assets/'                       # umumiy fakturalar: scripts/3d/fasad/asos.py


def box(x0, x1, y0, y1, z0, z1, tile=200.0):
    """Quti (mm) + har yog'iga uv (tile mm = 1 takror)."""
    P, N, U, F = [], [], [], []
    for ax in range(3):
        for sg in (-1, 1):
            lo, hi = np.array([x0, y0, z0], float), np.array([x1, y1, z1], float)
            a, b = [(1, 2), (2, 0), (0, 1)][ax]; n = np.zeros(3); n[ax] = sg; k = len(P) * 4
            q = []
            for s_, t_ in ((0, 0), (1, 0), (1, 1), (0, 1)):
                c = lo.copy(); c[ax] = hi[ax] if sg > 0 else lo[ax]; c[a] = hi[a] if s_ else lo[a]; c[b] = hi[b] if t_ else lo[b]; q.append(c)
            q = np.array(q); P.append(q); N.append(np.tile(n, (4, 1))); U.append(q[:, [2, 1] if ax == 0 else [0, 2] if ax == 1 else [0, 1]] / tile)
            F.append(np.array([[0, 1, 2], [0, 2, 3]] if sg > 0 else [[0, 2, 1], [0, 3, 2]]) + k)
    return np.concatenate(P), np.concatenate(N), np.concatenate(U), np.concatenate(F)


def planka(h_out, h_in):
    """Osma planka (temir, teshikli, to'lqinsimon cheti): xy tekislikda, y — yuqoriga; qalinligi 1,6 mm."""
    pitch, w = 18.0, 13.0; y = np.arange(-h_in, h_out + .01, 1.5)
    e = w + 3.2 * np.cos((y - h_out) / pitch * 2 * np.pi)
    ring = [np.concatenate([np.stack([e, y], 1), np.stack([-e, y], 1)[::-1]])]
    t = np.arange(14) / 14 * 2 * np.pi; k = 0; c = h_out - pitch / 2
    while c > -h_in + 8:
        ox = 4.5 if k % 2 else -4.5; ring.append(np.stack([ox + 3.4 * np.cos(-t), c + 4.4 * np.sin(-t)], 1)); c -= pitch / 1.5; k += 1
    V2 = np.concatenate(ring); ends = np.cumsum([len(r) for r in ring]).astype(np.uint32)
    T = earcut.triangulate_float64(V2, ends).reshape(-1, 3).astype(np.int64)
    a, b, c_ = V2[T[:, 0]], V2[T[:, 1]], V2[T[:, 2]]
    neg = (b[:, 0] - a[:, 0]) * (c_[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c_[:, 0] - a[:, 0]) < 0; T[neg] = T[neg][:, ::-1]
    n = len(V2); th = .8
    v = np.concatenate([np.c_[V2, np.full(n, th)], np.c_[V2, np.full(n, -th)]]); F = [T, T[:, ::-1] + n]; s0 = 0
    for r in ring:
        i = np.arange(len(r)) + s0; q = np.roll(i, -1); F += [np.stack([i, i + n, q], 1), np.stack([q, i + n, q + n], 1)]; s0 += len(r)
    return v, np.concatenate(F)


def plankalar(edge, d_out, Lx, Wz):
    """Mahsulot o'qlarida (yuzasi +y, tepasi -z, orqa tekisligi y=0): tepa chetidan chiqqan plankalar."""
    n = 3 if Lx >= 900 else 2 if Lx >= 280 else 1
    xs = [0.0] if n == 1 else np.linspace(-1, 1, n) * Lx * (.36 if n == 3 else .30)
    v, f = planka(d_out, min(30, Wz * .3)); V, F = [], []
    for k, x in enumerate(xs):
        q = np.stack([v[:, 0] + x, edge + v[:, 2], -Wz / 2 - v[:, 1]], 1); V.append(q); F.append(f + k * len(v))
    return np.concatenate(V), np.concatenate(F)


def quat_slerp(a, b, t):
    a, b = np.array(a, float), np.array(b, float); d = a @ b
    if d < 0: b, d = -b, -d
    th = np.arccos(min(1, d))
    return a if th < 1e-6 else (np.sin((1 - t) * th) * a + np.sin(t * th) * b) / np.sin(th)


def quyish(Z, dx, dz, W, ground):
    """«quyish» animatsiyasi (metr): bo'sh qolip → suyuq beton to'ladi → qotadi → quyma ko'tariladi → qolip orqasida tik turadi.
    Beton — birlik tekislik, har sathda bo'shliqning shu sathdagi kesimiga kengayadi (qolip devoridan tashqariga chiqmaydi)."""
    s = lambda a, b, t: float(np.clip((t - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((t - a) / (b - a), 0, 1)))
    zmax = float(Z.max()); R, C = Z.shape; M = Z[:, ::-1]
    lean = np.radians(80); q0 = (0, 0, 1, 0); q1 = (np.sin(lean / 2), 0, 0, np.cos(lean / 2))
    up = W * .62 + 40; back = -(W + 2 * BORT) / 2 - 45 - zmax - W / 2 * np.cos(lean); stand = ground + W / 2 * np.sin(lean)
    FULL = 2.5; T = np.r_[np.arange(0, 6.61, .1), FULL + .001]; T.sort()
    bt, bs, tr, ro, sc = [], [], [], [], []
    for t in T:
        k = float(np.clip((t - .6) / (FULL - .6), 0, 1)); y = -zmax + k * (zmax - .4)
        rr, cc = np.where(M >= min(-y, zmax - .05) - 1e-6); c0, c1, r0, r1 = cc.min(), cc.max(), rr.min(), rr.max()
        bt.append([((c0 + c1) / 2 - (C - 1) / 2) * dx * MM, y * MM, ((r0 + r1) / 2 - (R - 1) / 2) * dz * MM])
        bs.append([(c1 - c0) * dx * MM, 1, (r1 - r0) * dz * MM] if .6 < t <= FULL else [.0005] * 3)
        a, b, c = s(3.1, 4.3, t), s(4.0, 5.6, t), s(5.5, 6.4, t)
        tr.append([0, ((a * up - .4) * (1 - c) + stand * c) * MM, back * b * MM]); ro.append(quat_slerp(q0, q1, b)); sc.append([1] * 3 if t > FULL else [.0005] * 3)
    return T, np.array(bt), np.array(bs), np.array(tr), np.array(ro), np.array(sc)


PLASTIK = {'name': 'Plastik', 'doubleSided': True, 'pbrMetallicRoughness': {'baseColorFactor': [0.84, 0.84, 0.82, 1], 'metallicFactor': 0, 'roughnessFactor': .28, 'baseColorTexture': {'index': 0}}}
QUYMA = {'name': 'Quyma', 'doubleSided': True, 'pbrMetallicRoughness': {'baseColorFactor': KREM, 'metallicFactor': 0, 'roughnessFactor': .72, 'baseColorTexture': {'index': 0}}}
BETON = {'name': 'Beton', 'pbrMetallicRoughness': {'baseColorFactor': [0.50, 0.42, 0.28, 1], 'metallicFactor': 0, 'roughnessFactor': .30}}
TEMIR = {'name': 'Temir', 'doubleSided': True, 'pbrMetallicRoughness': {'baseColorFactor': [.74, .76, .78, 1], 'metallicFactor': .75, 'roughnessFactor': .38}}


def faktura(nom, rang, n):
    return {'name': nom, 'pbrMetallicRoughness': {'baseColorFactor': rang, 'metallicFactor': 0, 'roughnessFactor': .95, 'baseColorTexture': {'index': n}},
            'normalTexture': {'index': n + 1}}


def build(it, hm_dir, pub, out, n_prod=None, n_mold=None):
    code = it['code']; pid = code.lower(); src = f'{pub}/{pid}'
    d = np.load(f"{hm_dir}/{it['p']}.npz"); Z = d['Z'].astype(float); L, W = float(d['L']), float(d['W'])
    jm, bm = glb_read(f'{src}/mahsulot.glb'); pm = jm['meshes'][0]['primitives'][0]
    P = acc(jm, bm, pm['attributes']['POSITION']).astype(float)
    if code.startswith('FSD'):
        Z, nb = clean_relief(Z, float(str(it.get('dep', '45')).split()[0].replace(',', '.')), bool(it.get('kes')))
        if code not in ('FSD-008', 'FSD-016'): Z = ndimage.gaussian_filter(ndimage.median_filter(Z, 3, mode='nearest'), .7, mode='nearest')   # STL → to'r zinapoyasi
    Z = togri(Z, it)
    L0 = L; L, W = float(it.get('L', L)), float(it.get('W', W))
    Zo, (Lo, Wo), note = orient(Z, L, W, P, it.get('orient'))
    R, C = Zo.shape; dx, dz = Lo / (C - 1), Wo / (R - 1)
    while R * C > 420000:                           # juda zich to'r — uzunlik bo'yicha siyraklashtirish
        if dx <= dz: Zo = Zo[:, ::2]
        else: Zo = Zo[::2]
        R, C = Zo.shape; dx, dz = Lo / (C - 1), Wo / (R - 1)
    flat = float(np.ptp(Zo, axis=1).max()) < 0.2 or float(np.ptp(Zo, axis=0).max()) < 0.2
    if not flat:                                    # to'g'ri burchakli relyef (termopanel, sokol): siyrak to'r ham aniq — soddalashtirishsiz, qirralar toza
        a, _, xs, zs = thin(Zo, Zo, axis(C, dx), axis(R, dz)); flat = a.size < 14000
    n_prod = n_prod or (9000 if flat else 24000); n_mold = n_mold or (14000 if flat else 19000 if R * C > 124000 or R == C else 30000)
    os.makedirs(f'{out}/{pid}', exist_ok=True)

    Zp, Lp = (Zo[:, :C // 2], Lo / 2) if it.get('juft') else (Zo, Lo)     # juft qolip: bitta quyishda ikki dona
    # mahsulot: mesh 0 — quymaning o'zi (eski o'qlarda: yuzasi +y, tepasi -z — konstruktor ham shuni o'qiydi), keyin asos va plankalar
    v, f, A = product_mesh(Zp, dx, dz, n_prod, flat)
    y0 = float(P[:, 1].min())
    pv, pn, pf, _ = shade(v * MM, f); img, h = ao_tex(A, dx, dz); puv = ao_uv(pv / MM, pn, Lp, Wo, h)
    pv = pv + [0, y0, 0]
    termo = code.startswith('TP')
    if termo: bb = box(-Lp / 2 + .5, Lp / 2 - .5, -ASOS, -.2, -Wo / 2 + .5, Wo / 2 - .5)
    else:
        m = min(12, .12 * min(Lp, Wo)); bb = box(-Lp / 2 + m, Lp / 2 - m, -1.2, 2, -Wo / 2 + m, Wo / 2 - m)
    hv, hf = plankalar(1.2 if termo else 6.0, 95 if min(Lp, Wo) > 160 else 70, Lp, Wo)
    hp, hn, hi, _ = shade(hv * MM, hf)
    off = np.array([0, y0, 0])
    ims = [img, TEX + 'asos-penoplast.jpg', TEX + 'asos-penoplast-n.jpg'] + ([TEX + 'asos-bazalt.jpg', TEX + 'asos-bazalt-n.jpg'] if termo else [])
    mats = [QUYMA, TEMIR, faktura('Penoplast', [1, 1, 1, 1], 1)] + ([faktura('Bazalt', [1, 1, 1, 1], 3)] if termo else [])
    asos = {'name': 'Asos', 'pos': bb[0] * MM + off, 'nrm': bb[1], 'uv': bb[2], 'idx': bb[3], 'mat': 2}
    if termo: asos['vmats'] = [2, 3]
    tik = {'translation': [0, Wo / 2 * MM, -y0], 'rotation': [0.7071068, 0, 0, 0.7071068]}   # tik: tepasi yuqoriga, yuzasi oldinga
    glb_write(f'{out}/{pid}/mahsulot.glb',
              [{'name': 'Mahsulot', 'pos': pv, 'nrm': pn, 'uv': puv, 'idx': pf, 'mat': 0}, asos, {'name': 'Plankalar', 'pos': hp + off, 'nrm': hn, 'idx': hi, 'mat': 1}],
              [dict(name='Mahsulot', mesh=0, **tik), dict(name='Asos', mesh=1, **tik), dict(name='Plankalar', mesh=2, **tik)],
              mats, ims, variants=['penoplast', 'bazalt'] if termo else ())

    # terilgan: eski joylashuv, yangi to'r
    jt, bt = glb_read(f'{src}/terilgan.glb')
    counts = [sum(acc(jt, bt, p['attributes']['POSITION']).shape[0] for p in m['primitives']) for m in jt['meshes']]
    panel = next((i for i, m in enumerate(jt['meshes']) if m.get('name') == 'Mahsulot'), int(np.argmax(counts)))
    nw = next(k for k, m in enumerate(jt['meshes']) if k != panel)
    tn = [{k: n[k] for k in ('name', 'mesh', 'translation', 'rotation', 'scale', 'matrix') if k in n} for n in jt['nodes'] if n.get('mesh') in (panel, nw)]
    # panel oralig'i shu o'lchamga (fasad paneli yonma-yon, chok 3 mm); asl qadamdan katta bo'lsa — siqiladi
    y_1 = tn[[n['mesh'] for n in tn].index(panel)]['translation'][1]
    px = sorted({round(n['translation'][0], 4) for n in tn if n['mesh'] == panel and abs(n['translation'][1] - y_1) < .01})   # bitta qatordagi qadam
    if len(px) > 1 and (it.get('juft') or it.get('L')):
        k = (Lp + 3) * MM / (px[1] - px[0])
        for n in tn:
            if n['mesh'] == panel: n['translation'][0] *= k
    pz = min(n['translation'][2] for n in tn if n['mesh'] == panel) + y0            # panel orqa tekisligi (dunyo z)
    xs_ = [n['translation'][0] for n in tn if n['mesh'] == panel]; ys_ = [n['translation'][1] for n in tn if n['mesh'] == panel]
    m_ = max(.12, .22 * min(Lp, Wo) * MM); x0_, x1_ = min(xs_) - Lp * MM / 2 - m_, max(xs_) + Lp * MM / 2 + m_
    yb_ = min(ys_) - Wo * MM / 2; y0_, y1_ = (0 if yb_ > -.01 else yb_), max(ys_) + Wo * MM / 2 + m_
    zb = pz - (ASOS + 4 if termo else 4) * MM
    dv = box(x0_ * 1000, x1_ * 1000, y0_ * 1000, y1_ * 1000, zb * 1000 - 90, zb * 1000, 1000.0)
    tmat = [QUYMA, faktura('Penoplast', [1, 1, 1, 1], 1), faktura('Gisht', [1, 1, 1, 1], 3)]
    tm = [{'name': 'Mahsulot', 'pos': pv, 'nrm': pn, 'uv': puv, 'idx': pf, 'mat': 0},
          {'name': 'Devor', 'pos': dv[0] * MM, 'nrm': dv[1], 'uv': dv[2] * [1, -1], 'idx': dv[3], 'mat': 2},
          {'name': 'Asos', 'pos': bb[0] * MM + off, 'nrm': bb[1], 'uv': bb[2], 'idx': bb[3], 'mat': 1}]
    pn_ = [dict(n, mesh=0) for n in tn if n['mesh'] == panel]
    nodes = pn_ + ([dict(n, name=n.get('name', 't') + '_asos', mesh=2) for n in pn_] if termo else []) + [{'name': 'Devor', 'mesh': 1}]
    if not termo: tm = tm[:2]
    glb_write(f'{out}/{pid}/terilgan.glb', tm, nodes, tmat, [img, TEX + 'asos-penoplast.jpg', TEX + 'asos-penoplast-n.jpg', TEX + 'devor-gisht.jpg', TEX + 'devor-gisht-n.jpg'])

    # qolip + ichiga quyiladigan mahsulot (animatsiya «quyish»); uzun tomoni doim x o'qida
    Zq = Zo if Lo >= Wo else np.rot90(Zo, 1); (Lq, Wq), (qx, qz) = ((Lo, Wo), (dx, dz)) if Lo >= Wo else ((Wo, Lo), (dz, dx))
    v, f, Aq = mold_mesh(Zq, qx, qz, n_mold, flat)
    qv, qn, qf, _ = shade(v * MM, f); qimg, qh = ao_tex(Aq, qx, qz)
    quv = ao_uv(qv / MM, qn, Lq + 2 * round(BORT / qx) * qx, Wq + 2 * round(BORT / qz) * qz, qh)
    qy = -float(qv[:, 1].min())
    v, f, Ac = product_mesh(Zq, qx, qz, min(n_prod, 14000), flat); cv, cn, cf, _ = shade(v * MM, f); cimg, ch = ao_tex(Ac, qx, qz)
    cuv = ao_uv(cv / MM, cn, Lq, Wq, ch)
    t, bt, bs, tr, ro, sc = quyish(Zq, qx, qz, Wq, float(qv[:, 1].min()) / MM); tr[:, 1] += qy; bt[:, 1] += qy
    quy = dict(QUYMA, pbrMetallicRoughness=dict(QUYMA['pbrMetallicRoughness'], baseColorTexture={'index': 1}))
    sq = np.array([[-.5, 0, -.5], [-.5, 0, .5], [.5, 0, .5], [.5, 0, -.5]])
    glb_write(f'{out}/{pid}/qolip.glb',
              [{'name': 'Qolip', 'pos': qv, 'nrm': qn, 'uv': quv, 'idx': qf, 'mat': 0}, {'name': 'Quyma', 'pos': cv, 'nrm': cn, 'uv': cuv, 'idx': cf, 'mat': 1},
               {'name': 'Beton', 'pos': sq, 'nrm': np.tile([0., 1, 0], (4, 1)), 'idx': np.array([[0, 1, 2], [0, 2, 3]]), 'mat': 2}],
              [{'name': 'Qolip', 'mesh': 0, 'translation': [0, qy, 0]},
               {'name': 'Quyma', 'mesh': 1, 'translation': tr[0].tolist(), 'rotation': ro[0].tolist(), 'scale': sc[0].tolist()},
               {'name': 'Beton', 'mesh': 2, 'translation': bt[0].tolist(), 'scale': bs[0].tolist()}],
              [PLASTIK, quy, BETON], [qimg, cimg],
              [{'name': 'quyish', 'channels': [(1, 'translation', t, tr), (1, 'rotation', t, ro), (1, 'scale', t, sc), (2, 'translation', t, bt), (2, 'scale', t, bs)]}])
    sz = [os.path.getsize(f'{out}/{pid}/{n}.glb') // 1024 for n in ('qolip', 'mahsulot', 'terilgan')]
    print(f"{code:8s} {Lo:.0f}x{Wo:.0f} h{Zo.max():.0f} to'r {R}x{C} | mahsulot {len(pf)} yoq, qolip {len(qf)} yoq | KB {sz} | {note}", flush=True)


if __name__ == '__main__':
    items, hm_dir, pub, out = sys.argv[1:5]; only = set(a.upper() for a in sys.argv[5:])
    all_ = json.load(open(items))
    ts = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../src/components/model2027/detal3d.generated.ts')
    if not only:
        with open(ts, 'w') as f:
            f.write("// GENERATED — scripts/3d/fasad/gen3d_fasad.py. Detalli 3D: quyish animatsiyasi, asos (penoplast / bazalt), osma plankalar.\n")
            f.write('export const DETAL3D: readonly string[] = ' + json.dumps(sorted(i['code'].lower() for i in all_)) + ';\n')
    for it in all_:
        if only and it['code'].upper() not in only: continue
        if not os.path.isdir(f"{pub}/{it['code'].lower()}"): continue
        build(it, hm_dir, pub, out)
