"""Modellar: kontur (mm), qalinlik, relyef manbasi va terilish. `img` — qolip suratidagi (webp) nuqtalar, % da;
`mm` — shu nuqtalarning qolip KO'RINISHIDAGI o'rni (mahsulot — uning ko'zgusi, gen.py o'zi aylantiradi)."""
import math, os, itertools
import cv2, numpy as np
from PIL import Image
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
C2 = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../public/catalog/2027'))
R3 = math.sqrt(3); H90, H45 = math.pi / 2, math.pi / 4
R = lambda w, h: box(-w / 2, -h / 2, w / 2, h / 2)
def oct_(w, c1, c2=None, only=None):
    """kvadrat w, burchak kesimlari: (TL, TR, BR, BL)"""
    q = w / 2; c = c1 if isinstance(c1, tuple) else (c1,) * 4; p = []
    for (sx, sz), k, (d1, d2) in zip([(-1, -1), (1, -1), (1, 1), (-1, 1)], c, [((0, 1), (1, 0)), ((-1, 0), (0, 1)), ((0, -1), (-1, 0)), ((1, 0), (0, -1))]):
        v = (sx * q, sz * q); p += [v] if not k else [(v[0] + d1[0] * k, v[1] + d1[1] * k), (v[0] + d2[0] * k, v[1] + d2[1] * k)]
    return Polygon(p)
def ph(src, w, h, *img, **k): return dict(src=src, img=img, mm=[(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], **k)
S = lambda s: f'trotuar-{s}-mold-a'
def lat(a, b, items, Rm):
    n = int(Rm * 2 / min(math.hypot(*a), math.hypot(*b))) + 3
    return [(k, i * a[0] + j * b[0] + x, i * a[1] + j * b[1] + z, y) for i in range(-n, n + 1) for j in range(-n, n + 1) for k, x, z, y in (items(i, j) if callable(items) else items)]
grid = lambda w, h, items: (lambda Rm: lat((w, 0), (0, h), items, Rm))
CREAM, SAND, STONE, GREY, LGREY, DARK, BROWN, TERRA, RED, WHITE, OCHRE = (205, 193, 168), (196, 172, 138), (168, 160, 148), (128, 126, 122), (176, 174, 169), (62, 63, 67), (92, 72, 60), (172, 98, 72), (150, 58, 50), (222, 219, 211), (196, 150, 86)
M = {}
sq53 = dict(out=R(53, 53), T=25, rgb=DARK, cav=[(x * 78, z * 78, 0) for x in (-.5, .5) for z in (-1, 0, 1)])
def frame(A, B, C, m=400): return grid(m, m, [(A, 0, 0, 0), (B, m / 2, 0, 0), (B, 0, m / 2, H90), (C, m / 2, m / 2, 0)])
pyth = lambda A, B, a, b, s: (lambda Rm: lat((a, -s), (s, b), [(A, 0, 0, 0), (B, (a + s) / 2, (b - s) / 2, 0)], Rm))

# --- novinkalar (bosma katalog 5–19-betlar QR: t113–t127)
hexV = Polygon([(-55, -145), (55, -145), (95, 0), (55, 145), (-55, 145), (-95, 0)])
hx = lambda n: (lambda i, j: [('ABD'[(i + j * 0 + (i * 7 + j * 5) % 3) % 3], 0, 0, 0)])
M['t113'] = dict(slug='oltiburchak-galka', parts=dict(A=dict(out=hexV, T=45, rgb=STONE, photo=dict(src=S('oltiburchak-galka'), img=[(35.5, 18.5), (64.5, 18.5), (74.5, 45), (66, 85), (33, 85), (24.5, 46)], mm=[(-55, -145), (55, -145), (95, 0), (55, 145), (-55, 145), (-95, 0)], hp=9)), B=dict(like='A', rgb=GREY), D=dict(like='A', rgb=LGREY)), lay=lambda Rm: lat((150, 145), (0, 290), hx(3), Rm))
M['t114'] = dict(slug='antara-1', parts=dict(A=dict(out=Polygon([(0, -95), (145, -55), (145, 55), (0, 95), (-145, 55), (-145, -55)]), T=45, rgb=CREAM, photo=dict(src=S('antara-1'), img=[(49.5, 27), (84, 37.5), (84, 60), (49.5, 70), (15.5, 60), (15.5, 38)], mm=[(0, -95), (145, -55), (145, 55), (0, 95), (-145, 55), (-145, -55)]))), lay=lambda Rm: lat((290, 0), (145, 150), [('A', 0, 0, 0)], Rm))
k = S('kristall'); M['t115'] = dict(slug='kristall', parts=dict(A=dict(out=R(300, 300), T=30, rgb=LGREY, photo=ph(k, 300, 300, (11.5, 32), (48.3, 32), (48.3, 69), (11.5, 69), mm_h=1.3)), B=dict(out=R(100, 300), T=30, rgb=GREY, cav=[(-54, 0, 0), (54, 0, 0)], photo=ph(k, 100, 300, (62.5, 14), (73.6, 14), (73.6, 49.3), (62.5, 49.3), mm_h=1.1)), C=dict(out=R(100, 100), T=30, rgb=LGREY, cav=[(x, z, 0) for x in (-54, 54) for z in (-54, 54)], photo=ph(k, 100, 100, (62, 61), (73.8, 61), (73.8, 73.3), (62, 73.3), mm_h=1.1))), lay=frame('A', 'B', 'C'))
k = S('girih'); M['t116'] = dict(slug='girih', parts=dict(A=dict(out=R(300, 300), T=30, rgb=SAND, photo=ph(k, 300, 300, (13.6, 30.6), (49.2, 30.3), (50.3, 62.4), (12.6, 62.7), hp=22, mm_h=.8)), B=dict(out=R(100, 300), T=30, rgb=(74, 86, 116), cav=[(-54, 0, 0), (54, 0, 0)], photo=ph(k, 100, 300, (59.4, 19), (70.8, 19), (71.4, 48.6), (59.4, 48.4))), C=dict(out=R(100, 100), T=30, rgb=SAND, cav=[(x, z, 0) for x in (-54, 54) for z in (-54, 54)], photo=ph(k, 100, 100, (60, 56.6), (72, 56.6), (72.6, 66.3), (60.2, 66.3)))), lay=frame('A', 'B', 'C'))
k = S('natsional-3'); c = 28; cr = [(35, 35 + c), (35 + c, 35), (85, 35)]
cross = Polygon([(-35, -85), (35, -85), (35, -35 - c), (35 + c, -35), (85, -35), (85, 35), (35 + c, 35), (35, 35 + c), (35, 85), (-35, 85), (-35, 35 + c), (-35 - c, 35), (-85, 35), (-85, -35), (-35 - c, -35), (-35, -35 - c)])
M['t117'] = dict(slug='natsional-3', parts=dict(A=dict(out=oct_(300, c), T=30, rgb=CREAM, photo=ph(k, 300, 300, (14, 29), (57.3, 29), (57.5, 71.8), (14, 71.8), mm_h=.6)), B=dict(out=cross, T=30, rgb=TERRA), V=dict(out=R(70, 200), T=30, rgb=DARK, cav=[(-39, 0, 0), (39, 0, 0)], photo=ph(k, 70, 200, (67.3, 51.5), (75.8, 51.5), (75.8, 80.5), (67.3, 80.5), mm_h=1.))), lay=grid(370, 370, [('A', 0, 0, 0), ('V', 185, 0, 0), ('V', 0, 185, H90), ('B', 185, 185, 0)]))
k = S('qrim-valday-sayani')
def krim(Rm):
    o = []; z = -900
    for r in range(12):
        h = [200, 100, 200, 100][r % 4]; x = -1400 + [0, 150, 270, 40][r % 4]; q = 0
        while x < 1400:
            t, w = (('B', 400), ('C', 200))[q % 2] if h == 200 else ('A', 400); o.append((t, x + w / 2, z + h / 2, 0 if t == 'C' else H90)); x += w; q += 1
        z += h
    return o
M['t118'] = dict(slug='qrim-valday-sayani', lift='B', parts=dict(A=dict(out=R(100, 400), T=50, rgb=STONE, cav=[(x * 104, 0, 0) for x in (-1.5, -.5, .5, 1.5)], photo=ph(k, 100, 400, (62, 14.6), (69.5, 14.6), (69.5, 32.5), (60.6, 32.5))), B=dict(out=R(200, 400), T=50, rgb=CREAM, cav=[(-102, 0, 0), (102, 0, 0)], photo=ph(k, 200, 400, (18, 62), (36.8, 62), (36.8, 80), (13.5, 80))), C=dict(out=R(200, 200), T=50, rgb=STONE, cav=[(x, z, 0) for x in (-102, 102) for z in (-102, 102)], photo=ph(k, 200, 200, (35.6, 48.3), (52.6, 48.3), (52.6, 58), (33.6, 58)))), lay=krim)
chess = lambda w, h, a='A', b='B': grid(w, h, lambda i, j: [(a if (i + j) % 2 else b, 0, 0, 0)])
one = lambda w, h: grid(w, h, [('A', 0, 0, 0)])
M['t119'] = dict(slug='meandr-30-30', R=900, parts=dict(A=dict(out=R(400, 400), T=50, rgb=TERRA, photo=ph(S('meandr-30-30'), 400, 400, (15.5, 15.3), (82.8, 15.3), (82.8, 81.7), (15.3, 81.7), hp=26)), B=dict(like='A', rgb=CREAM)), lay=chess(400, 400))
def dom(X, Z):
    a, b = (X + 188) % 47 - 23.5, (Z + 188) % 47 - 23.5; d = np.hypot(a, b); return 5 * np.clip((14 - d) / 4.5, 0, 1) * (abs(X) < 188) * (abs(Z) < 188)
def rib(X, Z):
    a = (X + 189) % 42 - 21; e = np.maximum(abs(Z) - 158, 0); d = np.hypot(a, e); return 5 * np.clip((11 - d) / 4.5, 0, 1) * (abs(X) < 189)
M['t120'] = dict(slug='taktil-konus-30-30', R=900, parts=dict(A=dict(out=R(400, 400), T=50, rgb=OCHRE, fn=dom)), lay=one(400, 400))
M['t121'] = dict(slug='taktil-chiziq-30-30', R=900, parts=dict(A=dict(out=R(400, 400), T=50, rgb=OCHRE, fn=rib)), lay=one(400, 400))
M['t122'] = dict(slug='pletyonka', R=900, parts=dict(A=dict(out=R(400, 400), T=50, rgb=LGREY, photo=ph(S('pletyonka'), 400, 400, (20, 21.8), (79.4, 21.8), (82.3, 80), (17.3, 80), hp=9))), lay=one(400, 400))
M['t123'] = dict(slug='taxta-parket', R=1000, parts=dict(A=dict(out=R(600, 300), T=50, rgb=(140, 134, 128), res=1024, photo=ph(S('taxta-parket'), 600, 300, (12.3, 33), (86.7, 33), (89.3, 65.7), (10, 65.7), hp=9))), lay=lambda Rm: lat((600, 0), (200, 300), [('A', 0, 0, 0)], Rm))
def contour(src, idx, w, h, shr, n=64):
    a = np.asarray(Image.open(f'{C2}/{src}.webp').convert('RGBA'))[..., 3]; N = a.shape[0]; m = (a > 200).astype(np.uint8); m = cv2.erode(m, np.ones((3, 3)), iterations=max(1, int(shr * N / 200)))
    cs = sorted(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea, reverse=True)[:2]; cs.sort(key=lambda c: c[:, 0, 0].mean()); c = cs[idx][:, 0].astype(float)
    x0, y0, x1, y1 = c[:, 0].min(), c[:, 1].min(), c[:, 0].max(), c[:, 1].max(); t = np.linspace(0, len(c), n, endpoint=False).astype(int); s = np.stack([cv2.GaussianBlur(np.concatenate([c[-60:], c, c[:60]])[:, i:i + 1], (1, 61), 7)[60:-60, 0] for i in (0, 1)], 1)
    g = Polygon([(-((p[0] - x0) / (x1 - x0) - .5) * w, ((p[1] - y0) / (y1 - y0) - .5) * h) for p in s[t]]).buffer(0)
    q = 100 / N; return g, dict(src=src, img=[(x0 * q, y0 * q), (x1 * q, y0 * q), (x1 * q, y1 * q), (x0 * q, y1 * q)], mm=[(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)])
g, p = contour(S('daraxt-kesimi'), 0, 360, 360, 3.4)
M['t124'] = dict(slug='daraxt-kesimi', R=900, parts=dict(A=dict(out=g, T=30, rgb=(176, 160, 138), photo=dict(p, hp=9, mm_h=.9))), lay=lambda Rm: [('A', -260 + 520 * (i % 2) + 60 * math.sin(i * 1.7), -760 + i * 215, i * 1.1) for i in range(8)])
(gl, pl), (gr, pr) = contour(S('oyoq-izi'), 0, 300, 550, 2.2, 90), contour(S('oyoq-izi'), 1, 300, 550, 2.2, 90)
M['t125'] = dict(slug='oyoq-izi', R=1100, parts=dict(A=dict(out=gl, T=30, rgb=LGREY, photo=dict(pl, hp=22, mm_h=1.)), B=dict(out=gr, T=30, rgb=LGREY, photo=dict(pr, hp=22, mm_h=1.))), lay=lambda Rm: [t for i in range(4) for t in (('A', 190, -900 + i * 600 - 0, 0), ('B', -190, -900 + i * 600, 0))])
for t, s in (('t126', 'naqshli-bordyur'), ('t127', 'versache-setka-bordyur')):
    M[t] = dict(slug=s, parts=dict(A=dict(out=R(160, 600), T=50, rgb=LGREY, res=1100, photo=ph(S(s), 160, 600, (40, 16), (60, 16), (62, 87), (38.3, 87), hp=14, mm_h=.9))))
k = S('tomir-20-20-x1')
def cut1(i, j):
    for q in range(4):
        y = q * H90; v = (round(math.cos(y) - math.sin(y)), round(-math.sin(y) - math.cos(y)))
        if v == (-1 if i % 2 == 0 else 1, -1 if j % 2 == 0 else 1): return y
M['t128'] = dict(slug='tomir-20-20-x1', parts=dict(A=dict(out=oct_(200, (0, 37.5, 0, 0)), T=25, rgb=CREAM, photo=ph(k, 200, 200, (13.6, 27.5), (53, 26), (53, 72), (13, 70.7))), B={**sq53, 'rgb': BROWN}), lay=grid(200, 200, lambda i, j: [('A', 0, 0, cut1(i, j))] + ([('B', -100, -100, H45)] if i % 2 == 0 and j % 2 == 0 else [])))
M['t129'] = dict(slug='faiz-20-20-x4', parts=dict(A=dict(out=oct_(200, 37.5), T=25, rgb=WHITE, photo=ph(S('faiz-20-20-x4'), 200, 200, (13.5, 28.5), (54.3, 28.5), (54.6, 70.5), (13, 70.5), mm_h=1.)), B=sq53), lay=grid(200, 200, [('A', 0, 0, 0), ('B', 100, 100, H45)]))
k = S('sahara-aleya'); M['t130'] = dict(slug='sahara-aleya', parts=dict(A=dict(out=oct_(275, 70.7), T=40, rgb=WHITE, photo=ph(k, 275, 275, (14, 29.7), (54, 29.7), (54, 70.3), (14, 70.3), mm_h=.9)), B=dict(out=R(100, 100), T=30, rgb=DARK, cav=[(x, z, 0) for x in (-54, 54) for z in (-54, 54)], photo=ph(k, 100, 100, (58, 35.5), (71.3, 35), (71.3, 48.8), (57.8, 49)))), lay=grid(275, 275, [('A', 0, 0, 0), ('B', 137.5, 137.5, H45)]))
# --- QR'i sayt sahifasiga boradiganlar
M['t131'] = dict(slug='altay', R=620, parts=dict(A=dict(out=R(200, 100), T=40, rgb=SAND, cav=[(x * 204, z * 104, 0) for x in (-1, 0, 1) for z in (-1, 0, 1)], photo=ph(S('altay'), 200, 100, (38.6, 44.8), (62, 44.8), (62, 54.6), (38.6, 54.6), mm_h=.9))), lay=lambda Rm: lat((200, 0), (100, 100), [('A', 0, 0, 0)], Rm))
k = S('terratsso-1'); tq = ((16, 17), (82, 17), (82, 82.5), (16, 82.5))
M['t132'] = dict(slug='terratsso-1', R=900, parts=dict(A=dict(out=R(400, 400), T=50, rgb=CREAM, photo=ph(k, 400, 400, *tq, hp=6, mm_h=.35)), B=dict(like='A', rgb=DARK)), lay=chess(400, 400))
M['t133'] = dict(slug='terratsso-2', R=900, parts=dict(A=dict(out=R(200, 400), T=50, rgb=CREAM, cav=[(-102, 0, 0), (102, 0, 0)], photo=ph(k, 200, 400, (16, 17), (49, 17), (49, 82.5), (16, 82.5), hp=6, mm_h=.35)), B=dict(like='A', rgb=GREY)), lay=grid(400, 400, lambda i, j: [('A', -100, 0, 0), ('A', 100, 0, 0)] if (i + j) % 2 else [('B', 0, -100, H90), ('B', 0, 100, H90)]))
M['t134'] = dict(slug='terratsso-3', R=700, parts=dict(A=dict(out=R(200, 200), T=50, rgb=CREAM, cav=[(x, z, 0) for x in (-102, 102) for z in (-102, 102)], photo=ph(k, 200, 200, (16, 17), (49, 17), (49, 50), (16, 50), hp=6, mm_h=.35)), B=dict(like='A', rgb=GREY), C=dict(like='A', rgb=DARK)), lay=grid(200, 200, lambda i, j: [('AABAAC'[(i * 5 + j * 7 + i * j * 3) % 6], 0, 0, 0)]))
eg = unary_union([oct_(200.02, 58.6) if 0 else Polygon([(x + a, z + b) for a, b in list(oct_(200.4, 58.6).exterior.coords)[:-1]]) for x in (-200, 0, 200) for z in (-100, 100)]); dm = lambda x, z: Polygon([(x - 42, z), (x, z - 42), (x + 42, z), (x, z + 42)])
eg = eg.difference(unary_union([dm(x, z) for x in (-200, 0, 200) for z in (-100, 100)])).simplify(1)
M['t135'] = dict(slug='gidroponika-eko-gazon', R=900, parts=dict(A=dict(out=eg, T=80, rgb=WHITE)), lay=one(600, 400))

# --- 2026-11-23 modellari (sahifasi bor, 3D si yo'q edi)
k = S('vegas-2-shershaviy'); M['t93'] = dict(slug='vegas-2-shershaviy', R=900, parts=dict(A=dict(out=oct_(350, (37.5, 58.7, 37.5, 58.7)), T=38, rgb=(214, 190, 184), photo=ph(k, 350, 350, (12.6, 31), (48.5, 29.3), (48.3, 70.6), (11, 69.6), hp=14, mm_h=.9)), B=dict(out=R(83, 83), T=30, rgb=DARK, cav=[(x * 87, z * 87, 0) for x in (-.5, .5) for z in (-1, 0, 1)]), C=sq53), lay=grid(350, 350, lambda i, j: [('A', 0, 0, H90 * ((i + j) % 2)), ('C' if (i + j) % 2 == 0 else 'B', -175, -175, H45)]))
M['t94'] = dict(slug='ornament-18-36', parts=dict(A=dict(out=R(180, 360), T=38, rgb=SAND, photo=dict(src=S('ornament-18-36'), img=[(25.4, 26), (38.6, 25.4), (38.4, 73.6), (24, 73.6)], mm=[(-36, -131), (36, -131), (36, 131), (-36, 131)], mask=[(-36, -131), (36, -131), (36, 131), (-36, 131)], hp=7, mm_h=1.)), B=dict(out=R(83, 83), T=30, rgb=BROWN, cav=[(x * 87, z * 87, 0) for x in (-.5, .5) for z in (-1, 0, 1)])), lay=pyth('A', 'B', 180, 360, 83))
# bumerang: 3 romb (120° burchakli "L"), 1 m² ga 47 dona -> tomoni 90.5 mm; terilish — 3 yo'nalishli (sahnadagidek)
s = 90.5; U, V = np.array([s, 0]), s * np.array([-.5, R3 / 2]); bt = np.array([a * U + b * V for a, b in ((0, 0), (2, 0), (2, 1), (1, 1), (1, 2), (0, 2))]); bc = (bt.min(0) + bt.max(0)) / 2
def boom():
    rot = lambda p, q: np.array([p[0] * math.cos(q) + p[1] * math.sin(q), -p[0] * math.sin(q) + p[1] * math.cos(q)])
    tri = [(a * U + b * V) + (U + V) / 2 + t * (U - V) / 6 for a, b in ((0, 0), (1, 0), (0, 1)) for t in (1, -1)]; B = np.linalg.inv(np.stack([U, V], 1)); T3 = [np.array([B @ rot(p, q * 2 * math.pi / 3) for p in tri]) for q in range(3)]
    for a, d in ((1, 9), (3, 3), (9, 1)):
        for b in range(a):
            for o1, o2 in itertools.product(range(9), repeat=2):
                off = lambda o: np.array([o % a, o // a]) if a > 1 else np.array([0, o]); red = lambda p: tuple(np.round((lambda y: ((p[0] - b * y) % a, (p[1] % d)))(math.floor(p[1] / d)), 2))
                cells = {red(p + w) for T, w in zip(T3, (0, off(o1), off(o2))) for p in T}
                if len(cells) == 18: return (a * U, b * U + d * V, off(o1) @ np.stack([U, V]), off(o2) @ np.stack([U, V]), rot)
bm = boom()
if bm:
    L1, L2, O1, O2, rot = bm; its = [(k, *(o + rot(bc, q * 2 * math.pi / 3)), q * 2 * math.pi / 3) for q, (k, o) in enumerate((('A', np.zeros(2)), ('B', O1), ('C', O2)))]
    M['t96'] = dict(slug='bumerang', R=650, parts=dict(A=dict(out=Polygon(bt - bc), T=25, rgb=RED), B=dict(like='A', rgb=WHITE), C=dict(like='A', rgb=DARK)), lay=lambda Rm: lat(tuple(L1), tuple(L2), its, Rm))
c2 = [(0, -77, 0), (0, 77, 0)]
M['t97'] = dict(slug='glyanets-15-15', R=640, parts=dict(A=dict(out=R(150, 150), T=25, rgb=WHITE, cav=c2, grain=.03), B=sq53), lay=pyth('A', 'B', 150, 150, 53))
M['t98'] = dict(slug='tomir-15-15', R=640, parts=dict(A=dict(out=R(150, 150), T=25, rgb=LGREY, cav=c2, photo=ph(S('tomir-15-15'), 150, 150, (17.5, 53), (48.4, 53), (48.4, 85.5), (16.5, 85.5))), B=sq53), lay=pyth('A', 'B', 150, 150, 53))
M['t99'] = dict(slug='bodom-15-15', R=640, parts=dict(A=dict(out=R(150, 150), T=25, rgb=SAND, cav=c2, photo=ph(S('bodom-15-15'), 150, 150, (19.5, 53.8), (47.7, 53.8), (47.7, 84.8), (18.7, 84.8), mm_h=.9)), B={**sq53, 'rgb': BROWN}), lay=pyth('A', 'B', 150, 150, 53))
M['t100'] = dict(slug='tomir-20-20-kvadrat', R=720, parts=dict(A=dict(out=R(200, 200), T=25, rgb=SAND, photo=ph(S('tomir-20-20-kvadrat'), 200, 200, (16, 16.5), (84, 16.5), (84.5, 84.5), (15.5, 84.2), hp=9)), B=dict(like='A', rgb=GREY)), lay=grid(200, 200, lambda i, j: [('AB'[(i * 3 + j * 2 + i * j) % 5 % 2], 0, 0, 0)]))
M['t101'] = dict(slug='zina-1', parts=dict(A=dict(out=R(300, 300), T=30, rgb=LGREY, photo=ph(S('zina-1'), 300, 300, (21, 16.7), (84.2, 14), (84.2, 85.7), (18.3, 82), mm_h=1.))), lay=one(300, 300))
M['t102'] = dict(slug='zina-2', parts=dict(A=dict(out=R(300, 300), T=30, rgb=SAND, photo=ph(S('zina-2'), 300, 300, (20, 16.6), (83.2, 12.8), (83.4, 86.2), (17.3, 82.6), mm_h=1.))), lay=one(300, 300))
def rh(l, w): return Polygon([(0, -l / 2), (w / 2, 0), (0, l / 2), (-w / 2, 0)])
def conc(l, w, ds):
    n = math.hypot(l, w) / 2; ih = l * w / 4 / n
    def f(X, Z):
        d = ih * (1 - np.abs(X) / (w / 2) - np.abs(Z) / (l / 2)); return -1.3 * sum(np.exp(-((d - q) / .9) ** 2) for q in ds)
    return f
a = 160.0; T1, T2 = a * np.array([R3 / 2, .5]), a * np.array([0, 1.])
def star(Rm):
    o = []
    for i in range(-12, 13):
        for j in range(-12, 13):
            for di, dj in ((1, 0), (0, 1), (1, -1)):
                p, q = i * T1 + j * T2, (i + di) * T1 + (j + dj) * T2; d = q - p; c = (p + q) / 2; o.append(('A' if (i - j) % 3 == 0 or (i + di - j - dj) % 3 == 0 else 'B', c[0], c[1], math.atan2(d[0], d[1])))
    return o
star6 = lambda l: [(math.sin(q * math.pi / 3) * l / 2, math.cos(q * math.pi / 3) * l / 2, q * math.pi / 3) for q in range(6)]
M['t103'] = dict(slug='yulduz-yulduzsimon', R=620, parts=dict(A=dict(out=rh(160, 92.4), T=40, rgb=RED, fn=conc(160, 92.4, (9, 13, 17)), cav=star6(164)), B=dict(out=rh(160, 92.4), T=40, rgb=LGREY, cav=[(-50, 0, 0), (50, 0, 0)])), lay=star)
a = 191.6; P_ = lambda r, q: (r * math.cos(math.radians(q)), r * math.sin(math.radians(q)))
chev = Polygon([P_(92.4, 0), P_(160, 30), P_(a * R3, 30), P_(a, 0), P_(a * R3, -30), P_(160, -30)])
def chf(X, Z):
    r = np.minimum(X * math.cos(math.radians(60)) + abs(Z) * math.sin(math.radians(60)), 1e9) if 0 else X * .5 + abs(Z) * R3 / 2 * 0; d = X - abs(Z) / R3; return -1.3 * np.exp(-((d - 142) / 1.6) ** 2)
def afs(Rm):
    it = [('A', x, z, y) for x, z, y in star6(160)]; it = [('A', *(P_(80, 30 + 60 * q)), math.atan2(*P_(1, 30 + 60 * q))) for q in range(6)] + [('B', 0, 0, math.radians(60 * q)) for q in range(6)]
    it += [('C', 1.5 * a, 0, 0), ('D', 1.5 * a, R3 * a, 0)] + [('C', sx * .75 * a, z * a * R3 / 2, math.atan2(sx * 1.5, dz * R3 / 2)) for sx in (1, -1) for z, dz in ((1.5, -1), (2.5, 1))]
    return lat((3 * a, 0), (0, 2 * R3 * a), it, Rm)
M['t104'] = dict(slug='afsona', R=950, lift='C', parts=dict(A=dict(out=rh(160, 92.4), T=40, rgb=TERRA, fn=conc(160, 92.4, (9, 13, 17)), cav=star6(164)), B=dict(out=chev, T=40, rgb=BROWN, fn=chf), C=dict(out=rh(331.8, 191.6), T=35, rgb=CREAM, fn=conc(331.8, 191.6, (18, 22, 26, 30))), D=dict(like='C', rgb=BROWN)), lay=afs)
k = S('versal'); M['t105'] = dict(slug='versal', parts=dict(A=dict(out=R(300, 300), T=30, rgb=CREAM, photo=ph(k, 300, 300, (11.6, 31.6), (45.5, 31.2), (45.5, 67.8), (11, 67), hp=9, mm_h=.9)), B=dict(out=R(100, 300), T=30, rgb=BROWN), C=dict(out=R(100, 100), T=25, rgb=TERRA, cav=[(x, z, 0) for x in (-54, 54) for z in (-54, 54)], photo=ph(k, 100, 100, (65.8, 38), (75, 38), (75.1, 47.2), (65.5, 47.2)))), lay=frame('A', 'B', 'C'))
def trap(L, s): w = (L - s) / 2; return Polygon([(-L / 2, -w / 2), (L / 2, -w / 2), (s / 2, w / 2), (-s / 2, w / 2)])
def quad(L, s): r = (L + s) / 4; return [(0, -r, 0), (-r, 0, H90), (0, r, math.pi), (r, 0, -H90)]
k = S('charogon-1'); r = (360 + 175) / 4
M['t106'] = dict(slug='charogon-1', R=950, parts=dict(A=dict(out=trap(360, 175), T=40, rgb=CREAM, cav=[(0, -49, math.pi), (0, 49, 0)]), B=dict(out=R(110, 360), T=30, rgb=BROWN, photo=ph(k, 110, 360, (45, 34.5), (56, 34.5), (55, 67), (43.5, 66.5))), V=dict(out=R(175, 175), T=25, rgb=BROWN, photo=ph(k, 175, 175, (59, 40.5), (74.4, 40.5), (74.4, 59), (58, 58.5))), G=dict(out=R(110, 110), T=40, rgb=TERRA, cav=[(0, -57, 0), (0, 57, 0)], photo=ph(k, 110, 110, (80, 37), (90.5, 37), (90, 48), (79.5, 48)))), lay=grid(470, 470, [('A', x, z, y) for x, z, y in quad(360, 175)] + [('V', 0, 0, 0), ('B', 235, 0, 0), ('B', 0, 235, H90), ('G', 235, 235, 0)]))
k = S('charogon-2')
M['t107'] = dict(slug='charogon-2', R=850, parts=dict(A=dict(out=R(300, 300), T=30, rgb=CREAM, photo=ph(k, 300, 300, (12, 35.5), (39.4, 35), (39.4, 64), (11.5, 64), hp=9)), B=dict(out=R(100, 300), T=30, rgb=BROWN, photo=ph(k, 100, 300, (43, 35), (53.5, 35), (52.8, 67), (41.5, 66.5))), V=dict(out=trap(300, 175), T=35, rgb=CREAM), G=dict(out=R(100, 100), T=35, rgb=TERRA, cav=[(0, -52, 0), (0, 52, 0)], photo=ph(k, 100, 100, (76, 24.5), (89, 24.5), (88.8, 35.4), (75.5, 35.4))), D=dict(out=R(175, 175), T=25, rgb=BROWN, photo=ph(k, 175, 175, (74, 58), (89.4, 58), (89.4, 75), (73, 74.5)))), lay=grid(400, 400, lambda i, j: ([('A', 0, 0, 0)] if (i + j) % 2 else [('V', x, z, y) for x, z, y in quad(300, 175)] + [('D', 0, 0, 0)]) + [('B', 200, 0, 0), ('B', 0, 200, H90), ('G', 200, 200, 0)]))
st = [(-108.5, 0), (-150, -48), (-52, -52), (-48, -150), (0, -108.5), (48, -150), (52, -52), (150, -48), (108.5, 0), (150, 48), (52, 52), (48, 150), (0, 108.5), (-48, 150), (-52, 52), (-150, 48)]
sg = Polygon(st)
def stf(X, Z):
    h, w = X.shape; kx = w / (X.max() - X.min()); m = np.zeros((h + 2, w + 2), np.uint8); cv2.fillPoly(m, [np.int32([((x - X.min()) * kx + 1, (z - Z.min()) * kx + 1) for x, z in st])], 1); d = cv2.distanceTransform(m, cv2.DIST_L2, 5)[1:-1, 1:-1] / kx; return -1.4 * (np.exp(-((d - 16) / 1.2) ** 2) + np.exp(-((d - 30) / 1.2) ** 2))
k = S('flajok'); M['t108'] = dict(slug='flajok', parts=dict(A=dict(out=sg, T=45, rgb=SAND, fn=stf), B=dict(out=R(135, 135), T=45, rgb=(118, 98, 116), cav=[(0, -70, 0), (0, 70, 0)], photo=ph(k, 135, 135, (60, 33), (72, 33), (72, 46), (59.5, 46))), C=dict(out=R(100, 100), T=30, rgb=WHITE)), lay=lambda Rm: lat((204, 204), (204, -204), [('A', 204, 0, 0), ('B', 0, 0, H45), ('C', 102, 102, 0), ('C', 102, -102, 0)], Rm))
M['t109'] = dict(slug='okean-25-50', R=900, parts=dict(A=dict(out=R(250, 500), T=50, rgb=CREAM, photo=ph(S('okean-25-50'), 250, 500, (36.5, 15.5), (67.7, 14), (67.7, 86.7), (34, 86.5), hp=9))), lay=lambda Rm: lat((250, 250), (0, 500), [('A', 0, 0, 0)], Rm))
M['t110'] = dict(slug='kubiki-25-50', R=900, parts=dict(A=dict(out=R(250, 500), T=50, rgb=WHITE, photo=ph(S('kubiki-25-50'), 250, 500, (36, 14.5), (68, 13), (67.2, 86), (34, 85.7), mm_h=.9)), B=dict(like='A', rgb=DARK)), lay=lambda Rm: lat((250, 0), (0, 500), lambda i, j: [('AB'[(i + j) % 2], 0, 0, 0)], Rm))
M['t111'] = dict(slug='shershaviy-25-50', R=900, parts=dict(A=dict(out=R(250, 500), T=50, rgb=LGREY, photo=ph(S('shershaviy-25-50'), 250, 500, (35, 15), (67, 14.5), (67, 84), (34.8, 83.3), hp=7)), B=dict(like='A', rgb=GREY)), lay=chess(250, 500))
M['t112'] = dict(slug='travertino-30-40', R=900, parts=dict(A=dict(out=R(300, 400), T=48, rgb=LGREY, photo=ph(S('travertino-30-40'), 300, 400, (29.8, 18.4), (76.6, 14.4), (76.6, 85.6), (26.4, 84.7), hp=9, mm_h=1.))), lay=lambda Rm: lat((300, 200), (0, 400), [('A', 0, 0, 0)], Rm))
MODELS = dict(sorted(M.items(), key=lambda q: int(q[0][1:])))
