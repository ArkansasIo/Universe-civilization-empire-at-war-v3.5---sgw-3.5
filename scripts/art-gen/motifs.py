"""Motif library: each function paints one subject onto a Canvas.

Signature: fn(cv, pal) where pal = {'glow','alt','accent'} hex colours. Subjects
sit right of centre so the page title (bottom-left overlay) stays readable.
Banner coordinate space is 1200x509 (cv.w x cv.h); square portraits reuse the
same functions with cx/cy taken from the canvas size.
"""
from __future__ import annotations

import math

import numpy as np

from render_lib import hexrgb

TAU = 2 * math.pi


def rgb255(h, k=1.0):
    return tuple(int(min(255, c * 255 * k)) for c in hexrgb(h))


def centre(cv):
    if cv.w == cv.h:
        return cv.w * 0.5, cv.h * 0.52, cv.h / 509
    return cv.w * 0.72, cv.h * 0.5, 1.0


def rot(pts, a, ox=0, oy=0):
    c, s = math.cos(a), math.sin(a)
    return [(ox + x * c - y * s, oy + x * s + y * c) for x, y in pts]


# ---------------------------------------------------------------- building blocks
SHIP_HULLS = {
    'fighter': [(1, 0), (0.2, 0.18), (-0.1, 0.55), (-0.35, 0.5), (-0.25, 0.15), (-0.5, 0.12), (-0.5, -0.12), (-0.25, -0.15), (-0.35, -0.5), (-0.1, -0.55), (0.2, -0.18)],
    'cruiser': [(1, 0), (0.6, 0.1), (0.3, 0.12), (0.1, 0.24), (-0.4, 0.24), (-0.55, 0.14), (-0.75, 0.14), (-0.75, -0.14), (-0.55, -0.14), (-0.4, -0.24), (0.1, -0.24), (0.3, -0.12), (0.6, -0.1)],
    'capital': [(1, 0), (0.75, 0.07), (0.5, 0.09), (0.35, 0.2), (0.1, 0.22), (0.0, 0.32), (-0.3, 0.32), (-0.4, 0.2), (-0.7, 0.2), (-0.8, 0.12), (-0.8, -0.12), (-0.7, -0.2), (-0.4, -0.2), (-0.3, -0.32), (0.0, -0.32), (0.1, -0.22), (0.35, -0.2), (0.5, -0.09), (0.75, -0.07)],
    'hauler': [(0.8, 0.12), (0.9, 0), (0.8, -0.12), (0.5, -0.2), (-0.6, -0.2), (-0.75, -0.1), (-0.75, 0.1), (-0.6, 0.2), (0.5, 0.2)],
}


def ship(cv, x, y, length, angle, pal, hull='cruiser', trail=True, detail=True, glow_k=1.0):
    S = cv.S
    pts = rot([(px * length, py * length) for px, py in SHIP_HULLS[hull]], angle, x, y)
    m, md = cv.mask()
    md.polygon([(px * S, py * S) for px, py in pts], fill=255)
    cv.silhouette(m, '#0a1018', 0.97, 0.3)
    im, d = cv.layer()
    d.line([(px * S, py * S) for px, py in pts + [pts[0]]], fill=rgb255(pal['glow'], 0.55), width=max(1, int(S * length / 90)))
    if detail and length > 60:
        # hull panel lines + window lights
        for k in range(1, 4):
            a = rot([(-0.5 * length + k * 0.25 * length, -0.12 * length), (-0.5 * length + k * 0.25 * length, 0.12 * length)], angle, x, y)
            d.line([(a[0][0] * S, a[0][1] * S), (a[1][0] * S, a[1][1] * S)], fill=rgb255(pal['glow'], 0.25), width=S)
        for k in range(int(length / 14)):
            wx = -0.45 * length + k * 14
            for side in (-0.06, 0.06):
                (lx, ly), = rot([(wx, side * length)], angle, x, y)
                d.ellipse([lx * S - S, ly * S - S, lx * S + S, ly * S + S], fill=rgb255(pal['accent'], 0.9))
    cv.add_glow(im, 0.9 * glow_k, bloom=(2, 6, 16))
    # engines
    back = {'fighter': -0.5, 'cruiser': -0.75, 'capital': -0.8, 'hauler': -0.75}[hull]
    im, d = cv.layer()
    offsets = [0] if length < 50 else [-0.08, 0.08] if length < 120 else [-0.12, 0, 0.12]
    for off in offsets:
        (ex, ey), = rot([(back * length, off * length)], angle, x, y)
        r = max(1.5, length / 40)
        d.ellipse([(ex - r) * S, (ey - r) * S, (ex + r) * S, (ey + r) * S], fill=rgb255(pal['accent']))
        if trail:
            (tx, ty), = rot([(back * length - length * 1.6, off * length)], angle, x, y)
            d.line([ex * S, ey * S, tx * S, ty * S], fill=rgb255(pal['accent'], 0.35), width=max(1, int(r * S * 0.8)))
    cv.add_glow(im, 1.3 * glow_k, bloom=(3, 10, 30))


def holo_circle(cv, cx, cy, r, pal, ticks=72, rings=3, strength=0.8):
    S = cv.S
    im, d = cv.layer()
    col, col2 = rgb255(pal['glow'], 0.8), rgb255(pal['glow'], 0.35)
    for k in range(rings):
        rr = r * (1 - k * 0.18)
        d.ellipse([(cx - rr) * S, (cy - rr) * S, (cx + rr) * S, (cy + rr) * S], outline=col if k == 0 else col2, width=S)
    for k in range(ticks):
        a = TAU * k / ticks
        l = 0.07 if k % 6 == 0 else 0.035
        d.line([(cx + math.cos(a) * r) * S, (cy + math.sin(a) * r) * S,
                (cx + math.cos(a) * r * (1 + l)) * S, (cy + math.sin(a) * r * (1 + l)) * S], fill=col, width=S)
    cv.add_glow(im, strength, bloom=(2, 8, 20))


def hex_grid(cv, pal, x0=520, x1=1200, y0=0, y1=509, size=26, strength=0.35, fade=True):
    S = cv.S
    im, d = cv.layer()
    h = size * math.sqrt(3)
    row = 0
    y = y0
    while y < y1 + h:
        x = x0 + (size * 1.5 if row % 2 else 0)
        while x < x1 + size * 2:
            pts = [(x + size * math.cos(TAU * k / 6), y + size * math.sin(TAU * k / 6)) for k in range(7)]
            k = 1.0
            if fade:
                k = max(0.0, min(1.0, (x - x0) / (x1 - x0) * 1.4))
            if cv.rng.random() < 0.06:
                d.polygon([(px * S, py * S) for px, py in pts[:-1]], fill=rgb255(pal['glow'], 0.18 * k))
            d.line([(px * S, py * S) for px, py in pts], fill=rgb255(pal['glow'], 0.4 * k), width=S)
            x += size * 3
        y += h / 2
        row += 1
    cv.add_glow(im, strength, bloom=(2, 8))


def node_graph(cv, pal, cx, cy, spread=230, n=26, strength=1.0, tree=False):
    S = cv.S
    rng = cv.rng
    if tree:
        nodes = []
        levels = 5
        for lv in range(levels):
            cnt = 2 + lv
            for i in range(cnt):
                nodes.append((cx - spread + lv * spread * 0.5, cy + (i - (cnt - 1) / 2) * spread * 1.6 / cnt, lv))
    else:
        nodes = [(cx + rng.normal() * spread * 0.6, cy + rng.normal() * spread * 0.35, 0) for _ in range(n)]
    im, d = cv.layer()
    for i, (x, y, lv) in enumerate(nodes):
        if tree:
            nxt = [q for q in nodes if q[2] == lv + 1]
            for q in sorted(nxt, key=lambda q: abs(q[1] - y))[:2]:
                mx = (x + q[0]) / 2
                d.line([(x * S, y * S), (mx * S, y * S), (mx * S, q[1] * S), (q[0] * S, q[1] * S)], fill=rgb255(pal['glow'], 0.5), width=S * 2)
        else:
            dists = sorted(range(len(nodes)), key=lambda j: (nodes[j][0] - x) ** 2 + (nodes[j][1] - y) ** 2)
            for j in dists[1:3]:
                d.line([(x * S, y * S), (nodes[j][0] * S, nodes[j][1] * S)], fill=rgb255(pal['glow'], 0.45), width=S)
    for x, y, lv in nodes:
        r = 9 if tree else rng.uniform(2.5, 7)
        d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], outline=rgb255(pal['glow']), width=S * 2,
                  fill=rgb255(pal['accent'], 0.6) if rng.random() < 0.4 else None)
    cv.add_glow(im, strength, bloom=(2, 8, 26))


def bars(cv, pal, x0, base, w, heights, strength=1.0):
    S = cv.S
    im, d = cv.layer()
    for i, hgt in enumerate(heights):
        x = x0 + i * w * 1.4
        d.rectangle([x * S, (base - hgt) * S, (x + w) * S, base * S], outline=rgb255(pal['glow']), width=S * 2,
                    fill=rgb255(pal['glow'], 0.18))
    cv.add_glow(im, strength)


def emblem_star(cv, cx, cy, r, pal, points=8, strength=1.0):
    S = cv.S
    im, d = cv.layer()
    pts = []
    for k in range(points * 2 + 1):
        a = TAU * k / (points * 2) - math.pi / 2
        rr = r if k % 2 == 0 else r * 0.42
        pts.append(((cx + math.cos(a) * rr) * S, (cy + math.sin(a) * rr) * S))
    d.line(pts, fill=rgb255(pal['accent']), width=S * 3)
    d.ellipse([(cx - r * 0.25) * S, (cy - r * 0.25) * S, (cx + r * 0.25) * S, (cy + r * 0.25) * S], outline=rgb255(pal['glow']), width=S * 3)
    cv.add_glow(im, strength)


def skyline(cv, pal, y_base, x0=380, x1=1200, tall=1.0, lights=True, stacks=False):
    S = cv.S
    rng = cv.rng
    m, md = cv.mask()
    im, d = cv.layer()
    x = x0
    while x < x1:
        w = rng.uniform(18, 46)
        hgt = rng.uniform(30, 150) * tall * (0.5 + 0.8 * (x - x0) / (x1 - x0))
        md.rectangle([x * S, (y_base - hgt) * S, (x + w) * S, cv.h * S], fill=255)
        if rng.random() < 0.3:
            md.polygon([(x * S, (y_base - hgt) * S), ((x + w / 2) * S, (y_base - hgt - w * 0.8) * S), ((x + w) * S, (y_base - hgt) * S)], fill=255)
        if stacks and rng.random() < 0.35:
            sx = x + w * 0.3
            md.rectangle([sx * S, (y_base - hgt - 60) * S, (sx + 6) * S, (y_base - hgt) * S], fill=255)
            d.ellipse([(sx - 6) * S, (y_base - hgt - 70) * S, (sx + 12) * S, (y_base - hgt - 56) * S], fill=rgb255(pal['accent'], 0.5))
        if lights:
            for _ in range(int(hgt * w / 140)):
                lx, ly = rng.uniform(x + 2, x + w - 2), rng.uniform(y_base - hgt + 4, y_base)
                d.rectangle([lx * S, ly * S, (lx + 1.6) * S, (ly + 1.2) * S], fill=rgb255(pal['accent'], rng.uniform(0.4, 1)))
        x += w + rng.uniform(-4, 6)
    cv.silhouette(m, '#04070b', 0.98, 0.3)
    cv.add_glow(im, 0.9, bloom=(2, 6))
    # horizon haze
    yy = np.arange(cv.H, dtype=np.float32)[:, None] / cv.S
    haze = np.exp(-((yy - y_base) / 40) ** 2) * 0.35
    xs = np.clip((np.arange(cv.W, dtype=np.float32)[None, :] / cv.S - x0) / 200, 0, 1)
    cv.img += (haze * xs)[..., None] * hexrgb(pal['glow'])


def beam(cv, x0, y0, x1, y1, color, width=3, strength=1.2):
    S = cv.S
    im, d = cv.layer()
    d.line([x0 * S, y0 * S, x1 * S, y1 * S], fill=rgb255(color), width=int(width * S))
    cv.add_glow(im, strength, bloom=(3, 10, 30))


def planet_basic(cv, cx, cy, r, pal, kind='terra', light=(-0.6, -0.4, 0.7), **kw):
    presets = {
        'terra': (['#0c2a5a', '#1d5c8f', '#2f7d4a', '#8a7a4a', '#e8e8e0'], '#6fb8ff'),
        'desert': (['#5a3416', '#a8642a', '#d89a52', '#f0c98a'], '#ffb070'),
        'ice': (['#3a5a7a', '#8ab4d4', '#d8ecf8', '#ffffff'], '#bfe6ff'),
        'lava': (['#120404', '#3a0a04', '#9a2a08', '#ff7a1a'], '#ff5a20'),
        'gas': (['#3a2a5a', '#8a5a8a', '#d89a6a', '#f0d8b0'], '#ffcf9a'),
        'moon': (['#2a2a30', '#5a5a62', '#8a8a92', '#b8b8c0'], None),
        'toxic': (['#0a2a12', '#2a6a1a', '#8ab42a', '#d8f06a'], '#a8ff6a'),
        'violet': (['#1a0a3a', '#4a1a7a', '#8a3ab4', '#d8a0ff'], '#c08aff'),
        'ocean': (['#03122a', '#0a3a6a', '#1a6aa4', '#5ab4e0'], '#7ad0ff'),
    }
    cols, atm = presets[kind]
    cv.sphere(cx, cy, r, cols, light=light, atmos=kw.pop('atmos', atm), bands=4 if kind == 'gas' else 0,
              craters=kind == 'moon', **kw)


# ------------------------------------------------------------------ motifs
def m_planet(cv, pal, kind=None, rings=False, moons=1):
    cx, cy, k = centre(cv)
    kind = kind or cv.rng.choice(['terra', 'desert', 'ice', 'gas', 'ocean', 'violet'])
    r = 170 * k
    if rings:
        cv.ring(cx, cy, r * 1.9, r * 0.45, pal['glow'], width=4 * k, tilt=-0.25, back_only=True, strength=0.5)
    planet_basic(cv, cx, cy, r, pal, kind)
    if rings:
        cv.ring(cx, cy, r * 1.9, r * 0.45, pal['glow'], width=4 * k, tilt=-0.25, front_only=True, strength=0.7)
    for i in range(moons):
        a = cv.rng.uniform(0, TAU)
        planet_basic(cv, cx + math.cos(a) * r * 1.7, cy + math.sin(a) * r * 0.9, r * 0.16, pal, 'moon')


def m_stargate(cv, pal):
    cx, cy, k = centre(cv)
    r = 185 * k
    S = cv.S
    # event horizon: rippling disc
    yy, xx = np.mgrid[0:cv.H, 0:cv.W].astype(np.float32) / S
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (r * 0.82)
    inside = np.clip((1 - d) * 40, 0, 1)
    wob = np.sin(np.arctan2(yy - cy, xx - cx) * 3) * 0.008
    rip = 0.5 + 0.5 * np.sin((d + wob) * 26)
    water = hexrgb('#3a8adf') * 0.6 + hexrgb(pal['glow']) * 0.4
    col = water * (0.3 + 0.55 * rip[..., None]) + hexrgb('#e8f6ff') * np.clip(1 - d, 0, 1)[..., None] ** 2.5 * 0.9
    cv.blend(col * 0.85, inside * 0.92)
    m, md = cv.mask()
    md.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=255)
    md.ellipse([(cx - r * 0.82) * S, (cy - r * 0.82) * S, (cx + r * 0.82) * S, (cy + r * 0.82) * S], fill=0)
    cv.silhouette(m, '#1a1d24', 1.0, 0.4)
    im, dd = cv.layer()
    for rr in (r, r * 0.82, r * 0.92):
        dd.ellipse([(cx - rr) * S, (cy - rr) * S, (cx + rr) * S, (cy + rr) * S], outline=rgb255('#8a8f9a', 0.5), width=S * 2)
    for i in range(39):
        a = TAU * i / 39
        dd.line([(cx + math.cos(a) * r * 0.84) * S, (cy + math.sin(a) * r * 0.84) * S, (cx + math.cos(a) * r * 0.9) * S, (cy + math.sin(a) * r * 0.9) * S], fill=rgb255(pal['glow'], 0.4), width=S)
    cv.add_glow(im, 0.6, bloom=(2, 6))
    im, dd = cv.layer()
    for i in range(9):
        a = TAU * i / 9 - math.pi / 2
        pts = rot([(-14, -10), (14, -10), (0, 16)], a - math.pi / 2, cx + math.cos(a) * r * 0.95, cy + math.sin(a) * r * 0.95)
        dd.polygon([(px * S * 1, py * S) for px, py in [(p[0], p[1]) for p in pts]], fill=rgb255(pal['accent']))
    cv.add_glow(im, 1.2)


def m_fleet(cv, pal, count=9, hull='cruiser'):
    cx, cy, k = centre(cv)
    rng = cv.rng
    ang = -0.32
    for i in range(count):
        row = i
        x = cx + 170 - row * 55 + rng.uniform(-20, 20) - 80
        y = cy - 140 + (i % 5) * 70 + rng.uniform(-12, 12)
        ln = rng.uniform(40, 80) if i else 150
        ship(cv, x, y, ln, ang, pal, hull='capital' if i == 0 else hull)


def m_capital(cv, pal, hull='capital', size=360):
    cx, cy, k = centre(cv)
    planet_basic(cv, cx + 230, cy + 260, 230, pal, cv.rng.choice(['terra', 'gas', 'ocean']))
    ship(cv, cx, cy, size * k, -0.18, pal, hull=hull)
    for i in range(4):
        ship(cv, cx - 220 + i * 70, cy - 150 + i * 30, 28, -0.18, pal, hull='fighter')


def m_station(cv, pal):
    cx, cy, k = centre(cv)
    S = cv.S
    planet_basic(cv, cx - 40, cy + 330, 260, pal, 'terra', city_lights=pal['accent'])
    R, ry = 165 * k, 62 * k
    cv.ring(cx, cy, R, ry, pal['glow'], width=10 * k, back_only=True, strength=0.45)
    m, md = cv.mask()
    md.rectangle([(cx - 14) * S, (cy - 120) * S, (cx + 14) * S, (cy + 90) * S], fill=255)
    md.ellipse([(cx - 50) * S, (cy - 34) * S, (cx + 50) * S, (cy + 34) * S], fill=255)
    for a in (0.0, math.pi):
        md.line([cx * S, cy * S, (cx + math.cos(a) * R) * S, (cy + math.sin(a) * ry) * S], fill=255, width=S * 8)
    cv.silhouette(m, '#0b1119', 0.98)
    im, d = cv.layer()
    for yy in range(-110, 90, 12):
        d.rectangle([(cx - 6) * S, (cy + yy) * S, (cx + 6) * S, (cy + yy + 3) * S], fill=rgb255(pal['accent'], 0.8))
    d.ellipse([(cx - 50) * S, (cy - 34) * S, (cx + 50) * S, (cy + 34) * S], outline=rgb255(pal['glow']), width=S * 2)
    cv.add_glow(im, 1.0)
    cv.ring(cx, cy, R, ry, pal['glow'], width=10 * k, front_only=True, strength=0.8)
    for i in range(3):
        ship(cv, cx - 260 + i * 40, cy - 60 - i * 40, 26, 0.3, pal, hull='hauler')


def m_shield_dome(cv, pal):
    cx, cy, k = centre(cv)
    S = cv.S
    horizon = 420
    skyline(cv, pal, horizon, x0=560, x1=1100, tall=0.8)
    # dome
    yy, xx = np.mgrid[0:cv.H, 0:cv.W].astype(np.float32) / S
    R = 300
    d = np.sqrt(((xx - cx) / R) ** 2 + ((yy - horizon) / (R * 0.95)) ** 2)
    shell = np.exp(-((d - 1) / 0.012) ** 2) + np.clip(1 - d, 0, 1) ** 0.5 * 0.08
    hexes = 0.5 + 0.5 * np.cos(xx / 9) * np.cos(yy / 9 + xx / 18)
    shell = shell * (yy < horizon) * (0.8 + 0.4 * hexes)
    cv.img += shell[..., None] * hexrgb(pal['glow']) * 1.1
    # incoming fire splashing
    for i in range(5):
        a = cv.rng.uniform(-2.6, -0.5)
        px, py = cx + math.cos(a) * R, horizon + math.sin(a) * R * 0.95
        beam(cv, px + math.cos(a) * 260, py + math.sin(a) * 260, px, py, pal['accent'], 2, 0.9)
        cv.flare(px, py, 4, hexrgb(pal['accent']), spikes=False)


def m_turrets(cv, pal):
    cx, cy, k = centre(cv)
    S = cv.S
    horizon = 430
    m, md = cv.mask()
    md.rectangle([0, horizon * S, cv.W, cv.H], fill=255)
    for i, x in enumerate([600, 780, 960, 1110]):
        sz = 1.0 + 0.25 * (i % 2)
        md.rectangle([(x - 40 * sz) * S, (horizon - 30 * sz) * S, (x + 40 * sz) * S, horizon * S], fill=255)
        md.ellipse([(x - 30 * sz) * S, (horizon - 62 * sz) * S, (x + 30 * sz) * S, (horizon - 10 * sz) * S], fill=255)
        tip = rot([(110 * sz, 0)], -0.75, x, horizon - 38 * sz)[0]
        md.line([x * S, (horizon - 38 * sz) * S, tip[0] * S, tip[1] * S], fill=255, width=int(12 * sz * S))
        beam(cv, tip[0], tip[1], tip[0] + 700 * math.cos(-0.75), tip[1] + 700 * math.sin(-0.75), pal['accent'], 2.5, 1.1)
    cv.silhouette(m, '#05080c', 0.99)
    for i in range(4):
        ship(cv, 700 + i * 120, 70 + (i % 2) * 40, 40, 2.6, pal, hull='fighter', trail=False)
        cv.flare(700 + i * 120, 70 + (i % 2) * 40, 6, hexrgb('#ffb060'), spikes=False)


def m_radar(cv, pal):
    cx, cy, k = centre(cv)
    S = cv.S
    r = 200 * k
    holo_circle(cv, cx, cy, r, pal, rings=4, strength=0.7)
    yy, xx = np.mgrid[0:cv.H, 0:cv.W].astype(np.float32) / S
    ang = (np.arctan2(yy - cy, xx - cx) + 0.6) % TAU
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    sweep = np.exp(-ang / 0.9) * (d < r)
    cv.img += sweep[..., None] * hexrgb(pal['glow']) * 0.55
    im, dd = cv.layer()
    dd.line([cx * S, cy * S, (cx + math.cos(-0.6) * r) * S, (cy + math.sin(-0.6) * r) * S], fill=rgb255(pal['glow']), width=S * 2)
    dd.line([(cx - r) * S, cy * S, (cx + r) * S, cy * S], fill=rgb255(pal['glow'], 0.3), width=S)
    dd.line([cx * S, (cy - r) * S, cx * S, (cy + r) * S], fill=rgb255(pal['glow'], 0.3), width=S)
    cv.add_glow(im, 0.9)
    for _ in range(9):
        a, rr = cv.rng.uniform(0, TAU), cv.rng.uniform(0.2, 0.95) * r
        cv.flare(cx + math.cos(a) * rr, cy + math.sin(a) * rr, 3, hexrgb(pal['accent']), spikes=False)


def m_vault(cv, pal):
    cx, cy, k = centre(cv)
    S = cv.S
    r = 190 * k
    m, md = cv.mask()
    md.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=255)
    cv.silhouette(m, '#151a22', 1.0)
    im, d = cv.layer()
    for rr in (r, r * 0.86, r * 0.55, r * 0.22):
        d.ellipse([(cx - rr) * S, (cy - rr) * S, (cx + rr) * S, (cy + rr) * S], outline=rgb255(pal['glow'], 0.9), width=S * 3)
    for i in range(12):
        a = TAU * i / 12
        d.rectangle([0, 0, 0, 0])
        p0 = (cx + math.cos(a) * r * 0.86, cy + math.sin(a) * r * 0.86)
        p1 = (cx + math.cos(a) * r * 1.04, cy + math.sin(a) * r * 1.04)
        d.line([p0[0] * S, p0[1] * S, p1[0] * S, p1[1] * S], fill=rgb255(pal['accent']), width=S * 10)
    for i in range(3):
        a = TAU * i / 3 + 0.3
        d.line([(cx + math.cos(a) * r * 0.22) * S, (cy + math.sin(a) * r * 0.22) * S, (cx + math.cos(a) * r * 0.55) * S, (cy + math.sin(a) * r * 0.55) * S], fill=rgb255(pal['glow']), width=S * 6)
    cv.add_glow(im, 1.0)


def m_crystals(cv, pal, market=False):
    cx, cy, k = centre(cv)
    S = cv.S
    rng = cv.rng
    for i in range(7):
        x = cx - 170 + i * 58 + rng.uniform(-10, 10)
        h = rng.uniform(110, 240) * k
        w = h * 0.28
        base = cy + 170
        pts = [(x, base - h), (x + w, base - h * 0.75), (x + w * 0.8, base), (x - w * 0.8, base), (x - w, base - h * 0.75)]
        m, md = cv.mask()
        md.polygon([(px * S, py * S) for px, py in pts], fill=255)
        col = pal['glow'] if i % 2 else pal['accent']
        cv.silhouette(m, col, 0.35)
        im, d = cv.layer()
        d.line([(px * S, py * S) for px, py in pts + [pts[0]]], fill=rgb255(col), width=S * 2)
        d.line([x * S, (base - h) * S, x * S, base * S], fill=rgb255(col, 0.5), width=S)
        cv.add_glow(im, 1.0)
    if market:
        im, d = cv.layer()
        pts = []
        v = cy - 40
        for i in range(30):
            v += rng.normal(-3, 14)
            pts.append(((cx - 300 + i * 20) * S, v * S))
        d.line(pts, fill=rgb255('#7affb0'), width=S * 3)
        cv.add_glow(im, 1.0)


def m_factory(cv, pal):
    planet_basic(cv, 980, 120, 70, pal, 'gas')
    skyline(cv, pal, 400, x0=420, tall=1.3, stacks=True)
    for x in (640, 820, 1010):
        beam(cv, x, 0, x, 300, pal['accent'], 1.5, 0.35)


def m_power(cv, pal):
    cx, cy, k = centre(cv)
    S = cv.S
    r = 85 * k
    cv.flare(cx, cy, 30, hexrgb(pal['accent']) * 0.9, spikes=False)
    holo_circle(cv, cx, cy, r * 1.6, pal, ticks=36, rings=2)
    rng = cv.rng
    im, d = cv.layer()
    for i in range(10):
        a = TAU * i / 10 + rng.uniform(-0.1, 0.1)
        x, y = cx + math.cos(a) * r * 0.6, cy + math.sin(a) * r * 0.6
        pts = [(x * S, y * S)]
        for s in range(14):
            x += math.cos(a) * 26 + rng.normal(0, 10)
            y += math.sin(a) * 26 + rng.normal(0, 10)
            pts.append((x * S, y * S))
        d.line(pts, fill=rgb255(pal['glow']), width=S * 2)
    cv.add_glow(im, 1.0, bloom=(3, 10, 30))
    # pylons
    m, md = cv.mask()
    for x in (500, 640, 1080):
        md.polygon([((x - 20) * S, 509 * S), (x * S, 330 * S), ((x + 20) * S, 509 * S)], fill=255)
        md.line([((x - 40) * S, 360 * S), ((x + 40) * S, 360 * S)], fill=255, width=S * 4)
    cv.silhouette(m, '#04070b', 0.95)


def m_tech_tree(cv, pal):
    cx, cy, k = centre(cv)
    hex_grid(cv, pal, strength=0.2)
    node_graph(cv, pal, cx, cy, spread=260, tree=True)


def m_network(cv, pal):
    cx, cy, k = centre(cv)
    node_graph(cv, pal, cx, cy, spread=300, n=34)
    cv.stars(120, 6)


def m_blueprint(cv, pal):
    cx, cy, k = centre(cv)
    S = cv.S
    im, d = cv.layer()
    for x in range(400, 1200, 24):
        d.line([x * S, 0, x * S, cv.H], fill=rgb255(pal['glow'], 0.12), width=1)
    for y in range(0, 509, 24):
        d.line([400 * S, y * S, cv.W, y * S], fill=rgb255(pal['glow'], 0.12), width=1)
    pts = [(cx + px * 300, cy + py * 300) for px, py in SHIP_HULLS['capital']]
    d.line([(px * S, py * S) for px, py in pts + [pts[0]]], fill=rgb255(pal['glow']), width=S * 2)
    for i in range(-3, 4):
        d.line([(cx + i * 60) * S, (cy - 110) * S, (cx + i * 60) * S, (cy + 110) * S], fill=rgb255(pal['glow'], 0.3), width=S)
    d.line([(cx - 240) * S, (cy + 140) * S, (cx + 300) * S, (cy + 140) * S], fill=rgb255(pal['accent']), width=S)
    for x in (cx - 240, cx + 300):
        d.line([x * S, (cy + 130) * S, x * S, (cy + 150) * S], fill=rgb255(pal['accent']), width=S)
    d.ellipse([(cx - 40) * S, (cy - 40) * S, (cx + 40) * S, (cy + 40) * S], outline=rgb255(pal['accent']), width=S)
    cv.add_glow(im, 0.9)


def m_crown(cv, pal):
    cx, cy, k = centre(cv)
    S = cv.S
    holo_circle(cv, cx, cy, 200 * k, pal, ticks=48, rings=2, strength=0.5)
    pts = [(-120, 60), (-140, -70), (-70, -10), (0, -110), (70, -10), (140, -70), (120, 60)]
    pts = [(cx + x * k, cy + y * k) for x, y in pts]
    m, md = cv.mask()
    md.polygon([(x * S, y * S) for x, y in pts], fill=255)
    md.rectangle([(cx - 125 * k) * S, (cy + 60 * k) * S, (cx + 125 * k) * S, (cy + 95 * k) * S], fill=255)
    cv.silhouette(m, pal['accent'], 0.4)
    im, d = cv.layer()
    d.line([(x * S, y * S) for x, y in pts], fill=rgb255(pal['accent']), width=S * 4)
    d.rectangle([(cx - 125 * k) * S, (cy + 60 * k) * S, (cx + 125 * k) * S, (cy + 95 * k) * S], outline=rgb255(pal['accent']), width=S * 4)
    for x, y in pts[1:-1:2] + [pts[3]]:
        d.ellipse([(x - 10) * S, (y - 10) * S, (x + 10) * S, (y + 10) * S], fill=rgb255(pal['glow']))
    cv.add_glow(im, 1.1)


def m_boss(cv, pal):
    cx, cy, k = centre(cv)
    S = cv.S
    r = 210 * k
    yy, xx = np.mgrid[0:cv.H, 0:cv.W].astype(np.float32) / S
    d = np.sqrt(((xx - cx) / r) ** 2 + ((yy - cy) / (r * 0.45)) ** 2)
    eye = np.clip(1 - d, 0, 1)
    iris = np.exp(-(np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (r * 0.28)) ** 2)
    pupil = np.exp(-(((xx - cx) / (r * 0.05)) ** 2 + ((yy - cy) / (r * 0.3)) ** 2))
    cv.img += (eye ** 0.4 * 0.25 + iris * 1.4)[..., None] * hexrgb(pal['accent'])
    cv.img *= (1 - np.clip(pupil * 1.5, 0, 0.97))[..., None]
    im, dd = cv.layer()
    for s in (-1, 1):
        for i in range(5):
            a = -0.9 + i * 0.3
            dd.line([(cx + s * r * 0.9) * S, cy * S, (cx + s * (r * 0.9 + 140 * math.cos(a))) * S, (cy + 160 * math.sin(a)) * S], fill=rgb255(pal['glow'], 0.6), width=S * 3)
    cv.add_glow(im, 0.8)


def m_galaxy(cv, pal):
    cx, cy, k = centre(cv)
    S = cv.S
    rng = cv.rng
    n = 9000
    arms = 3
    t = rng.random(n) ** 0.7
    arm = rng.integers(0, arms, n)
    ang = arm * TAU / arms + t * 7 + rng.normal(0, 0.28, n)
    rr = t * 260 * k
    x = cx + np.cos(ang) * rr
    y = cy + np.sin(ang) * rr * 0.42
    layer = np.zeros((cv.H, cv.W), np.float32)
    xi, yi = (x * S).astype(int), (y * S).astype(int)
    ok = (xi >= 0) & (xi < cv.W) & (yi >= 0) & (yi < cv.H)
    np.add.at(layer, (yi[ok], xi[ok]), 1.0)
    glow = gaussian(layer, 1) * 2 + gaussian(layer, 6) * 6 + gaussian(layer, 18) * 10
    cv.img += glow[..., None] * hexrgb(pal['glow']) * 0.6
    cv.flare(cx, cy, 16, hexrgb('#fff0d0'), spikes=False)


def gaussian(a, s):
    from scipy.ndimage import gaussian_filter
    return gaussian_filter(a, s)


def m_anvil(cv, pal):
    cx, cy, k = centre(cv)
    S = cv.S
    pts = [(-170, -60), (150, -60), (210, -40), (90, -10), (60, 40), (110, 90), (-110, 90), (-60, 40), (-90, -10), (-150, -20)]
    pts = [(cx + x, cy + 60 + y) for x, y in pts]
    cv.flare(cx, cy - 10, 26, hexrgb('#ff8a2a'), spikes=False)
    m, md = cv.mask()
    md.polygon([(x * S, y * S) for x, y in pts], fill=255)
    cv.silhouette(m, '#1a1410', 1.0)
    im, d = cv.layer()
    d.line([(x * S, y * S) for x, y in pts + [pts[0]]], fill=rgb255('#ff9a4a', 0.45), width=S * 2)
    d.line([(x * S, y * S) for x, y in pts[:3]], fill=rgb255('#ffd08a'), width=S * 4)
    # glowing ingot on the anvil face
    d.rounded_rectangle([(cx - 60) * S, (cy - 26) * S, (cx + 50) * S, (cy - 4) * S], radius=6 * S, fill=rgb255('#ffb050'))
    rng = cv.rng
    for _ in range(140):
        a = rng.uniform(-math.pi, 0)
        l = rng.uniform(20, 220)
        x0, y0 = cx, cy - 4
        d.line([(x0 + math.cos(a) * l * 0.7) * S, (y0 + math.sin(a) * l * 0.7) * S, (x0 + math.cos(a) * l) * S, (y0 + math.sin(a) * l) * S], fill=rgb255('#ffb04a', rng.uniform(0.5, 1)), width=S)
    cv.add_glow(im, 1.1)


def m_population(cv, pal):
    planet_basic(cv, 860, 600, 470, pal, 'terra', light=(0.9, -0.3, 0.3), city_lights=pal['accent'])
    for i in range(5):
        ship(cv, 640 + i * 110, 120 + (i % 2) * 30, 22, 0.1, pal, hull='hauler')


def m_leaderboard(cv, pal):
    cx, cy, k = centre(cv)
    S = cv.S
    m, md = cv.mask()
    im, d = cv.layer()
    for x, h, rank in ((cx - 150, 120, 2), (cx - 50, 180, 1), (cx + 50, 90, 3)):
        md.rectangle([(x) * S, (430 - h) * S, (x + 96) * S, 430 * S], fill=255)
        d.rectangle([(x) * S, (430 - h) * S, (x + 96) * S, 430 * S], outline=rgb255(pal['glow']), width=S * 2)
        for j in range(rank):
            d.ellipse([(x + 40 - j * 12 + (rank - 1) * 6) * S, (400 - h - 30) * S, (x + 56 - j * 12 + (rank - 1) * 6) * S, (400 - h - 14) * S], fill=rgb255(pal['accent']))
    cv.silhouette(m, '#0d121a', 0.95)
    cv.add_glow(im, 0.9)
    emblem_star(cv, cx - 2, 130, 40, pal)
    bars(cv, pal, cx + 200, 430, 22, [60, 110, 80, 160, 130], 0.6)


def m_terminal(cv, pal):
    cx, cy, k = centre(cv)
    S = cv.S
    rng = cv.rng
    im, d = cv.layer()
    for panel in range(3):
        x0 = 520 + panel * 230
        y0 = 70 + (panel % 2) * 40
        d.rectangle([x0 * S, y0 * S, (x0 + 200) * S, (y0 + 320) * S], outline=rgb255(pal['glow'], 0.8), width=S * 2)
        d.rectangle([x0 * S, y0 * S, (x0 + 200) * S, (y0 + 18) * S], fill=rgb255(pal['glow'], 0.35))
        for row in range(24):
            w = rng.uniform(30, 170)
            d.rectangle([(x0 + 10) * S, (y0 + 28 + row * 12) * S, (x0 + 10 + w) * S, (y0 + 32 + row * 12) * S], fill=rgb255(pal['accent'] if rng.random() < 0.15 else pal['glow'], 0.55))
    cv.add_glow(im, 0.8)


def m_clock(cv, pal):
    cx, cy, k = centre(cv)
    S = cv.S
    r = 190 * k
    holo_circle(cv, cx, cy, r, pal, ticks=60, rings=2)
    im, d = cv.layer()
    for i in range(12):
        a = TAU * i / 12
        d.line([(cx + math.cos(a) * r * 0.78) * S, (cy + math.sin(a) * r * 0.78) * S, (cx + math.cos(a) * r * 0.9) * S, (cy + math.sin(a) * r * 0.9) * S], fill=rgb255(pal['accent']), width=S * 4)
    d.line([cx * S, cy * S, (cx + r * 0.55 * math.cos(-1.1)) * S, (cy + r * 0.55 * math.sin(-1.1)) * S], fill=rgb255(pal['accent']), width=S * 6)
    d.line([cx * S, cy * S, (cx + r * 0.8 * math.cos(0.5)) * S, (cy + r * 0.8 * math.sin(0.5)) * S], fill=rgb255(pal['glow']), width=S * 3)
    cv.add_glow(im, 1.0)
    cv.flare(cx, cy, 6, hexrgb(pal['accent']), spikes=False)


def m_hazard(cv, pal):
    planet_basic(cv, 860, 260, 150, pal, 'lava')
    rng = cv.rng
    S = cv.S
    for _ in range(26):
        x, y, r = rng.uniform(450, 1200), rng.uniform(0, 509), rng.uniform(5, 28)
        pts = [(x + math.cos(a) * r * rng.uniform(0.7, 1.2), y + math.sin(a) * r * rng.uniform(0.7, 1.2)) for a in np.linspace(0, TAU, 9)]
        m, md = cv.mask()
        md.polygon([(px * S, py * S) for px, py in pts], fill=255)
        cv.silhouette(m, '#1a1410', 1.0)
        im, d = cv.layer()
        d.line([(px * S, py * S) for px, py in pts[1:5]], fill=rgb255('#ff8a40', 0.6), width=S)
        d.line([(x - r * 4) * S, (y - r * 2) * S, (x - r) * S, (y - r * 0.5) * S], fill=rgb255('#ff7a30', 0.3), width=S * 2)
        cv.add_glow(im, 0.7)


def m_artifact(cv, pal):
    cx, cy, k = centre(cv)
    S = cv.S
    cv.flare(cx, cy, 20, hexrgb(pal['accent']) * 0.6, spikes=True)
    pts = [(0, -170), (70, -40), (40, 130), (-40, 130), (-70, -40)]
    pts = [(cx + x * k, cy + y * k) for x, y in pts]
    m, md = cv.mask()
    md.polygon([(x * S, y * S) for x, y in pts], fill=255)
    cv.silhouette(m, pal['glow'], 0.45)
    im, d = cv.layer()
    d.line([(x * S, y * S) for x, y in pts + [pts[0]]], fill=rgb255(pal['glow']), width=S * 3)
    for p in pts:
        d.line([cx * S, (cy - 10) * S, p[0] * S, p[1] * S], fill=rgb255(pal['glow'], 0.5), width=S)
    cv.add_glow(im, 1.2)
    holo_circle(cv, cx, cy + 150 * k, 120 * k, pal, ticks=40, rings=2, strength=0.5)


def m_moon_base(cv, pal):
    planet_basic(cv, 1000, 110, 80, pal, 'terra')
    cv.sphere(820, 900, 560, ['#2a2a30', '#55555d', '#85858d'], light=(-0.4, -0.9, 0.3), craters=True)
    S = cv.S
    im, d = cv.layer()
    m, md = cv.mask()
    for x, r in ((620, 40), (720, 60), (850, 34), (960, 50)):
        y = 380 - r * 0.2
        md.pieslice([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], 180, 360, fill=255)
        d.arc([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], 180, 360, fill=rgb255(pal['glow']), width=S * 2)
    md.rectangle([1050 * S, 260 * S, 1058 * S, 380 * S], fill=255)
    cv.silhouette(m, '#0d1218', 0.9)
    d.ellipse([1040 * S, 250 * S, 1068 * S, 270 * S], outline=rgb255(pal['accent']), width=S * 2)
    cv.add_glow(im, 1.0)


def m_miners(cv, pal):
    rng = cv.rng
    S = cv.S
    for _ in range(14):
        x, y, r = rng.uniform(520, 1200), rng.uniform(40, 480), rng.uniform(14, 60)
        cv.sphere(x, y, r, ['#2a2018', '#5a4632', '#8a6a48'], craters=True, light=(-0.5, -0.5, 0.7))
    for i in range(3):
        x, y = 650 + i * 170, 180 + (i % 2) * 120
        ship(cv, x, y, 70, 0.2, pal, hull='hauler', trail=False)
        beam(cv, x + 50, y + 10, x + 120, y + 60, pal['accent'], 2, 0.8)


def m_comms(cv, pal):
    cx, cy, k = centre(cv)
    S = cv.S
    m, md = cv.mask()
    md.pieslice([(cx - 260) * S, (cy - 60) * S, (cx - 60) * S, (cy + 140) * S], 120, 300, fill=255)
    md.line([(cx - 160) * S, (cy + 40) * S, (cx - 140) * S, (cy + 260) * S], fill=255, width=S * 12)
    cv.silhouette(m, '#0b1018', 0.98)
    im, d = cv.layer()
    for i in range(1, 7):
        r = i * 55
        d.arc([(cx - 150 - r) * S, (cy - r) * S, (cx - 150 + r) * S, (cy + r) * S], -55, 15, fill=rgb255(pal['glow'], 1 - i * 0.12), width=S * 3)
    cv.add_glow(im, 1.0)
    holo_circle(cv, cx + 200, cy - 90, 50, pal, ticks=24, rings=1, strength=0.6)


def m_gears(cv, pal):
    cx, cy, k = centre(cv)
    S = cv.S
    im, d = cv.layer()
    for gx, gy, r, teeth in ((cx - 60, cy - 30, 120, 16), (cx + 130, cy + 110, 70, 10), (cx + 150, cy - 140, 50, 8)):
        pts = []
        for i in range(teeth * 4 + 1):
            a = TAU * i / (teeth * 4)
            rr = r * (1.0 if (i // 2) % 2 == 0 else 0.84)
            pts.append(((gx + math.cos(a) * rr) * S, (gy + math.sin(a) * rr) * S))
        d.line(pts, fill=rgb255(pal['glow']), width=S * 3)
        d.ellipse([(gx - r * 0.35) * S, (gy - r * 0.35) * S, (gx + r * 0.35) * S, (gy + r * 0.35) * S], outline=rgb255(pal['accent']), width=S * 3)
    cv.add_glow(im, 1.0)


def m_sanctuary(cv, pal):
    cx, cy, k = centre(cv)
    planet_basic(cv, cx, cy, 130, pal, 'ocean')
    S = cv.S
    yy, xx = np.mgrid[0:cv.H, 0:cv.W].astype(np.float32) / S
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / 200
    shell = np.exp(-((d - 1) / 0.015) ** 2) + np.clip(1 - d, 0, 1) * 0.12 * (d > 0.66)
    cv.img += shell[..., None] * hexrgb(pal['glow'])


def m_ascension(cv, pal):
    cx, cy, k = centre(cv)
    S = cv.S
    yy, xx = np.mgrid[0:cv.H, 0:cv.W].astype(np.float32) / S
    col = np.exp(-((xx - cx) / 40) ** 2) * 1.4 + np.exp(-((xx - cx) / 130) ** 2) * 0.4
    cv.img += col[..., None] * hexrgb(pal['accent'])
    for i in range(4):
        cv.ring(cx, cy + 160 - i * 90, 150 - i * 20, 26, pal['glow'], width=3, strength=0.7)
    cv.flare(cx, 40, 10, hexrgb('#ffffff'))


def m_biodome(cv, pal):
    cx, cy, k = centre(cv)
    S = cv.S
    horizon = 410
    m, md = cv.mask()
    md.rectangle([0, horizon * S, cv.W, cv.H], fill=255)
    cv.silhouette(m, '#06090c', 0.98)
    yy, xx = np.mgrid[0:cv.H, 0:cv.W].astype(np.float32) / S
    for dx, R in ((cx - 90, 170), (cx + 170, 110)):
        d = np.sqrt(((xx - dx) / R) ** 2 + ((yy - horizon) / R) ** 2)
        inside = (d < 1) & (yy < horizon)
        cv.img += (inside * 0.12)[..., None] * hexrgb('#5aff9a')
        cv.img += (np.exp(-((d - 1) / 0.01) ** 2) * (yy < horizon))[..., None] * hexrgb(pal['glow'])
        rng = cv.rng
        im, dd = cv.layer()
        for _ in range(int(R / 4)):
            tx = rng.uniform(dx - R * 0.8, dx + R * 0.8)
            th = rng.uniform(20, R * 0.6)
            dd.line([tx * S, horizon * S, tx * S, (horizon - th) * S], fill=rgb255('#3aff8a', 0.5), width=S * 2)
            dd.ellipse([(tx - 10) * S, (horizon - th - 10) * S, (tx + 10) * S, (horizon - th + 6) * S], fill=rgb255('#3aff8a', 0.4))
        cv.add_glow(im, 0.6)


def m_wormhole(cv, pal):
    cx, cy, k = centre(cv)
    S = cv.S
    yy, xx = np.mgrid[0:cv.H, 0:cv.W].astype(np.float32) / S
    dx, dy = xx - cx, (yy - cy) * 1.4
    d = np.sqrt(dx ** 2 + dy ** 2)
    a = np.arctan2(dy, dx)
    swirl = 0.5 + 0.5 * np.sin(a * 4 + np.log(d + 1) * 7)
    inten = np.exp(-d / 150) * (0.4 + 0.8 * swirl)
    cv.img += inten[..., None] * hexrgb(pal['glow']) * 1.2
    cv.img *= (1 - np.exp(-(d / 26) ** 2) * 0.95)[..., None]


def m_handshake(cv, pal):
    # two allied capital ships meeting across a holo-table
    cx, cy, k = centre(cv)
    holo_circle(cv, cx, cy + 40, 150, pal, ticks=48, rings=3, strength=0.6)
    ship(cv, cx - 190, cy - 80, 150, 0.05, pal, hull='capital')
    p2 = dict(pal, glow=pal['accent'], accent=pal['glow'])
    ship(cv, cx + 190, cy - 20, 150, math.pi - 0.05, p2, hull='capital')


def m_news(cv, pal):
    m_terminal(cv, pal)
    m_comms(cv, pal)


def m_profile(cv, pal):
    cx, cy, k = centre(cv)
    S = cv.S
    holo_circle(cv, cx, cy, 190 * k, pal, ticks=60, rings=3)
    m, md = cv.mask()
    md.ellipse([(cx - 55) * S, (cy - 120) * S, (cx + 55) * S, (cy - 10) * S], fill=255)
    md.pieslice([(cx - 120) * S, (cy) * S, (cx + 120) * S, (cy + 240) * S], 180, 360, fill=255)
    cv.silhouette(m, pal['glow'], 0.35)
    im, d = cv.layer()
    d.ellipse([(cx - 55) * S, (cy - 120) * S, (cx + 55) * S, (cy - 10) * S], outline=rgb255(pal['glow']), width=S * 3)
    d.arc([(cx - 120) * S, (cy) * S, (cx + 120) * S, (cy + 240) * S], 180, 360, fill=rgb255(pal['glow']), width=S * 3)
    cv.add_glow(im, 1.0)


def m_cards(cv, pal):
    cx, cy, k = centre(cv)
    S = cv.S
    for i, a in enumerate((-0.35, -0.12, 0.12, 0.35)):
        w, h = 120, 180
        pts = rot([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], a, cx - 60 + i * 50, cy + 20 + abs(a) * 80)
        m, md = cv.mask()
        md.polygon([(x * S, y * S) for x, y in pts], fill=255)
        cv.silhouette(m, '#121822', 0.97)
        im, d = cv.layer()
        d.line([(x * S, y * S) for x, y in pts + [pts[0]]], fill=rgb255(pal['accent'] if i == 3 else pal['glow']), width=S * 3)
        cv.add_glow(im, 0.9)
    emblem_star(cv, cx + 100, cy + 30, 36, pal, 6)


def m_store(cv, pal):
    m_crystals(cv, pal)
    cv.flare(1000, 120, 14, hexrgb(pal['accent']))


def m_invasion(cv, pal):
    planet_basic(cv, 900, 620, 440, pal, 'desert')
    rng = cv.rng
    for i in range(10):
        x, y = 560 + i * 60 + rng.uniform(-20, 20), 60 + rng.uniform(0, 160)
        ship(cv, x, y, 30, 1.2, pal, hull='fighter')


def m_codex(cv, pal):
    cx, cy, k = centre(cv)
    S = cv.S
    im, d = cv.layer()
    for i in range(5):
        x0 = cx - 220 + i * 90
        h = 240 - abs(i - 2) * 30
        d.rectangle([x0 * S, (cy - h / 2) * S, (x0 + 70) * S, (cy + h / 2) * S], outline=rgb255(pal['glow'], 0.9), width=S * 2)
        for r in range(int(h / 16)):
            d.line([(x0 + 10) * S, (cy - h / 2 + 14 + r * 14) * S, (x0 + 60) * S, (cy - h / 2 + 14 + r * 14) * S], fill=rgb255(pal['glow'], 0.35), width=S)
    cv.add_glow(im, 0.8)
    emblem_star(cv, cx, cy - 170, 30, pal, 8, 0.9)


def m_missions(cv, pal):
    cx, cy, k = centre(cv)
    S = cv.S
    planet_basic(cv, cx + 180, cy + 120, 110, pal, 'violet')
    im, d = cv.layer()
    pts = [(560, 420), (680, 300), (760, 340), (880, 200), (1000, 160)]
    d.line([(x * S, y * S) for x, y in pts], fill=rgb255(pal['accent']), width=S * 3)
    for x, y in pts:
        d.ellipse([(x - 9) * S, (y - 9) * S, (x + 9) * S, (y + 9) * S], outline=rgb255(pal['glow']), width=S * 3)
    cv.add_glow(im, 1.0)


def m_mercenary(cv, pal):
    rng = cv.rng
    cx, cy, k = centre(cv)
    for i in range(6):
        ship(cv, cx - 220 + i * 80, cy - 150 + rng.uniform(0, 300), rng.uniform(40, 90), math.pi + rng.uniform(-0.3, 0.3), pal, hull=rng.choice(['fighter', 'cruiser']))
    cv.flare(cx + 260, cy - 160, 10, hexrgb(pal['accent']))


def m_dev(cv, pal):
    m_terminal(cv, pal)
    emblem_star(cv, 1050, 120, 40, pal)


def m_universe(cv, pal):
    rng = cv.rng
    spots = [(640, 140), (820, 330), (980, 130), (1120, 360), (720, 430)]
    for sx, sy in spots:
        x, y, s = sx + rng.uniform(-30, 30), sy + rng.uniform(-25, 25), rng.uniform(0.4, 0.75)
        S = cv.S
        n = 2500
        t = rng.random(n) ** 0.7
        arm = rng.integers(0, 2, n)
        ang = arm * math.pi + t * 6 + rng.normal(0, 0.3, n)
        rr = t * 200 * s
        xs, ys = x + np.cos(ang) * rr, y + np.sin(ang) * rr * 0.5
        layer = np.zeros((cv.H, cv.W), np.float32)
        xi, yi = (xs * S).astype(int), (ys * S).astype(int)
        ok = (xi >= 0) & (xi < cv.W) & (yi >= 0) & (yi < cv.H)
        np.add.at(layer, (yi[ok], xi[ok]), 1.0)
        cv.img += (gaussian(layer, 1) * 2 + gaussian(layer, 8) * 6)[..., None] * hexrgb(pal['glow'] if rng.random() < 0.5 else pal['accent']) * 0.6


MOTIFS = {name[2:]: fn for name, fn in globals().items() if name.startswith('m_')}
