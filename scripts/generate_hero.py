#!/usr/bin/env python3
"""
Generate assets/hero.svg — the profile's terminal hero.

Hand-built, deterministic, stdlib only: no fonts, no raster, no network.
Everything is circles and paths, so it stays sharp at any width and the
file is a few dozen KB instead of a few hundred.

  python3 scripts/generate_hero.py          # write assets/hero.svg
  python3 scripts/generate_hero.py --check  # exit 1 if the file is stale

Palette (shared with banner/footer/stats): bg #0d1117, accent #1f6feb,
ink #e6edf3, dim #8b949e, bright #58a6ff.
"""

import argparse
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "hero.svg")

W, H = 1600, 760
BG = "#0d1117"
DEEP = "#010409"
BORDER = "#30363d"
HAIRLINE = "#21262d"
ACCENT = "#1f6feb"
BRIGHT = "#58a6ff"
INK = "#e6edf3"
DIM = "#8b949e"
GREEN = "#3fb950"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

# --- dot-matrix glyphs: 5 wide x 9 tall ---------------------------------------
GLYPHS = {
    "T": ["#####", "#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "H": ["##.##", "##.##", "##.##", "#####", "#####", "##.##", "##.##", "##.##", "##.##"],
    "E": ["#####", "#####", "##...", "##...", "#####", "##...", "##...", "#####", "#####"],
    "R": ["####.", "##.##", "##.##", "####.", "##.#.", "##.##", "##.##", "##.##", "##.##"],
    "O": [".###.", "##.##", "##.##", "##.##", "##.##", "##.##", "##.##", "##.##", ".###."],
    "C": [".###.", "##.##", "##...", "##...", "##...", "##...", "##...", "##.##", ".###."],
    "K": ["##.##", "##.##", "##.#.", "###..", "###..", "##.#.", "##.##", "##.##", "##.##"],
    "S": [".###.", "##.##", "##...", ".###.", "...##", "...##", "...##", "##.##", ".###."],
    ".": [".....", ".....", ".....", ".....", ".....", ".....", ".....", "##...", "##..."],
}

# --- the raven ---------------------------------------------------------------
# The outline below was traced from a stock side-profile raven cutout (pngimg.com,
# free-for-personal-use), then simplified with RDP and baked in as 65 normalised
# points so this generator stays offline and deterministic. Everything drawn from
# it — the hatch, the shading, the eye, the commissure — is generated here.
RAVEN = [
    (0.158, 0.0), (0.164, 0.007), (0.203, 0.007), (0.209, 0.0), (0.215, 0.007),
    (0.254, 0.007), (0.271, 0.022), (0.288, 0.022), (0.311, 0.036), (0.322, 0.051),
    (0.345, 0.058), (0.356, 0.072), (0.379, 0.087), (0.39, 0.087), (0.39, 0.094),
    (0.412, 0.123), (0.418, 0.123), (0.52, 0.232), (0.525, 0.232), (0.605, 0.333),
    (0.605, 0.341), (0.627, 0.37), (0.627, 0.377), (0.655, 0.413), (0.661, 0.413),
    (0.701, 0.457), (0.701, 0.464), (0.729, 0.5), (0.729, 0.507), (0.751, 0.543),
    (0.757, 0.565), (0.768, 0.58), (0.785, 0.623), (0.825, 0.674), (0.87, 0.71),
    (0.859, 0.71), (0.836, 0.696), (0.825, 0.696), (0.819, 0.703), (0.887, 0.783),
    (0.927, 0.812), (0.949, 0.819), (0.949, 0.826), (0.927, 0.819), (0.921, 0.833),
    (0.938, 0.848), (0.949, 0.848), (0.983, 0.87), (0.989, 0.877), (0.972, 0.877),
    (0.966, 0.884), (1.0, 0.906), (0.938, 0.891), (0.921, 0.877), (0.893, 0.87),
    (0.876, 0.855), (0.757, 0.812), (0.661, 0.746), (0.644, 0.746), (0.638, 0.739),
    (0.571, 0.739), (0.565, 0.732), (0.531, 0.732), (0.525, 0.739), (0.52, 0.775),
    (0.486, 0.812), (0.458, 0.884), (0.435, 0.906), (0.435, 0.92), (0.452, 0.935),
    (0.503, 0.935), (0.508, 0.928), (0.525, 0.928), (0.542, 0.942), (0.548, 0.964),
    (0.548, 0.957), (0.537, 0.942), (0.508, 0.942), (0.497, 0.964), (0.48, 0.964),
    (0.463, 0.949), (0.441, 0.949), (0.418, 0.935), (0.412, 0.942), (0.39, 0.942),
    (0.384, 0.949), (0.373, 0.949), (0.35, 0.964), (0.339, 0.986), (0.316, 0.978),
    (0.305, 0.993), (0.305, 1.0), (0.311, 0.978), (0.328, 0.957), (0.322, 0.949),
    (0.305, 0.957), (0.294, 0.942), (0.277, 0.942), (0.26, 0.957), (0.277, 0.935),
    (0.333, 0.935), (0.339, 0.928), (0.333, 0.92), (0.305, 0.92), (0.299, 0.906),
    (0.277, 0.906), (0.282, 0.899), (0.322, 0.899), (0.356, 0.92), (0.367, 0.92),
    (0.373, 0.913), (0.407, 0.913), (0.418, 0.899), (0.424, 0.899), (0.463, 0.833),
    (0.463, 0.819), (0.475, 0.797), (0.475, 0.746), (0.452, 0.717), (0.435, 0.71),
    (0.412, 0.746), (0.401, 0.746), (0.373, 0.768), (0.328, 0.826), (0.333, 0.841),
    (0.367, 0.862), (0.384, 0.862), (0.395, 0.87), (0.401, 0.884), (0.39, 0.87),
    (0.373, 0.87), (0.367, 0.884), (0.356, 0.884), (0.345, 0.862), (0.339, 0.862),
    (0.328, 0.848), (0.311, 0.848), (0.305, 0.841), (0.243, 0.841), (0.22, 0.855),
    (0.209, 0.855), (0.203, 0.848), (0.181, 0.848), (0.175, 0.855), (0.186, 0.841),
    (0.209, 0.841), (0.215, 0.826), (0.209, 0.819), (0.192, 0.819), (0.181, 0.804),
    (0.169, 0.804), (0.164, 0.812), (0.181, 0.797), (0.186, 0.804), (0.209, 0.804),
    (0.215, 0.812), (0.232, 0.812), (0.237, 0.804), (0.203, 0.783), (0.22, 0.783),
    (0.237, 0.797), (0.249, 0.797), (0.282, 0.819), (0.305, 0.819), (0.316, 0.812),
    (0.384, 0.725), (0.384, 0.703), (0.39, 0.688), (0.379, 0.667), (0.339, 0.638),
    (0.294, 0.58), (0.288, 0.58), (0.26, 0.536), (0.26, 0.529), (0.237, 0.5),
    (0.237, 0.493), (0.226, 0.478), (0.226, 0.464), (0.215, 0.435), (0.203, 0.326),
    (0.169, 0.275), (0.158, 0.268), (0.119, 0.268), (0.056, 0.355), (0.056, 0.377),
    (0.034, 0.442), (0.028, 0.442), (0.006, 0.406), (0.0, 0.348), (0.006, 0.341),
    (0.006, 0.254), (0.011, 0.246), (0.011, 0.21), (0.006, 0.203), (0.006, 0.145),
    (0.011, 0.138), (0.011, 0.116), (0.023, 0.087), (0.045, 0.058), (0.079, 0.036),
    (0.09, 0.036), (0.113, 0.022), (0.13, 0.022),
]

# The commissure runs from the bill tip back to the gape.
RAVEN_MOUTH = [(0.006, 0.352), (0.052, 0.362), (0.104, 0.374), (0.156, 0.386)]
# Contours on the face and neck; clipped to the silhouette when drawn.
RAVEN_FEATHERS = []

RAVEN_BOX = (846, 112, 742, 578)   # x, y, w, h


def wordmark(x, y, text, pitch, dot_r):
    """Dotted wordmark: one <circle> per set cell, so it never depends on fonts."""
    out = []
    cx = x
    for ch in text:
        g = GLYPHS.get(ch)
        if g is None:
            raise KeyError(f"glyph missing: {ch!r}")
        for row, line in enumerate(g):
            for col, cell in enumerate(line):
                if cell == "#":
                    out.append(
                        f'<circle cx="{cx + col * pitch + pitch / 2:.1f}" '
                        f'cy="{y + row * pitch + pitch / 2:.1f}" r="{dot_r}"/>'
                    )
        cx += len(g[0]) * pitch + pitch
    return "\n    ".join(out)


def _spans(poly, py):
    """x-intervals where the horizontal line y=py crosses the polygon."""
    xs = []
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > py) != (y2 > py):
            xs.append(x1 + (py - y1) * (x2 - x1) / (y2 - y1))
    xs.sort()
    return [(xs[i], xs[i + 1]) for i in range(0, len(xs) - 1, 2)]


def raven(x, y, w, h):
    poly = [(x + px * w, y + py * h) for px, py in RAVEN]
    # only hatch the part that can actually be seen
    ymin = max(0.0, min(p[1] for p in poly))
    ymax = min(float(H), max(p[1] for p in poly))
    eye = (x + 0.170 * w, y + 0.226 * h)
    eye_r = 0.0175 * w
    light = (x + 0.36 * w, y + 0.24 * h)          # light source on the forehead

    # Engraved hatch: horizontal rules, chopped into dashes so the form shades.
    hatch = []
    step = 4.6
    yy = ymin
    while yy <= ymax:
        for x1, x2 in _spans(poly, yy):
            x1, x2 = max(x1, 0.0), min(x2, float(W))
            if x2 - x1 < 0.8:
                continue
            seg = x1
            while seg < x2:
                width = min(14.0, x2 - seg)
                cx, cy = seg + width / 2, yy
                d = math.hypot(cx - light[0], cy - light[1]) / (w * 0.92)
                op = max(0.10, 0.92 - d * 1.05)
                if width > 3.2:
                    hatch.append(
                        f'<line x1="{seg + 0.6:.1f}" y1="{yy:.1f}" '
                        f'x2="{seg + width - 0.6:.1f}" y2="{yy:.1f}" '
                        f'stroke-opacity="{op:.2f}"/>'
                    )
                seg += 14.0
        yy += step

    def polyline(pts, close=False):
        mapped = [(x + px * w, y + py * h) for px, py in pts]
        d = "M" + " L".join(f"{a:.1f} {b:.1f}" for a, b in mapped)
        return d + (" Z" if close else "")

    silhouette = polyline(RAVEN, close=True)
    mouth = polyline(RAVEN_MOUTH)
    feathers = "".join(f'<path d="{polyline(f)}"/>' for f in RAVEN_FEATHERS)

    return f"""
  <clipPath id="raven-clip"><path d="{silhouette}"/></clipPath>
  <g aria-hidden="true">
    <ellipse cx="{x + w * 0.42:.0f}" cy="{y + h * 0.40:.0f}" rx="{w * 0.52:.0f}" ry="{h * 0.44:.0f}" fill="url(#halo)"/>
    <g clip-path="url(#raven-clip)">
      <path d="{silhouette}" fill="{ACCENT}" fill-opacity="0.07"/>
      <g stroke="{BRIGHT}" stroke-width="1.25" stroke-linecap="round">
        {"".join(hatch)}
      </g>
      <g fill="none" stroke="{BRIGHT}" stroke-opacity="0.50" stroke-width="1.5" stroke-linecap="round">
        <path d="{mouth}"/>
        {feathers}
      </g>
    </g>
    <path d="{silhouette}" fill="none" stroke="#a5d6ff" stroke-opacity="0.70" stroke-width="1.9" stroke-linejoin="round"/>
    <circle cx="{eye[0]:.1f}" cy="{eye[1]:.1f}" r="{eye_r:.1f}" fill="{DEEP}"/>
    <circle cx="{eye[0]:.1f}" cy="{eye[1]:.1f}" r="{eye_r * 1.05:.1f}" fill="none" stroke="{BRIGHT}" stroke-width="2.2"/>
    <circle cx="{eye[0] - eye_r * 0.34:.1f}" cy="{eye[1] - eye_r * 0.34:.1f}" r="{eye_r * 0.26:.1f}" fill="#a5d6ff"/>
  </g>"""


def build():
    wm = wordmark(58, 172, "THEROCKSSS", 12.2, 4.05)

    rows = [
        ("01", "NAME", "Owen"),
        ("02", "SHIPS", "agent-ready tools"),
        ("03", "CREW", "Hermes Agent \u00b7 Claude Code \u00b7 Codex"),
    ]
    block = []
    for i, (num, label, value) in enumerate(rows):
        y = 424 + i * 36
        block.append(
            f'<text x="60" y="{y}" font-family="{MONO}" font-size="15.5" fill="{ACCENT}">{num}</text>'
            f'<text x="104" y="{y}" font-family="{MONO}" font-size="15.5" letter-spacing="2.6" fill="{DIM}">{label}</text>'
            f'<text x="216" y="{y}" font-family="{MONO}" font-size="15.5" fill="{INK}">{value}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
  <title id="t">THEROCKSSS — Owen builds agent-ready tools in human–agent pairs</title>
  <desc id="d">A terminal window titled THEROCKSSS / profile. A dotted THEROCKSSS wordmark sits above a prompt line and a numbered identity block reading NAME Owen, SHIPS agent-ready tools, CREW Hermes Agent · Claude Code · Codex. A raven's head, drawn in stipple, fills the right side.</desc>
  <defs>
    <pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse">
      <circle cx="1.4" cy="1.4" r="1.1" fill="#161b22"/>
    </pattern>
    <radialGradient id="halo" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="{ACCENT}" stop-opacity="0.16"/>
      <stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="fade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{BRIGHT}" stop-opacity="0.30"/>
      <stop offset="1" stop-color="{ACCENT}" stop-opacity="0.05"/>
    </linearGradient>
  </defs>

  <rect width="{W}" height="{H}" rx="16" fill="{BG}"/>
  <rect width="{W}" height="{H}" rx="16" fill="url(#grid)" opacity="0.5"/>

  <!-- left column -->
  <text x="58" y="126" font-family="{MONO}" font-size="14" letter-spacing="4.4" fill="{BRIGHT}">AGENT-READY TOOLS<tspan fill="#3d444d"> / </tspan>OPEN SOURCE</text>

  <g fill="{INK}">
    {wm}
  </g>

  <text x="58" y="352" font-family="{MONO}" font-size="16.5">
    <tspan fill="{DIM}">owen@workshop</tspan><tspan fill="#6e7681">:~$</tspan> <tspan fill="{INK}" font-weight="600">./profile</tspan>
  </text>

  <g>
    {chr(10).join("    " + b for b in block).strip()}
  </g>

  <text x="58" y="586" font-family="{MONO}" font-size="26" font-weight="700" fill="{INK}" letter-spacing="0.4">Tools that outlast the demo.</text>
  <path d="M58 610h318" stroke="url(#fade)" stroke-width="2"/>

{raven(*RAVEN_BOX)}

  <!-- chrome drawn last so the art is cut by it -->
  <path d="M0 16a16 16 0 0 1 16-16h{W - 32}a16 16 0 0 1 16 16v4H0z" fill="{DEEP}"/>
  <line x1="0" y1="20" x2="{W}" y2="20" stroke="{HAIRLINE}"/>
  <g>
    <circle cx="34" cy="40" r="6.5" fill="#ff5f56"/>
    <circle cx="56" cy="40" r="6.5" fill="#ffbd2e"/>
    <circle cx="78" cy="40" r="6.5" fill="#27c93f"/>
    <text x="106" y="45" font-family="{MONO}" font-size="15" fill="{DIM}">THEROCKSSS<tspan fill="#3d444d"> / </tspan>profile</text>
    <text x="{W - 34}" y="45" text-anchor="end" font-family="{MONO}" font-size="14" fill="{DIM}">hermes<tspan fill="#3d444d"> · </tspan><tspan fill="{ACCENT}">raven</tspan><tspan fill="#3d444d"> · </tspan>tty 01</text>
  </g>
  <line x1="0" y1="60" x2="{W}" y2="60" stroke="{HAIRLINE}"/>
  <rect x="0" y="{H - 50}" width="{W}" height="50" fill="{BG}"/>
  <line x1="0" y1="{H - 50}" x2="{W}" y2="{H - 50}" stroke="{HAIRLINE}"/>
  <text x="58" y="{H - 20}" font-family="{MONO}" font-size="13.5" fill="{DIM}">owen@workshop<tspan fill="#6e7681">:~$</tspan> <tspan fill="{BRIGHT}">█</tspan></text>
  <text x="{W - 58}" y="{H - 20}" text-anchor="end" font-family="{MONO}" font-size="13" letter-spacing="3.2" fill="{ACCENT}">PROFILE LOADED ✦</text>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="15.5" fill="none" stroke="{BORDER}"/>
</svg>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="fail if assets/hero.svg is out of date")
    args = ap.parse_args()

    svg = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    existing = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else None

    if args.check:
        if existing != svg:
            print("hero.svg is stale — run scripts/generate_hero.py")
            sys.exit(1)
        print("hero.svg is current")
        return

    if existing != svg:
        open(OUT, "w", encoding="utf-8", newline="\n").write(svg)
    print(f"wrote {OUT} ({len(svg)} bytes)")


if __name__ == "__main__":
    main()
