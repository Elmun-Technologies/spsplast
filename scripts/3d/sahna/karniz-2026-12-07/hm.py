#!/usr/bin/env python3
"""profil.json → scripts/3d/fasad/hm/<p>.npz (karnizlar): sayt 3D modeli (`npm run 3d:fasad -- KRN-005 …`) qolip suratidagi
profil bilan bir xil bo'lsin. Z: qatorlar = eni (tepadan, 1 mm), ustunlar = uzunligi (1200 mm, profil o'zgarmaydi)."""
import json, os
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(os.path.join(H, '../../../..'))
P = json.load(open(os.path.join(H, 'profil.json')))
items = {i['code']: i for i in json.load(open(os.path.join(R, 'scripts/3d/fasad/items.json')))}
for k, v in P.items():
    t = np.array([p[0] for p in v['pts']]); z = np.array([p[1] for p in v['pts']])
    rows = np.arange(v['W']) + 0.5
    prof = np.interp(rows, t, z)
    Z = np.repeat(prof[:, None], 1200, axis=1).astype(np.float64)
    np.savez(os.path.join(R, f"scripts/3d/fasad/hm/{items[k]['p']}.npz"), Z=Z, L=np.array(1200.), W=np.array(float(v['W'])))
    print(k, items[k]['p'], Z.shape, round(prof.max(), 1))
