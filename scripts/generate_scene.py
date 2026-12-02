#!/usr/bin/env python3
"""
Generate the profile's landscape hero -- as an iteration engine.

Iteration 1 is the scene that shipped: the frozen generator kept in
``scene_v1.py``. Iterations 2-10 rebuild it layer by layer, cumulatively, so
``--iteration N`` literally means "the scene after N rounds of work" and
``--iteration 10`` is where it ends up. Seasons are an axis on top of that:
the engine only learns about them at iteration 9.

    python3 scripts/generate_scene.py                       # iteration 10, winter
    python3 scripts/generate_scene.py --iteration 4         # the build-up
    python3 scripts/generate_scene.py --season autumn       # seasonal palette
    python3 scripts/generate_scene.py --season auto         # from today's date
    python3 scripts/generate_scene.py --frames DIR --fps 12.5
    python3 scripts/generate_scene.py --check

Stdlib only, deterministic, offline. Every animated period divides LOOP, so
the WebP repeats without a jump cut.
"""

import argparse
import datetime
import math
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from scene_v1 import build as build_v1  # noqa: E402  (frozen iteration 1)

ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'assets', 'scene.svg')

W, H = 1440, 560
LOOP = 4.8
BASE = 388

MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
SERIF = ("'Iowan Old Style', 'Palatino Linotype', Palatino, 'Book Antiqua', "
         "Georgia, serif")

INK = '#e9eef5'
DIM = '#8ea3b6'
AMBER = '#f0a95c'

# --------------------------------------------------------------------------
# the ladder
# --------------------------------------------------------------------------
# Each stage turns a system on; nothing is ever turned back off, so iteration
# N is always iteration N-1 plus one more layer of work.
THRESH = {
    'depth': 2,      # aerial perspective, horizon glow, four tonal steps
    'light': 3,      # directional moonlight, rim light, moon phase + craters
    'ground': 4,     # sculpted snowfield, sparkle, pond ice, drift shadows
    'cabin': 5,      # log courses, doors, icicles, roof load, window interiors
    'smoke': 6,      # physically-plausible plume: warm -> cool, embers
    'weather': 7,    # 3-layer parallax, wind field, spindrift, real loop
    'grade': 8,      # grain, split tone, bloom, cloud streaks
    'seasons': 9,    # season engine: palette, foliage, precipitation, ground
    'final': 10,     # framing, composition, contrast pass
}

STAGE_NOTES = [
    (1, 'base', 'the scene that shipped - flat fills, three ridges, five marks'),
    (2, 'depth', 'aerial perspective: horizon glow, tonal recession, four ranges'),
    (3, 'light', 'directional moonlight: rim light, lit slopes, a real moon'),
    (4, 'ground', 'sculpted snowfield, sparkle, pond ice, drift shadows'),
    (5, 'cabin', 'log courses, eave icicles, roof load, lit interiors'),
    (6, 'smoke', 'plume that cools as it rises, embers off the chimney'),
    (7, 'weather', 'parallax snow, wind field, spindrift, seamless loop'),
    (8, 'grade', 'grain, split tone, bloom, cloud streaks across the moon'),
    (9, 'seasons', 'spring / summer / autumn / winter as one parameter'),
    (10, 'final', 'framing pines, low mist, contrast + composition pass'),
]

SEASON_ORDER = ('spring', 'summer', 'autumn', 'winter')


# --------------------------------------------------------------------------
# palettes
# --------------------------------------------------------------------------
def season_cfg(name):
    """Every colour the scene needs, for one season, still at night."""
    c = {
        'winter': dict(
            sky=('#02060c', '#050d18', '#081621', '#0e2030'),
            glow='#1d3f5c',
            far=('#1d3852', '#8ba6bd'), deep=('#162c40', '#4d7593'),
            mid=('#0e1c2b', '#3c5c7a'),
            near=('#061019', '#27435c'),
            snow=('#DCE7F1', '#93aec6'),
            land=('#08111a', '#0b1922', '#0f1f2b', '#15303f'),
            tree_far='#08131b', tree_near='#03080c', canopy='#0a1a22',
            canopy_lit='#2b4f66',
            warm=('#ffb454', '#ffe0ae'),
            mist='#0a1a28', precip='snow', ground='snow',
            moon=(1206, 96, 33, '#e8f1fb', '#c9d9e7'),
            smoke=('#9fb2c2', '#43566a'), leaf=('#dbe9f5', '#a8c0d4'),
        ),
        'spring': dict(
            sky=('#02060c', '#051018', '#0a2029', '#123240'),
            glow='#2a6675',
            far=('#1b3547', '#6d9cb2'), deep=('#16283a', '#4d7f96'),
            mid=('#10222e', '#40738a'),
            near=('#0b1720', '#2a4f63'),
            snow=('#f2f8ff', '#a8c6d8'),
            land=('#0a1417', '#102021', '#162b25', '#1d3a2c'),
            tree_far='#0b1a19', tree_near='#050e0c', canopy='#14361f',
            canopy_lit='#3f8a4a',
            warm=('#ffc07a', '#ffe9c7'),
            mist='#0e2630', precip='petal', ground='thaw',
            moon=(1198, 110, 31, '#eaf3fb', '#c9d9e7'),
            smoke=('#a7b8c4', '#4c6070'), leaf=('#f4c2d0', '#fbe5ea'),
        ),
        'summer': dict(
            sky=('#010508', '#030c13', '#061a21', '#0a2b33'),
            glow='#1c5c60',
            far=('#16303b', '#5a93a2'), deep=('#0f2530', '#3f7a8a'),
            mid=('#0c1f26', '#357387'),
            near=('#08141a', '#21505a'),
            snow=('#e2f0f8', '#93b6c6'),
            land=('#07130f', '#0b1c14', '#0f2418', '#173a24'),
            tree_far='#071410', tree_near='#030a07', canopy='#0f2c1b',
            canopy_lit='#2f7a44',
            warm=('#ffb454', '#ffe0ae'),
            mist='#0a2430', precip='firefly', ground='grass',
            moon=(1216, 86, 30, '#eef6ff', '#cfe0ec'),
            smoke=('#93a6b2', '#3d5060'), leaf=('#cfe8a8', '#9fd07a'),
        ),
        'autumn': dict(
            sky=('#040306', '#08060d', '#140e13', '#221511'),
            glow='#6f3a1e',
            far=('#241b22', '#a07864'), deep=('#1e171e', '#6b4c44'),
            mid=('#140e13', '#6d4835'),
            near=('#0c090c', '#4a2e22'),
            snow=('#f2eee4', '#b19a86'),
            land=('#100b08', '#1a120c', '#241811', '#33231a'),
            tree_far='#140d0a', tree_near='#080505', canopy='#4a2c14',
            canopy_lit='#8a5a2a',
            warm=('#ffb454', '#ffe0ae'),
            mist='#241610', precip='leaf', ground='litter',
            moon=(1148, 148, 38, '#ffd9a8', '#e5b478'),
            smoke=('#a89a8c', '#4a3a32'), leaf=('#d8873a', '#b4612a'),
        ),
    }[name]
    c['name'] = name
    return c


def season_for(date):
    m = date.month
    if m in (3, 4, 5):
        return 'spring'
    if m in (6, 7, 8):
        return 'summer'
    if m in (9, 10, 11):
        return 'autumn'
    return 'winter'


# --------------------------------------------------------------------------
# geometry helpers (shared with the look of iteration 1 on purpose)
# --------------------------------------------------------------------------
# Ranges are a ridged multifractal heightfield, not a row of cones. Peaks come
# out of the noise; an envelope per range decides how tall it runs across the
# frame, which is also how the wordmark keeps open sky - the near ranges are
# deliberately low on the left third.
def _hash01(i, seed):
    x = (i * 374761393 + seed * 668265263) & 0xFFFFFFFF
    x = ((x ^ (x >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((x ^ (x >> 16)) & 0xFFFFFF) / float(0xFFFFFF)


def vnoise(x, freq, seed):
    """Smooth 1D value noise in 0..1."""
    u = x * freq
    i0 = math.floor(u)
    f = u - i0
    a = _hash01(int(i0), seed)
    b = _hash01(int(i0) + 1, seed)
    t = f * f * (3.0 - 2.0 * f)
    return a + (b - a) * t


def ridge_noise(x, seed, octaves=5, freq=1.0 / 420.0, persistence=0.52):
    """Ridged multifractal in 0..1: crests where the noise crosses 0.5."""
    total = 0.0
    amp = 1.0
    norm = 0.0
    for k in range(octaves):
        n = vnoise(x, freq * (2.0 ** k), seed + k * 31)
        r = 1.0 - abs(2.0 * n - 1.0)
        total += amp * r * r
        norm += amp
        amp *= persistence
    return total / norm


def _smoothstep(t):
    if t <= 0.0:
        return 0.0
    if t >= 1.0:
        return 1.0
    return t * t * (3.0 - 2.0 * t)


# seed, base offset from the ground line, low, high, frequency, power, envelope
RANGES = {
    # far ranges keep their high-frequency detail (they read as sharp, distant
    # alpine peaks); the nearer a range is, the fewer octaves and the softer its
    # persistence, so the foreground reads as rounded, weathered ridges.
    'deep': dict(seed=17, base=-30, lo=8, hi=150, freq=1 / 340.0, power=1.0,
                 env=(0.46, 260, 1180), oct=5, pers=0.50, passes=1,
                 peaks=[(90, 96, 300, 260, 1.5), (470, 128, 260, 330, 1.45),
                        (840, 108, 300, 250, 1.5), (1180, 132, 280, 300, 1.4),
                        (1450, 92, 240, 280, 1.55)]),
    'far': dict(seed=41, base=0, lo=6, hi=282, freq=1 / 250.0, power=1.0,
                env=(0.18, 210, 1100), oct=5, pers=0.52, passes=1,
                peaks=[(96, 150, 250, 200, 1.55), (330, 118, 190, 260, 1.7),
                       (508, 214, 240, 300, 1.4), (742, 262, 300, 200, 1.5),
                       (980, 196, 220, 180, 1.6), (1152, 150, 180, 240, 1.75),
                       (1332, 236, 270, 190, 1.45), (1470, 176, 200, 230, 1.6)]),
    'mid': dict(seed=73, base=10, lo=4, hi=176, freq=1 / 150.0, power=1.0,
                env=(0.28, 170, 1230), oct=3, pers=0.34, passes=2,
                peaks=[(-30, 74, 240, 190, 1.6), (210, 52, 180, 250, 1.8),
                       (360, 104, 250, 170, 1.45), (600, 62, 180, 240, 1.7),
                       (776, 126, 260, 180, 1.4), (1000, 78, 190, 250, 1.75),
                       (1150, 138, 240, 170, 1.35), (1320, 92, 180, 260, 1.7),
                       (1470, 118, 230, 190, 1.5)]),
    'near': dict(seed=109, base=18, lo=4, hi=70, freq=1 / 210.0, power=1.0,
                 env=(0.55, 120, 1300), oct=2, pers=0.28, passes=2,
                 peaks=[(-70, 42, 270, 210, 1.6), (150, 26, 190, 260, 1.9),
                        (360, 50, 260, 190, 1.5), (560, 22, 180, 270, 2.0),
                        (740, 44, 270, 200, 1.55), (950, 34, 200, 250, 1.8),
                        (1130, 52, 260, 190, 1.5), (1320, 30, 190, 260, 1.9),
                        (1460, 46, 250, 210, 1.6)]),
}


CABIN_X, CABIN_BASE, CABIN_W, CABIN_H = 986, 402, 126, 62
ROOF_H = 40
CHIM_X = CABIN_X + CABIN_W - 42
CHIM_TOP = CABIN_BASE - CABIN_H - ROOF_H + 2

STARS = 250
BRIGHT = 46
MILKY = 320


def y_at(x, r):
    """Silhouette height of a range at x (screen y).

    Peaks carry the alpine form - a max of asymmetric concave falloffs, which is
    what gives a crisp summit and a long shoulder. The ridged noise is only a
    small perturbation on top (6%), so the outline is not a row of identical
    cones but is still unmistakably a mountain range.
    """
    best = 0.0
    for px, ph, wl, wr, sharp in r['peaks']:
        w = wl if x < px else wr
        if w <= 0:
            continue
        d = abs(x - px) / w
        if d < 1.0:
            h = ph * (1.0 - d) ** sharp
            if h > best:
                best = h
    if best > 8:
        n = ridge_noise(x, r['seed'], r.get('oct', 3), r['freq'], 0.5) - 0.36
        best += n * best * 0.16
    floor, x0, x1 = r['env']
    best *= floor + (1.0 - floor) * _smoothstep((x - x0) / (x1 - x0))
    return (BASE + r['base']) - r['lo'] - best


def ridge_pts(r, x0=-40, x1=W + 40, step=6, smooth=True):
    """Sample the silhouette, then binomial-smooth it.

    Raw octave noise puts a kink every few pixels, which reads as a zigzag
    outline rather than a ridge. One 5-tap pass removes the kinks and leaves the
    summits where they were.
    """
    base = BASE + r['base']
    xs = []
    x = float(x0)
    while x <= x1:
        xs.append(x)
        x += step
    ys = [y_at(x, r) for x in xs]
    if smooth and len(ys) > 4:
        for _ in range(r.get('passes', 1)):
            ys = [ys[0]] + [(ys[i - 1] + 2 * ys[i] + ys[i + 1]) / 4.0
                            for i in range(1, len(ys) - 1)] + [ys[-1]]
    pts = [(float(x0), float(base))] + list(zip(xs, ys)) + [(float(x1), float(base))]
    return pts


def smooth_path(pts):
    """Catmull-Rom through the points, as cubic beziers."""
    if len(pts) < 3:
        return 'M' + ' L'.join('%.1f %.1f' % (a, b) for a, b in pts)
    d = ['M%.1f %.1f' % pts[0]]
    for i in range(len(pts) - 1):
        p0 = pts[max(i - 1, 0)]
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[min(i + 2, len(pts) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d.append('C%.1f %.1f %.1f %.1f %.1f %.1f'
                 % (c1[0], c1[1], c2[0], c2[1], p2[0], p2[1]))
    return ' '.join(d)


def body_of(pts, base):
    return '%s L%.1f %.1f L%.1f %.1fZ' % (smooth_path(pts), pts[-1][0], base,
                                          pts[0][0], base)


# --------------------------------------------------------------------------
# sky
# --------------------------------------------------------------------------
def aurora(t, stage, cfg):
    """Northern lights: six curtains that sway once per loop.

    Each curtain is a closed path down the sky, filled with a vertical gradient
    that fades to transparent before it reaches the treeline. Opacity is low on
    purpose - the sky behind the wordmark must stay dark enough to read against.
    """
    # wrap the phase: 4.8/4.8 is 1.0, and sin(2pi*(x+1)) differs from sin(2pi*x)
    # in the last bits - enough to flip a 1-decimal coordinate and break the loop
    t = t % LOOP
    out = ['<filter id="auroraSoft" x="-30%" y="-30%" width="160%" height="160%">'
           '<feGaussianBlur stdDeviation="6"/></filter>']
    specs = ((612, 118, 232, '#7ee0c8', 0.15),
             (762, 150, 300, '#3ddc97', 0.30),
             (912, 196, 366, '#57e3b0', 0.24),
             (1076, 158, 288, '#9b7bff', 0.18),
             (1240, 150, 250, '#6fd6ff', 0.14),
             (1330, 120, 210, '#9b7bff', 0.11))
    for k, (x, wid, hgt, col, op) in enumerate(specs):
        sway = 22.0 * math.sin(2 * math.pi * t / LOOP + k * 1.7)
        top = 46.0 + 9.0 * math.sin(2 * math.pi * t / LOOP + k * 1.1)
        left, right, n = [], [], 40
        for s_ in range(n + 1):
            f = s_ / n
            y = top + f * hgt
            bend = sway * f + 9.0 * math.sin(6.283 * (f * 1.4 + t / LOOP + k * 0.21))
            half = wid * (0.5 + 0.20 * math.sin(6.283 * (f * 2.2 - t / LOOP + k)))
            left.append((x + bend - half, y))
            right.append((x + bend + half, y))
        d = 'M' + ' L'.join('%.1f %.1f' % p for p in left)
        d += ' L' + ' L'.join('%.1f %.1f' % p for p in reversed(right)) + 'Z'
        gid = 'aur%d' % k
        out.append('<linearGradient id="%s" x1="0" y1="0" x2="0" y2="1">'
                   '<stop offset="0" stop-color="%s" stop-opacity="%.3f"/>'
                   '<stop offset="0.5" stop-color="%s" stop-opacity="%.3f"/>'
                   '<stop offset="1" stop-color="%s" stop-opacity="0"/>'
                   '</linearGradient>' % (gid, col, op, col, op * 0.6, col))
        out.append('<path d="%s" fill="url(#%s)" filter="url(#auroraSoft)"/>' % (d, gid))
    return ''.join(out)


def stars(t, stage, cfg):
    """A sky with density, not a uniform sprinkle."""
    rng = random.Random(20261201)
    out = []
    for i in range(STARS):
        x = rng.uniform(4, W - 4)
        y = rng.uniform(6, 320)
        # keep the type block quiet - no scrim, just fewer stars behind it
        if 40 < x < 560 and 40 < y < 300 and rng.random() < 0.78:
            continue
        if stage >= 3 and y > 250:
            continue
        r = rng.choice([0.5, 0.7, 0.8, 1.0, 1.3, 1.7])
        period = rng.choice([1.2, 1.6, 2.4, 4.8])
        phase = rng.uniform(0, period)
        k = 0.5 - 0.5 * math.cos(2 * math.pi * ((t + phase) / period))
        out.append('<circle cx="%.1f" cy="%.1f" r="%s" fill="#cfe2f2" opacity="%.2f"/>'
                   % (x, y, r, 0.16 + 0.58 * k))
    if stage >= 2:
        for i in range(BRIGHT):
            x = rng.uniform(4, W - 4)
            y = rng.uniform(6, 280)
            if 40 < x < 560 and 40 < y < 300:
                continue
            period = rng.choice([1.6, 2.4, 4.8])
            k = 0.5 - 0.5 * math.cos(2 * math.pi * ((t + rng.uniform(0, period)) / period))
            out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#f2f8ff" '
                       'opacity="%.2f"/>' % (x, y, rng.uniform(1.2, 1.9),
                                             0.45 + 0.5 * k))
            out.append('<circle cx="%.1f" cy="%.1f" r="3.6" fill="#bcd8f0" '
                       'opacity="%.2f"/>' % (x, y, 0.05 + 0.07 * k))
    return ''.join(out)


def milky_way(stage, cfg):
    """A faint dust band - the cue that says 'clear, cold, far from town'."""
    if stage < 3:
        return ''
    rng = random.Random(778)
    out = ['<g opacity="0.5">']
    for _ in range(MILKY):
        u = rng.uniform(0, 1)
        spread = rng.gauss(0, 1)
        x = -80 + u * 1560
        y = 300 - u * 250 + spread * 34 + math.sin(u * 7) * 8
        if y < 4 or y > 340:
            continue
        r = abs(rng.gauss(0.55, 0.25)) + 0.22
        out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#9fc0dc" '
                   'opacity="%.2f"/>' % (x, y, r, 0.05 + 0.07 * rng.random()))
    out.append('</g>')
    return ''.join(out)


def moon(stage, cfg):
    cx, cy, r, face, shade = cfg['moon']
    out = []
    if stage >= 3:
        out.append('<circle cx="%d" cy="%d" r="%d" fill="url(#moonHalo)"/>'
                   % (cx, cy, int(r * 5.4)))
        out.append('<circle cx="%d" cy="%d" r="%d" fill="url(#moonGlow2)"/>'
                   % (cx, cy, int(r * 2.6)))
    else:
        out.append('<circle cx="%d" cy="%d" r="96" fill="url(#moonGlow)"/>' % (cx, cy))
    out.append('<circle cx="%d" cy="%d" r="%d" fill="%s"/>' % (cx, cy, r, face))
    if stage >= 3:
        # limb darkening + a soft terminator: this is what makes it read as a sphere
        out.append('<circle cx="%d" cy="%d" r="%d" fill="url(#moonLimb)"/>' % (cx, cy, r))
        rng = random.Random(31)
        for _ in range(9):
            a = rng.uniform(0, 2 * math.pi)
            d = rng.uniform(0, r * 0.72)
            cr = rng.uniform(2.4, r * 0.3)
            out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" '
                       'opacity="%.2f"/>'
                       % (cx + math.cos(a) * d, cy + math.sin(a) * d, cr, shade,
                          0.10 + 0.14 * rng.random()))
        out.append('<circle cx="%d" cy="%d" r="%d" fill="none" stroke="#ffffff" '
                   'stroke-opacity="0.30" stroke-width="0.8"/>' % (cx, cy, r - 0.4))
    else:
        out.append('<circle cx="%d" cy="%d" r="7" fill="#c6d6e4" opacity="0.5"/>'
                   % (cx - 12, cy - 10))
        out.append('<circle cx="%d" cy="%d" r="4.6" fill="#c6d6e4" opacity="0.4"/>'
                   % (cx + 10, cy + 10))
    return ''.join(out)


def clouds(t, stage, cfg):
    """Thin high wisps above the treeline.

    Painted *before* the moon, not after: a wisp across a 33px disc reads as a
    smudge rather than as atmosphere, and dithering it costs ~15% of the WebP.
    """
    if stage < 8:
        return ''
    rng = random.Random(5150)
    drift = 22.0 * math.sin(2 * math.pi * t / LOOP)
    out = []
    for i in range(8):
        y = rng.uniform(46, 200)
        h = rng.uniform(5.0, 13.0)
        wdt = rng.uniform(300, 760)
        x0 = -160 + i * 250 + rng.uniform(-60, 60) + drift
        op = rng.uniform(0.06, 0.17)
        belly = rng.uniform(0.0, 1.0)
        d = ('M%.1f %.1f C%.1f %.1f %.1f %.1f %.1f %.1f '
             'C%.1f %.1f %.1f %.1f %.1f %.1fZ'
             % (x0, y,
                x0 + wdt * 0.22, y - h * (0.8 + belly), x0 + wdt * 0.55,
                y - h * (0.5 + belly * 0.6), x0 + wdt, y + h * 0.15,
                x0 + wdt * 0.6, y + h * 0.75, x0 + wdt * 0.28, y + h * 0.6,
                x0, y))
        out.append('<path d="%s" fill="%s" opacity="%.3f" filter="url(#soft)"/>'
                   % (d, cfg['mist'], op))
    return ''.join(out)


# --------------------------------------------------------------------------
# light
# --------------------------------------------------------------------------
# One light for the whole frame. The moon sits up and to the right, so shadows
# are thrown down and to the left. Every object that touches the ground uses
# this vector - that shared direction is what makes the scene read as lit
# instead of drawn. It is not a path tracer; it is a fixed light plus real
# occlusion, which is the part a viewer actually checks.
LIGHT = (0.940, -0.341)            # unit vector pointing *at* the moon
GROUND_SHADOW = (-0.955, 0.296)    # where a vertical object's shadow lands

_LIT_CACHE = {}


def lit_spans(r, step=7):
    """Stretches of a ridge the moon can actually see, by marching shadow rays."""
    key = (r['seed'], r['base'], r['lo'], r['hi'])
    if key in _LIT_CACHE:
        return _LIT_CACHE[key]
    lx, ly = LIGHT
    spans, start = [], None
    x = 0.0
    while x <= W:
        y = y_at(x, r)
        occluded = False
        t = 5.0
        while t < 720.0:
            xx = x + lx * t
            if xx > W + 90:
                break
            if y_at(xx, r) < (y + ly * t) - 0.8:
                occluded = True
                break
            t += 5.0
        if occluded and start is None:
            start = x
        elif not occluded and start is not None:
            spans.append((start, x))
            start = None
        x += step
    if start is not None:
        spans.append((start, W))
    _LIT_CACHE[key] = spans
    return spans


def shadow_bands(r, sid, opacity=0.34):
    """Occlusion shadow painted onto the face, dying out ~130px below the crest."""
    out = []
    base = BASE + r['base']
    for k, (x0, x1) in enumerate(lit_spans(r)):
        if x1 - x0 < 12:
            continue
        pts = []
        x = x0
        while x <= x1:
            pts.append((x, y_at(x, r)))
            x += 7
        if len(pts) < 2:
            continue
        top = min(p[1] for p in pts)
        gid = 'fs%s%d' % (sid, k)
        out.append('<linearGradient id="%s" x1="0" y1="%.0f" x2="0" y2="%.0f" '
                   'gradientUnits="userSpaceOnUse">'
                   '<stop offset="0" stop-color="#000000" stop-opacity="0.46"/>'
                   '<stop offset="0.55" stop-color="#000000" stop-opacity="0.17"/>'
                   '<stop offset="1" stop-color="#000000" stop-opacity="0"/>'
                   '</linearGradient>' % (gid, top, top + 132))
        d = smooth_path(pts)
        body = d + ' L%.1f %.1f L%.1f %.1fZ' % (pts[-1][0], base, pts[0][0], base)
        out.append('<path d="%s" fill="url(#%s)" opacity="%.2f"/>' % (body, gid, opacity))
    return ''.join(out)


def ground_shadow(x, base, w, h, op=0.34):
    """A cast shadow on the snow: umbra plus a longer penumbra, angled off the moon."""
    dx, dy = GROUND_SHADOW
    ln = min(h * 0.62, 108.0)     # a 344px pine must not paint the whole field
    depth = max(0.0, min(1.0, (base - 396.0) / 150.0))
    op *= 0.42 + 0.58 * depth      # distant trees barely mark the snow

    def shape(scale, pad):
        tx = x + dx * ln * scale
        ty = base + dy * ln * scale
        hw = (w * 0.5) * (1.0 - 0.62 * scale) + pad
        return ('M%.1f %.1f C %.1f %.1f, %.1f %.1f, %.1f %.1f '
                'C %.1f %.1f, %.1f %.1f, %.1f %.1fZ'
                % (x - w * 0.42, base,
                   x - w * 0.30 + dx * ln * scale * 0.45, base + dy * ln * scale * 0.30,
                   tx - hw * 1.2, ty - 2,
                   tx, ty,
                   tx + hw * 0.35, ty + 3,
                   x + w * 0.34 + dx * ln * scale * 0.5, base + dy * ln * scale * 0.34,
                   x + w * 0.42, base))
    return ('<path d="%s" fill="#02060c" opacity="%.3f"/>'
            '<path d="%s" fill="#01050a" opacity="%.3f"/>'
            % (shape(1.42, 2.2), op * 0.42, shape(1.0, 0.0), op))


def contact(x, base, w, op=0.42):
    """The dark seam where an object meets the ground - cheap ambient occlusion."""
    return ('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="2.6" fill="#01050a" '
            'opacity="%.2f"/>' % (x, base, max(3.0, w * 0.5), op))

# --------------------------------------------------------------------------
# terrain
# --------------------------------------------------------------------------
def snow_caps(r, sid, snowline, amp, cols):
    """Snow is a clip over the ridge, with gullies fingering down from the crests."""
    base = BASE + r['base']
    pts = ridge_pts(r)
    body = body_of(pts, base)
    wave = []
    x = -60.0
    while x <= W + 60:
        y = (snowline
             + amp * math.sin(x / 74.0)
             + amp * 0.55 * math.sin(x / 29.0 + 2.1)
             + amp * 0.30 * math.sin(x / 12.0 + 0.7)
             + 2.4 * math.sin(x / 4.3 + 1.2))
        wave.append((x, y))
        x += 5
    clip = ('M-60 -60 L%d -60 L' % (W + 60)
            + ' L'.join('%.1f %.1f' % (a, b) for a, b in reversed(wave)) + 'Z')
    rng = random.Random(r['seed'])
    gul = []
    x = 0.0
    while x < W:
        y = y_at(x, r)
        if y < snowline - 4:
            depth = min(104.0, (snowline - y) * 2.6 + 12)
            if rng.random() < 0.22:
                gul.append('<path d="M%.1f %.1f C %.1f %.1f, %.1f %.1f, %.1f %.1f" '
                           'fill="none" stroke="%s" stroke-opacity="0.15" '
                           'stroke-width="%.1f"/>'
                           % (x, y + 3, x - 3, y + depth * 0.4, x + 3,
                              y + depth * 0.75, x + 1, y + depth, cols[0],
                              rng.uniform(0.7, 1.3)))
        x += 9.0
    return ('<clipPath id="sc%s"><path d="%s"/></clipPath>'
            '<clipPath id="sb%s"><path d="%s"/></clipPath>'
            '<g clip-path="url(#sc%s)">'
            '<path d="%s" fill="url(#snowGrad)"/>'
            '<path d="%s" fill="none" stroke="%s" stroke-opacity="0.20" stroke-width="1"/>'
            '<g clip-path="url(#sb%s)">%s</g></g>'
            % (sid, clip, sid, body, sid, body, body, cols[0], sid, ''.join(gul)))


def mountain(r, fill, rim, stage, shade_op=0.55, rim_op=0.4, wid=1.3,
             snow=None, snowline=None, snow_amp=20.0, fog_op=0.0, sid='r'):
    """One range: mass, occluded faces, snow, rim light, haze."""
    base = BASE + r['base']
    pts = ridge_pts(r)
    d = smooth_path(pts)
    body = body_of(pts, base)
    out = ['<path d="%s" fill="%s"/>' % (body, fill),
           '<path d="%s" fill="url(#rangeShade)" opacity="%.2f"/>' % (body, shade_op)]
    if stage >= 3:
        out.append('<clipPath id="mc%s"><path d="%s"/></clipPath>' % (sid, body))
        out.append('<g clip-path="url(#mc%s)">%s</g>'
                   % (sid, shadow_bands(r, sid, 0.30)))
        out.append('<path d="%s" fill="url(#rangeLit)" opacity="0.42"/>' % body)
    if snow and snowline is not None:
        out.append(snow_caps(r, sid, snowline, snow_amp, snow))
    out.append('<path d="%s" fill="none" stroke="%s" stroke-opacity="%.2f" '
               'stroke-width="%s" stroke-linejoin="round"/>'
               % (d, rim, rim_op, wid))
    if stage >= 3:
        out.append('<path d="%s" fill="none" stroke="url(#rimFade)" '
                   'stroke-opacity="0.38" stroke-width="%.1f" '
                   'stroke-linejoin="round"/>' % (d, wid * 0.85))
    if fog_op:
        out.append('<rect x="0" y="%.0f" width="%d" height="170" '
                   'fill="url(#fogBand)" opacity="%.2f"/>' % (base - 150, W, fog_op))
    return ''.join(out)


def pine(x, base, height, width, fill, snow=0.0, seed=0, lit=0.0, kind='pine'):
    """A conifer as one notched silhouette.

    Every tree leans, tapers and notches differently - `lean` drifts the crown,
    `taper` decides how fast it narrows, and the tier count and notch depth are
    seeded per tree. A single shape repeated across a field is the tell that
    makes an illustrated forest read as a pattern.
    """
    rng = random.Random(seed or int(x * 31 + height))
    half = width * 0.5
    layers = rng.randint(4, 6) if height >= 70 else rng.randint(3, 4)
    lean = rng.uniform(-0.06, 0.06) * height
    taper = rng.uniform(0.86, 0.97)
    notch = rng.uniform(0.26, 0.42)
    left, right, tiers = [], [], []
    for i in range(layers):
        t = i / layers
        y_in = base - height * (0.14 + 0.82 * t)
        y_out = base - height * (0.14 + 0.82 * t + rng.uniform(0.15, 0.25))
        w_at = half * (1.0 - t * taper) * rng.uniform(0.86, 1.12)
        dx = lean * t
        left.append((x - w_at * notch + dx, y_in))
        left.append((x - w_at + dx, y_out))
        right.append((x + w_at * notch + dx, y_in))
        right.append((x + w_at + dx, y_out))
        tiers.append((y_out, w_at, dx))

    trunk_w = max(1.4, width * 0.045)
    apex = (x + lean, base - height)
    outline = ([(x - trunk_w, base)] + left + [apex]
               + list(reversed(right)) + [(x + trunk_w, base)])
    d = 'M' + ' L'.join('%.1f %.1f' % (a, b) for a, b in outline) + 'Z'

    out = ['<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>'
           % (x - trunk_w, base - height * 0.18, trunk_w * 2, height * 0.19, fill),
           '<path d="%s" fill="%s"/>' % (d, fill)]

    if lit:
        # moon side catches a sliver of light on each branch tip
        for y_out, w_at, dx in tiers:
            out.append('<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1fZ" fill="#a9c8de" '
                       'opacity="%.2f"/>'
                       % (x + dx + w_at * 0.42, y_out + height * 0.055,
                          x + dx + w_at * 0.98, y_out - height * 0.004,
                          x + dx + w_at * 0.52, y_out - height * 0.035,
                          lit * 0.16))
    if snow and height > 60:
        for idx in range(layers - 1, max(layers - 3, 0) - 1, -1):
            t = idx / layers
            y = base - height * (0.14 + 0.82 * t + 0.20)
            w_at, dx = half * (1.0 - t * taper), lean * t
            cap = [(x + dx - w_at * 0.30, y + height * 0.018),
                   (x + dx + w_at * 0.16, y + height * 0.004),
                   (x + dx + w_at * 0.94, y - height * 0.012),
                   (x + dx + w_at * 0.34, y + height * 0.034)]
            cd = 'M' + ' L'.join('%.1f %.1f' % (a, b) for a, b in cap) + 'Z'
            out.append('<path d="%s" fill="#dfeef8" opacity="%.2f"/>'
                       % (cd, snow * rng.uniform(0.22, 0.40)))
    if kind == 'bud':
        rng2 = random.Random(seed + 7)
        for y_out, w_at, dx in tiers[:3]:
            for sg in (-1, 1):
                out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#4f8f4a" '
                           'opacity="0.32"/>'
                           % (x + dx + sg * w_at * rng2.uniform(0.55, 0.8),
                              y_out - height * 0.02, max(0.7, height * 0.009)))
    return ''.join(out)


def broadleaf(x, base, height, width, fill, seed=0, lit=0.0, tint='#0f2c1b'):
    """A deciduous canopy: a cluster, not a lollipop.

    Circles overlap on purpose - the revealed arcs read as foliage mass at this
    scale. The trunk is omitted on short trees: a 4px stick under a 40px crown
    is the thing that makes a tree look like clip art.
    """
    rng = random.Random(seed or int(x * 17 + height))
    cx = x
    trunk_w = max(1.6, width * 0.055)
    out = []
    if height > 72:
        out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>'
                   % (cx - trunk_w / 2, base - height * 0.45, trunk_w, height * 0.46, fill))
    blobs = []
    for _ in range(rng.randint(7, 10)):
        bx = cx + rng.uniform(-width * 0.42, width * 0.42)
        by = base - height * rng.uniform(0.46, 0.88)
        br = width * rng.uniform(0.17, 0.30)
        blobs.append((bx, by, br))
    for bx, by, br in blobs:
        out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>'
                   % (bx, by, br, fill))
    if lit:
        # moon side: a crescent of lighter foliage *on the edge*, never a core
        for bx, by, br in blobs:
            out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" '
                       'opacity="%.2f"/>'
                       % (bx + br * 0.52, by - br * 0.40, br * 0.42, tint, lit * 0.30))
    return ''.join(out)


def tree(x, base, height, width, fill, cfg, stage, snow=0.0, seed=0, lit=0.0):
    kind = cfg['name']
    if kind in ('summer', 'autumn') and height > 58 and seed % 10 > 5:
        return broadleaf(x, base, height, width, fill, seed=seed,
                         lit=lit if stage >= 3 else 0.0, tint=cfg['canopy_lit'])
    return pine(x, base, height, width, fill,
                snow=snow if stage >= 2 else 0.0, seed=seed,
                lit=lit if stage >= 3 else 0.0,
                kind='bud' if kind == 'spring' else 'pine')


def treeline(base, hmin, hmax, fill, cfg, stage, seed, jitter=6,
             snow=0.0, lit=0.0, shadows=True):
    rng = random.Random(seed)
    specs = []
    x = -50.0
    while x < W + 50:
        cluster = rng.randint(1, 4)
        for k in range(cluster):
            px = x + k * rng.uniform(8, 22)
            h = rng.uniform(hmin, hmax)
            if rng.random() < 0.14:
                h *= rng.uniform(1.4, 2.1)
            specs.append((px, base + rng.uniform(-jitter, jitter), h,
                          h * rng.uniform(0.34, 0.52)))
        x += cluster * rng.uniform(10, 24) + rng.uniform(14, 52)
    out = []
    if stage >= 3 and shadows:
        # Only the individuals tall enough to read as objects cast; a treeline
        # of 200 tiny quads crosses itself into a cracked-glass mesh.
        out.append(''.join(ground_shadow(px, py, w, h, 0.16)
                           for px, py, h, w in specs if h > 58))
    out.append(''.join(tree(px, py, h, w, fill, cfg, stage, snow=snow,
                            seed=int(px * 13 + h), lit=lit)
                       for px, py, h, w in specs))
    return ''.join(out)


def near_band(base, count, hmin, hmax, seed, cfg, stage, jitter=6, fill=None,
              snow=0.0, lit=0.0):
    rng = random.Random(seed)
    specs = []
    x = -40.0
    fill = fill or cfg['tree_near']
    while x < W + 40 and count > 0:
        h = rng.uniform(hmin, hmax)
        specs.append((x, base + rng.uniform(-jitter, jitter), h,
                      h * rng.uniform(0.34, 0.54)))
        # clusters with real gaps: even spacing reads as wallpaper
        x += rng.choice([22, 28, 34, 210, 300, 420])
        count -= 1
    out = []
    if stage >= 3:
        out.append(''.join(ground_shadow(px, py, w, h, 0.20)
                           for px, py, h, w in specs if h > 52))
    out.append(''.join(tree(px, py, h, w, fill, cfg, stage, snow=snow,
                            seed=int(px * 7 + h), lit=lit)
                       for px, py, h, w in specs))
    return ''.join(out)


def land(stage, cfg):
    """The clearing floor: stacked bands, each with a lit crest."""
    c = cfg['land']
    ground = cfg['ground']
    out = ['<path d="M-40 %d L1480 %d L1480 %d L-40 %dZ" fill="%s"/>'
           % (BASE, BASE, H + 40, H + 40, c[0])]
    out.append('<path d="M-40 434 C 180 402, 360 448, 560 432 '
               'C 760 416, 900 454, 1080 438 C 1240 424, 1360 448, 1480 430 '
               'L1480 %d L-40 %dZ" fill="%s"/>' % (H + 40, H + 40, c[1]))
    out.append('<path d="M-40 434 C 180 402, 360 448, 560 432 '
               'C 760 416, 900 454, 1080 438 C 1240 424, 1360 448, 1480 430" '
               'fill="none" stroke="url(#crestFade)" stroke-width="1.6"/>')
    out.append('<path d="M-40 514 C 200 482, 420 530, 660 510 '
               'C 900 490, 1160 536, 1480 508 L1480 %d L-40 %dZ" fill="%s"/>'
               % (H + 40, H + 40, c[2]))
    out.append('<path d="M-40 514 C 200 482, 420 530, 660 510 '
               'C 900 490, 1160 536, 1480 508" fill="none" '
               'stroke="url(#crestFade)" stroke-width="1.3"/>')
    out.append('<path d="M-40 %d L1480 %d L1480 %d L-40 %dZ" fill="url(#fieldDepth)"/>'
               % (BASE, BASE, H + 40, H + 40))
    if stage >= 4:
        out.append(ground_detail(cfg, ground))
    return ''.join(out)


def ground_detail(cfg, kind):
    rng = random.Random(9001)
    out = []
    if kind == 'snow':
        # sparkle - static, only where the moon can reach
        for _ in range(340):
            x = rng.uniform(0, W)
            y = rng.uniform(402, H - 6)
            r = rng.uniform(0.4, 1.05)
            out.append('<circle cx="%.1f" cy="%.1f" r="%.2f" fill="#eaf4ff" '
                       'opacity="%.2f"/>' % (x, y, r, rng.uniform(0.16, 0.68)))
        # wind-packed streaks: few, short and faint - as full-length 1px lines
        # they read as scratches on the frame rather than as texture
        for _ in range(6):
            x = rng.uniform(0, W)
            y = rng.uniform(452, H - 24)
            ln = rng.uniform(22, 58)
            out.append('<path d="M%.1f %.1f q%.1f -3 %.1f 0.6" fill="none" '
                       'stroke="#bdd6e8" stroke-opacity="0.07" stroke-width="1"/>'
                       % (x, y, ln / 2, ln))
    elif kind == 'thaw':
        for _ in range(11):
            x = rng.uniform(-20, W + 20)
            y = rng.uniform(424, H - 26)
            rx = rng.uniform(46, 128)
            ry = rx * rng.uniform(0.16, 0.30)
            n = 9
            pts = []
            for i in range(n):
                a = 2 * math.pi * i / n
                rr = 1 + rng.uniform(-0.26, 0.26)
                pts.append((x + math.cos(a) * rx * rr, y + math.sin(a) * ry * rr))
            d = smooth_path(pts + [pts[0]])
            out.append('<path d="%sZ" fill="url(#meltPatch)" opacity="%.2f"/>'
                       % (d, rng.uniform(0.55, 0.9)))
        for _ in range(140):
            x = rng.uniform(0, W)
            y = rng.uniform(430, H - 8)
            out.append('<path d="M%.1f %.1f l%.1f -%.1f" stroke="#3f7a4a" '
                       'stroke-opacity="%.2f" stroke-width="1"/>'
                       % (x, y, rng.uniform(-2, 2), rng.uniform(3, 7),
                          rng.uniform(0.16, 0.42)))
    elif kind == 'grass':
        for _ in range(220):
            x = rng.uniform(0, W)
            y = rng.uniform(420, H - 6)
            h = rng.uniform(3, 9)
            out.append('<path d="M%.1f %.1f q%.1f -%.1f %.1f -%.1f" fill="none" '
                       'stroke="%s" stroke-opacity="%.2f" stroke-width="1"/>'
                       % (x, y, rng.uniform(-1.6, 1.6), h * 0.6,
                          rng.uniform(-2.4, 2.4), h, cfg['canopy'],
                          rng.uniform(0.18, 0.5)))
    elif kind == 'litter':
        for _ in range(200):
            x = rng.uniform(0, W)
            y = rng.uniform(415, H - 6)
            out.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" '
                       'fill="%s" opacity="%.2f" transform="rotate(%.0f %.1f %.1f)"/>'
                       % (x, y, rng.uniform(1.4, 3.2), rng.uniform(0.7, 1.5),
                          rng.choice(['#7a4322', '#a3562a', '#5e3419']),
                          rng.uniform(0.18, 0.5), rng.uniform(0, 180), x, y))
    return ''.join(out)


def pond(stage, cfg):
    """A pond on the left of the clearing - a ground-plane anchor.

    Closed with curves at *both* ends: the old path ended in `L760 540`, which
    put a hard vertical edge across the field that the phone crop ran straight
    into. Ice in the cold seasons, dark water in the green ones.
    """
    if stage < 4:
        return ''
    ice = cfg['ground'] in ('snow', 'thaw')
    fill = '#0c2130' if ice else '#071119'
    edge = '#9dc2da' if ice else '#5d7b8c'
    op = 0.58 if ice else 0.66
    shape = ('M-40 508 C 90 495, 240 513, 380 505 C 498 498, 596 502, 654 514 '
             'C 700 523, 707 536, 688 546 C 596 553, 420 551, 240 553 '
             'C 100 555, 20 551, -40 547Z')
    top = ('M-40 508 C 90 495, 240 513, 380 505 C 498 498, 596 502, 654 514 '
           'C 700 523, 707 536, 688 546')
    out = ['<path d="%s" fill="%s" opacity="%.2f"/>' % (shape, fill, op),
           '<path d="%s" fill="none" stroke="%s" stroke-opacity="0.20" '
           'stroke-width="1.2"/>' % (top, edge)]
    if ice:
        out.append('<path d="M40 522 C 200 514, 330 530, 470 522" fill="none" '
                   'stroke="#cfe4f2" stroke-opacity="0.10" stroke-width="1"/>')
    else:
        # a dark pond still catches the moon along one edge
        out.append('<path d="M300 516 C 420 508, 520 510, 600 518" fill="none" '
                   'stroke="%s" stroke-opacity="0.28" stroke-width="1.6"/>'
                   % cfg['moon'][3])
    return ''.join(out)


def snow_bank(stage, cfg):
    """A drift piled against the windward wall - the season pass leaves this mark."""
    if stage < 9:
        return ''
    if cfg['ground'] != 'snow':
        return ''
    x, base, w = CABIN_X, CABIN_BASE, CABIN_W
    return (
        '<path d="M%d %d C %d %d, %d %d, %d %d L%d %d L%d %dZ" fill="%s" '
        'opacity="0.55"/>'
        '<path d="M%d %d C %d %d, %d %d, %d %d" fill="none" stroke="%s" '
        'stroke-opacity="0.30" stroke-width="1.1"/>'
        % (x - 26, base + 2,
           x - 8, base - 7, x + 26, base + 1, x + 60, base - 3,
           x + 60, base + 12, x - 26, base + 12, cfg['snow'][0],
           x - 26, base + 2,
           x - 8, base - 7, x + 26, base + 1, x + 60, base - 3,
           cfg['snow'][1]))


# --------------------------------------------------------------------------
# christmas
# --------------------------------------------------------------------------
# Everything here is drawn from the same primitives as the rest of the scene -
# circles, short strokes, one silhouette - so the decorations belong to the
# illustration instead of sitting on top of it like clip art.
XMAS_RED = '#c0392b'
XMAS_GREEN = '#1f5c3a'
XMAS_GOLD = '#e8b64c'
XMAS_WHITE = '#fff0d0'


def bulb(x, y, r, col, k, op=0.95):
    """One fairy-light bulb: a warm core, a coloured shell, a soft halo."""
    return ('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="%.2f"/>'
            '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fff6e2" opacity="%.2f"/>'
            % (x, y, r * 3.2, col, 0.16 * k, x, y, r, op * (0.55 + 0.45 * k)))


def xmas_cabin(t, cfg, x, base, w, h, roof_apex, eave_l, eave_r):
    """Lights along both roof pitches, a wreath, a bow, lanterns, more snow."""
    out = []
    warm = XMAS_WHITE
    # roof strings: bulbs spaced along each pitch, alternating multicolour
    cols = (XMAS_RED, XMAS_GOLD, warm, XMAS_GREEN, warm)
    for (x0, y0), (x1, y1) in ((eave_l, roof_apex), (eave_r, roof_apex)):
        n = 9
        for i in range(n):
            u = (i + 0.5) / n
            px = x0 + (x1 - x0) * u
            py = y0 + (y1 - y0) * u + 3.4
            # each bulb breathes on its own phase, all periods divide the loop
            ph = i * 0.7
            k = 0.5 - 0.5 * math.cos(2 * math.pi * (t / 1.6 + ph))
            out.append(bulb(px, py, 1.5, cols[i % len(cols)], k))
    # wreath: a ring of evergreen with a red bow, left of the door
    wx, wy = x + w * 0.5, base - h + 22
    out.append('<circle cx="%.1f" cy="%.1f" r="9.5" fill="none" stroke="%s" '
               'stroke-width="5" opacity="0.95"/>' % (wx - 26, wy, XMAS_GREEN))
    out.append('<circle cx="%.1f" cy="%.1f" r="9.5" fill="none" stroke="%s" '
               'stroke-width="1.6" stroke-dasharray="2 3" opacity="0.8"/>'
               % (wx - 26, wy, XMAS_GOLD))
    out.append('<path d="M%.1f %.1f l-4 -3 l0 6Z M%.1f %.1f l4 -3 l0 6Z" fill="%s"/>'
               % (wx - 26, wy + 9, wx - 26, wy + 9, XMAS_RED))
    # two lanterns on the porch, steady warm light
    for lx in (x + 8, x + w - 8):
        out.append('<circle cx="%.1f" cy="%.1f" r="13" fill="url(#lanternGlow)"/>'
                   % (lx, base - 14))
        out.append('<rect x="%.1f" y="%.1f" width="5" height="7" rx="1" fill="%s"/>'
                   % (lx - 2.5, base - 18, XMAS_GOLD))
        out.append('<circle cx="%.1f" cy="%.1f" r="2.2" fill="%s" opacity="0.95"/>'
                   % (lx, base - 14.5, XMAS_WHITE))
    return ''.join(out)


def xmas_tree(t, cfg, x, base, h):
    """A decorated evergreen: lights, baubles, a star, presents, snow."""
    out = []
    w = h * 0.52
    # the tree itself, same notched silhouette as every other pine
    out.append(pine(x, base, h, w, XMAS_GREEN, snow=0.55,
                    seed=int(x * 13 + h), lit=0.5))
    rng = random.Random(int(x))
    # baubles and lights inside the cone
    for i in range(26):
        u = rng.uniform(0.06, 0.94)               # height fraction from the base
        half = (w * 0.5) * (1.0 - u * 0.92)
        px = x + rng.uniform(-half * 0.72, half * 0.72)
        py = base - h * (0.10 + 0.82 * u)
        if rng.random() < 0.55:
            k = 0.5 - 0.5 * math.cos(2 * math.pi * (t / 1.6 + i * 0.31))
            col = (XMAS_GOLD, XMAS_RED, XMAS_WHITE)[i % 3]
            out.append(bulb(px, py, 1.15, col, k, 0.85))
        else:
            col = (XMAS_RED, XMAS_GOLD, '#cfd8e0')[i % 3]
            out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" '
                       'opacity="0.95"/>' % (px, py, rng.uniform(1.5, 2.3), col))
    # star: a steady glow, slowly pulsing, never strobing
    k = 0.5 - 0.5 * math.cos(2 * math.pi * t / 4.8)
    out.append('<circle cx="%.1f" cy="%.1f" r="15" fill="url(#starGlow)" '
               'opacity="%.2f"/>' % (x, base - h - 2, 0.5 + 0.5 * k))
    out.append('<path d="M%.1f %.1f l3.2 6.4 l7 1 l-5 5 l1.2 7 l-6.4 -3.4 l-6.4 3.4 '
               'l1.2 -7 l-5 -5 l7 -1Z" fill="%s"/>'
               % (x, base - h - 9, XMAS_GOLD))
    # presents, sitting in the tree's spill
    px0 = x - w * 0.42
    for i, (dw, dh, col) in enumerate(((11, 8, XMAS_RED), (8, 7, XMAS_GREEN),
                                       (9, 6, XMAS_GOLD))):
        bx = px0 + i * 9
        by = base - dh - 1
        out.append('<rect x="%.1f" y="%.1f" width="%d" height="%d" fill="%s"/>'
                   % (bx, by, dw, dh, col))
        out.append('<path d="M%.1f %.1f v%d M%.1f %.1f h%d" stroke="%s" '
                   'stroke-width="1" opacity="0.75"/>'
                   % (bx + dw / 2, by, dh, bx, by + dh * 0.45, dw, XMAS_WHITE))
    out.append('<ellipse cx="%.1f" cy="%.1f" rx="%.0f" ry="16" fill="url(#glowWarm)" '
               'opacity="0.5"/>' % (x, base + 2, w * 0.8))
    return ''.join(out)


def santa(t):
    """Sleigh, three reindeer, a sparkle trail - one pass per loop.

    The path climbs from below the type block on the left (so he never crosses
    the wordmark) up to the moon's altitude, then holds the sky and exits right.
    """
    u = (t / LOOP) % 1.0
    sx = -120 + 1860 * u
    # Geometry, not vibes: while his trail is still left of x=500 he stays below
    # y=310 (under the tagline), and he only climbs once the whole team is clear
    # of the branding box. Verified across all 60 frames, not one still.
    climb = _smoothstep((sx - 860.0) / 520.0)
    sy = 352 - 250 * climb + 7.0 * math.sin(2 * math.pi * (u * 2.0))
    if sx < -180 or sx > 1660:
        return ''
    # readable at 880px: at 1.9 the sl>eigh was a red speck for the whole
    # low pass over the field, where the branding forces him to stay
    out = ['<g transform="translate(%.1f %.1f) scale(2.6)" opacity="0.97">'
           % (sx, sy)]
    out.append('<ellipse cx="6" cy="4" rx="30" ry="9" fill="url(#lanternGlow)" '
               'opacity="0.5"/>')
    # sparkle trail behind the runners
    rng = random.Random(7)
    for i in range(14):
        p = (u * 3.0 + i * 0.071) % 1.0
        tx = -18 - p * 210
        ty = 6 + math.sin(p * 9.0 + i) * 5
        out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="%.2f"/>'
                   % (tx, ty, 0.7 + p * 1.1, XMAS_WHITE, 0.5 * (1 - p)))
    # three reindeer ahead of the sleigh
    for i in range(3):
        rx = -60 - i * 34
        ry = -6 - i * 3 + math.sin(2 * math.pi * (u * 6.0) + i * 1.1) * 1.8
        out.append(reindeer(rx, ry, u, i))
    # sleigh: body, runner, back, and Santa
    out.append('<path d="M0 0 q-4 -9 4 -11 q14 -3 22 0 q6 2 5 7 l-2 4Z" '
               'fill="%s"/>' % XMAS_RED)
    out.append('<path d="M-2 3 q30 5 34 0" fill="none" stroke="%s" '
               'stroke-width="1.6"/>' % XMAS_GOLD)
    out.append('<path d="M-1 -1 q22 4 29 -1" fill="none" stroke="#8e2a20" '
               'stroke-width="1"/>')
    out.append('<circle cx="8" cy="-14" r="4.1" fill="#e9c8a4"/>')
    out.append('<path d="M4 -14 q4 -5 8 0 q-4 3 -8 0Z" fill="%s"/>' % XMAS_RED)
    out.append('<path d="M4.5 -19.5 q3.5 -2.4 7 0 q-3.5 1.6 -7 0Z" fill="#f2f6fa"/>')
    out.append('</g>')
    return ''.join(out)


def reindeer(x, y, u, i):
    """A reindeer in profile: body, legs on a trot cycle, head, antlers."""
    swing = math.sin(2 * math.pi * (u * 6.0) + i * 0.9 + 0.4)
    leg = 4.2 * swing
    col = '#3a2a24'
    return ('<g transform="translate(%.1f %.1f)">'
            '<ellipse cx="0" cy="0" rx="7.6" ry="3.6" fill="%s"/>'
            '<path d="M-5 2 l%.1f 6 M-2 2 l%.1f 6 M2 2 l%.1f 6 M5 2 l%.1f 6" '
            'stroke="%s" stroke-width="1.5" stroke-linecap="round"/>'
            '<path d="M6.4 -1.4 q4.2 -1.6 5.4 1.6 q0.6 2 -1.6 2.4" fill="none" '
            'stroke="%s" stroke-width="2.4" stroke-linecap="round"/>'
            '<circle cx="11.8" cy="-0.4" r="2.1" fill="%s"/>'
            '<path d="M11 -2.4 l-1.2 -3.4 M12.6 -2.6 l1.4 -3.2" stroke="%s" '
            'stroke-width="2" stroke-linecap="round"/>'
            '</g>'
            % (x, y, col, leg, -leg, -leg, leg, col, col, col, col))


# --------------------------------------------------------------------------
# the cabin
# --------------------------------------------------------------------------
def cabin(t, stage, cfg):
    x, base, w, h = CABIN_X, CABIN_BASE, CABIN_W, CABIN_H
    warm, hot = cfg['warm']
    flick = 0.84 + 0.16 * (0.5 - 0.5 * math.cos(2 * math.pi * t / 1.2))
    flick2 = 0.90 + 0.10 * (0.5 - 0.5 * math.cos(2 * math.pi * t / 0.8 + 1.1))
    out = []

    # light the cabin throws on the snow, before the cabin exists in front of it
    out.append('<ellipse cx="%.0f" cy="%.0f" rx="%.0f" ry="%d" fill="url(#glowWarm)" '
               'opacity="%.2f"/>'
               % (x + w / 2, base + 14, w * 1.35, 34, 0.62 * flick))
    if stage >= 3:
        # the cabin blocks the moon: a parallelogram thrown down-left, and a
        # longer softer one off the roof overhang
        dx, dy = GROUND_SHADOW
        for ln, op in ((h * 0.95, 0.42), ((h + ROOF_H) * 1.25, 0.22)):
            out.append('<path d="M%d %d L%d %d L%.1f %.1f L%.1f %.1fZ" '
                       'fill="#01050a" opacity="%.2f"/>'
                       % (x - 6, base, x + w + 6, base,
                          x + w + 6 + dx * ln, base + dy * ln,
                          x - 6 + dx * ln, base + dy * ln, op))
        out.append(contact(x + w / 2, base, w, 0.5))
    else:
        out.append('<ellipse cx="%.0f" cy="%.0f" rx="%.0f" ry="%d" fill="#04090f" '
                   'opacity="0.55"/>' % (x + w / 2, base + 5, w * 0.82, 9))

    roof_apex = (x + w / 2, base - h - ROOF_H)
    eave_l = (x - 13, base - h + 2)
    eave_r = (x + w + 13, base - h + 2)

    # walls
    out.append('<rect x="%d" y="%d" width="%d" height="%d" fill="%s"/>'
               % (x, base - h, w, h, '#191310'))
    out.append('<rect x="%d" y="%d" width="%d" height="%d" fill="url(#cabinShade)"/>'
               % (x, base - h, w, h))
    if stage >= 5:
        for i in range(1, 7):
            yy = base - h + i * 9
            out.append('<path d="M%d %d h%d" stroke="#0a0706" stroke-opacity="0.6" '
                       'stroke-width="1.1"/>' % (x, yy, w))
            out.append('<path d="M%d %d h%d" stroke="#6b5442" stroke-opacity="0.22" '
                       'stroke-width="1"/>' % (x, yy + 1.2, w))
        for i in range(1, 7):
            yy = base - h + i * 9 - 3
            for cx2 in (x - 4, x + w):
                out.append('<rect x="%.1f" y="%.1f" width="4" height="6" rx="1.6" '
                           'fill="#2a1e16" stroke="#5a4232" stroke-opacity="0.5" '
                           'stroke-width="0.6"/>' % (cx2, yy))
    else:
        out.append('<path d="M%d %d h%d M%d %d h%d M%d %d h%d" stroke="#0a0706" '
                   'stroke-opacity="0.55" stroke-width="1"/>'
                   % (x, base - h + 16, w, x, base - h + 32, w, x, base - h + 48, w))

    # roof body
    out.append('<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1fZ" fill="%s"/>'
               % (eave_l[0], eave_l[1], roof_apex[0], roof_apex[1], eave_r[0],
                  eave_r[1], '#0f0b09'))

    if stage >= 5:
        out.append(roof_snow(eave_l, roof_apex, eave_r, cfg))
        out.append(icicles(eave_l, roof_apex, eave_r, cfg))
        out.append('<rect x="%d" y="%d" width="15" height="%d" fill="#141110"/>'
                   % (CHIM_X, CHIM_TOP, base - h - CHIM_TOP + 30))
        rngc = random.Random(88)
        for i in range(6):
            yy = CHIM_TOP + 3 + i * 5
            out.append('<path d="M%d %d h15" stroke="#4c423c" stroke-opacity="0.35" '
                       'stroke-width="0.8"/>' % (CHIM_X, yy))
            out.append('<rect x="%d" y="%d" width="%d" height="4" fill="#2a2421" '
                       'opacity="%.2f"/>'
                       % (CHIM_X + rngc.randint(1, 5), yy + 1,
                          rngc.randint(4, 8), rngc.uniform(0.3, 0.7)))
        out.append('<rect x="%d" y="%d" width="18" height="4" fill="%s" '
                   'opacity="0.85"/>' % (CHIM_X - 1, CHIM_TOP - 2, cfg['snow'][0]))
    else:
        out.append('<rect x="%d" y="%d" width="12" height="24" fill="%s"/>'
                   % (x + w - 34, base - h - ROOF_H + 6, '#0f0b09'))
        out.append('<rect x="%d" y="%d" width="14" height="4" fill="%s" '
                   'opacity="0.85"/>' % (x + w - 35, base - h - ROOF_H + 5,
                                         '#8ba0b4'))

    # door
    door_x = x + w / 2 - 11
    out.append('<rect x="%.0f" y="%d" width="22" height="30" fill="#0a0807"/>'
               % (door_x, base - 30))
    if stage >= 5:
        out.append('<rect x="%.0f" y="%d" width="22" height="30" fill="%s" '
                   'opacity="%.2f"/>' % (door_x, base - 30, warm, 0.18 * flick))
        out.append('<path d="M%.0f %d v30" stroke="#3a2410" stroke-opacity="0.7" '
                   'stroke-width="0.9"/>' % (door_x + 11, base - 30))
        out.append('<circle cx="%.0f" cy="%d" r="1.4" fill="#8a6a45"/>'
                   % (door_x + 17, base - 15))

    # windows
    for wx, ww in ((x + 16, 30), (x + w - 46, 30)):
        wy, wh = base - h + 16, 24
        out.append('<rect x="%d" y="%d" width="%d" height="%d" fill="%s" '
                   'opacity="%.2f"/>' % (wx - 2, wy - 2, ww + 4, wh + 4,
                                         '#2a1e16', 0.9))
        out.append('<rect x="%d" y="%d" width="%d" height="%d" fill="%s" '
                   'opacity="%.2f"/>' % (wx, wy, ww, wh, warm, flick))
        out.append('<rect x="%d" y="%d" width="%d" height="%d" fill="%s" '
                   'opacity="%.2f"/>' % (wx, wy, ww, wh, hot, 0.42 * flick2))
        if stage >= 5:
            out.append('<path d="M%d %d h%d" stroke="#5a3a18" stroke-width="1" '
                       'opacity="0.55"/>' % (wx, wy + wh - 5, ww))
            out.append('<circle cx="%d" cy="%d" r="3.4" fill="#8a4d12" '
                       'opacity="0.55"/>' % (wx + 8, wy + wh - 9))
            out.append('<path d="M%d %d v%d h6" fill="none" stroke="#6b3f14" '
                       'stroke-width="1.4" opacity="0.5"/>'
                       % (wx + ww - 10, wy + wh - 6, -7))
        out.append('<path d="M%d %d v%d M%d %d h%d" stroke="#3a2410" '
                   'stroke-width="1.5" opacity="0.9"/>'
                   % (wx + ww / 2, wy, wh, wx, wy + wh / 2, ww))

    if stage >= 5:
        for wx, ww in ((x + 16, 30), (x + w - 46, 30)):
            out.append('<path d="M%d %d L%d %d L%d %d L%d %dZ" fill="url(#spill)" '
                       'opacity="%.2f"/>'
                       % (wx, base - h + 40, wx + ww, base - h + 40,
                          wx + ww + 26, base + 34, wx - 22, base + 34,
                          0.30 * flick))
    return ''.join(out)


def roof_snow(eave_l, apex, eave_r, cfg):
    """Snow sitting on both pitches, hanging over the eave."""
    snow0, snow1 = cfg['snow']
    out = []
    for (x0, y0), (x1, y1) in ((eave_l, apex), (eave_r, apex)):
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        if ny > 0:
            nx, ny = -nx, -ny
        t = 6.0
        ox, oy = nx * t, ny * t
        steps = 9
        pts = []
        for i in range(steps + 1):
            u = i / steps
            px = x0 + dx * u + ox
            py = y0 + dy * u + oy
            sag = 2.2 * math.sin(u * math.pi * 4.2) + 1.4 * math.sin(u * 13.0)
            pts.append((px, py + sag))
        d = ('M%.1f %.1f L%.1f %.1f L' % (x0 + ox, y0 + oy, x1 + ox, y1 + oy)
             + ' '.join('%.1f %.1f' % p for p in reversed(pts[1:-1]))
             + 'Z')
        out.append('<path d="%s" fill="%s" opacity="0.95"/>' % (d, snow0))
        out.append('<path d="%s" fill="none" stroke="%s" stroke-opacity="0.5" '
                   'stroke-width="0.9"/>' % (d, snow1))
    return ''.join(out)


def icicles(eave_l, apex, eave_r, cfg):
    rng = random.Random(404)
    out = []
    for (x0, y0), (x1, y1) in ((eave_l, apex), (eave_r, apex)):
        n = 7
        for i in range(n):
            u = (i + 0.5) / n
            px = x0 + (x1 - x0) * u
            py = y0 + (y1 - y0) * u + 2.4
            ln = rng.uniform(3.0, 11.0) * (0.5 + u)
            wd = rng.uniform(0.9, 1.7)
            out.append('<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1fZ" fill="#cfe4f2" '
                       'opacity="0.55"/>'
                       % (px - wd, py, px + wd, py, px + rng.uniform(-0.4, 0.4),
                          py + ln))
            out.append('<path d="M%.1f %.1f v%.1f" stroke="#ffffff" '
                       'stroke-opacity="0.55" stroke-width="0.6"/>'
                       % (px - wd * 0.4, py + 0.6, ln * 0.7))
    return ''.join(out)


def smoke(t, stage, cfg, season_k=1.0):
    if stage < 6:
        return ''
    warm, cool = cfg['smoke']
    out = []
    n = 16
    wind = math.sin(2 * math.pi * t / LOOP) * 6.0
    for i in range(n):
        p = ((t / LOOP) + i / n) % 1.0
        yb = CHIM_TOP - 4 - p * 128
        xb = (CHIM_X + 7 + math.sin(p * 5.4 + i * 0.7) * (7 + p * 16)
              + p * 40 + wind * p)
        rb = 4.0 + p * 30
        core = max(0.0, 1.0 - p / 0.36)
        out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="url(#smokeWarm)" '
                   'opacity="%.3f"/>' % (xb, yb, rb * 0.8, 0.16 * core * season_k))
        out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="url(#smokeCool)" '
                   'opacity="%.3f"/>'
                   % (xb + p * 6, yb - p * 6, rb, 0.20 * (1 - p) ** 1.15 * season_k))
    for i in range(7):
        p = ((t / LOOP * 2.0) + i / 7.0) % 1.0
        ex = CHIM_X + 7 + math.sin(p * 7 + i * 1.3) * (4 + p * 12) + p * 26
        ey = CHIM_TOP - 6 - p * 74
        out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#ffc46a" '
                   'opacity="%.2f"/>'
                   % (ex, ey, 0.9 + (1 - p) * 0.8, 0.85 * (1 - p) ** 2.2))
    return ''.join(out)


def woodpile(stage, cfg):
    x = CABIN_X - 36
    y = CABIN_BASE - 6
    out = []
    for row in range(3):
        for i in range(3 - row):
            cx = x + i * 11 + row * 5
            out.append('<ellipse cx="%.1f" cy="%.1f" rx="5.4" ry="4.4" fill="#241a12" '
                       'stroke="#3a2a1c" stroke-width="0.9"/>' % (cx, y - row * 9))
            if stage >= 5:
                out.append('<ellipse cx="%.1f" cy="%.1f" rx="2.6" ry="2.1" '
                           'fill="#573d26" opacity="0.75"/>' % (cx, y - row * 9 - 0.6))
    out.append('<ellipse cx="%.1f" cy="%.1f" rx="17" ry="4" fill="#a8bccd" '
               'opacity="0.25"/>' % (x + 16, y - 27))
    return ''.join(out)


def fence(cfg):
    out = []
    x0 = CABIN_X - 152
    for i in range(3):
        px = x0 + i * 44
        out.append('<rect x="%.0f" y="%d" width="4" height="30" fill="#0a0f14"/>'
                   % (px, CABIN_BASE - 26))
        out.append('<rect x="%.0f" y="%d" width="6" height="4" fill="%s" '
                   'opacity="0.35"/>' % (px - 1, CABIN_BASE - 28, cfg['snow'][0]))
    for ry in (CABIN_BASE - 22, CABIN_BASE - 12):
        out.append('<path d="M%.0f %d H%.0f" stroke="#0a0f14" stroke-width="2.4"/>'
                   % (x0, ry, x0 + 88))
    return ''.join(out)


def path_worn(stage, cfg):
    """The track somebody actually walks - and the eye's guide to the cabin."""
    d = 'M742 566 C 812 512, 906 462, 1040 410'
    out = ['<path d="%s" fill="none" stroke="#0a141c" stroke-width="24" '
           'stroke-linecap="round" opacity="0.45"/>' % d,
           '<path d="%s" fill="none" stroke="#16283a" stroke-width="8" '
           'stroke-linecap="round" opacity="0.30"/>' % d]
    if stage >= 4:
        out.append('<path d="%s" fill="none" stroke="#a9c6da" stroke-width="2.2" '
                   'stroke-linecap="round" opacity="0.30" '
                   'stroke-dasharray="4 11"/>' % d)
    return ''.join(out)


# --------------------------------------------------------------------------
# weather
# --------------------------------------------------------------------------
def precip(t, stage, cfg):
    kind = cfg['precip']
    if stage < 7:
        if cfg['name'] != 'winter':
            return ''
        rng = random.Random(4242)
        out = []
        for i in range(170):
            x0 = rng.uniform(-20, W + 20)
            r = rng.uniform(0.6, 2.1)
            speed = rng.uniform(0.8, 1.2)
            drift = rng.uniform(8, 34)
            p = ((t / LOOP) * speed + i * 0.0137) % 1.0
            y = -16 + p * (H + 32)
            x = x0 + math.sin(p * 3.1 + i * 0.7) * drift
            out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#dbe9f5" '
                       'opacity="%.2f"/>'
                       % (x, y, r, 0.22 + 0.45 * rng.random()))
        return ''.join(out)
    if kind == 'snow':
        return snow_field(t, cfg)
    if kind == 'petal':
        return petals(t, cfg)
    if kind == 'leaf':
        return leaves(t, cfg)
    if kind == 'firefly':
        return fireflies(t, cfg)
    return ''


def snow_field(t, cfg):
    """Three depth bands. Integer speeds, so the loop is actually seamless."""
    out = []
    wind = math.sin(2 * math.pi * t / LOOP)
    rng = random.Random(4242)
    for i in range(120):
        x0 = rng.uniform(-20, W + 20)
        r = rng.uniform(0.45, 1.0)
        drift = rng.uniform(6, 22)
        p = ((t / LOOP) + i * 0.0137) % 1.0
        y = -16 + p * (H + 32)
        x = x0 + math.sin(2 * math.pi * p + i * 0.7) * drift + wind * 4
        out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#dbe9f5" '
                   'opacity="%.2f"/>' % (x, y, r, 0.14 + 0.30 * rng.random()))
    rng = random.Random(919)
    for i in range(64):
        x0 = rng.uniform(-20, W + 20)
        r = rng.uniform(1.0, 1.9)
        drift = rng.uniform(14, 40)
        p = ((t / LOOP) + i * 0.0157) % 1.0
        y = -20 + p * (H + 40)
        x = x0 + math.sin(2 * math.pi * p * 2 + i * 1.1) * drift + wind * 9
        out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#e8f2fb" '
                   'opacity="%.2f"/>' % (x, y, r, 0.30 + 0.40 * rng.random()))
    rng = random.Random(77)
    for i in range(20):
        x0 = rng.uniform(0, W)
        r = rng.uniform(2.4, 4.6)
        p = (((t / LOOP) * 2 % 1.0) + i / 20.0) % 1.0
        y = -30 + p * (H + 60)
        x = x0 + math.sin(2 * math.pi * p + i * 2.0) * 26 + wind * 18
        out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="url(#flakeSoft)" '
                   'opacity="%.2f"/>' % (x, y, r, 0.55 + 0.35 * rng.random()))
    return ''.join(out)


def petals(t, cfg):
    rng = random.Random(1201)
    out = []
    for i in range(46):
        x0 = rng.uniform(-20, W + 20)
        sz = rng.uniform(1.5, 3.0)
        p = ((t / LOOP) + i * 0.0217) % 1.0
        y = -20 + p * (H + 40)
        x = x0 + math.sin(2 * math.pi * p * 2 + i * 1.7) * rng.uniform(16, 44)
        out.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" '
                   'opacity="%.2f" transform="rotate(%.0f %.1f %.1f)"/>'
                   % (x, y, sz, sz * 0.55, cfg['leaf'][0],
                      rng.uniform(0.35, 0.8), p * 720 + i * 31, x, y))
    return ''.join(out)


def leaves(t, cfg):
    rng = random.Random(3311)
    out = []
    for i in range(38):
        x0 = rng.uniform(-20, W + 20)
        sz = rng.uniform(2.6, 5.2)
        p = ((t / LOOP) + i * 0.0263) % 1.0
        y = -24 + p * (H + 46)
        x = (x0 + math.sin(2 * math.pi * p * 2 + i * 1.3) * rng.uniform(20, 62)
             + p * 30)
        col = cfg['leaf'][0] if i % 3 else cfg['leaf'][1]
        out.append('<path d="M0 0 q%.1f -%.1f 0 -%.1f q-%.1f %.1f 0 %.1fZ" fill="%s" '
                   'opacity="%.2f" transform="translate(%.1f %.1f) rotate(%.0f)"/>'
                   % (sz, sz * 0.55, sz * 1.3, sz, sz * 0.55, sz * 1.3, col,
                      rng.uniform(0.45, 0.9), x, y, p * 540 + i * 47))
    return ''.join(out)


def fireflies(t, cfg):
    rng = random.Random(6006)
    out = []
    for i in range(28):
        bx = rng.uniform(60, W - 60)
        by = rng.uniform(400, H - 40)
        period = rng.choice([1.6, 2.4, 4.8])
        ph = rng.uniform(0, period)
        k = 0.5 - 0.5 * math.cos(2 * math.pi * ((t + ph) / period))
        x = bx + math.sin(2 * math.pi * t / LOOP * 2 + i) * rng.uniform(8, 26)
        y = by + math.sin(2 * math.pi * t / LOOP + i * 1.7) * rng.uniform(6, 18)
        out.append('<circle cx="%.1f" cy="%.1f" r="8" fill="url(#firefly)" '
                   'opacity="%.2f"/>' % (x, y, 0.10 + 0.30 * k))
        out.append('<circle cx="%.1f" cy="%.1f" r="1.1" fill="#ffe9a8" '
                   'opacity="%.2f"/>' % (x, y, 0.15 + 0.80 * k))
    return ''.join(out)


def valley_mist(stage, t, cfg):
    """Mist pooling along the ridge bases - mass moving in the valley, not lines."""
    if stage < 7:
        return ''
    rng = random.Random(3131)
    out = []
    for i in range(5):
        x = 90 + i * 310 + math.sin(2 * math.pi * ((t / LOOP) + i / 5.0)) * 64
        y = 336 + rng.uniform(-20, 20)
        rx = rng.uniform(250, 430)
        ry = rng.uniform(15, 27)
        out.append('<ellipse cx="%.0f" cy="%.0f" rx="%.0f" ry="%.0f" '
                   'fill="url(#mistBlob)" opacity="%.2f"/>'
                   % (x, y, rx, ry, rng.uniform(0.10, 0.20)))
    return ''.join(out)


# --------------------------------------------------------------------------
# type
# --------------------------------------------------------------------------
def type_block(vx, width):
    scale = min(1.0, width / 1180.0)
    x = vx + 64
    return '''
  <g>
    <path d="M{x} 58h46" stroke="{AMBER}" stroke-width="2" opacity="0.85"/>
    <text x="{x2}" y="64" font-family="{MONO}" font-size="{s1:.1f}" letter-spacing="{s2:.1f}" fill="{DIM}">THEROCKSSS<tspan fill="#4b6076"> / </tspan>OPEN WORKSHOP</text>
    <text x="{x3}" y="186" font-family="{SERIF}" font-size="{s3:.1f}" fill="{INK}">Owen<tspan fill="{AMBER}">.</tspan></text>
    <text x="{x4}" y="236" font-family="{MONO}" font-size="{s4:.1f}" fill="{DIM}">Agent-ready tools,</text>
    <text x="{x4}" y="266" font-family="{MONO}" font-size="{s4:.1f}" fill="{DIM}">built in human-agent pairs.</text>
  </g>'''.format(x=x, x2='%.1f' % (x + 60), x3='%.1f' % (x - 4),
                 x4='%.1f' % (x + 2), s1=13 * scale, s2=4.6 * scale,
                 s3=116 * scale, s4=19 * scale,
                 AMBER=AMBER, MONO=MONO, SERIF=SERIF, INK=INK, DIM=DIM)


# --------------------------------------------------------------------------
# defs
# --------------------------------------------------------------------------
def defs(cfg, stage):
    sky = cfg['sky']
    far_rim = cfg['far'][1]
    moon_cx, moon_cy, moon_r, face, shade = cfg['moon']
    warm, hot = cfg['warm']
    d = []
    d.append('''<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="%s"/>
      <stop offset="0.48" stop-color="%s"/>
      <stop offset="0.78" stop-color="%s"/>
      <stop offset="1" stop-color="%s"/>
    </linearGradient>''' % sky)

    d.append('''<radialGradient id="skyScatter" cx="%.2f%%" cy="%.2f%%" r="70%%">
      <stop offset="0" stop-color="%s" stop-opacity="0.19"/>
      <stop offset="0.45" stop-color="%s" stop-opacity="0.07"/>
      <stop offset="1" stop-color="%s" stop-opacity="0"/>
    </radialGradient>''' % (moon_cx / W * 100, moon_cy / H * 100, cfg['glow'],
                             cfg['glow'], cfg['glow']))

    d.append('''<linearGradient id="horizonGlow" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="%s" stop-opacity="0"/>
      <stop offset="0.72" stop-color="%s" stop-opacity="0.13"/>
      <stop offset="1" stop-color="%s" stop-opacity="0"/>
    </linearGradient>''' % (cfg['glow'], cfg['glow'], cfg['glow']))

    d.append('''<radialGradient id="skyVignette" cx="50%" cy="42%" r="62%">
      <stop offset="0" stop-color="#0b1c2b" stop-opacity="0.55"/>
      <stop offset="1" stop-color="#02040a" stop-opacity="0.85"/>
    </radialGradient>''')

    d.append('''<linearGradient id="rangeShade" x1="0" y1="120" x2="0" y2="410"
        gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#000000" stop-opacity="0"/>
      <stop offset="0.6" stop-color="#01050a" stop-opacity="0.30"/>
      <stop offset="1" stop-color="#01050a" stop-opacity="0.80"/>
    </linearGradient>''')

    d.append('''<linearGradient id="rangeLit" x1="%.0f" y1="0" x2="%.0f" y2="440"
        gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="%s" stop-opacity="0.17"/>
      <stop offset="0.45" stop-color="%s" stop-opacity="0.05"/>
      <stop offset="1" stop-color="%s" stop-opacity="0"/>
    </linearGradient>''' % (W, W * 0.25, far_rim, far_rim, far_rim))

    d.append('''<linearGradient id="rimFade" x1="0" y1="0" x2="%d" y2="0"
        gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="%s" stop-opacity="0.02"/>
      <stop offset="0.35" stop-color="%s" stop-opacity="0.10"/>
      <stop offset="%.3f" stop-color="%s" stop-opacity="0.75"/>
      <stop offset="0.92" stop-color="%s" stop-opacity="0.30"/>
      <stop offset="1" stop-color="%s" stop-opacity="0.08"/>
    </linearGradient>''' % (W, far_rim, far_rim, moon_cx / W, far_rim, far_rim, far_rim))

    d.append('''<linearGradient id="snowGrad" x1="0" y1="120" x2="0" y2="330"
        gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="%s" stop-opacity="0.97"/>
      <stop offset="0.45" stop-color="%s" stop-opacity="0.78"/>
      <stop offset="1" stop-color="%s" stop-opacity="0.22"/>
    </linearGradient>''' % (cfg['snow'][0], cfg['snow'][0], cfg['snow'][1]))

    d.append('''<radialGradient id="lanternGlow" cx="50%%" cy="50%%" r="50%%">
      <stop offset="0" stop-color="#ffd79a" stop-opacity="0.55"/>
      <stop offset="1" stop-color="#ffd79a" stop-opacity="0"/>
    </radialGradient>''')

    d.append('''<radialGradient id="starGlow" cx="50%%" cy="50%%" r="50%%">
      <stop offset="0" stop-color="#ffe9b0" stop-opacity="0.85"/>
      <stop offset="1" stop-color="#ffe9b0" stop-opacity="0"/>
    </radialGradient>''')

    d.append('''<radialGradient id="peakGlow" cx="50%%" cy="50%%" r="50%%">
      <stop offset="0" stop-color="#5d86a8" stop-opacity="0.16"/>
      <stop offset="1" stop-color="#5d86a8" stop-opacity="0"/>
    </radialGradient>''')

    d.append('''<radialGradient id="meltPatch" cx="50%%" cy="50%%" r="52%%">
      <stop offset="0" stop-color="#e8f4fc" stop-opacity="0.85"/>
      <stop offset="0.62" stop-color="#dceaf6" stop-opacity="0.55"/>
      <stop offset="1" stop-color="#dceaf6" stop-opacity="0"/>
    </radialGradient>''')

    d.append('''<radialGradient id="mistBlob" cx="50%%" cy="50%%" r="50%%">
      <stop offset="0" stop-color="%s" stop-opacity="0.55"/>
      <stop offset="0.6" stop-color="%s" stop-opacity="0.20"/>
      <stop offset="1" stop-color="%s" stop-opacity="0"/>
    </radialGradient>''' % (cfg['mist'], cfg['mist'], cfg['mist']))

    d.append('''<linearGradient id="fogBand" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="%s" stop-opacity="0"/>
      <stop offset="0.65" stop-color="%s" stop-opacity="0.42"/>
      <stop offset="1" stop-color="%s" stop-opacity="0"/>
    </linearGradient>''' % (cfg['mist'], cfg['mist'], cfg['mist']))

    d.append('''<linearGradient id="cabinShade" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#000000" stop-opacity="0.55"/>
      <stop offset="0.6" stop-color="#000000" stop-opacity="0.16"/>
      <stop offset="1" stop-color="#ffb454" stop-opacity="0.06"/>
    </linearGradient>''')

    d.append('''<radialGradient id="glowWarm" cx="50%%" cy="50%%" r="50%%">
      <stop offset="0" stop-color="%s" stop-opacity="0.40"/>
      <stop offset="0.5" stop-color="%s" stop-opacity="0.12"/>
      <stop offset="1" stop-color="%s" stop-opacity="0"/>
    </radialGradient>''' % (warm, warm, warm))

    d.append('''<linearGradient id="spill" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="%s" stop-opacity="0.55"/>
      <stop offset="1" stop-color="%s" stop-opacity="0"/>
    </linearGradient>''' % (warm, warm))

    d.append('''<radialGradient id="moonGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="#dce9f6" stop-opacity="0.26"/>
      <stop offset="1" stop-color="#dce9f6" stop-opacity="0"/>
    </radialGradient>''')

    d.append('''<radialGradient id="moonHalo" cx="50%%" cy="50%%" r="50%%">
      <stop offset="0" stop-color="%s" stop-opacity="0.13"/>
      <stop offset="0.42" stop-color="%s" stop-opacity="0.05"/>
      <stop offset="1" stop-color="%s" stop-opacity="0"/>
    </radialGradient>''' % (face, face, face))

    d.append('''<radialGradient id="moonGlow2" cx="50%%" cy="50%%" r="50%%">
      <stop offset="0.55" stop-color="%s" stop-opacity="0.30"/>
      <stop offset="1" stop-color="%s" stop-opacity="0"/>
    </radialGradient>''' % (face, face))

    d.append('''<radialGradient id="moonLimb" cx="36%%" cy="32%%" r="72%%">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0.18"/>
      <stop offset="0.62" stop-color="#ffffff" stop-opacity="0.02"/>
      <stop offset="1" stop-color="%s" stop-opacity="0.42"/>
    </radialGradient>''' % shade)

    d.append('''<radialGradient id="flakeSoft" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0.85"/>
      <stop offset="0.45" stop-color="#e6f2fb" stop-opacity="0.40"/>
      <stop offset="1" stop-color="#dbe9f5" stop-opacity="0"/>
    </radialGradient>''')

    d.append('''<radialGradient id="firefly" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="#ffe9a8" stop-opacity="0.85"/>
      <stop offset="1" stop-color="#ffd166" stop-opacity="0"/>
    </radialGradient>''')

    d.append('''<radialGradient id="smokeWarm" cx="50%%" cy="50%%" r="50%%">
      <stop offset="0" stop-color="%s" stop-opacity="0.9"/>
      <stop offset="1" stop-color="%s" stop-opacity="0"/>
    </radialGradient>''' % (warm, warm))

    d.append('''<radialGradient id="smokeCool" cx="50%%" cy="50%%" r="50%%">
      <stop offset="0" stop-color="%s" stop-opacity="0.85"/>
      <stop offset="1" stop-color="%s" stop-opacity="0"/>
    </radialGradient>''' % (cfg['smoke'][1], cfg['smoke'][1]))

    d.append('''<pattern id="screen" width="4" height="4" patternUnits="userSpaceOnUse">
      <circle cx="1" cy="1" r="0.55" fill="#000000" opacity="0.5"/>
    </pattern>''')

    d.append('''<pattern id="grain" width="9" height="9" patternUnits="userSpaceOnUse">
      <circle cx="1.3" cy="2.1" r="0.5" fill="#ffffff" opacity="0.10"/>
      <circle cx="5.6" cy="1.2" r="0.4" fill="#ffffff" opacity="0.07"/>
      <circle cx="7.4" cy="6.3" r="0.6" fill="#000000" opacity="0.15"/>
      <circle cx="3.1" cy="7.1" r="0.45" fill="#000000" opacity="0.12"/>
      <circle cx="8.2" cy="3.4" r="0.35" fill="#ffffff" opacity="0.05"/>
      <circle cx="2.2" cy="5.0" r="0.3" fill="#000000" opacity="0.07"/>
    </pattern>''')

    d.append('''<radialGradient id="vignette" cx="50%" cy="48%" r="68%">
      <stop offset="0.52" stop-color="#000000" stop-opacity="0"/>
      <stop offset="1" stop-color="#000000" stop-opacity="0.58"/>
    </radialGradient>''')

    d.append('''<linearGradient id="splitTone" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#2b6fa8" stop-opacity="0.16"/>
      <stop offset="0.55" stop-color="#000000" stop-opacity="0"/>
      <stop offset="1" stop-color="%s" stop-opacity="0.10"/>
    </linearGradient>''' % warm)

    d.append('''<linearGradient id="facetShade" x1="0" y1="140" x2="0" y2="400"
        gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#000000" stop-opacity="0.34"/>
      <stop offset="0.42" stop-color="#000000" stop-opacity="0.15"/>
      <stop offset="1" stop-color="#000000" stop-opacity="0"/>
    </linearGradient>''')

    d.append('''<linearGradient id="facetLit" x1="0" y1="140" x2="0" y2="400"
        gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="%s" stop-opacity="0.20"/>
      <stop offset="0.5" stop-color="%s" stop-opacity="0.07"/>
      <stop offset="1" stop-color="%s" stop-opacity="0"/>
    </linearGradient>''' % (far_rim, far_rim, far_rim))

    d.append('''<linearGradient id="crestFade" x1="0" y1="0" x2="%d" y2="0"
        gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="%s" stop-opacity="0.02"/>
      <stop offset="0.42" stop-color="%s" stop-opacity="0.10"/>
      <stop offset="%.3f" stop-color="%s" stop-opacity="0.42"/>
      <stop offset="1" stop-color="%s" stop-opacity="0.08"/>
    </linearGradient>''' % (W, far_rim, far_rim, moon_cx / W, far_rim, far_rim))

    d.append('''<linearGradient id="fieldDepth" x1="0" y1="388" x2="0" y2="560"
        gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="0.14" stop-color="#ffffff" stop-opacity="0.045"/>
      <stop offset="0.55" stop-color="#ffffff" stop-opacity="0.012"/>
      <stop offset="1" stop-color="#000000" stop-opacity="0.16"/>
    </linearGradient>''')

    if stage >= 8:
        d.append('''<filter id="soft" x="-20%" y="-120%" width="140%" height="340%">
      <feGaussianBlur stdDeviation="4.6"/>
    </filter>''')

    return '<defs>' + ''.join(d) + '</defs>'


# --------------------------------------------------------------------------
# the scene
# --------------------------------------------------------------------------
def build(t=0.0, stage=10, season='winter', width=W, height=H, view_x=0,
          view_w=None, theme='classic', no_santa=False):
    """Iteration `stage` of the scene, at time `t` of the loop."""
    if height != H:
        # every ridge, drift and glyph is placed in a 560px-tall design space;
        # accepting another height would emit a silently wrong frame
        raise SystemExit('the scene is drawn for height=%d; scale with --width/--view'
                         % H)
    if stage <= 1:
        return build_v1(t, width, height, view_x, view_w)
    if stage < THRESH['seasons']:
        season = 'winter'
    cfg = season_cfg(season)
    view_w = view_w or width
    on = {k: stage >= v for k, v in THRESH.items()}
    snow_amt = 1.0 if cfg['ground'] == 'snow' else 0.0
    if cfg['name'] == 'spring':
        snow_amt = 0.25

    out = []
    out.append(defs(cfg, stage))
    out.append('<rect width="%d" height="%d" fill="url(#sky)"/>' % (W, H))
    if on['depth']:
        out.append('<ellipse cx="%d" cy="%d" rx="820" ry="520" fill="url(#skyScatter)"/>'
                   % (cfg['moon'][0], cfg['moon'][1]))
        out.append('<rect x="0" y="%.0f" width="%d" height="%.0f" fill="url(#horizonGlow)"/>'
                   % (H * 0.36, W, H * 0.5))
    out.append('<rect width="%d" height="%d" fill="url(#skyVignette)"/>' % (W, H))
    out.append(milky_way(stage, cfg))
    out.append(stars(t, stage, cfg))
    if theme == 'christmas':
        out.append(aurora(t, stage, cfg))
    out.append(clouds(t, stage, cfg))
    out.append(moon(stage, cfg))

    if on['depth']:
        # furthest range: barely separated from the sky, and only its shoulders
        # clear the next ridge - that gap is what reads as distance
        out.append(mountain(RANGES['deep'], cfg['deep'][0], cfg['deep'][1], stage,
                            shade_op=0.30, rim_op=0.16, wid=1.0,
                            fog_op=0.0, sid='deep'))
        out.append('<ellipse cx="760" cy="%d" rx="620" ry="150" '
                   'fill="url(#peakGlow)"/>' % (BASE - 150))
        out.append('<rect x="0" y="%d" width="%d" height="130" fill="url(#fogBand)" '
                   'opacity="0.42"/>' % (BASE - 176, W))
    out.append(mountain(RANGES['far'], cfg['far'][0], cfg['far'][1], stage,
                        shade_op=0.52, rim_op=0.20, wid=1.4,
                        snow=cfg['snow'] if snow_amt else None,
                        snowline=198 if cfg['name'] != 'summer' else 220,
                        snow_amp=17.0,
                        fog_op=0.34 if on['depth'] else 0.0, sid='far'))
    out.append(mountain(RANGES['mid'], cfg['mid'][0], cfg['mid'][1], stage,
                        shade_op=0.70, rim_op=0.16, wid=1.3,
                        snow=cfg['snow'] if snow_amt > 0.5 else None,
                        snowline=322, snow_amp=13.0,
                        fog_op=0.26 if on['depth'] else 0.0, sid='mid'))
    out.append(mountain(RANGES['near'], cfg['near'][0], cfg['near'][1], stage,
                        shade_op=0.78, rim_op=0.14, wid=1.1,
                        fog_op=0.0, sid='near'))
    out.append('<rect x="0" y="%d" width="%d" height="150" fill="url(#fogBand)" '
               'opacity="%.2f"/>' % (BASE - 130, W, 0.55 if on['depth'] else 0.85))

    out.append(treeline(BASE + 10, 12, 30, cfg['tree_far'], cfg, stage,
                        seed=91, snow=snow_amt * 0.5, lit=1.0, shadows=False))
    out.append(land(stage, cfg))
    out.append(treeline(432, 16, 40, cfg['tree_far'], cfg, stage,
                        seed=205, jitter=5, snow=snow_amt * 0.5, lit=0.8))
    out.append(pond(stage, cfg))
    out.append(snow_bank(stage, cfg))
    out.append(path_worn(stage, cfg))

    if theme == 'christmas':
        out.append(xmas_tree(t, cfg, CABIN_X - 176, CABIN_BASE + 6, 128))
    out.append(cabin(t, stage, cfg))
    if theme == 'christmas':
        out.append(xmas_cabin(t, cfg, CABIN_X, CABIN_BASE, CABIN_W, CABIN_H,
                              (CABIN_X + CABIN_W / 2, CABIN_BASE - CABIN_H - ROOF_H + 2),
                              (CABIN_X - 11, CABIN_BASE - CABIN_H + 4),
                              (CABIN_X + CABIN_W + 11, CABIN_BASE - CABIN_H + 4)))
    out.append(smoke(t, stage, cfg, 1.0 if cfg['name'] in ('winter', 'autumn') else 0.75))
    out.append(raven(stage))
    out.append(woodpile(stage, cfg))
    out.append(fence(cfg))
    out.append(near_band(474, 7, 40, 68, seed=205, cfg=cfg, stage=stage,
                         jitter=4, snow=snow_amt * 0.55, lit=0.7))
    out.append(near_band(506, 5, 58, 94, seed=143, cfg=cfg, stage=stage,
                         jitter=6, snow=snow_amt * 0.55, lit=0.6))
    out.append(tree_shadowed(-14, 524, 344, 138, cfg['tree_near'], cfg, stage,
                             snow=snow_amt * (0.72 if stage >= 9 else 0.4), seed=7, lit=1.0))

    out.append(tree_shadowed(1436, 532, 316, 132, cfg['tree_near'], cfg, stage,
                             snow=snow_amt * 0.35, seed=13, lit=0.9))
    out.append(tree_shadowed(1348, 544, 262, 108, cfg['tree_near'], cfg, stage,
                             snow=snow_amt * 0.25, seed=23, lit=0.8))
    out.append(near_band(556, 4, 66, 104, seed=311, cfg=cfg, stage=stage,
                         jitter=5, snow=0.0, lit=0.5))

    if on['final']:
        out.append('<path d="M-40 %d L-40 552 C 240 520, 520 566, 760 546 '
                   'C 1000 526, 1240 566, 1480 540 L1480 %dZ" fill="#08131d" '
                   'opacity="0.5"/>' % (H + 40, H + 40))
        out.append('<path d="M-40 552 C 240 520, 520 566, 760 546 C 1000 526, '
                   '1240 566, 1480 540" fill="none" stroke="#3d6076" '
                   'stroke-opacity="0.18" stroke-width="1.4"/>')
        out.append(tree(-40, 596, 300, 150, '#03070b', cfg, stage,
                        snow=snow_amt * 0.5, seed=91, lit=1.0))
        out.append(tree(1478, 604, 330, 160, '#03070b', cfg, stage,
                        snow=snow_amt * 0.45, seed=97, lit=1.0))
        out.append('<rect x="0" y="%d" width="%d" height="90" fill="url(#fogBand)" '
                   'opacity="0.22"/>' % (H - 120, W))
    else:
        out.append(foreground_drift(cfg))

    if on['grade']:
        out.append('<rect width="%d" height="%d" fill="url(#grain)" opacity="0.55"/>'
                   % (W, H))
    else:
        out.append('<rect width="%d" height="%d" fill="url(#screen)" opacity="0.35"/>'
                   % (W, H))
    out.append('<rect width="%d" height="%d" fill="url(#vignette)"/>' % (W, H))
    if on['grade']:
        out.append('<rect width="%d" height="%d" fill="url(#splitTone)"/>' % (W, H))
    out.append(valley_mist(stage, t, cfg))
    out.append(precip(t, stage, cfg))
    if on['grade']:
        out.append('<circle cx="%d" cy="%d" r="%.0f" fill="url(#moonGlow2)" '
                   'opacity="0.45"/>' % (cfg['moon'][0], cfg['moon'][1],
                                         cfg['moon'][2] * 3.4))
    if theme == 'christmas' and not no_santa:
        out.append(santa(t))
    out.append(type_block(view_x, view_w))

    head = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" '
            'viewBox="%d 0 %d %d" role="img" aria-labelledby="t d" '
            'data-iteration="%d" data-season="%s" data-view="%d:%d" '
            'data-theme="%s" data-no-santa="%d">\n'
            '  <title id="t">Owen - a cabin in a %s clearing</title>\n'
            '  <desc id="d">A moonlit clearing: an engraved mountain range, a pine '
            'forest and a log cabin with warm lit windows. %s</desc>\n'
            % (width, height, view_x, view_w, height, stage, season, view_x, view_w,
               theme, 1 if no_santa else 0, season,
               'Snow falls, chimney smoke drifts, and the stars turn.' if snow_amt
               else 'Smoke drifts off the chimney and the stars turn.'))
    return head + ''.join(out) + '\n</svg>\n'


def raven(stage):
    """A perched raven on the roof ridge - the small thing that rewards a look."""
    x = CABIN_X + 32
    y = CABIN_BASE - CABIN_H - ROOF_H + 6
    if stage < 5:
        return ('<g fill="#0f0b09">'
                '<path d="M%d %d q7 -10 16 -9 q10 1 12 9 q-14 5 -28 0Z"/>'
                '<circle cx="%d" cy="%d" r="4.4"/>'
                '<path d="M%d %d l8 3.4 l-8 1.2Z"/></g>'
                % (x, y, x + 25, y - 7, x + 28, y - 7))
    return ('<g fill="#06080a">'
            '<path d="M%d %d q7 -10 16 -9 q10 1 12 9 q-14 5 -28 0Z"/>'
            '<circle cx="%d" cy="%d" r="4.4"/>'
            '<path d="M%d %d l8 3.4 l-8 1.2Z"/>'
            '<path d="M%d %d l-7 11 l4 1 l6 -10Z"/>'
            '<path d="M%d %d l-9 6 l10 1Z"/>'
            '<circle cx="%d" cy="%.1f" r="1.1" fill="#c9a227" opacity="0.8"/>'
            '</g>'
            % (x, y, x + 25, y - 7, x + 28, y - 7,
               x + 21, y + 2, x + 4, y + 1, x + 26.5, y - 7.6))


def tree_shadowed(x, base, height, width, fill, cfg, stage, snow=0.0, seed=0,
                  lit=0.0):
    """A single near tree with its cast shadow behind it."""
    lead = ''
    if stage >= 3:
        lead = ground_shadow(x, base, width, height, 0.24) + contact(x, base, width)
    return lead + tree(x, base, height, width, fill, cfg, stage,
                       snow=snow, seed=seed, lit=lit)


def foreground_drift(cfg):
    return (
        '<path d="M-40 %d L-40 552 C 240 520, 520 566, 760 546 '
        'C 1000 526, 1240 566, 1480 540 L1480 %dZ" fill="%s" opacity="0.85"/>'
        '<path d="M-40 552 C 240 520, 520 566, 760 546 C 1000 526, 1240 566, '
        '1480 540" fill="none" stroke="%s" stroke-opacity="0.18" stroke-width="1.4"/>'
        % (H + 40, H + 40, cfg['land'][0], cfg['land'][3]))


# --------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--frames', metavar='DIR')
    ap.add_argument('--fps', type=float, default=12.5)
    ap.add_argument('--iteration', type=int, default=10, help='1-10')
    ap.add_argument('--season', default='winter',
                    help='spring|summer|autumn|winter|auto')
    ap.add_argument('--width', type=int, default=W)
    ap.add_argument('--view', help='crop as X:WIDTH in design space')
    ap.add_argument('--out', default=OUT)
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--list', action='store_true')
    ap.add_argument('--theme', default='classic', choices=('classic', 'christmas'))
    ap.add_argument('--no-santa', action='store_true',
                    help='christmas scene without Santa, for a page that animates him itself')
    args = ap.parse_args()

    if args.list:
        for n, key, note in STAGE_NOTES:
            print(' %2d  %-8s %s' % (n, key, note))
        return

    if not 1 <= args.iteration <= 10:
        sys.exit('--iteration must be 1-10')

    season = args.season
    if season == 'auto':
        season = season_for(datetime.date.today())
    if season not in SEASON_ORDER:
        sys.exit('--season must be one of %s' % ', '.join(SEASON_ORDER + ('auto',)))

    vx, vw = 0, None
    if args.view:
        a, b = args.view.split(':')
        vx, vw = float(a), float(b)

    if args.frames:
        os.makedirs(args.frames, exist_ok=True)
        n = int(round(LOOP * args.fps))
        for i in range(n):
            svg = build(i * LOOP / n, args.iteration, season,
                        args.width, H, int(vx),
                        int(vw) if vw else None, args.theme)
            open(os.path.join(args.frames, 'f%04d.svg' % i), 'w',
                 encoding='utf-8', newline='\n').write(svg)
        print('wrote %d frames to %s' % (n, args.frames))
        return

    svg = build(0.0, args.iteration, season, args.width, H,
                int(vx), int(vw) if vw else None, args.theme, args.no_santa)
    if args.check:
        if not os.path.exists(args.out):
            print('%s is missing' % os.path.basename(args.out))
            sys.exit(1)
        cur = open(args.out, encoding='utf-8').read()
        # The committed file says which iteration and season made it. Regenerate
        # for *that*, not for the CLI defaults - otherwise shipping an autumn or
        # a mobile hero would fail the check that is supposed to validate it.
        want_stage, want_season = args.iteration, season
        # Read each stamp independently: a single regex that assumes one
        # attribute order fails silently the moment anything reorders the header.
        def stamp(name):
            hit = re.search(r'%s="([^"]*)"' % name, cur)
            return hit.group(1) if hit else None

        want_theme, want_no_santa = args.theme, args.no_santa
        if stamp('data-iteration'):
            want_stage = int(stamp('data-iteration'))
            want_season = stamp('data-season') or want_season
            view = (stamp('data-view') or '').split(':')
            if len(view) == 2:
                vx, vw = int(view[0]), int(view[1])
            want_theme = stamp('data-theme') or want_theme
            want_no_santa = (stamp('data-no-santa') or '0') == '1'
            if not 1 <= want_stage <= len(STAGE_NOTES) or want_season not in SEASON_ORDER:
                # a stamp the generator cannot produce is a corrupt file, not a
                # crash: nobody wants a KeyError traceback out of a lint check
                print('%s carries a stamp this generator cannot produce '
                      '(iteration %d, season %r)'
                      % (os.path.basename(args.out), want_stage, want_season))
                sys.exit(1)
        rebuilt = build(0.0, want_stage, want_season, args.width, H, vx, vw,
                        want_theme, want_no_santa)
        if cur != rebuilt:
            print('%s is stale (committed: iteration %d %s %dx%d)'
                  % (os.path.basename(args.out), want_stage, want_season,
                     args.width, H))
            sys.exit(1)
        print('%s is current (iteration %d, %s, %s)'
              % (os.path.basename(args.out), want_stage, want_season, want_theme))
        return
    out_dir = os.path.dirname(args.out)
    if out_dir:                       # a bare filename has no directory
        os.makedirs(out_dir, exist_ok=True)
    open(args.out, 'w', encoding='utf-8', newline='\n').write(svg)
    print('wrote %s (%d bytes, iteration %d, %s)'
          % (os.path.basename(args.out), len(svg), args.iteration, season))


if __name__ == '__main__':
    main()
