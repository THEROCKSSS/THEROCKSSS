# AGENTS.md — how to work in this repo

This repo is **THEROCKSSS's GitHub profile**. `README.md` renders publicly at
https://github.com/THEROCKSSS — treat it as production.

## Rules

- **Never hand-edit generated files.** `assets/scene.svg` comes from
  `scripts/generate_scene.py`; `assets/scene.webp`, `scene.png`, `scene-mobile.webp` and
  `scene-mobile.png` come from `scripts/build_scene_webp.py`; `assets/seasons/*.webp` and
  `assets/iterations/*.webp` come from the same script; `assets/stats.svg` and `assets/stats.json` come from
  `scripts/generate_stats.py` (daily via `.github/workflows/stats.yml`). The recent-repository
  table between `<!-- RECENT-REPOS:BEGIN -->` and `<!-- RECENT-REPOS:END -->` comes from
  `scripts/generate_repos.py`. CI fails if the hero no longer matches its generator
  (`python3 scripts/generate_scene.py --check`).
- **The hero is a ladder, not a one-off.** `scripts/scene_v1.py` is the *frozen* first
  iteration and must never be edited; `generate_scene.py --iteration N` reproduces the scene
  after N rounds of work, and iteration 10 is the shipped default. The other nine exist so the
  build-up is reproducible and reviewable — `tests/test_generate_scene.py` pins iteration 1 to
  a sha256 of the art that shipped (the same digest as `assets/scene.svg` at b3b6d08), so an
  edit to the frozen module fails the build.
- **Seasons are a parameter, not a fork.** `--season spring|summer|autumn|winter` (or `auto`,
  which reads today's date). Only iteration 9 and up knows what a season is; below that the
  scene is winter whatever you pass. The README serves winter; the other three live in
  `assets/seasons/` so switching is a one-line `<picture>` edit.
- **`assets/quote-banner.svg` and `assets/awesome-jev.svg` are hand-made.** Edit carefully;
  keep the palette (bg `#0d1117`, accent `#1f6feb`, bright `#58a6ff`, ink `#e6edf3`, dim `#8b949e`).
- **The hero ships four ways, on purpose.** `<picture>` picks between an animated WebP and a
  still PNG, at two widths: `scene.webp` / `scene.png` (desktop 1440×560) and
  `scene-mobile.webp` / `scene-mobile.png` (880×560 crop for ≤600px viewports). An SVG inside
  `<img>` renders in secure static mode, so CSS animation inside it never runs — the WebP is
  the only thing that moves. Verified: inline the SVG and `getAnimations()` advances; load the
  same file as `<img src>` and the pixels never change.
- **The seasonal and iteration assets are not wired into `<picture>`.** `assets/seasons/*.webp`
  and `assets/iterations/*.webp` are linked from the caption under the hero, so they cost the
  page nothing until someone clicks. Rebuild them whenever the scene changes; they are not
  covered by `--check` (that only guards the SVG).
- **The scene is deterministic and offline.** No fonts baked in, no network, no raster — every
  mark is a circle, line or path. Rebuild, never patch by hand: `generate_scene.py` for the
  SVG, `build_scene_webp.py` for the WebPs (needs Chrome + ffmpeg with libwebp_anim).
- **Embeds must be verified before adding.** Run `python3 scripts/selftest.py --embeds --strict`.
  Known-broken-for-everyone (do not re-add until they recover): ghstats.dev (500 as of
  2026-12-01), github-readme-stats (deploy paused), profile-trophy (402), readme-activity-graph (402).
- **GitHub camo caches README images** — the stats card may lag a few hours behind the repo.
  That is normal.
- **Nothing is pushed straight to `main`.** Every change — a typo, an asset, a workflow — goes
  through a pull request, and the branch is protected to enforce it. The profile renders from the
  default branch, so a merge *is* the publish step; that is exactly why it gets reviewed first.
  There is no bypass actor on the ruleset — not for the owner's token, not for Actions — so the
  daily stats refresh publishes to a `chore/stats` branch and keeps one pull request open instead
  of committing.
- **No credentials, no personal email** anywhere in this repo. Public attribution name is
  **Owen** ("by Owen").

## Commands

| Command | What it does |
|---|---|
| `python3 scripts/generate_scene.py` | Rebuild `assets/scene.svg` (iteration 10, winter) |
| `python3 scripts/generate_scene.py --check` | Fail if `assets/scene.svg` is stale |
| `python3 scripts/generate_scene.py --list` | Print the ten iterations and what each one adds |
| `python3 scripts/generate_scene.py --iteration 4` | Render the scene after four rounds of work |
| `python3 scripts/generate_scene.py --season autumn` | Same scene, seasonal palette (`--season auto` follows the date) |
| `python3 scripts/generate_scene.py --frames DIR` | Write animation frames as SVG |
| `python3 scripts/build_scene_webp.py` | Every asset: hero (2 widths) + 4 seasons + 10 iteration stills + the reel |
| `python3 scripts/build_scene_webp.py --only seasons` | Just the seasonal WebPs (pair with `--season autumn`) |
| `python3 scripts/build_scene_webp.py --only iterations reel` | Just the ladder stills and the making-of reel |
| `python3 scripts/generate_stats.py` | Regenerate the stats card (token optional: `GITHUB_TOKEN=$(gh auth token)`) |
| `python3 scripts/generate_repos.py` | Refresh the recent-repositories table from GitHub metadata |
| `python3 scripts/selftest.py` | Assets exist, XML valid, README refs resolve, stats fresh |
| `python3 scripts/selftest.py --embeds` | Also checks every third-party embed URL |
| `python3 -m unittest discover -s tests` | Generator invariants: the ladder, the loop, the seasons, the mobile crop |

## Context

- Maintain `HANDOFF.md` with state + evidence — work must resume after interruption.
- `README.md` is the deliverable; everything else exists to keep it accurate.

## Review

Pull requests here are reviewed by the lab's own **Mira** bot before a human reads them. It reads
the diff and comments — it never merges, pushes, or closes.

It is wired as a **GitHub App** that delivers `pull_request` events to Mira's webhook, so reviews
start from GitHub's own event, not from a poller. The app's private key and the webhook secret
live in the deployment's environment and credentials store, outside this repo.
