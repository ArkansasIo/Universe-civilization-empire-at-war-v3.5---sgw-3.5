"""Procedural space-art toolkit shared by the banner and portrait generators.

Everything is drawn at 2x and downsampled. A canvas is a float RGB array; motifs
are added either as glowing line-art (additive, with bloom) or dark silhouettes.
Deterministic: every image is seeded from its id, so reruns give identical files.
"""
from __future__ import annotations

import hashlib
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter, map_coordinates, zoom


def seed_of(text: str) -> int:
    return int(hashlib.sha1(text.encode()).hexdigest()[:8], 16)


def hexrgb(h: str) -> np.ndarray:
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], dtype=np.float32)


def resize(a: np.ndarray, h: int, w: int) -> np.ndarray:
    """Smoothly resize a 2D or HxWxC float array to exactly (h, w)."""
    if a.ndim == 2:
        return np.asarray(Image.fromarray(a.astype(np.float32), 'F').resize((w, h), Image.BICUBIC))
    return np.stack([resize(a[..., c], h, w) for c in range(a.shape[2])], -1)


def fbm(rng: np.random.Generator, h: int, w: int, octaves: int = 6, base: int = 4, persistence: float = 0.55) -> np.ndarray:
    """Fractal value noise in [0,1], shape (h, w)."""
    out = np.zeros((h, w), np.float32)
    amp, total = 1.0, 0.0
    for o in range(octaves):
        cells = base * 2 ** o
        gh, gw = max(2, int(cells * h / max(h, w)) + 2), cells + 2
        grid = rng.random((gh, gw)).astype(np.float32)
        layer = resize(grid, h, w)
        out += amp * layer
        total += amp
        amp *= persistence
    out /= total
    out -= out.min()
    out /= max(out.max(), 1e-6)
    return out


class Canvas:
    def __init__(self, w: int, h: int, seed: int, scale: int = 2):
        self.S = scale
        self.w, self.h = w, h
        self.W, self.H = w * scale, h * scale
        self.rng = np.random.default_rng(seed)
        self.img = np.zeros((self.H, self.W, 3), np.float32)

    # ---- coordinates are given in output pixels; these scale to the 2x canvas
    def p(self, *v):
        return [x * self.S for x in v]

    # ---------------------------------------------------------------- backdrop
    def nebula(self, c1, c2, c3=None, density: float = 0.9, dark_left: bool = True):
        h, w = self.H // 4, self.W // 4
        n1 = fbm(self.rng, h, w, 6, 3)
        n2 = fbm(self.rng, h, w, 5, 2)
        n3 = fbm(self.rng, h, w, 4, 5)
        cloud = np.clip((n1 - 0.38) * 1.9, 0, 1) ** 1.6
        wisps = np.clip((n3 - 0.5) * 3, 0, 1) ** 2
        mix = n2[..., None]
        col = hexrgb(c1) * (1 - mix) + hexrgb(c2) * mix
        if c3:
            col = col * (1 - wisps[..., None] * 0.6) + hexrgb(c3) * wisps[..., None] * 0.6
        neb = col * (cloud[..., None] * density + wisps[..., None] * 0.25)
        # dark dust lanes + a brighter glow pocket behind the motif area
        dust = np.clip((fbm(self.rng, h, w, 5, 4) - 0.55) * 3, 0, 1)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        pocket = np.exp(-(((xx / w - 0.7) / 0.32) ** 2 + ((yy / h - 0.5) / 0.55) ** 2))
        neb = neb * (1 - dust[..., None] * 0.7) * (0.6 + 0.9 * pocket[..., None])
        neb = resize(neb.astype(np.float32), self.H, self.W)
        base = np.array([0.012, 0.02, 0.035], np.float32)
        self.img = base + neb * 1.05
        if dark_left:
            x = np.linspace(0, 1, self.W, dtype=np.float32)
            self.img *= (0.55 + 0.45 * np.clip(x * 1.6, 0, 1))[None, :, None]

    def stars(self, count: int = 1100, big: int = 7, tint=None):
        rng = self.rng
        ys = rng.integers(0, self.H, count)
        xs = rng.integers(0, self.W, count)
        b = rng.random(count) ** 3
        layer = np.zeros((self.H, self.W), np.float32)
        np.add.at(layer, (ys, xs), 0.4 + 1.6 * b)
        layer = gaussian_filter(layer, 0.8) * 3
        star_col = np.array([0.85, 0.9, 1.0], np.float32) if tint is None else hexrgb(tint) * 0.5 + 0.5
        self.img += layer[..., None] * star_col
        for _ in range(big):
            x, y = rng.integers(0, self.W), rng.integers(0, self.H)
            self.flare(x / self.S, y / self.S, rng.uniform(1.5, 3.2), star_col)

    def flare(self, x, y, r, color, spikes: bool = True):
        L = Image.new('L', (self.W, self.H), 0)
        d = ImageDraw.Draw(L)
        X, Y, R = x * self.S, y * self.S, r * self.S
        d.ellipse([X - R, Y - R, X + R, Y + R], fill=255)
        if spikes:
            d.line([X - R * 5, Y, X + R * 5, Y], fill=70, width=1)
            d.line([X, Y - R * 5, X, Y + R * 5], fill=70, width=1)
        a = np.asarray(L, np.float32) / 255
        glow = a + gaussian_filter(a, R * 2) * 2.5 + gaussian_filter(a, R * 6) * 1.5
        self.img += glow[..., None] * np.asarray(color, np.float32)

    # ------------------------------------------------------------- layers
    def layer(self):
        im = Image.new('RGB', (self.W, self.H), (0, 0, 0))
        return im, ImageDraw.Draw(im)

    def mask(self):
        im = Image.new('L', (self.W, self.H), 0)
        return im, ImageDraw.Draw(im)

    def add_glow(self, im: Image.Image, strength: float = 1.0, bloom=(3, 12, 36), core: float = 1.0):
        a = np.asarray(im, np.float32) / 255
        out = a * core
        for i, r in enumerate(bloom):
            out = out + gaussian_filter(a, (r * self.S / 2, r * self.S / 2, 0)) * (1.6 / (i + 1))
        self.img += out * strength

    def silhouette(self, m: Image.Image, color='#05080d', alpha: float = 0.95, soften: float = 0.6):
        a = np.asarray(m.filter(ImageFilter.GaussianBlur(soften * self.S)), np.float32)[..., None] / 255 * alpha
        self.img = self.img * (1 - a) + hexrgb(color) * a

    def blend(self, rgb: np.ndarray, alpha: np.ndarray):
        a = alpha[..., None]
        self.img = self.img * (1 - a) + rgb * a

    # ------------------------------------------------------------- primitives
    def sphere(self, cx, cy, r, colors, light=(-0.55, -0.45, 0.7), bands: float = 0.0, atmos=None,
               city_lights=None, craters: bool = False, alpha: float = 1.0, tex_scale: float = 1.0):
        """Lit, textured planet. Coordinates in output px."""
        S = self.S
        CX, CY, R = cx * S, cy * S, r * S
        x0, x1 = int(max(0, CX - R * 1.3)), int(min(self.W, CX + R * 1.3))
        y0, y1 = int(max(0, CY - R * 1.3)), int(min(self.H, CY + R * 1.3))
        if x1 <= x0 or y1 <= y0:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        dx, dy = (xx - CX) / R, (yy - CY) / R
        d = np.sqrt(dx * dx + dy * dy)
        inside = d <= 1
        z = np.sqrt(np.clip(1 - d * d, 0, 1))
        L = np.array(light, np.float32)
        L /= np.linalg.norm(L)
        lam = np.clip(dx * L[0] + dy * L[1] + z * L[2], 0, 1)
        u = np.arctan2(dx, z + 1e-6)
        v = np.arcsin(np.clip(dy, -1, 1))
        tex = fbm(self.rng, 256, 512, 6, 3)
        tu = ((u / math.pi + 1) * 0.5 * 511 * tex_scale) % 511
        tv = ((v / math.pi + 0.5) * 255 * tex_scale) % 255
        t = map_coordinates(tex, [tv, tu], order=1)
        if bands:
            t = 0.5 + 0.5 * np.sin(v * bands * 6 + t * 5)
        if craters:
            cr = map_coordinates(fbm(self.rng, 256, 512, 3, 12), [tv, tu], order=1)
            t = t * 0.7 + (cr > 0.62) * 0.3
        cols = [hexrgb(c) for c in colors]
        seg = np.clip(t * (len(cols) - 1), 0, len(cols) - 1.001)
        i = seg.astype(int)
        f = (seg - i)[..., None]
        palette = np.stack(cols)
        surf = palette[i] * (1 - f) + palette[np.minimum(i + 1, len(cols) - 1)] * f
        shade = (0.04 + lam ** 0.9 * 1.05)[..., None]
        rgb = surf * shade
        if city_lights:
            night = np.clip(0.25 - lam, 0, 0.25)[..., None] * 4
            # clustered settlements (low-freq) made of individual points (high-freq speckle)
            region_n = map_coordinates(fbm(self.rng, 128, 256, 3, 6), [tv / 2, tu / 2], order=1)
            speck = self.rng.random(region_n.shape, dtype=np.float32)
            lights = ((region_n > 0.55) & (speck > 0.93))[..., None].astype(np.float32)
            rgb += hexrgb(city_lights) * night * lights * 1.6
        edge = np.clip((1 - d) * R / 1.5, 0, 1) * alpha
        region = self.img[y0:y1, x0:x1]
        region[:] = region * (1 - edge[..., None]) + rgb * edge[..., None]
        if atmos:
            ac = hexrgb(atmos)
            rim = np.exp(-(((d - 1.0) / 0.045) ** 2)) * (0.35 + 0.9 * np.clip(dx * L[0] + dy * L[1] + 0.5, 0, 1))
            inner = np.where(inside, (d ** 6) * 0.6 * (0.3 + lam), 0)
            region += (rim + inner)[..., None] * ac * 1.2 * alpha

    def ring(self, cx, cy, rx, ry, color, width=3, tilt=0.0, front_only=False, back_only=False, strength=1.0):
        im, d = self.layer()
        S = self.S
        steps = 360
        pts = []
        for k in range(steps + 1):
            a = 2 * math.pi * k / steps
            x, y = rx * math.cos(a), ry * math.sin(a)
            xr = x * math.cos(tilt) - y * math.sin(tilt)
            yr = x * math.sin(tilt) + y * math.cos(tilt)
            front = math.sin(a) > 0
            pts.append(((cx + xr) * S, (cy + yr) * S, front))
        col = tuple(int(c * 255) for c in hexrgb(color))
        for (x0, y0, f0), (x1, y1, _) in zip(pts, pts[1:]):
            if (front_only and not f0) or (back_only and f0):
                continue
            d.line([x0, y0, x1, y1], fill=col, width=int(width * S))
        self.add_glow(im, strength, bloom=(2, 8, 24))

    def finish(self, path: str, quality: int = 84, grade: float = 1.0):
        img = 1 - np.exp(-self.img * 1.25 * grade)  # filmic tonemap
        img = np.clip(img, 0, 1) ** 0.95
        # vignette
        yy, xx = np.mgrid[0:self.H, 0:self.W].astype(np.float32)
        v = ((xx / self.W - 0.55) ** 2 * 1.2 + (yy / self.H - 0.5) ** 2 * 1.6)
        img *= np.clip(1.05 - v * 0.9, 0.35, 1)[..., None]
        # fine grain to avoid banding
        img += (self.rng.random(img.shape[:2], dtype=np.float32)[..., None] - 0.5) / 160
        out = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
        out = out.resize((self.w, self.h), Image.LANCZOS)
        out.save(path, 'WEBP', quality=quality, method=6)
