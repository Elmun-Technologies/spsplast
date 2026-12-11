"""Qolip surati yo'q kodlar uchun qolip renderi (Blender 5.x, Cycles) — 2026-12-09, egasi: «nimani topolmasang render qil».
Sessiyada egasining Mac'idagi Blender'da (MCP) bo'lib-bo'lib ishga tushirilgan kodning YIG'MASI (ma'lumot uchun; bir butun
holda qayta sinalmagan). Sahna fayli: sps_qoliplar.blend (egasining kompyuterida, repoda emas). Natija: <KOD>.png 1600x2000 RGBA.

Usul: mahsulot kesimi (x = eni bo'ylab mm, z = chiqish mm; asosi z = 0) -> uchlari 7° qiya ekstruziya + gardish (flange)
+ Bevel. Kanalli pilyastrning qisqa (tepa) bo'lagi = blok − silindr − sfera (boolean), ramkali = blok − ikki kesik piramida.
Material sutrang ABS (0.80, 0.74, 0.60), Standard view, Key 78 W / Fill 9 / Top 13, dunyo 0.14, kamera (-0.46,-0.70,0.80).
Profil manbasi: qolip toretsi surati (KRN-002, KRN-012, NL-002, NL-003, KPL-008, KPL baza) yoki mahsulot katalogidagi
chizgi / eski katalogdagi mahsulot rasmi (prof_mahsulot_chizgi.json, build9.py dagi N2/N3/K2/K3/KB)."""
import bpy, bmesh, math
from mathutils import Vector, Matrix
MM = 0.001

def finish(o, bevel=3.5):
    o.data.materials.clear(); o.data.materials.append(bpy.data.materials['SPS_ABS'])
    for p in o.data.polygons: p.use_smooth = True
    if bevel:
        b = o.modifiers.new('Bevel', 'BEVEL'); b.width = bevel * MM; b.segments = 4; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(22)
    o.modifiers.new('WN', 'WEIGHTED_NORMAL')
    return o

def body(name, pts, L, y0=0.0, draft=7.0, bevel=3.5):
    t = math.tan(math.radians(draft)); bm = bmesh.new(); r0 = []; r1 = []
    for x, z in pts:
        r0.append(bm.verts.new((x * MM, (y0 + z * t) * MM, z * MM))); r1.append(bm.verts.new((x * MM, (y0 + L - z * t) * MM, z * MM)))
    n = len(pts)
    for i in range(n): bm.faces.new((r0[i], r0[(i + 1) % n], r1[(i + 1) % n], r1[i]))
    bm.faces.new(r0); bm.faces.new(list(reversed(r1))); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return finish(o, bevel)

def flange(name, x0, x1, y0, y1, f=26, t=3.0, r=14):
    bm = bmesh.new(); pts = []; X0, X1, Y0, Y1 = x0 - f, x1 + f, y0 - f, y1 + f
    for cx, cy, a0 in ((X1 - r, Y1 - r, 0), (X0 + r, Y1 - r, 90), (X0 + r, Y0 + r, 180), (X1 - r, Y0 + r, 270)):
        for k in range(7):
            a = math.radians(a0 + k * 15); pts.append(bm.verts.new(((cx + r * math.cos(a)) * MM, (cy + r * math.sin(a)) * MM, 0)))
    fc = bm.faces.new(pts); ex = bmesh.ops.extrude_face_region(bm, geom=[fc])
    for v in [g for g in ex['geom'] if isinstance(g, bmesh.types.BMVert)]: v.co.z = -t * MM
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return finish(o, 1.2)

def side_draft(pts, a=6.0):
    t = math.tan(math.radians(a)); P = [list(p) for p in pts]; n = len(P)
    base = [i for i, p in enumerate(P) if p[1] < 1e-6]; il = min(base, key=lambda i: P[i][0]); ir = max(base, key=lambda i: P[i][0])
    wh = lambda i: max(P[(i - 1) % n][1], P[(i + 1) % n][1])
    P[il][0] -= wh(il) * t; P[ir][0] += wh(ir) * t; return P

def mold(name, pts, L, y0=0.0, bevel=3.5):
    P = side_draft(pts); xs = [p[0] for p in P]
    b = body(name, P, L, y0, bevel=bevel); f = flange(name + '_fl', min(xs), max(xs), y0, y0 + L); f.parent = b; return b

def fluted(W, H, centers, r=16.5, depth=17, n=14):
    P = [(0, 0), (W, 0), (W, H)]
    for c in sorted(centers, reverse=True):
        P += [(c + r * math.cos(math.pi * k / n), H - depth * math.sin(math.pi * k / n)) for k in range(n + 1)]
    return P + [(0, H)]

# Kodlar (x mm, z mm). To'liq nuqtalar: build9.py (N2, N3, K2, K3, KB) va prof_mahsulot_chizgi.json.
FLUTES = {'PL-011': (300, 60, [50, 100, 150, 200, 250]), 'PL-012': (400, 50, [56, 128, 200, 272, 344]), 'PL-013': (500, 40, [60, 136, 212, 288, 364, 440])}
FRAMED = {'PL-009': dict(W=180, b=22, band=11), 'PL-010': dict(W=250, b=28, band=14), 'PL-015': dict(W=500, H=50, b=40, band=16)}  # ikki pog'ona: 4.5 va 9.5 mm
# Bitta bo'lak, uzunligi 1200: KRN-001/002/003/004-35/012, NL-001/002/003, PL-005, PL-014; KPL-003/004/005 = baza profili, L = 300/350/450;
# KPL-008 L = 500; KRN-011 (muqarnas) — balandlik xaritasidan (3 qavat gumbazli tokcha, pastda yoy chiziqlar): taxminiy, mahsulot rasmiga qarab.
