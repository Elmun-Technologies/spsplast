#!/usr/bin/env python3
"""Trotuar modellari uchun 3D paket: qolip.glb / mahsulot.glb / terilgan.glb (public/3d/t<NN>/).

3D paketi bo'lmagan modellar uchun (t93–t135): kontur va o'lcham — bosma katalogdan, relyef — saytdagi
haqiqiy qolip suratidan (burchaklar `models.py` da), terilish — katalogdagi natija rasmi bo'yicha.
Format tashqi pipeline bilan bir xil (glb-layout.mjs / tering/builder.js shuni kutadi).

  python3 scripts/3d/trotuar/gen.py [t113 ...]     # numpy, opencv, shapely, mapbox_earcut, pillow
"""
import io, json, math, os, struct, sys
import cv2
import mapbox_earcut as earcut
import numpy as np
from PIL import Image
from shapely.affinity import affine_transform
from shapely.geometry import MultiPolygon, Point, Polygon, box
from shapely.ops import unary_union

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
sys.path.insert(0, os.path.dirname(__file__))


# ------------------------------------------------------------------ GLB yozuvchi
class Glb:
    def __init__(s):
        s.b = bytearray(); s.j = dict(asset=dict(version='2.0', generator='SPS trotuar gen.py'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)], images=[], textures=[])
    def view(s, d, target=None):
        while len(s.b) % 4: s.b.append(0)
        v = dict(buffer=0, byteOffset=len(s.b), byteLength=len(d)); s.b += d
        if target: v['target'] = target
        s.j['bufferViews'].append(v); return len(s.j['bufferViews']) - 1
    def acc(s, a, typ, target, mm=False):
        a = np.asarray(a); ct = 5126 if a.dtype == np.float32 else (5123 if a.dtype == np.uint16 else 5125)
        d = dict(bufferView=s.view(a.tobytes(), target), componentType=ct, count=len(a), type=typ)
        if mm: d['min'] = [float(x) for x in a.min(0)]; d['max'] = [float(x) for x in a.max(0)]
        s.j['accessors'].append(d); return len(s.j['accessors']) - 1
    def tex(s, img, name):
        o = io.BytesIO(); Image.fromarray(img).save(o, 'JPEG', quality=86, subsampling=0, optimize=True)
        s.j['images'].append(dict(bufferView=s.view(o.getvalue()), mimeType='image/jpeg', name=name)); s.j['textures'].append(dict(sampler=0, source=len(s.j['images']) - 1)); return len(s.j['textures']) - 1
    def mat(s, name, rgb, rough, tex=None, base=None):
        lin = [((c / 255) / 12.92 if c <= 10 else ((c / 255 + .055) / 1.055) ** 2.4) for c in rgb]
        m = dict(name=name, doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=[*[round(x, 4) for x in lin], 1], metallicFactor=0, roughnessFactor=rough))
        if tex is not None: m['normalTexture'] = dict(index=tex)
        if base is not None: m['pbrMetallicRoughness'].update(baseColorTexture=dict(index=base), baseColorFactor=[1, 1, 1, 1])
        s.j['materials'].append(m); return len(s.j['materials']) - 1
    def prim(s, mesh, mat):
        p, n, u, i = mesh; i = i.astype(np.uint16 if len(p) < 65536 else np.uint32)
        return dict(attributes=dict(POSITION=s.acc(p.astype(np.float32), 'VEC3', 34962, True), NORMAL=s.acc(n.astype(np.float32), 'VEC3', 34962), TEXCOORD_0=s.acc(u.astype(np.float32), 'VEC2', 34962)), indices=s.acc(i.reshape(-1), 'SCALAR', 34963), material=mat)
    def mesh(s, name, prims):
        s.j['meshes'].append(dict(name=name, primitives=prims)); return len(s.j['meshes']) - 1
    def recolor(s, name, m, mat):
        s.j['meshes'].append(dict(name=name, primitives=[dict(p, material=q) for p, q in zip(s.j['meshes'][m]['primitives'], mat)])); return len(s.j['meshes']) - 1
    def node(s, name, mesh, t, yaw=0):
        n = dict(mesh=mesh, name=name, translation=[round(float(x), 6) for x in t])
        if abs(yaw) > 1e-9: n['rotation'] = [0, math.sin(yaw / 2), 0, math.cos(yaw / 2)]
        s.j['nodes'].append(n); s.j['scenes'][0]['nodes'].append(len(s.j['nodes']) - 1)
    def save(s, path):
        while len(s.b) % 4: s.b.append(0)
        s.j['buffers'] = [dict(byteLength=len(s.b))]
        if not s.j['images']: [s.j.pop(k) for k in ('images', 'textures', 'samplers')]
        js = json.dumps(s.j, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
        with open(path, 'wb') as f:
            f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(s.b)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(s.b), 0x004E4942) + s.b)


# ------------------------------------------------------------------ geometriya (mm -> m)
def polys(g): return [g] if isinstance(g, Polygon) else [p for p in g.geoms if p.area > 1]
def rings(p): return [np.array(r.coords)[:-1] for r in [p.exterior, *p.interiors]]
class Buf:
    def __init__(s, bb): s.p, s.n, s.u, s.i, s.k, s.bb = [], [], [], [], 0, bb
    def add(s, p, n, tri, side=False):
        # yon devor: UV bitta nuqtada (hosila 0) — normal xarita yonboshga cho'zilib chiziq bermaydi
        p = np.asarray(p, float); x0, z0, x1, z1 = s.bb; uv = np.full((len(p), 2), .5) if side else np.stack([(p[:, 0] - x0) / (x1 - x0), (p[:, 2] - z0) / (z1 - z0)], 1)
        s.p.append(p / 1000); s.n.append(np.broadcast_to(n, p.shape).astype(float)); s.u.append(uv); s.i.append(np.asarray(tri) + s.k); s.k += len(p)
    def flat(s, g, y, up=True):
        for p in polys(g):
            r = rings(p); v = np.concatenate(r); t = earcut.triangulate_float64(v, np.cumsum([len(a) for a in r]).astype(np.uint32)).reshape(-1, 3)
            a = v[t]; e, f = a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]; c = e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]; t = np.where((c > 0)[:, None] == (not up), t, t[:, ::-1])
            s.add(np.stack([v[:, 0], np.full(len(v), y), v[:, 1]], 1), [0, 1 if up else -1, 0], t)
    def wall(s, g0, y0, g1, y1, out=1):
        """g0 (yuqori) va g1 (pastki) bir xil sonli nuqtalar: yon devor yoki faska"""
        for a, b in zip(polys(g0), polys(g1)):
            for r0, r1 in zip(rings(a), rings(b)):
                if len(r0) != len(r1): r1 = np.array([min(r1, key=lambda q: np.hypot(*(q - w))) for w in r0])
                n = len(r0)
                for k in range(n):
                    m = (k + 1) % n; v = np.array([[r0[k][0], y0, r0[k][1]], [r0[m][0], y0, r0[m][1]], [r1[m][0], y1, r1[m][1]], [r1[k][0], y1, r1[k][1]]])
                    nn = np.cross(v[1] - v[0], v[3] - v[0]); l = np.linalg.norm(nn)
                    if l < 1e-6: nn = np.cross(v[2] - v[1], v[3] - v[1]); l = np.linalg.norm(nn)
                    if l < 1e-6: continue
                    nn /= l; c = (v[0] + v[2]) / 2
                    if s.inside(a, c, nn) == (out > 0): nn = -nn
                    s.add(v, nn, [[0, 1, 2], [0, 2, 3]] if np.dot(np.cross(v[1] - v[0], v[2] - v[0]), nn) > 0 else [[0, 2, 1], [0, 3, 2]], True)
    @staticmethod
    def inside(p, c, n):
        h = np.hypot(n[0], n[2])
        return h > 1e-6 and p.contains(Point(c[0] + n[0] / h * .8, c[2] + n[2] / h * .8))
    def out(s): return np.concatenate(s.p), np.concatenate(s.n), np.concatenate(s.u), np.concatenate(s.i)
def inset(g, d):
    """Bir xil nuqtalar soni bilan ichkariga siljitish (mitre)."""
    def ring(r, ccw):
        r = np.array(r.coords)[:-1]; s = 1 if ccw else -1; n = len(r); o = []
        for k in range(n):
            a, b, c = r[k - 1], r[k], r[(k + 1) % n]; e, f = (b - a) / np.hypot(*(b - a)), (c - b) / np.hypot(*(c - b))
            n1, n2 = np.array([-e[1], e[0]]) * s, np.array([-f[1], f[0]]) * s; m = n1 + n2; q = max(1 + np.dot(n1, n2), .25); o.append(b + m / q * d)
        return o
    return Polygon(ring(g.exterior, g.exterior.is_ccw), [ring(i, i.is_ccw) for i in g.interiors] and [ring(i, i.is_ccw) for i in g.interiors])
def mirror(g): return affine_transform(g, [-1, 0, 0, 1, 0, 0])
def place(g, x, z, yaw):
    c, s = math.cos(yaw), math.sin(yaw); return affine_transform(g, [c, s, -s, c, x, z])


# ------------------------------------------------------------------ relyef
def relief(P, bb):
    """Mahsulot yuzasining balandlik xaritasi (mm) va masshtabi; ko'rinish — tepadan (x o'ngga, z pastga)."""
    x0, z0, x1, z1 = bb; W, H = x1 - x0, z1 - z0; k = min(P.get('res', 768) / max(W, H), 4.0); w, h = max(8, round(W * k)), max(8, round(H * k))
    X, Z = np.meshgrid((np.arange(w) + .5) / k + x0, (np.arange(h) + .5) / k + z0); out = np.zeros((h, w), np.float32)
    if 'photo' in P:
        q = P['photo']; im = Image.open(f"{ROOT}/public/catalog/2027/{q['src']}.webp").convert('RGBA'); a = np.asarray(im).astype(np.float32)
        g = a[..., :3].mean(2) * (a[..., 3] / 255) + 60 * (1 - a[..., 3] / 255); S = g.shape[0] / 100
        # qolip ichiga tepadan qaraladi — mahsulot shu ko'rinishning ko'zgusi: mahalliy x -> -x
        src = np.float32([[p[0] * S, p[1] * S] for p in q['img']]); dst = np.float32([[(-p[0] - x0) * k, (p[1] - z0) * k] for p in q['mm']])
        M = cv2.findHomography(src, dst)[0]; t = cv2.warpPerspective(cv2.GaussianBlur(g, (0, 0), .7), M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        L = np.maximum(t, 0) + 14; s = q.get('hp', 12) * k / 2; r = L / cv2.GaussianBlur(L, (0, 0), s) - 1; sd = np.sqrt(cv2.GaussianBlur(r * r, (0, 0), s * 3)) + .05
        r = np.clip(r / sd, -1.6, 1.6); r = cv2.GaussianBlur(r, (0, 0), max(.6, .35 * k)) * q.get('mm_h', .7) * q.get('sign', -1)
        if 'mask' in q: r = r * (cv2.GaussianBlur(cv2.fillPoly(np.zeros((h, w), np.float32), [np.int32([[(-p[0] - x0) * k, (p[1] - z0) * k] for p in q['mask']])], 1.), (0, 0), 1))
        out += r
    if 'fn' in P: out += P['fn'](X, Z).astype(np.float32)
    rng = np.random.default_rng(5); out += cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.1) * P.get('grain', .10)
    return out, k
def normal(h, k, gain=2.4, blur=.7):
    h = cv2.GaussianBlur(h, (0, 0), blur); dx, dz = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3, scale=k / 8), cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3, scale=k / 8)
    n = np.stack([-dx * gain, dz * gain, np.ones_like(h)], 2); n /= np.linalg.norm(n, axis=2, keepdims=True); return ((n * .5 + .5) * 255 + .5).astype(np.uint8)


# ------------------------------------------------------------------ modellar
GAP, BEV = 1.0, 2.0
def tile_mesh(P):
    g = P['out']; g = inset(g, P.get('gap', GAP)); T = P['T']; bb = g.bounds; top = inset(g, BEV)
    # yon + faska alohida primitiv (relyef xaritasi yo'q); u BIRINCHI — glb-layout.mjs gabaritni 1-primitivdan oladi
    s, b = Buf(bb), Buf(bb); s.wall(top, 0, g, -BEV); s.wall(g, -BEV, g, -T); s.flat(g, -T, False); b.flat(top, 0); return (s.out(), b.out()), bb
def mold_mesh(P, cav):
    """qolip: cav — (x, z, yaw) kataklar; kontur — mahsulotning ko'zgusi. Qaytaradi: korpus, tublar"""
    g0 = mirror(P['out']); g0 = inset(g0, GAP); T = P['T']; body = Buf((0, 0, 1, 1)); fl = []; tops = [place(g0, *c) for c in cav]
    rim = unary_union([t.buffer(11, join_style=1, quad_segs=6) for t in tops]); rim = unary_union([Polygon(p.exterior, [h for h in p.interiors if Polygon(h).area > 3000]) for p in polys(rim.buffer(16).buffer(-16))])
    body.flat(rim.difference(unary_union(tops)), 0)
    f = Buf(g0.bounds); floor = inset(g0, 1.6)
    for t, c in zip(tops, cav): body.wall(t, 0, place(floor, *c), -T, out=-1)
    body.wall(rim, 0, rim, -7)
    return body.out(), floor, g0.bounds, rim
def check(M, tiles, R):
    A = [place(inset(M['parts'][t[0]]['out'], GAP), *t[1:4]) for t in tiles]; u = unary_union(A); win = box(-R * .5, -R * .5, R * .5, R * .5)
    return sum(a.area for a in A) / u.area - 1, u.intersection(win).area / win.area
def build(tid, M, out=None):
    d = out or f'{ROOT}/public/3d/{tid}'; os.makedirs(d, exist_ok=True); parts = M['parts']; cache = {}
    for k, P in parts.items():
        if 'like' in P: parts[k] = P = {**parts[P['like']], **P}
        m, bb = tile_mesh(P); h, kk = relief(P, bb); cache[k] = m, normal(h, kk), h, kk
    # mahsulot
    G = Glb(); x = 0; keys = [k for k in parts if 'like' not in parts[k]]; wd = [parts[k]['out'].bounds for k in keys]; tot = sum(b[2] - b[0] for b in wd) + 14 * (len(keys) - 1); x = -tot / 2
    for k, b in zip(keys, wd):
        P = parts[k]; m = G.mat('Beton_' + k, P['rgb'], .78, G.tex(cache[k][1], 'n_' + k)); e = G.mat('Beton_yon_' + k, P['rgb'], .85); i = G.mesh('mahsulot_' + k, [G.prim(cache[k][0][0], e), G.prim(cache[k][0][1], m)]); G.node('mahsulot_' + k, i, ((x - b[0]) / 1000, P['T'] / 1000, 0)); x += b[2] - b[0] + 14
    G.save(f'{d}/mahsulot.glb')
    # qolip
    G = Glb(); pp = G.mat('PP', (38, 38, 41), .42); off = 0; items = []
    for k in keys:
        P = parts[k]
        if P.get('nomold'): continue
        items.append((k, *mold_mesh(P, P.get('cav', [(0, 0, 0)]))))
    tot = sum(r.bounds[2] - r.bounds[0] for *_, r in items) + 16 * (len(items) - 1); x = -tot / 2; Tm = max(parts[k]['T'] for k, *_ in items)
    for k, body, floor, bb, rim in items:
        P = parts[k]; n = cache[k][2]; fb = Buf(bb); fb.flat(floor, 0); hq = cv2.GaussianBlur(-n[:, ::-1], (0, 0), 1.2); t = G.tex(normal(hq, cache[k][3], .9, 1.2), 'nq_' + k)
        # naqsh uzoqdan ham o'qilsin: chuqurlik bo'yicha yengil ton (mat grafit)
        tone = np.clip(52 + 34 * hq / (np.percentile(abs(hq), 98) + .25), 20, 100)[..., None] * np.array([1, 1, 1.05]); fm = G.mat('PP_' + k, (40, 40, 43), .5, t, G.tex(tone.clip(0, 255).astype(np.uint8), 'cq_' + k))
        i = G.mesh(f'qolip_{k}_skin', [G.prim(body, pp)]); f = G.mesh(f'qolip_{k}_tub', [G.prim(fb.out(), fm)]); ox = x - rim.bounds[0]; x += rim.bounds[2] - rim.bounds[0] + 16
        y = (Tm + 3) / 1000; G.node('qolip_' + k, i, (ox / 1000, y, 0))
        for c in P.get('cav', [(0, 0, 0)]): G.node('tub_' + k, f, ((ox + c[0]) / 1000, y - P['T'] / 1000, c[1] / 1000), c[2])
    G.save(f'{d}/qolip.glb')
    res = [tid]
    if 'lay' in M:
        R = M.get('R', 800); tiles = [t for t in M['lay'](R) if abs(t[1]) <= R and abs(t[2]) <= R]; ov, cov = check(M, tiles, R); G = Glb(); mesh = {}
        for k, P in parts.items():
            if not any(t[0] == k for t in tiles): continue
            if 'like' in P and P['like'] in mesh and 'photo' not in M['raw'][k] and 'fn' not in M['raw'][k]: base = P['like']; mesh[k] = G.recolor('t_' + k, mesh[base], [G.mat('T_yon_' + k, P['rgb'], .85), G.mat('T_' + k, P['rgb'], .74, G.j['materials'][G.j['meshes'][mesh[base]]['primitives'][1]['material']]['normalTexture']['index'])])
            else: mesh[k] = G.mesh('t_' + k, [G.prim(cache[k][0][0], G.mat('T_yon_' + k, P['rgb'], .85)), G.prim(cache[k][0][1], G.mat('T_' + k, P['rgb'], .74, G.tex(cache[k][1], 'n_' + k)))])
        L = M.get('lift', keys[0]); c = [i for i, t in enumerate(tiles) if t[0] == L]; li = min(c, key=lambda i: math.hypot(tiles[i][1], tiles[i][2])); T = max(P['T'] for P in parts.values())
        for i, t in enumerate(tiles):
            if i == li:
                b = cache[t[0]][0][0][0]; mx = max(np.ptp(b[:, 0]), np.ptp(b[:, 2])); G.node(f't.{i:03d}', mesh[t[0]], (t[1] / 1000 + .62 * mx, (T + 1) / 1000, t[2] / 1000 + .18 * mx), t[3] + math.radians(9))
            else: G.node(f't.{i:03d}', mesh[t[0]], (t[1] / 1000, 0, t[2] / 1000), t[3])
        ext = max(max(abs(v) for v in place(parts[t[0]]['out'], *t[1:4]).bounds) for t in tiles) + 30; q = Buf((-1, -1, 1, 1)); q.flat(box(-ext, -ext, ext, ext), 0)
        G.node('qum', G.mesh('qum', [G.prim(q.out(), G.mat('Qum', (155, 142, 121), .95))]), (0, -(T + 1) / 1000, 0)); G.save(f'{d}/terilgan.glb'); res += [len(tiles), f'ustma-ust {ov:.4f}', f'qoplash {cov:.3f}']
    print(*res, [os.path.getsize(f'{d}/{f}.glb') // 1024 for f in ('qolip', 'mahsulot', 'terilgan') if os.path.exists(f'{d}/{f}.glb')])


if __name__ == '__main__':
    from models import MODELS
    ids = [a for a in sys.argv[1:] if a.startswith('t')] or list(MODELS)
    for t in ids:
        M = MODELS[t]; M['raw'] = {k: dict(v) for k, v in M['parts'].items()}; build(t, M)
