#!/usr/bin/env python3
"""
Build the landscape hero assets from generate_scene.py.

Produces the same four-file set the reference profile uses:

    assets/scene.webp         desktop, animated
    assets/scene.png          desktop, still  (prefers-reduced-motion)
    assets/scene-mobile.webp  narrow crop, animated
    assets/scene-mobile.png   narrow crop, still

    python3 scripts/build_scene_webp.py            # everything
    python3 scripts/build_scene_webp.py --only desktop

Needs Chrome (or Edge) to rasterise and ffmpeg with libwebp_anim to encode.
"""

import argparse
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN = os.path.join(ROOT, "scripts", "generate_scene.py")
FPS = 12.5

CHROME_CANDIDATES = [
    r"C:/Program Files/Google/Chrome/Application/chrome.exe",
    r"C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",
    r"C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
    r"C:/Program Files/Microsoft/Edge/Application/msedge.exe",
]

# name, width, height, view crop (design space), fps
VARIANTS = {
    "desktop": (1440, 560, None),
    "mobile": (880, 560, "460:880"),
}


def find_chrome(explicit=None):
    if explicit:
        return explicit
    for path in CHROME_CANDIDATES:
        if os.path.exists(path):
            return path
    for name in ("chrome", "google-chrome", "chromium"):
        found = shutil.which(name)
        if found:
            return found
    raise SystemExit("no Chrome/Edge found — pass --chrome <path>")


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("failed: %s\n%s" % (" ".join(map(str, cmd)), r.stderr[-600:]))


def svg_path(*args):
    """Write one scene SVG with the given args and return its file path."""
    out = os.path.join(ROOT, "frames", "tmp.svg")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    run([sys.executable, GEN, "--out", out] + list(args))
    return out


def rasterise(chrome, src, dst, w, h):
    run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
         "--force-device-scale-factor=1", "--window-size=%d,%d" % (w, h),
         "--screenshot=" + dst, "file:///" + src.replace("\\", "/")])


def build_variant(chrome, name, quality):
    w, h, view = VARIANTS[name]
    frames = os.path.join(ROOT, "frames", name, "svg")
    pngs = os.path.join(ROOT, "frames", name, "png")
    os.makedirs(pngs, exist_ok=True)
    for d in (frames, pngs):
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d, exist_ok=True)

    args = ["--frames", frames, "--fps", str(FPS), "--width", str(w), "--height", str(h)]
    if view:
        args += ["--view", view]
    run([sys.executable, GEN] + args)

    svgs = sorted(f for f in os.listdir(frames) if f.endswith(".svg"))
    print("  rasterising %d frames…" % len(svgs))
    for f in svgs:
        rasterise(chrome, os.path.join(frames, f),
                  os.path.join(pngs, f.replace(".svg", ".png")), w, h)

    webp = os.path.join(ROOT, "assets", "scene%s.webp" % ("" if name == "desktop" else "-" + name))
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
         "-framerate", str(FPS), "-i", os.path.join(pngs, "f%04d.png"),
         "-c:v", "libwebp_anim", "-lossless", "0", "-q:v", str(quality),
         "-loop", "0", "-preset", "default", "-an", "-vsync", "0", webp])

    still_args = ["--width", str(w), "--height", str(h)] + (["--view", view] if view else [])
    still_svg = svg_path(*still_args)
    still = os.path.join(ROOT, "assets", "scene%s.png" % ("" if name == "desktop" else "-" + name))
    rasterise(chrome, still_svg, still, w, h)

    print("  %s: %s %.0f KB · %s %.0f KB"
          % (os.path.basename(webp), "", os.path.getsize(webp) / 1024,
             os.path.basename(still), os.path.getsize(still) / 1024))
    return webp, still


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quality", type=int, default=80)
    ap.add_argument("--chrome")
    ap.add_argument("--only", choices=sorted(VARIANTS), action="append")
    ap.add_argument("--keep", action="store_true")
    args = ap.parse_args()

    chrome = find_chrome(args.chrome)
    names = args.only or ["desktop", "mobile"]
    for name in names:
        print("%s:" % name)
        build_variant(chrome, name, args.quality)

    # the shared static SVG the README links to as its reduced-motion fallback
    run([sys.executable, GEN, "--out", os.path.join(ROOT, "assets", "scene.svg")])
    print("wrote assets/scene.svg")

    if not args.keep:
        shutil.rmtree(os.path.join(ROOT, "frames"), ignore_errors=True)


if __name__ == "__main__":
    main()
