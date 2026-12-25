#!/usr/bin/env python3
"""Fasad konstruktori ("Fasadni o'zingiz tering") uchun yengil detallar.

Kirish: public/3d/<id>/mahsulot.glb (aniq xaritadan yasalgan mahsulot, scripts/3d/fasad) va shu faylda modellangan
6 ta qo'shimcha qolip (bosma katalogning 17, 18, 19, 49, 76, 77-betlari — 3D paketi yo'q, suratga qarab).
Chiqish: public/3d/fasad-lego/<id>.glb (shakl) + <id>-n.webp (relyef normallari, 1 mm/px) + <id>-c.webp (botiq joy soyasi).
Profil (uzunasiga bir xil kesim) — aniq ekstruziya, xaritasiz. Ramkali/ariqchali pilyastra ikki detal: tepa (`-t`) va tana.

  python3 scripts/3d/fasad-lego/gen.py [id ...]        # numpy scipy pillow fast-simplification
"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../..')
sys.path.insert(0, os.path.join(HERE, '../fasad'))
from gen3d_fasad import glb_read, acc, glb_write, solid, simplify, shade, thin, axis, ao_field, rdp_lines  # noqa: E402

OUT = os.path.join(ROOT, 'public/3d/fasad-lego'); PUB = os.path.join(ROOT, 'public/3d')
PIECES = json.load(open(os.path.join(HERE, 'pieces.json')))
FRAMED = {'pl-009', 'pl-010', 'pl-011', 'pl-012', 'pl-013', 'pl-015'}
PROFIL = {'cornice', 'trim', 'lintel'}          # har doim ekstruziya (eski paketdagi mayda tebranish olinadi), RELYEF — bundan mustasno
RELYEF = {'krn-011', 'tishli-karniz', 'pl-009'}
LONG = {'pilaster', 'capital', 'cornice', 'trim', 'lintel'}
MAT = [{'name': 'M', 'pbrMetallicRoughness': {'baseColorFactor': [1, 1, 1, 1], 'metallicFactor': 0, 'roughnessFactor': .85}}]


def raster(id, gw, gh):
    """GLB ustki yuzasi -> balandlik xaritasi (mm, 1 mm/px): qatorlar = z (yuqoridan pastga), ustunlar = x."""
    j, bn = glb_read(f'{PUB}/{id}/mahsulot.glb'); V = []; F = []; n = 0
    for m in j['meshes'][:1]:  # 0 — quymaning o'zi; asos va plankalar kerak emas
        for p in m['primitives']:
            v = acc(j, bn, p['attributes']['POSITION']).astype(float); f = acc(j, bn, p['indices']).reshape(-1, 3).astype(int)
            V.append(v); F.append(f + n); n += len(v)
    v = np.concatenate(V) * 1000; f = np.concatenate(F)
    lo, hi = v.min(0), v.max(0); C, R = int(gw) + 1, int(gh) + 1
    x = (v[:, 0] - lo[0]) / (hi[0] - lo[0]) * (C - 1); z = (v[:, 2] - lo[2]) / (hi[2] - lo[2]) * (R - 1); y = v[:, 1] - lo[1]
    H = np.zeros((R, C))
    for a, b, c in f:
        x0, x1, x2 = x[a], x[b], x[c]; z0, z1, z2 = z[a], z[b], z[c]
        den = (z1 - z2) * (x0 - x2) + (x2 - x1) * (z0 - z2)
        if abs(den) < 1e-9: continue
        ca, cb = int(np.ceil(min(x0, x1, x2) - 1e-6)), int(np.floor(max(x0, x1, x2) + 1e-6))
        ra, rb = int(np.ceil(min(z0, z1, z2) - 1e-6)), int(np.floor(max(z0, z1, z2) + 1e-6))
        if ca > cb or ra > rb: continue
        X, Z = np.meshgrid(np.arange(ca, cb + 1), np.arange(ra, rb + 1))
        l0 = ((z1 - z2) * (X - x2) + (x2 - x1) * (Z - z2)) / den; l1 = ((z2 - z0) * (X - x2) + (x0 - x2) * (Z - z2)) / den; l2 = 1 - l0 - l1
        ok = (l0 > -1e-6) & (l1 > -1e-6) & (l2 > -1e-6)
        S = H[ra:rb + 1, ca:cb + 1]; np.maximum(S, np.where(ok, l0 * y[a] + l1 * y[b] + l2 * y[c], 0), out=S)
    return H


# ---------- 3D paketi yo'q qoliplar (katalogdagi surat va chizmaga qarab) ----------
def pores(R, C, n, rmin, rmax, dep, seed, box):
    rng = np.random.default_rng(seed); H = np.zeros((R, C)); Z, X = np.mgrid[:R, :C]; x0, z0, x1, z1 = box
    for _ in range(n):
        r = rmin + (rmax - rmin) * rng.random() ** 3; cx, cz = rng.uniform(x0 + r, x1 - r), rng.uniform(z0 + r, z1 - r); e = rng.uniform(.6, 1); t = rng.uniform(0, 3.14)
        u = (X - cx) * np.cos(t) + (Z - cz) * np.sin(t); w = -(X - cx) * np.sin(t) + (Z - cz) * np.cos(t)
        q = np.hypot(u / r, w / (r * e)) + ndimage.gaussian_filter(rng.random((R, C)), 2) * .8 - .4 if r > 4 else np.hypot(u / r, w / (r * e))
        H = np.minimum(H, -dep * min(1, r / 4) * np.clip(1.25 - q, 0, .6) / .6)
    return H


def edge(R, C): Z, X = np.mgrid[:R, :C]; return np.minimum(np.minimum(X, C - 1 - X), np.minimum(Z, R - 1 - Z)).astype(float)
def ramp(d, a, w): return np.clip((d - a) / w, 0, 1)


def frame(R, C, x0, z0, x1, z1, steps, w, h):
    """Ichma-ich pog'onali ramka: tashqaridan ichkariga har pog'ona h mm ko'tariladi."""
    Z, X = np.mgrid[:R, :C]; d = np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Z - z0, z1 - Z)).astype(float)
    return sum(ramp(d, k * w, 1.5) for k in range(steps)) * h


def extra(id, gw, gh, d):
    R, C = int(gh) + 1, int(gw) + 1; e = edge(R, C)
    if id == 'govak-ramkali':
        return d - 9 + ramp(e, 0, 2) * 1 + ramp(e, 24, 5) * 8 + pores(R, C, 130, 1, 6.5, 4, 5, (36, 36, C - 36, R - 36))
    if id == 'govak-tarqoq':
        return d - 3 + ramp(e, 0, 3) * 3 + pores(R, C, 190, 1, 8, 5, 9, (8, 8, C - 8, R - 8))
    if id == 'donador-tokchali':
        Z = np.mgrid[:R, :C][0]; body = ramp(Z.astype(float), 36, 5); g = ndimage.gaussian_filter(np.random.default_rng(3).normal(size=(R, C)), 1.5); g = g / g.std()
        return d - 9 + ramp(e, 0, 3) * 1 + body * (8 + np.clip(g, -2.4, .3) * 1.1 * ramp(e, 3, 4))
    if id == 'tishli-karniz':
        # kesim (yuqoridan pastga, mm): peshtoq, botiq yoy, tekis maydon + 17 o'yiq, yumaloq valik, tokcha
        z = np.arange(R) / (R - 1) * 160
        p = np.interp(z, [0, 21, 25, 32, 41, 46, 47, 122, 123, 126, 128, 132, 136, 138, 160], [57, 57, 46, 36, 30, 28, 27, 27, 32, 33, 42, 46, 42, 32, 32]) * d / 57
        H = np.repeat(p[:, None], C, 1); a, b = int(R * 52 / 160), int(R * 112 / 160); pitch = C / 17
        for k in range(17): H[a:b, int((k + .27) * pitch):int((k + .73) * pitch)] -= 16 * d / 57
        return H
    if id in ('sokol-bir', 'sokol-ikki'):
        H = np.full((R, C), float(d - 12)); m = 22; top = 40 if id == 'sokol-ikki' else 22; y = int(R * .27); s = 4
        boxes = [(m, y + 12, C - 1 - m, R - 1 - m)]
        boxes += [(m, top, C - 1 - m, y - 10)] if id == 'sokol-bir' else [(m, top, C // 2 - 8, y - 10), (C // 2 + 8, top, C - 1 - m, y - 10)]
        for b in boxes: H = np.maximum(H, d - 12 + frame(R, C, *b, s, 8, 2.6))
        if id == 'sokol-ikki':
            z = np.arange(R).astype(float); H = np.maximum(H, (d - 12 + 14 * np.sqrt(np.clip(1 - ((z - 13) / 13) ** 2, 0, 1)))[:, None])
        return H
    raise SystemExit(id)


# ---------- chiqarish ----------
def write(name, v, f, normals=None):
    if normals is None: v, nr, f, _ = shade(v, f, np.cos(np.radians(32)))
    else:
        # relyef normal xaritasida: ustki yuzaning normali tik, yon devorlar — yoqniki
        t = v[f]; fn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9)
        lo, hi = v.min(0), v.max(0); mid = t.mean(1)
        rim = (np.minimum(mid[:, 0] - lo[0], hi[0] - mid[:, 0]) < .6) | (np.minimum(mid[:, 2] - lo[2], hi[2] - mid[:, 2]) < .6)
        up = (fn[:, 1] > .02) & ~(rim & (fn[:, 1] < .5)); cn = np.repeat(np.where(up[:, None], [0, 1, 0], fn)[:, None], 3, 1).reshape(-1, 3); cv = t.reshape(-1, 3)
        key = np.round(np.concatenate([cv * 20, cn * 50], 1)).astype(np.int64); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
        v, nr, f = cv[first], cn[first], inv.reshape(-1, 3)
    # orqa (devorga tegadigan) yuza ko'rinmaydi
    t = v[f]; f = f[~(t[:, :, 1].max(1) < .01)]; used = np.unique(f); re = np.full(len(v), -1); re[used] = np.arange(len(used))
    glb_write(f'{OUT}/{name}.glb', [{'name': 'M', 'pos': v[used] / 1000, 'nrm': nr[used], 'idx': re[f], 'mat': 0}], [{'name': name, 'mesh': 0}], MAT)
    return len(f)


def lines(A, n=36):
    """To'r chiziqlari: relyef sinadigan joylarda (chet va pog'onalar aniq turadi), ko'pi bilan n ta; mayda naqshda — bir tekis."""
    pos = np.arange(len(A)).astype(float); B = A[:, ::3]
    for tol in (.6, 1, 1.6, 2.5, 4, 6):
        k = rdp_lines(B, pos, tol)
        if len(k) <= n: return k
    return np.unique(np.round(np.linspace(0, len(A) - 1, n)).astype(int))


def emit(name, H, long_axis, force=False):
    R, C = H.shape; H = np.maximum(H, 1)
    if long_axis is not None:
        A = H if long_axis == 1 else H.T; mid = np.median(A[:, int(A.shape[1] * .2):int(A.shape[1] * .8)], 1)
        dev = np.abs(A[:, 8:-8] - mid[:, None])[3:-3]
        if force or np.percentile(dev, 98) < 1.2:                                # profil: aniq ekstruziya
            P = np.repeat(mid[:, None], A.shape[1], 1); P = P if long_axis == 1 else P.T
            top, bot, xs, zs = thin(P, np.zeros_like(P), axis(C, 1), axis(R, 1), None)
            v, f = solid(top, bot, xs, zs); v, f = simplify(v, f, 1, lossless_only=True); return 'profil', write(name, v, f)
    G = ndimage.gaussian_filter(H, .8, mode='nearest'); gx, gz = np.gradient(G, axis=1), np.gradient(G, axis=0)
    N = np.stack([-gx, gz, np.ones_like(G)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
    Image.fromarray(np.round((N * .5 + .5) * 255).astype(np.uint8)).save(f'{OUT}/{name}-n.webp', quality=88, method=6)
    A = np.clip(ao_field(H, 1, 1), 0, 1); im = Image.fromarray(np.round(A * 255).astype(np.uint8)); im.resize((max(1, C // 2), max(1, R // 2)), Image.LANCZOS).convert('RGB').save(f'{OUT}/{name}-c.webp', quality=80, method=6)
    S = ndimage.gaussian_filter(H, 1, mode='nearest'); r, c = lines(S), lines(S.T)
    v, f = solid(S[np.ix_(r, c)], np.zeros((len(r), len(c))), axis(C, 1)[c], axis(R, 1)[r]); return 'relyef', write(name, v, f, True)


only = sys.argv[1:]; os.makedirs(OUT, exist_ok=True)

for p in PIECES:
    id, gw, gh = p['id'], p['gw'], p['gh']
    if only and id not in only: continue
    if os.path.exists(f'{PUB}/{id}/mahsulot.glb'):
        H = raster(id, gw * (2 if id == 'kpl-007' else 1), gh)
        if id == 'kpl-007': H = H[:, :int(gw) + 1]                          # xaritada ikki kapitel yonma-yon (400 = 2×200)
        H = H * p['d'] / np.percentile(H, 99.9)
        if id == 'krn-011': H[:, :14] = H[:, 14:15]; H[:, -14:] = H[:, -15:-14]   # detallar qatorda choksiz tutashsin
        if id == 'bp-004':                                                    # donador faktura eski paketda faqat teksturada edi
            g = ndimage.gaussian_filter(np.random.default_rng(4).normal(size=H.shape), 1.5); g /= g.std()
            H += np.where(np.arange(H.shape[0])[:, None] > 70, np.clip(g, -2.4, .3) * .9, 0)
    else: H = extra(id, gw, gh, p['d'])
    la = (1 if gw >= gh else 0) if p['cat'] in LONG else None
    if id in FRAMED:
        R = H.shape[0]; row = np.median(H[int(R * .3):int(R * .36)], 0); T = H.copy(); T[int(R * .33):] = row
        print(id, *emit(id + '-t', T, None), *emit(id, np.repeat(row[None], R, 0), None))   # tana ham xaritali: tepasi bilan bir xil yoritilsin
    else: print(id, *emit(id, H, la, p['cat'] in PROFIL and id not in RELYEF))

r = sorted(f[:-7] for f in os.listdir(OUT) if f.endswith('-n.webp'))
with open(os.path.join(ROOT, 'src/components/lego/relief.generated.ts'), 'w') as f:
    f.write("/** GENERATED: scripts/3d/fasad-lego/gen.py — relyefi normal xaritada bo'lgan detallar (qolganlari aniq profil). */\nexport const RELIEF = new Set<string>(" + json.dumps(r) + ');\n')
