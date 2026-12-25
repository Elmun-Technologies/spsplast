#!/usr/bin/env python3
"""Asos fakturalari (penoplast, bazalt) — public/3d/assets/asos-*.jpg, choksiz 512 px (≈200 mm). Protsedurali, tashqi manba yo'q."""
import os
import numpy as np
from PIL import Image
from scipy import ndimage, spatial

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../public/3d/assets')
N = 512
Y, X = np.mgrid[:N, :N]


def save(name, rgb, H, k):
    Image.fromarray(np.clip(rgb * 255, 0, 255).astype(np.uint8)).save(f'{OUT}/{name}.jpg', quality=84)
    gx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) * k; gy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) * k
    n = np.stack([-gx, gy, np.ones_like(H)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    Image.fromarray(((n * .5 + .5) * 255).round().astype(np.uint8)).save(f'{OUT}/{name}-n.jpg', quality=86)


def noise(s, seed):
    a = ndimage.gaussian_filter(np.random.default_rng(seed).normal(size=(N, N)), s, mode='wrap'); return a / a.std()


# penoplast: zich donalar (Voronoi), oq
rng = np.random.default_rng(4); g = 34; c = N / g
p = np.array([[(i + .5 + rng.uniform(-.38, .38)) * c, (j + .5 * (i % 2) + .5 + rng.uniform(-.38, .38)) * c] for i in range(g) for j in range(g)]) % N
d, ix = spatial.cKDTree(p, boxsize=N).query(np.stack([Y, X], -1).reshape(-1, 2).astype(float) % N, k=2)
gap = ((d[:, 1] - d[:, 0]) / c).reshape(N, N); tone = rng.uniform(-.018, .018, len(p))[ix[:, 0]].reshape(N, N)
H = 1 - np.exp(-gap * 5); H = ndimage.gaussian_filter(H, 1, mode='wrap')
save('asos-penoplast', (.66 + .30 * H + 1.6 * tone)[..., None] * np.array([.985, .995, 1.0]), H * 5, .5)

# bazalt: tolali paxta (gorizontal qatlamlar), kulrang-zaytun
f = sum(w * ndimage.gaussian_filter(np.random.default_rng(s).normal(size=(N, N)), sg, mode='wrap') / ndimage.gaussian_filter(np.random.default_rng(s).normal(size=(N, N)), sg, mode='wrap').std()
        for w, s, sg in ((.5, 1, (.7, 14)), (.35, 2, (.8, 5)), (.3, 3, (2.5, 40)), (.22, 5, (1, 1))))
rgb = np.array([.66, .57, .41]) * (1 + .12 * f + .025 * noise(26, 8))[..., None]
save('asos-bazalt', rgb, f, .55)
