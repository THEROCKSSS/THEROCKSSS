# HANDOFF — GitHub Profile (THEROCKSSS/THEROCKSSS)

**Status:** DEPLOYED and live at https://github.com/THEROCKSSS
**Owner:** Owen (public attribution: "by Owen"). Maintained by Familiar (Hermes Agent).

## What this is

The special `THEROCKSSS/THEROCKSSS` repo whose README renders on
https://github.com/THEROCKSSS.

## Layout

- `README.md` — the profile (production; renders publicly)
- `assets/hero.svg` — **generated** by `scripts/generate_hero.py`: a terminal window with a
  dot-matrix `THEROCKSSS` wordmark, a numbered identity block, and an engraved raven.
  Palette: bg `#0d1117`, accent `#1f6feb`, bright `#58a6ff`, ink `#e6edf3`, dim `#8b949e`.
- `assets/quote-banner.svg` — hand-made closer (pull quote, "by Owen")
- `assets/awesome-jev.svg` — hand-made catalog illustration
- `assets/stats.svg` + `assets/stats.json` — **generated** daily by `scripts/generate_stats.py`
- `scripts/generate_hero.py` — hero generator (stdlib, deterministic, offline, `--check`)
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
