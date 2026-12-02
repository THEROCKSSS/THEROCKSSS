#!/usr/bin/env python3
"""
Build the landscape hero assets from generate_scene.py.

Produces:

    assets/scene.webp            desktop, animated, 1440x560, iteration 10 / winter
    assets/scene.png             desktop still (prefers-reduced-motion fallback)
    assets/scene-mobile.webp     narrow crop, 880x560  (--view 460:880)
    assets/scene-mobile.png      narrow crop still
    assets/seasons/<season>.webp animated, one per season
    assets/seasons/<season>-still.webp  still, one per season
    assets/iterations/NN.webp    the ten iterations as stills
    assets/iterations.webp       the ten-iteration "making of" reel, 8.95 s

    python3 scripts/build_scene_webp.py                  # everything
    python3 scripts/build_scene_webp.py --only desktop mobile
    python3 scripts/build_scene_webp.py --only seasons --season autumn
    python3 scripts/build_scene_webp.py --only iterations reel

Needs Chrome (or Edge) to rasterise and ffmpeg with libwebp_anim to encode.
"""

import argparse
import concurrent.futures
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN = os.path.join(ROOT, "scripts", "generate_scene.py")
FPS = 12.5
SEASONS = ("spring", "summer", "autumn", "winter")
STAGES = range(1, 11)

CHROME_CANDIDATES = [
    r"C:/Program Files/Google/Chrome/Application/chrome.exe",
    r"C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",
    r"C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
    r"C:/Program Files/Microsoft/Edge/Application/msedge.exe",
]

# name -> (width, height, view crop, iteration, season)
# The hero season is a build argument, not a copy-paste: switching the profile
# from winter to autumn has to move the mobile crop and the checked-in SVG with
# it, or a phone silently gets last season's art.
VARIANTS = {
    "desktop": (1440, 560, None, 10, "winter", "classic"),
    "mobile": (880, 560, "460:880", 10, "winter", "classic"),
    # the Christmas edition ships alongside the original rather than replacing it
    "christmas": (1440, 560, None, 10, "winter", "christmas"),
    "christmas-mobile": (880, 560, "460:880", 10, "winter", "christmas"),
}

WORKERS = min(8, (os.cpu_count() or 4))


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
    raise SystemExit("no Chrome/Edge found - pass --chrome <path>")


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("failed: %s\n%s" % (" ".join(map(str, cmd)), r.stderr[-600:]))


def gen_svg(dst, args):
    run([sys.executable, GEN, "--out", dst] + list(args))
    return dst


def rasterise(chrome, src, dst, w, h):
    r = subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                        "--force-device-scale-factor=1", "--window-size=%d,%d" % (w, h),
                        "--screenshot=" + dst,
                        "file:///" + src.replace("\\", "/")],
                       capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("raster failed: %s\n%s" % (src, r.stderr[-400:]))
    return dst


def raster_many(chrome, jobs):
    """jobs: list of (src, dst, w, h). Chrome launches are the cost; run them wide."""
    with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as pool:
        list(pool.map(lambda j: rasterise(chrome, *j), jobs))


def palette_png(src, dst):
    """8-bit palettised PNG: a third of the bytes, no visible banding at 560px."""
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src,
         "-vf", "split[a][b];[a]palettegen=max_colors=256:stats_mode=full[p];"
                "[b][p]paletteuse=dither=sierra2_4a", dst])
    os.replace(dst, src)
    return src


def still_webp(src, dst, quality=92):
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src,
         "-c:v", "libwebp", "-lossless", "0", "-q:v", str(quality), dst])
    return dst


def encode_webp(png_dir, out, quality):
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
         "-framerate", str(FPS), "-i", os.path.join(png_dir, "f%04d.png"),
         "-c:v", "libwebp_anim", "-lossless", "0", "-q:v", str(quality),
         "-loop", "0", "-preset", "default", "-an", "-vsync", "0", out])


def frames_for(name, w, h, view, iteration, season, theme="classic"):
    """Write every frame's SVG, return the raster jobs."""
    svg_dir = os.path.join(ROOT, "frames", name, "svg")
    png_dir = os.path.join(ROOT, "frames", name, "png")
    for d in (svg_dir, png_dir):
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d, exist_ok=True)
    args = ["--frames", svg_dir, "--fps", str(FPS), "--width", str(w),
            "--iteration", str(iteration), "--season", season, "--theme", theme]
    if view:
        args += ["--view", view]
    run([sys.executable, GEN] + args)
    jobs = []
    for f in sorted(os.listdir(svg_dir)):
        if f.endswith(".svg"):
            jobs.append((os.path.join(svg_dir, f),
                         os.path.join(png_dir, f.replace(".svg", ".png")), w, h))
    return jobs


def build_variant(chrome, name, quality, hero_season=None):
    w, h, view, iteration, season, theme = VARIANTS[name]
    season = hero_season or season
    jobs = frames_for(name, w, h, view, iteration, season, theme)
    print("  rasterising %d frames..." % len(jobs))
    raster_many(chrome, jobs)

    suffix = "" if name == "desktop" else "-" + name
    webp = os.path.join(ROOT, "assets", "scene%s.webp" % suffix)
    encode_webp(os.path.join(ROOT, "frames", name, "png"), webp, quality)

    still_svg = os.path.join(ROOT, "frames", name, "still.svg")
    gen_svg(still_svg, ["--width", str(w),
                        "--iteration", str(iteration), "--season", season,
                        "--theme", theme]
            + (["--view", view] if view else []))
    still = os.path.join(ROOT, "assets", "scene%s.png" % suffix)
    rasterise(chrome, still_svg, still, w, h)
    palette_png(still, still + ".tmp.png")
    print("  %s %.0f KB . %s %.0f KB"
          % (os.path.basename(webp), os.path.getsize(webp) / 1024,
             os.path.basename(still), os.path.getsize(still) / 1024))
    return webp, still


def build_season(chrome, season, quality):
    """One animated WebP + still per season, at desktop size."""
    name = "season-" + season
    jobs = frames_for(name, 1440, 560, None, 10, season)
    print("  %s: rasterising %d frames..." % (season, len(jobs)))
    raster_many(chrome, jobs)
    out_dir = os.path.join(ROOT, "assets", "seasons")
    os.makedirs(out_dir, exist_ok=True)
    webp = os.path.join(out_dir, season + ".webp")
    encode_webp(os.path.join(ROOT, "frames", name, "png"), webp, quality)
    # season stills only ever render in an HTML gallery, so WebP is enough
    still_png = os.path.join(ROOT, "frames", name, "still.png")
    still_svg = os.path.join(ROOT, "frames", name, "still.svg")
    gen_svg(still_svg, ["--season", season, "--iteration", "10"])
    rasterise(chrome, still_svg, still_png, 1440, 560)
    still_out = os.path.join(out_dir, season + "-still.webp")
    still_webp(still_png, still_out)
    print("  %s.webp %.0f KB  still %.0f KB"
          % (season, os.path.getsize(webp) / 1024,
             os.path.getsize(still_out) / 1024))
    return webp


def build_iterations(chrome):
    """Ten stills, one per iteration - the rungs of the ladder."""
    out_dir = os.path.join(ROOT, "assets", "iterations")
    os.makedirs(out_dir, exist_ok=True)
    jobs, outs = [], []
    for n in STAGES:
        svg = os.path.join(ROOT, "frames", "ladder", "s%02d.svg" % n)
        os.makedirs(os.path.dirname(svg), exist_ok=True)
        gen_svg(svg, ["--iteration", str(n), "--season", "winter"])
        png = os.path.join(out_dir, "%02d.png" % n)
        jobs.append((svg, png, 1440, 560))
        outs.append(png)
    raster_many(chrome, jobs)
    total = 0
    for png in outs:
        # stills ship as WebP: same pixels, a third of the bytes
        webp = png.replace(".png", ".webp")
        run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
             "-i", png, "-c:v", "libwebp", "-lossless", "0", "-q:v", "88", webp])
        os.remove(png)
        total += os.path.getsize(webp)
    print("  10 iteration stills, %.0f KB total" % (total / 1024))
    return outs


def build_reel(quality):
    """Crossfade the ten stills into one short WebP: the making-of."""
    src = [os.path.join(ROOT, "assets", "iterations", "%02d.webp" % n) for n in STAGES]
    missing = [p for p in src if not os.path.exists(p)]
    if missing:
        sys.exit("reel needs the iteration stills: %s" % missing[0])
    hold, fade, fps = 1.30, 0.45, 20   # 10*hold - 9*fade = 8.95 s
    inputs = []
    for p in src:
        inputs += ["-loop", "1", "-framerate", str(fps), "-t", str(hold), "-i", p]
    chain = []
    prev = "0:v"
    for k in range(1, len(src)):
        out = "v%d" % k
        offset = k * (hold - fade)
        chain.append("[%s][%d:v]xfade=transition=fade:duration=%s:offset=%s[%s]"
                     % (prev, k, fade, offset, out))
        prev = out
    graph = ";".join(chain)
    out = os.path.join(ROOT, "assets", "iterations.webp")
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"] + inputs
        + ["-filter_complex", graph, "-map", "[%s]" % prev,
           "-c:v", "libwebp_anim", "-lossless", "0", "-q:v", str(quality),
           "-loop", "0", "-preset", "default", "-an", "-vsync", "0", out])
    print("  iterations.webp %.0f KB" % (os.path.getsize(out) / 1024))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quality", type=int, default=80)
    ap.add_argument("--chrome")
    ap.add_argument("--season", action="append", choices=SEASONS)
    ap.add_argument("--hero-season", choices=SEASONS, default="winter",
                    help="season for the hero itself (desktop + mobile + scene.svg)")
    ap.add_argument("--only", nargs="+", action="extend",
                    choices=["desktop", "mobile", "christmas", "christmas-mobile",
                             "seasons", "iterations", "reel"])
    ap.add_argument("--keep", action="store_true")
    args = ap.parse_args()

    chrome = find_chrome(args.chrome)
    only = args.only or ["desktop", "mobile", "christmas", "christmas-mobile",
                         "seasons", "iterations", "reel"]

    for name in ("desktop", "mobile", "christmas", "christmas-mobile"):
        if name in only:
            print("%s (%s):" % (name, args.hero_season))
            build_variant(chrome, name, args.quality, args.hero_season)

    if "seasons" in only:
        print("seasons:")
        for season in (args.season or SEASONS):
            build_season(chrome, season, args.quality)

    if "iterations" in only:
        print("iterations:")
        build_iterations(chrome)
    if "reel" in only:
        print("reel:")
        build_reel(args.quality)

    # the page backdrop: same scene with Santa removed, so he is not drawn twice
    if "christmas" in only:
        bg_svg = os.path.join(ROOT, "frames", "christmas-bg", "bg.svg")
        os.makedirs(os.path.dirname(bg_svg), exist_ok=True)
        gen_svg(bg_svg, ["--theme", "christmas", "--no-santa",
                         "--iteration", "10", "--season", "winter"])
        bg_png = os.path.join(ROOT, "assets", "christmas-bg.png")
        raw = bg_png + ".raw.png"
        rasterise(chrome, bg_svg, raw, 1440, 560)
        palette_png(raw, bg_png + ".tmp.png")   # palette_png replaces its source
        os.replace(raw, bg_png)
        print("  christmas-bg.png %.0f KB" % (os.path.getsize(bg_png) / 1024))

    # the static SVG the README links to as its reduced-motion source
    run([sys.executable, GEN, "--iteration", "10", "--season", args.hero_season,
         "--out", os.path.join(ROOT, "assets", "scene.svg")])
    print("wrote assets/scene.svg (iteration 10, %s)" % args.hero_season)

    if not args.keep:
        shutil.rmtree(os.path.join(ROOT, "frames"), ignore_errors=True)


if __name__ == "__main__":
    main()
