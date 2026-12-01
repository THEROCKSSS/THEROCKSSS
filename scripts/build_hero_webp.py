#!/usr/bin/env python3
"""
Build assets/hero.webp from the frames generate_hero.py emits.

Why a WebP and not an animated SVG: a browser renders an SVG referenced by
<img> in secure *static* mode, so CSS/SMIL animation inside it never advances.
GitHub's README only ever uses <img>, so the browser is the only way to show
motion there — hence a looping WebP, exactly like the profile this format is
based on.

    python3 scripts/build_hero_webp.py            # frames -> png -> webp
    python3 scripts/build_hero_webp.py --keep     # keep the png frames

Needs: Chrome (or Edge) for rasterising, ffmpeg with libwebp_anim.
"""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "hero.webp")

CHROME_CANDIDATES = [
    r"C:/Program Files/Google/Chrome/Application/chrome.exe",
    r"C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",
    r"C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
    r"C:/Program Files/Microsoft/Edge/Application/msedge.exe",
]


def find_chrome(explicit=None):
    if explicit:
        return explicit
    for path in CHROME_CANDIDATES:
        if os.path.exists(path):
            return path
    found = shutil.which("chrome") or shutil.which("google-chrome") or shutil.which("chromium")
    if found:
        return found
    raise SystemExit("no Chrome/Edge found — pass --chrome <path>")


def run(cmd, **kw):
    result = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if result.returncode != 0:
        sys.exit(f"failed: {' '.join(map(str, cmd))}\n{result.stderr[-800:]}")
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fps", type=float, default=15.0)
    ap.add_argument("--quality", type=int, default=82, help="libwebp quality (0-100)")
    ap.add_argument("--chrome", help="path to a Chrome/Edge binary")
    ap.add_argument("--keep", action="store_true", help="keep the rasterised PNG frames")
    args = ap.parse_args()

    chrome = find_chrome(args.chrome)
    work = os.path.join(ROOT, "frames")
    svg_dir = os.path.join(work, "svg")
    png_dir = os.path.join(work, "png")
    os.makedirs(png_dir, exist_ok=True)

    print("generating frames…")
    run([sys.executable, os.path.join(ROOT, "scripts", "generate_hero.py"),
         "--frames", svg_dir, "--fps", str(args.fps)])
    svgs = sorted(f for f in os.listdir(svg_dir) if f.endswith(".svg"))
    if not svgs:
        sys.exit("no frames generated")

    print(f"rasterising {len(svgs)} frames with {os.path.basename(chrome)}…")
    for name in svgs:
        src = "file:///" + os.path.join(svg_dir, name).replace("\\", "/")
        dst = os.path.join(png_dir, name.replace(".svg", ".png"))
        run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
             "--force-device-scale-factor=1", "--window-size=1600,760",
             f"--screenshot={dst}", src])

    print("encoding webp…")
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
         "-framerate", str(args.fps), "-i", os.path.join(png_dir, "f%04d.png"),
         "-c:v", "libwebp_anim", "-lossless", "0", "-q:v", str(args.quality),
         "-loop", "0", "-preset", "default", "-an", "-vsync", "0", OUT])

    size = os.path.getsize(OUT)
    print(f"wrote {os.path.relpath(OUT, ROOT)} — {size / 1024:.0f} KB, "
          f"{len(svgs)} frames @ {args.fps:g} fps, {len(svgs) / args.fps:.1f}s loop")

    if not args.keep:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
