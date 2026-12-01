#!/usr/bin/env python3
'''
Generate the profile's landscape hero - a night clearing with a cabin.

Deterministic, stdlib only. Emits one SVG (static) or a frame sequence with the
animation state baked in, which build_webp.py then rasterises and encodes.

    python3 scripts/generate_scene.py                      # assets/scene.svg
    python3 scripts/generate_scene.py --frames DIR --fps 12.5
    python3 scripts/generate_scene.py --width 880 --view 560:880 --out ...

The animation loops at 4.8 s: every period divides it (snow 4.8, smoke 4.8,
stars 1.2 / 1.6 / 2.4 / 4.8, window 1.2), so the WebP repeats without a cut.
'''

import argparse
import math
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'scene.svg')

W, H = 1440, 560
LOOP = 4.8
BASE = 388

# palette - cold night, one warm light
FAR_FILL, FAR_EDGE = '#122234', '#2f5372'
MID_FILL, MID_EDGE = '#0d1a26', '#22405a'
FOG = '#0a1a28'
SNOW_FAR, SNOW_NEAR = '#b9cfe2', '#cfdeec'
TREE_FAR, TREE_NEAR = '#0a1620', '#04090e'
LAND = ['#091219', '#0c1a24', '#101f2b']
LAND_EDGE = '#33506a'
CABIN = '#191310'
CABIN_DARK = '#0f0b09'
ROOF = '#8ba0b4'
WARM = '#ffb454'
WARM_HOT = '#ffe0ae'
INK = '#e9eef5'
DIM = '#8ea3b6'
AMBER = '#f0a95c'
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
SERIF = "'Iowan Old Style', 'Palatino Linotype', Palatino, 'Book Antiqua', Georgia, serif"

# each range: (x, height, half_width, sharpness)
# (x, height, left_half_width, right_half_width, sharpness) - asymmetric on purpose
FAR_PEAKS = [(104, 118, 240, 210, 1.6), (298, 92, 200, 250, 1.7),
             (498, 148, 240, 286, 1.5), (726, 206, 268, 214, 1.55),
             (946, 238, 232, 196, 1.5), (1146, 186, 208, 244, 1.6),
             (1332, 228, 244, 198, 1.5), (1468, 176, 200, 222, 1.6)]
MID_PEAKS = [(-20, 62, 220, 190, 1.6), (176, 52, 190, 230, 1.7),
             (368, 88, 214, 178, 1.5), (556, 64, 186, 220, 1.6),
             (742, 104, 220, 186, 1.5), (948, 78, 194, 228, 1.6),
             (1128, 118, 212, 178, 1.45), (1312, 82, 186, 220, 1.6),
             (1458, 112, 204, 194, 1.5)]

CABIN_X, CABIN_BASE, CABIN_W, CABIN_H = 986, 402, 122, 60
STAR_COUNT = 150
FLAKE_COUNT = 170


def y_at(x, peaks, base):
    '''Ridge height at x: max of every peak's asymmetric concave falloff.'''
    best = 0.0
    for px, ph, wl, wr, sharp in peaks:
        w = wl if x < px else wr
        if w <= 0:
            continue
        d = abs(x - px) / w
        if d < 1.0:
            h = ph * (1.0 - d) ** sharp
            if h > best:
                best = h
    # low-frequency undulation so the range is not just a row of cones
    if best > 6:
        best += 9.0 * math.sin(x / 96.0) + 5.0 * math.sin(x / 41.0 + 1.7)
    return base - max(best, 0.0)


def ridge_path(peaks, base, x0=-40, x1=W + 40, step=6):
    pts = [(x0, base)]
    x = x0
    while x <= x1:
        pts.append((x, y_at(x, peaks, base)))
        x += step
    pts.append((x1, base))
    return pts


def smooth_path(pts):
    '''Catmull-Rom through the points, as cubic beziers.'''
    if len(pts) < 3:
        return 'M' + ' L'.join(f'{a:.1f} {b:.1f}' for a, b in pts)
    d = [f'M{pts[0][0]:.1f} {pts[0][1]:.1f}']
    for i in range(len(pts) - 1):
        p0 = pts[max(i - 1, 0)]
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[min(i + 2, len(pts) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d.append(f'C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}')
    return ' '.join(d)


def range_with_contours(peaks, base, fill, edge, gid, rim_op=0.35, shade_op=0.55):
    '''A mountain range: filled silhouette, rim light, soft vertical shading.'''
    pts = ridge_path(peaks, base)
    ridge_d = smooth_path(pts)
    body = f'{ridge_d} L{pts[-1][0]:.1f} {base} L{pts[0][0]:.1f} {base}Z'
    rim = (f'<path d="{ridge_d}" fill="none" stroke="{edge}" stroke-opacity="{rim_op}" '
           f'stroke-width="1.4" stroke-linejoin="round"/>')
    shade = (f'<path d="{body}" fill="url(#{gid})" opacity="{shade_op}"/>')
    return f'<path d="{body}" fill="{fill}"/>{shade}{rim}'


def snow_caps(peaks, base, snowline, amp=22, opacity=0.55):
    '''Snow on the peaks: the ridge itself, filled pale above a wavy snowline.'''
    pts = ridge_path(peaks, base)
    ridge_d = smooth_path(pts)
    body = f'{ridge_d} L{pts[-1][0]:.1f} {base} L{pts[0][0]:.1f} {base}Z'
    # the snowline: a wave the snow sits above, with a few deeper pockets
    wave = []
    x = -60.0
    while x <= W + 60:
        y = snowline + amp * math.sin(x / 78.0) + amp * 0.55 * math.sin(x / 31.0 + 2.1)
        wave.append((x, y))
        x += 8
    clip = 'M-60 -60 L' + f'{W + 60} -60 L' + ' L'.join(f'{a:.1f} {b:.1f}' for a, b in reversed(wave)) + 'Z'
    return (f'<clipPath id="snowline"><path d="{clip}"/></clipPath>'
            f'<path d="{body}" fill="#c3d7e8" opacity="{opacity}" clip-path="url(#snowline)"/>'
            f'<path d="{body}" fill="none" stroke="#dfeaf5" stroke-opacity="{opacity * 0.5:.2f}" '
            f'stroke-width="1.2" clip-path="url(#snowline)"/>')


def pine(x, base, height, width, fill, snow=0.0, seed=0):
    '''A conifer as one notched silhouette - reads at any size.'''
    rng = random.Random(seed or int(x * 31 + height))
    half = width * 0.5
    layers = 4 if height < 60 else 5
    left, right = [], []
    for i in range(layers):
        t = i / layers
        y_in = base - height * (0.16 + 0.80 * t)
        y_out = base - height * (0.16 + 0.80 * t + 0.20)
        w_at = half * (1.0 - t * 0.94) * rng.uniform(0.92, 1.06)
        left.append((x - w_at * 0.34, y_in))
        left.append((x - w_at, y_out))
        right.append((x + w_at * 0.34, y_in))
        right.append((x + w_at, y_out))

    trunk_w = max(1.4, width * 0.045)
    outline = ([(x - trunk_w, base)] + left +
               [(x, base - height)] + list(reversed(right)) + [(x + trunk_w, base)])
    d = "M" + " L".join(f"{a:.1f} {b:.1f}" for a, b in outline) + "Z"

    out = [f'<rect x="{x - trunk_w:.1f}" y="{base - height * 0.18:.1f}" '
           f'width="{trunk_w * 2:.1f}" height="{height * 0.19:.1f}" fill="{fill}"/>',
           f'<path d="{d}" fill="{fill}"/>']
    if snow and height > 70:
        # snow catching the upper branches, on the moon side
        cap = []
        for i in range(layers - 1, max(layers - 3, 0) - 1, -1):
            t = i / layers
            y = base - height * (0.16 + 0.80 * t + 0.20)
            w_at = half * (1.0 - t * 0.94)
            cap.append((x + w_at * 0.15, y + height * 0.02))
            cap.append((x + w_at * 0.92, y - height * 0.005))
        if cap:
            cd = "M" + " L".join(f"{a:.1f} {b:.1f}" for a, b in cap) + "Z"
            out.append(f'<path d="{cd}" fill="{SNOW_NEAR}" opacity="{snow * 0.30:.2f}"/>')
    return "".join(out)


def stars(t):
    rng = random.Random(20261201)
    out = []
    for i in range(STAR_COUNT):
        x = rng.uniform(6, W - 6)
        y = rng.uniform(10, 300)
        r = rng.choice([0.6, 0.8, 1.0, 1.3, 1.8])
        period = rng.choice([1.2, 1.6, 2.4, 4.8])
        phase = rng.uniform(0, period)
        k = 0.5 - 0.5 * math.cos(2 * math.pi * ((t + phase) / period))
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#cfe2f2" opacity="{0.22 + 0.7 * k:.2f}"/>')
    return ''.join(out)


def treeline(base, count, hmin, hmax, fill, seed, jitter=6):
    '''Clustered conifers along a base line: mixed heights, gaps, big outliers.'''
    rng = random.Random(seed)
    out = []
    x = -50.0
    while x < W + 50:
        cluster = rng.randint(1, 4)
        for k in range(cluster):
            px = x + k * rng.uniform(8, 22)
            h = rng.uniform(hmin, hmax)
            if rng.random() < 0.14:                     # occasional tall outlier
                h *= rng.uniform(1.4, 2.1)
            out.append(pine(px, base + rng.uniform(-jitter, jitter), h,
                            h * rng.uniform(0.34, 0.52), fill,
                            seed=int(px * 13 + h)))
        x += cluster * rng.uniform(10, 24) + rng.uniform(14, 52)
    return ''.join(out)


def cabin(t):
    x, base, w, h = CABIN_X, CABIN_BASE, CABIN_W, CABIN_H
    roof_h = 38
    flick = 0.84 + 0.16 * (0.5 - 0.5 * math.cos(2 * math.pi * t / 1.2))
    out = [
        f'<ellipse cx="{x + w / 2:.0f}" cy="{base + 12:.0f}" rx="{w * 1.05:.0f}" ry="26" fill="url(#glowWarm)" opacity="{0.7 * flick:.2f}"/>',
        f'<rect x="{x}" y="{base - h}" width="{w}" height="{h}" fill="{CABIN}"/>',
        f'<rect x="{x}" y="{base - h}" width="{w}" height="{h}" fill="url(#cabinShade)"/>',
        f'<path d="M{x} {base - h + 16}h{w} M{x} {base - h + 32}h{w} M{x} {base - h + 48}h{w}" '
        f'stroke="#0a0706" stroke-opacity="0.55" stroke-width="1"/>',
        f'<path d="M{x - 14} {base - h + 1} L{x + w / 2:.0f} {base - h - roof_h} L{x + w + 14} {base - h + 1}Z" fill="{CABIN_DARK}"/>',
        f'<path d="M{x - 8} {base - h - 1} L{x + w / 2:.0f} {base - h - roof_h + 4} L{x + w + 8} {base - h - 1} '
        f'L{x + w + 3} {base - h + 5} L{x + w / 2:.0f} {base - h - roof_h + 10} L{x - 3} {base - h + 5}Z" fill="{ROOF}" opacity="0.9"/>',
        f'<rect x="{x + w - 34}" y="{base - h - roof_h + 6}" width="12" height="24" fill="{CABIN_DARK}"/>',
        f'<rect x="{x + w - 35}" y="{base - h - roof_h + 5}" width="14" height="4" fill="{ROOF}" opacity="0.85"/>',
        f'<rect x="{x + w / 2 - 10:.0f}" y="{base - 28}" width="20" height="28" fill="#0a0807"/>',
        f'<rect x="{x + 13}" y="{base - h + 16}" width="26" height="21" fill="{WARM}" opacity="{flick:.2f}"/>',
        f'<rect x="{x + w - 39}" y="{base - h + 16}" width="26" height="21" fill="{WARM}" opacity="{flick:.2f}"/>',
        f'<rect x="{x + 13}" y="{base - h + 16}" width="26" height="21" fill="{WARM_HOT}" opacity="{0.45 * flick:.2f}"/>',
        f'<rect x="{x + w - 39}" y="{base - h + 16}" width="26" height="21" fill="{WARM_HOT}" opacity="{0.45 * flick:.2f}"/>',
    ]
    for wx in (x + 13, x + w - 39):
        out.append(f'<path d="M{wx + 13} {base - h + 16} v21 M{wx} {base - h + 26.5} h26" stroke="#3a2410" stroke-width="1.3"/>')
    for i in range(8):
        p = ((t / LOOP) + i / 8.0) % 1.0
        sy = base - h - roof_h + 4 - p * 108
        sx = x + w - 28 + math.sin(p * 4.6 + i * 0.9) * 13 + p * 20
        r = 4 + p * 19
        op = (1 - p) * 0.16
        if op > 0.008:
            out.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{r:.1f}" fill="#a8bccd" opacity="{op:.3f}"/>')
    return ''.join(out)


def raven():
    '''A perched raven on the roof ridge.'''
    x = CABIN_X + 30
    y = CABIN_BASE - CABIN_H - 38 + 3
    return (
        f'<g fill="{CABIN_DARK}">'
        f'<path d="M{x} {y} q7 -10 16 -9 q10 1 12 9 q-14 5 -28 0Z"/>'
        f'<circle cx="{x + 25}" cy="{y - 7}" r="4.4"/>'
        f'<path d="M{x + 28} {y - 7} l8 3.4 l-8 1.2Z"/>'
        f'<path d="M{x + 21} {y + 2} l-7 11 l4 1 l6 -10Z"/>'
        f'<path d="M{x + 4} {y + 1} l-9 6 l10 1Z"/>'
        f'</g>'
    )


def land():
    '''Snowfield: stacked drifts with a rim light on each crest.'''
    return (
        f'<path d="M-40 {BASE} L1480 {BASE} L1480 {H + 40} L-40 {H + 40}Z" fill="{LAND[0]}"/>'
        f'<path d="M-40 432 C 180 400, 360 446, 560 430 C 760 414, 900 452, 1080 436 C 1240 422, 1360 446, 1480 428 L1480 {H + 40} L-40 {H + 40}Z" fill="{LAND[1]}"/>'
        f'<path d="M-40 432 C 180 400, 360 446, 560 430 C 760 414, 900 452, 1080 436 C 1240 422, 1360 446, 1480 428" fill="none" stroke="{LAND_EDGE}" stroke-opacity="0.30" stroke-width="1.2"/>'
        f'<path d="M-40 512 C 200 480, 420 528, 660 508 C 900 488, 1160 534, 1480 506 L1480 {H + 40} L-40 {H + 40}Z" fill="{LAND[2]}"/>'
        f'<path d="M-40 512 C 200 480, 420 528, 660 508 C 900 488, 1160 534, 1480 506" fill="none" stroke="{LAND_EDGE}" stroke-opacity="0.22" stroke-width="1.2"/>'
        f'<path d="M120 470 C 300 452, 470 486, 640 470" fill="none" stroke="{LAND_EDGE}" stroke-opacity="0.10" stroke-width="1"/>'
        f'<path d="M820 476 C 980 458, 1140 492, 1330 470" fill="none" stroke="{LAND_EDGE}" stroke-opacity="0.10" stroke-width="1"/>'
        f'<path d="M-40 400 C 160 384, 340 412, 520 398" fill="none" stroke="{LAND_EDGE}" stroke-opacity="0.08" stroke-width="1"/>'
    )


def flakes(t):
    rng = random.Random(4242)
    out = []
    for i in range(FLAKE_COUNT):
        x0 = rng.uniform(-20, W + 20)
        r = rng.uniform(0.6, 2.1)
        speed = rng.uniform(0.8, 1.2)
        drift = rng.uniform(8, 34)
        p = ((t / LOOP) * speed + i * 0.0137) % 1.0
        y = -16 + p * (H + 32)
        x = x0 + math.sin(p * 3.1 + i * 0.7) * drift
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#dbe9f5" opacity="{0.22 + 0.45 * rng.random():.2f}"/>')
    return ''.join(out)


def woodpile():
    """Split logs stacked against the cabin's near wall."""
    x = CABIN_X - 34
    y = CABIN_BASE - 6
    out = []
    for row in range(3):
        for i in range(3 - row):
            cx = x + i * 11 + row * 5
            out.append(f'<ellipse cx="{cx:.1f}" cy="{y - row * 9:.1f}" rx="5.4" ry="4.4" '
                       f'fill="#241a12" stroke="#3a2a1c" stroke-width="0.9"/>')
    out.append(f'<ellipse cx="{x + 16:.1f}" cy="{y - 27:.1f}" rx="17" ry="4" fill="#a8bccd" opacity="0.25"/>')
    return ''.join(out)


def fence():
    """Three posts and two rails to the left of the cabin, half-buried in snow."""
    out = []
    x0 = CABIN_X - 150
    for i in range(3):
        px = x0 + i * 44
        out.append(f'<rect x="{px}" y="{CABIN_BASE - 26}" width="4" height="30" fill="#0a0f14"/>')
        out.append(f'<rect x="{px - 1}" y="{CABIN_BASE - 28}" width="6" height="4" fill="#9fb3c4" opacity="0.35"/>')
    for ry in (CABIN_BASE - 22, CABIN_BASE - 12):
        out.append(f'<path d="M{x0} {ry} H{x0 + 88}" stroke="#0a0f14" stroke-width="2.4"/>')
    return ''.join(out)


def near_band(base, count, hmin, hmax, seed, jitter=6, snow=0.35):
    """A sparse band of near trees: silhouettes, snow on the branches."""
    rng = random.Random(seed)
    out = []
    x = -40.0
    while x < W + 40 and count > 0:
        h = rng.uniform(hmin, hmax)
        out.append(pine(x, base + rng.uniform(-jitter, jitter), h, h * rng.uniform(0.36, 0.52),
                        TREE_NEAR, snow=snow, seed=int(x * 7 + h)))
        x += rng.uniform(70, 190)
        count -= 1
    return ''.join(out)


def foreground_drift():
    """A near snowbank along the bottom edge - gives the frame a floor."""
    return (
        f'<path d="M-40 {H + 40} L-40 552 C 240 520, 520 566, 760 546 '
        f'C 1000 526, 1240 566, 1480 540 L1480 {H + 40}Z" fill="#060f16" opacity="0.85"/>'
        f'<path d="M-40 552 C 240 520, 520 566, 760 546 C 1000 526, 1240 566, 1480 540" '
        f'fill="none" stroke="{LAND_EDGE}" stroke-opacity="0.18" stroke-width="1.4"/>'
    )


def type_block(vx, width):
    scale = min(1.0, width / 1180.0)
    x = vx + 64
    return f'''
  <g>
    <path d="M{x} 58h46" stroke="{AMBER}" stroke-width="2" opacity="0.85"/>
    <text x="{x + 60}" y="64" font-family="{MONO}" font-size="{13 * scale:.1f}" letter-spacing="{4.6 * scale:.1f}" fill="{DIM}">THEROCKSSS<tspan fill="#4b6076"> / </tspan>OPEN WORKSHOP</text>
    <text x="{x - 4}" y="186" font-family="{SERIF}" font-size="{116 * scale:.1f}" fill="{INK}">Owen<tspan fill="{AMBER}">.</tspan></text>
    <text x="{x + 2}" y="236" font-family="{MONO}" font-size="{19 * scale:.1f}" fill="{DIM}">Agent-ready tools,</text>
    <text x="{x + 2}" y="266" font-family="{MONO}" font-size="{19 * scale:.1f}" fill="{DIM}">built in human-agent pairs.</text>
  </g>'''


def build(t=0.0, width=W, height=H, view_x=0, view_w=None):
    view_w = view_w or width
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="{view_x} 0 {view_w} {height}" role="img" aria-labelledby="t d">
  <title id="t">Owen - a cabin in a night clearing</title>
  <desc id="d">A moonlit clearing: an engraved mountain range, a pine forest, and a log cabin with warm lit windows. Snow falls, chimney smoke drifts, and the stars turn.</desc>
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#03060a"/>
      <stop offset="0.55" stop-color="#061019"/>
      <stop offset="1" stop-color="#0a1a28"/>
    </linearGradient>
    <linearGradient id="fog" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{FOG}" stop-opacity="0"/>
      <stop offset="0.7" stop-color="{FOG}" stop-opacity="0.85"/>
      <stop offset="1" stop-color="{FOG}" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="skyVignette" cx="50%" cy="42%" r="62%">
      <stop offset="0" stop-color="#0b1c2b" stop-opacity="0.55"/>
      <stop offset="1" stop-color="#02040a" stop-opacity="0.85"/>
    </radialGradient>
    <radialGradient id="typeScrim" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="#03060c" stop-opacity="0.78"/>
      <stop offset="1" stop-color="#03060c" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="cabinShade" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#000000" stop-opacity="0.5"/>
      <stop offset="1" stop-color="#000000" stop-opacity="0.05"/>
    </linearGradient>
    <radialGradient id="glowWarm" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="{WARM}" stop-opacity="0.34"/>
      <stop offset="1" stop-color="{WARM}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="rangeFar" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#000000" stop-opacity="0"/>
      <stop offset="0.65" stop-color="#000000" stop-opacity="0.25"/>
      <stop offset="1" stop-color="#02060c" stop-opacity="0.75"/>
    </linearGradient>
    <linearGradient id="rangeMid" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#000000" stop-opacity="0.15"/>
      <stop offset="1" stop-color="#02060c" stop-opacity="0.85"/>
    </linearGradient>
    <pattern id="screen" width="4" height="4" patternUnits="userSpaceOnUse">
      <circle cx="1" cy="1" r="0.55" fill="#000000" opacity="0.5"/>
    </pattern>
    <radialGradient id="vignette" cx="50%" cy="48%" r="68%">
      <stop offset="0.55" stop-color="#000000" stop-opacity="0"/>
      <stop offset="1" stop-color="#000000" stop-opacity="0.55"/>
    </radialGradient>
    <radialGradient id="moonGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="#dce9f6" stop-opacity="0.26"/>
      <stop offset="0.45" stop-color="#cfe0ef" stop-opacity="0.10"/>
      <stop offset="1" stop-color="#dce9f6" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <rect width="{W}" height="{H}" fill="url(#sky)"/>
  <rect width="{W}" height="{H}" fill="url(#skyVignette)"/>
  {stars(t)}
  <circle cx="1206" cy="96" r="96" fill="url(#moonGlow)"/>
  <circle cx="1206" cy="96" r="33" fill="#e6f0fa" opacity="0.95"/>
  <circle cx="1194" cy="86" r="7" fill="#c6d6e4" opacity="0.5"/>
  <circle cx="1216" cy="106" r="4.6" fill="#c6d6e4" opacity="0.4"/>

  {range_with_contours(FAR_PEAKS, BASE, FAR_FILL, FAR_EDGE, "rangeFar", rim_op=0.42, shade_op=0.55)}
  {snow_caps(FAR_PEAKS, BASE, snowline=246, amp=20, opacity=0.5)}
  <rect x="0" y="{BASE - 130}" width="{W}" height="150" fill="url(#fog)"/>
  {range_with_contours(MID_PEAKS, BASE + 10, MID_FILL, MID_EDGE, "rangeMid", rim_op=0.26, shade_op=0.7)}
  {treeline(BASE + 10, 64, 12, 30, TREE_FAR, seed=91)}
  {land()}
  {treeline(432, 30, 16, 40, TREE_FAR, seed=205, jitter=5)}
  <path d="M742 566 C 812 512, 906 462, 1040 410" fill="none" stroke="#060e15" stroke-width="20" stroke-linecap="round" opacity="0.55"/>
  <path d="M742 566 C 812 512, 906 462, 1040 410" fill="none" stroke="#1b3042" stroke-width="6" stroke-linecap="round" opacity="0.28"/>
  <ellipse cx="{CABIN_X + CABIN_W / 2:.0f}" cy="{CABIN_BASE + 5}" rx="{CABIN_W * 0.8:.0f}" ry="9" fill="#04090f" opacity="0.6"/>
  {cabin(t)}
  {raven()}
  {woodpile()}
  {fence()}
  {near_band(470, 22, 26, 54, seed=205, jitter=4, snow=0)}
  {near_band(500, 18, 40, 74, seed=143, jitter=6, snow=0)}
  {pine(-14, 524, 344, 138, TREE_NEAR, snow=0.4, seed=7)}
  {pine(74, 536, 268, 112, TREE_NEAR, snow=0.3, seed=19)}
  {pine(1436, 532, 316, 132, TREE_NEAR, snow=0.35, seed=13)}
  {pine(1348, 544, 262, 108, TREE_NEAR, snow=0.25, seed=23)}
  {near_band(556, 9, 52, 92, seed=311, jitter=5, snow=0)}
  {foreground_drift()}
  <rect width="{W}" height="{H}" fill="url(#screen)" opacity="0.5"/>
  <rect width="{W}" height="{H}" fill="url(#vignette)"/>
  {flakes(t)}
  {type_block(view_x, view_w)}
</svg>
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--frames', metavar='DIR')
    ap.add_argument('--fps', type=float, default=12.5)
    ap.add_argument('--width', type=int, default=W)
    ap.add_argument('--height', type=int, default=H)
    ap.add_argument('--view', help='crop as X:WIDTH in design space')
    ap.add_argument('--out', default=OUT)
    ap.add_argument('--check', action='store_true')
    args = ap.parse_args()

    vx, vw = 0, None
    if args.view:
        a, b = args.view.split(':')
        vx, vw = float(a), float(b)

    if args.frames:
        os.makedirs(args.frames, exist_ok=True)
        n = int(round(LOOP * args.fps))
        for i in range(n):
            svg = build(i * LOOP / n, args.width, args.height, int(vx), int(vw) if vw else None)
            open(os.path.join(args.frames, 'f%04d.svg' % i), 'w', encoding='utf-8', newline='\n').write(svg)
        print('wrote %d frames to %s' % (n, args.frames))
        return

    svg = build(0.0, args.width, args.height, int(vx), int(vw) if vw else None)
    if args.check:
        cur = open(args.out, encoding='utf-8').read() if os.path.exists(args.out) else None
        if cur != svg:
            print('%s is stale' % os.path.basename(args.out))
            sys.exit(1)
        print('%s is current' % os.path.basename(args.out))
        return
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    open(args.out, 'w', encoding='utf-8', newline='\n').write(svg)
    print('wrote %s (%d bytes)' % (os.path.basename(args.out), len(svg)))


if __name__ == '__main__':
    main()
