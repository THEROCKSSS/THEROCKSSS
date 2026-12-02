# HANDOFF — GitHub Profile (THEROCKSSS/THEROCKSSS)

**Status:** DEPLOYED and live at https://github.com/THEROCKSSS
**Owner:** Owen (public attribution: "by Owen"). Maintained by Familiar (Hermes Agent).

## What this is

The special `THEROCKSSS/THEROCKSSS` repo whose README renders on
https://github.com/THEROCKSSS.

## Layout

- `README.md` — the profile (production; renders publicly)
- `assets/scene.webp` — **generated**, 1440×560, 60 frames @ 12.5 fps, 4.8 s seamless loop,
  ~690 KB. Iteration 10, winter. What the README serves on wide viewports.
- `assets/scene.png` — the still: `prefers-reduced-motion` fallback and `<img src>` fallback.
  8-bit palettised (256 colours) — 300 KB instead of 830 KB, no visible banding at 560 px.
- `assets/scene-mobile.webp` / `scene-mobile.png` — same scene, 880×560 crop (`--view 460:880`)
  for viewports ≤600px.
- `assets/scene.svg` — **generated** source art, deterministically rebuilt and checked in CI.
  An SVG in `<img>` does not animate (secure static mode), which is why the WebPs exist.
- `assets/seasons/{spring,summer,autumn,winter}.webp` — **generated** animated seasonal
  variants, plus `{season}-still.webp` stills. Not wired into `<picture>`; linked from the
  caption under the hero.
- `assets/iterations/01..10.webp` — **generated** stills, one per iteration of the ladder.
- `assets/iterations.webp` — **generated** 8.95 s / 79-frame "making of" reel: the ten
  iterations crossfaded in order (10x1.30 s hold - 9x0.45 s crossfade).
- `assets/quote-banner.svg` — hand-made closer (pull quote, "by Owen")
- `assets/awesome-jev.svg` — hand-made catalog illustration
- `assets/stats.svg` + `assets/stats.json` — **generated** daily by `scripts/generate_stats.py`
- `scripts/scene_v1.py` — **frozen** first iteration of the scene. Never edit it; it is the
  byte-for-byte anchor that `tests/test_generate_scene.py` compares against.
- `scripts/generate_scene.py` — the iteration engine (stdlib, deterministic, offline).
  `--iteration 1..10`, `--season spring|summer|autumn|winter|auto`, `--check`, `--frames`,
  `--width/--view` for the mobile crop, `--list` to print the ladder.
- `scripts/build_scene_webp.py` — frames → PNG via headless Chrome → WebP via ffmpeg. Builds
  the hero at both widths, the four seasons, the ten iteration stills and the reel.
- `scripts/generate_stats.py` — stats card from public GitHub data (stdlib only)
- `scripts/generate_repos.py` — recent-repository table between the RECENT-REPOS markers
- `scripts/selftest.py` — asset/README/freshness checks; `--embeds` checks third-party URLs
- `.github/workflows/` — `verify.yml` (selftest + hero freshness + tests on push) ·
  `stats.yml` (daily 05:23 UTC) · `embed-check.yml` (weekly Mon 06:41 UTC)

Retired in the 2026-12-01 redesign: `assets/banner.svg` and `assets/footer.svg` (replaced by
`hero.svg` and `quote-banner.svg`), and `hero.svg` itself (replaced by `scene.svg`). The old
ghstats.dev activity card was dropped — it returns 500 for everyone.

## How to update

1. Edit `README.md` or the hand-made assets. For scene art, edit `scripts/generate_scene.py`
   and rebuild — never patch the SVG.
2. `python3 scripts/generate_scene.py --check && python3 scripts/selftest.py` (add `--embeds`
   when touching embed URLs) and `python3 -m unittest discover -s tests`.
3. Regenerating art: `python3 scripts/build_scene_webp.py` (~8 min; Chrome + ffmpeg with
   `libwebp_anim`). Narrow it with `--only desktop mobile`, `--only seasons`, or
   `--only iterations reel`.
4. Commit on a branch and open a PR. Nothing goes straight to `main` — the branch is protected.

Stats self-refresh daily. Manual refresh: `gh workflow run stats.yml -R THEROCKSSS/THEROCKSSS`

## The iteration ladder

Iteration 1 is `scene_v1.py`, the scene that shipped. 2–10 rebuild it cumulatively; each rung
switches one system on and nothing is ever switched off, so `--iteration N` means "the scene
after N rounds of work".

| # | System | What it adds |
|---|---|---|
| 1 | base | the shipped scene: flat fills, three ridges, five marks |
| 2 | depth | horizon glow, tonal recession, a fourth range, bright stars |
| 3 | light | per-peak facets, rim light, limb-darkened moon with craters, milky way |
| 4 | ground | sparkle, wind streaks, pond ice, worn path |
| 5 | cabin | log courses, corner notches, roof load, icicles, lit interiors, door |
| 6 | smoke | plume that cools and widens as it rises, embers off the chimney |
| 7 | weather | three-band parallax snow, wind field, valley mist, **seamless loop** |
| 8 | grade | film grain, split tone, moon bloom, cloud wisps |
| 9 | seasons | one parameter drives palette, foliage, precipitation and ground |
| 10 | final | framing pines, snow bank, low mist, contrast pass |

Two bugs live in the early rungs on purpose, because they are what the later rungs fix:
iteration 1's snow uses per-flake speeds of 0.8–1.2×, so its loop **never closes** (fixed at 7
by integer speeds), and the cloud drift added at 8 moved a fixed 46 px per loop and teleported
at the cut (fixed by making the drift a sine of the loop phase). `tests/test_generate_scene.py`
asserts both — the loop must close from iteration 7 on, and must not close before it.

## Animation

Loop is 4.8 s and every animated period divides it — snow 4.8, chimney smoke 4.8, embers 2.4,
star twinkle 1.2 / 1.6 / 2.4 / 4.8, window flicker 1.2 / 0.8, cloud drift 4.8, mist 4.8 — so
the WebP repeats without a jump cut. **`build(0)` must equal `build(4.8)`**, and the test suite
enforces it from iteration 7 on. No intro sequence: an intro replays on every loop and reads as
a flash.

Rendered by `build_scene_webp.py`: SVG frames → headless Chrome screenshots (8 in parallel) →
ffmpeg `libwebp_anim` at q80. Verify motion by decoding the file with the browser's
`ImageDecoder` and comparing frame pixels — `ffprobe` cannot demux animated WebP, so it reports
"image data not found" on a perfectly good file.

```js
const dec = new ImageDecoder({data: buf, type: 'image/webp'});
await dec.tracks.ready;
dec.tracks.selectedTrack.frameCount;   // 60 for the scene, 73 for the reel
```

## Scene design notes

- **Ridges, not cones.** Each range is `max` of asymmetric concave falloffs, sampled every 6 px
  and run through a Catmull-Rom spline. Symmetric peaks read as circus tents.
- **Facets are clipped, never free-floating.** Every peak gets a shadow face and a lit face
  whose top edge is the real ridge path, clipped to the ridge body — the silhouette stays exact
  but the mass reads as a solid with a light on it. The facet fill is a vertical gradient that
  dissolves to nothing near the base; a flat fill runs to the ground line and reads as a curtain.
- **Snow is a clip, not a polygon.** The ridge path filled pale, clipped by a wavy snowline with
  four harmonics (the finest at 4.7 px period) so the edge is ragged rather than scalloped.
  Peak gullies are clipped to the body *and* to the snowline.
- **Aerial perspective is tonal, and fragile.** Three ranges at #16293c / #0d1c28 / #0a141d.
  Every extra haze rect washes the whole frame out; the fog bands sit at 0.12–0.22 opacity.
- **Light comes from the moon, upper right.** `rangeLit` is a diagonal wash; `rimFade` is a
  horizontal gradient with its hot spot under the moon's x, so the rim brightens toward the light.
- **The type sits over deliberately quiet sky.** No scrim — stars are rejected probabilistically
  in the 40–560 × 40–300 box instead, so the wordmark never fights a soft grey ellipse.
- **Seasons change value, not just hue.** Autumn drops the moon lower and warms it; spring thaws
  the meadow into soft melt patches; summer trades snow for fireflies and grass tufts.
- **Clouds are painted before the moon.** A wisp across a 33 px disc reads as a smudge, and
  dithering that gradient costs ~15% of the WebP. The docstring used to claim the opposite.
- **One light, and everything shares it.** `LIGHT` is the unit vector pointing at the moon;
  `GROUND_SHADOW` is where a vertical object's shadow lands. Every tree, the cabin, the fence
  and the woodpile use that single vector, which is what makes the frame read as *lit* rather
  than as a composition with some dark patches in it.
- **Terrain shadows are cast, not painted.** `lit_spans()` marches a ray from each point on a
  ridge toward the light and asks whether that range's own terrain blocks it; the shadowed
  stretches get a wash that dies out over ~128 px. Memoised per range - the geometry does not
  animate, so it costs one pass per process, not one per frame. Be precise about what this is:
  shadow rays against a heightfield, with no bounce, no soft shadow and no colour bleed. In a
  2D medium that is the honest ceiling, and calling it ray tracing would be a lie.
- **Cast shadows carry depth.** Length is `min(h * 0.92, 190)` and opacity falls off with
  distance from the camera, so the treeline 100 px back barely marks the snow while the near
  pines throw long ones. Every shadow is emitted in a pass *before* any trunk - otherwise a
  tree drawn early gets a later tree's shadow painted across it.
- **Contact darkening** (a 2.6 px ellipse where an object meets the snow) is the cheapest
  ambient occlusion there is, and it is what stops the cabin looking like it floats.
- **Two "improvements" were tried and reverted; don't redo them blindly.**
  (a) Replacing the circle-cluster canopy with one noised outline plus clipped lit lobes: the
  lobes landed inside the crown and read as a glowing yolk. (b) Gaussian-blurring the facet
  group to soften the hard polygon edges: the filter region clipped at its own boundary and
  left a visible rectangle. Both looked worse than what they replaced. Render and look before
  assuming a smoother construction is better - the circle arcs the eye reads as foliage are
  the thing that makes the canopy work at 880 px.
- **The design space is fixed at 1440x560.** `--width` and `--view` scale and crop; there is no
  `--height`, because every ridge, drift and glyph is placed for 560 and any other height used
  to emit a silently wrong frame.
- **Verify a WebP by its chunks, not its extension.** `VP8X` means *extended* (alpha or
  animation), not animated — the animation flag is bit `0x02` of the flags byte at offset 20.
  `selftest.py` parses ANMF frame counts and summed durations directly.
- `--check` compares the generator's output byte-for-byte, so CI catches hand edits.

## Embed policy / known constraints

- GitHub camo caches README images — stats card may lag a few hours.
- Verified 2026-12-01: ghstats.dev → 500 (dropped from the README). streak-stats.demolab.com
  and github-profile-summary-cards.vercel.app → 200 (in use, `github_dark`/custom blue palette).
- Broken-for-everyone, do not re-add: github-readme-stats (DEPLOYMENT_PAUSED), profile-trophy
  (402), readme-activity-graph (402).

## Open items

- Profile "location" / social fields left unset (no confirmed values).
- Consider pruning the 34 stale forks (2020–2023 era) from the profile.
- Portfolio README skills table still shows the Phase-1 placeholder.
- Seasons are local-build only. If they should flip automatically, the missing piece is a
  scheduled workflow with Chrome + ffmpeg on the runner — not attempted yet, because a broken
  asset job is worse than a manual `--season autumn` and a one-line README edit.
