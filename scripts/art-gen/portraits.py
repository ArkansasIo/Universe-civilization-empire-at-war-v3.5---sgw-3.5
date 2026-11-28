"""Square 512x512 content portraits for collections that had no art.

    python3 scripts/art-gen/portraits.py

Then run `node scripts/art-gen/gen-content-index.mjs` so contentImages.ts lists them.
"""
from __future__ import annotations

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from motifs import holo_circle, rgb255  # noqa: E402
from render_lib import Canvas, hexrgb, seed_of  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))


def capitol(cv, pal):
    """Seat of government: domed senate hall on a plinth, under a holo crest."""
    S = cv.S
    cx, base = 256, 400
    cv.sphere(256, 660, 330, ['#06121e', '#0c2234', '#142e2a'], light=(0.1, -0.9, -0.15), atmos=pal['glow'])
    m, md = cv.mask()
    md.rectangle([(cx - 170) * S, (base - 18) * S, (cx + 170) * S, base * S], fill=255)
    md.rectangle([(cx - 150) * S, (base - 34) * S, (cx + 150) * S, (base - 18) * S], fill=255)
    md.rectangle([(cx - 130) * S, (base - 150) * S, (cx + 130) * S, (base - 132) * S], fill=255)
    md.polygon([((cx - 140) * S, (base - 150) * S), (cx * S, (base - 190) * S), ((cx + 140) * S, (base - 150) * S)], fill=255)
    for i in range(8):
        x = cx - 115 + i * 32.8
        md.rectangle([(x - 7) * S, (base - 132) * S, (x + 7) * S, (base - 34) * S], fill=255)
    md.rectangle([(cx - 60) * S, (base - 220) * S, (cx + 60) * S, (base - 186) * S], fill=255)
    md.pieslice([(cx - 62) * S, (base - 285) * S, (cx + 62) * S, (base - 160) * S], 180, 360, fill=255)
    md.rectangle([(cx - 2) * S, (base - 320) * S, (cx + 2) * S, (base - 284) * S], fill=255)
    cv.silhouette(m, '#0c1118', 1.0)
    im, d = cv.layer()
    # rim light on the dome, pediment and steps
    d.arc([(cx - 62) * S, (base - 285) * S, (cx + 62) * S, (base - 160) * S], 182, 358, fill=rgb255(pal['accent']), width=S * 3)
    for i in range(1, 4):
        d.arc([(cx - 62 + i * 15) * S, (base - 285) * S, (cx + 62 - i * 15) * S, (base - 160) * S], 182, 358, fill=rgb255(pal['accent'], 0.35), width=S)
    d.line([((cx - 140) * S, (base - 150) * S), (cx * S, (base - 190) * S), ((cx + 140) * S, (base - 150) * S)], fill=rgb255(pal['accent'], 0.8), width=S * 2)
    d.line([((cx - 170) * S, (base - 18) * S), ((cx + 170) * S, (base - 18) * S)], fill=rgb255(pal['glow'], 0.6), width=S * 2)
    # lit windows between the columns
    for i in range(7):
        x = cx - 99 + i * 32.8
        d.rectangle([(x - 6) * S, (base - 110) * S, (x + 6) * S, (base - 50) * S], fill=rgb255(pal['accent'], 0.16))
    d.ellipse([(cx - 6) * S, (base - 330) * S, (cx + 6) * S, (base - 318) * S], fill=rgb255(pal['glow']))
    cv.add_glow(im, 1.0)
    holo_circle(cv, cx, 150, 96, pal, ticks=48, rings=2, strength=0.55)
    # banner light shafts
    for x in (cx - 190, cx + 190):
        yy = __import__('numpy').mgrid[0:cv.H, 0:cv.W][1].astype('float32') / S
        cv.img += (__import__('numpy').exp(-((yy - x) / 10) ** 2) * 0.12)[..., None] * hexrgb(pal['glow'])


PORTRAITS = {
    ('workforce_branches', 'government'): (capitol, dict(neb=('#6a1a0a', '#1a2a4a', '#8a3a1a'), glow='#ff9a5a', accent='#ffd27a')),
}


if __name__ == '__main__':
    for (collection, item), (fn, pal) in PORTRAITS.items():
        cv = Canvas(512, 512, seed_of(f'{collection}:{item}'))
        cv.nebula(*pal['neb'], dark_left=False)
        cv.stars(500, 4)
        fn(cv, {'glow': pal['glow'], 'alt': pal['neb'][1], 'accent': pal['accent']})
        out = os.path.join(ROOT, 'public', 'images', 'content', collection, f'{item}.webp')
        cv.finish(out)
        print(os.path.relpath(out, ROOT))
