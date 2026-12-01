# HANDOFF — GitHub Profile (THEROCKSSS/THEROCKSSS)

**Status:** DEPLOYED and live at https://github.com/THEROCKSSS
**Owner:** Owen (public attribution: "by Owen"). Maintained by Familiar (Hermes Agent).

## What this is

The special `THEROCKSSS/THEROCKSSS` repo whose README renders on
https://github.com/THEROCKSSS.

## Layout

- `README.md` — the profile (production; renders publicly)
- `assets/hero.webp` — **generated**, 1600×760, 60 frames @ 15 fps, 4 s seamless loop,
  ~143 KB. This is what the README serves (animated).
- `assets/hero.svg` — **generated**, same art: the `prefers-reduced-motion` fallback and the
  source the WebP frames are rasterised from. An SVG in `<img>` does not animate (secure
  static mode) — the WebP is the only thing that moves on GitHub.
- `assets/quote-banner.svg` — hand-made closer (pull quote, "by Owen")
- `assets/awesome-jev.svg` — hand-made catalog illustration
- `assets/stats.svg` + `assets/stats.json` — **generated** daily by `scripts/generate_stats.py`
- `scripts/generate_hero.py` — hero generator (stdlib, deterministic, offline, `--check`,
  `--frames`)
- `scripts/build_hero_webp.py` — frames → PNG via headless Chrome → `hero.webp` via ffmpeg
- `scripts/generate_stats.py` — stats card from public GitHub data (stdlib only)
- `scripts/generate_repos.py` — recent-repository table between the RECENT-REPOS markers
- `scripts/selftest.py` — asset/README/freshness checks; `--embeds` checks third-party URLs
- `.github/workflows/` — `verify.yml` (selftest + hero freshness + tests on push) ·
  `stats.yml` (daily 05:23 UTC) · `embed-check.yml` (weekly Mon 06:41 UTC)

Retired in the 2026-12-01 redesign: `assets/banner.svg` and `assets/footer.svg` (replaced by
`hero.svg` and `quote-banner.svg`). The old ghstats.dev activity card was dropped — it returns
500 for everyone.

## How to update

1. Edit `README.md` or the hand-made assets. For hero art, edit `scripts/generate_hero.py`
   and rebuild — never patch the SVG.
2. `python3 scripts/generate_hero.py --check && python3 scripts/selftest.py` (add `--embeds`
   when touching embed URLs).
3. Commit + push to `main` (profile renders from the default branch only).

Stats self-refresh daily. Manual refresh: `gh workflow run stats.yml -R THEROCKSSS/THEROCKSSS`

## Animation

Loop is 4.0 s: the shell cursor blinks (1 s duty cycle, two of them), the raven's eye and
halo pulse (4 s), and a light band sweeps the dot wordmark left→right (4 s). No intro
sequence — every period divides the loop, so it repeats without a jump cut.

Rendered by `build_hero_webp.py`: 60 SVG frames → headless Chrome screenshots → ffmpeg
`libwebp_anim` at q82. Verified in a real browser by screenshotting the `<img>` five times
and comparing hashes — distinct frames, so it moves.

## Hero design notes

- The raven outline is a **traced polygon** (65 normalised points) baked into
  `generate_hero.py` as `RAVEN`; the hatched fill is generated per scanline, shaded by distance
  from a light source on the head. Eyes/mouth are explicit coordinates.
- The wordmark is a **5x9 dot-matrix font** (`GLYPHS`) drawn as one `<circle>` per set cell —
  font-independent, so it renders identically on every viewer's machine.
- Chrome (title bar, status bar, frame border) is drawn **after** the art so the raven is cut
  cleanly by it.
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
