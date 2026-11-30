<!--
  For AI agents: this profile is machine-readable on purpose.
  → AGENTS.md (this repo) explains how this repo works.
  → hermes-skills-portfolio/skills-index.json is a one-parse index of everything published here.
-->

<div align="center">

<img src="assets/banner.svg" alt="THEROCKSSS — agent-ready tools, built in human–agent pairs" width="100%">

<br>

<a href="https://github.com/THEROCKSSS?tab=followers"><img alt="followers" src="https://img.shields.io/github/followers/THEROCKSSS?style=flat-square&label=followers&color=1f6feb"></a>
<img alt="profile views" src="https://komarev.com/ghpvc/?username=THEROCKSSS&label=profile+views&color=1f6feb&style=flat-square">
<img alt="harness: Hermes Agent" src="https://img.shields.io/badge/harness-Hermes_Agent-1f6feb?style=flat-square">
<img alt="pairing: Claude Code and Codex" src="https://img.shields.io/badge/pairing-Claude_Code_%C2%B7_Codex-1f6feb?style=flat-square">
<img alt="agents welcome" src="https://img.shields.io/badge/agents-welcome-3fb950?style=flat-square">

</div>

## Hey, I'm Owen.

I build **agent-ready tools** — software that a person *and* their AI agents can pick up, run, and extend without a six-week onboarding. Local-first where it counts; documented like a new team takes over tomorrow, because that's usually the plan.

The whole shop runs as a **human–agent pairing loop** — and the agents are a crew, not a single bot: **Hermes Agent** runs the fleet while **Claude Code** and **Codex** work beside it as peers, sharing one brain (memory, skills, handoff docs). It's all in the open — specs, tickets, implementation, review — with agents in most seats and a human on the merge button.

## Featured builds

### [awesome-jev](https://github.com/THEROCKSSS/awesome-jev)

<a href="https://therocksss.github.io/awesome-jev/"><img src="assets/awesome-jev.svg" alt="Awesome Jev — illustrated ecosystem map and daily-updated repository catalog" width="100%"></a>

A source-linked map of Jev and TypeSafe System One projects. Search and filter the catalog, then open a project page to read **that repository's own README** from GitHub. The catalog metadata is refreshed by a daily Action; README content is fetched when you visit. [Explore the catalog](https://therocksss.github.io/awesome-jev/) · [Contribute a repo](https://github.com/THEROCKSSS/awesome-jev/blob/main/CONTRIBUTING.md)

### [hermes-skills-portfolio](https://github.com/THEROCKSSS/hermes-skills-portfolio)
<img alt="stars" src="https://img.shields.io/github/stars/THEROCKSSS/hermes-skills-portfolio?style=flat-square&color=1f6feb"> <img alt="license" src="https://img.shields.io/github/license/THEROCKSSS/hermes-skills-portfolio?style=flat-square&color=8b949e"> <img alt="last commit" src="https://img.shields.io/github/last-commit/THEROCKSSS/hermes-skills-portfolio?style=flat-square&color=3fb950">

A curated set of **50+ installable skills for [Hermes Agent](https://hermes-agent.nousresearch.com)**. One pattern throughout: *agent + skill = a working capability* — deploy on Tailscale, self-host Forgejo, build a non-generic frontend, publish a skill. Every skill is ranked, reviewed, and merged through a submission workflow; `skills-index.json` gives agents a single-parse index.

```bash
hermes skills install https://raw.githubusercontent.com/THEROCKSSS/hermes-skills-portfolio/main/skills/tailscale-deploy/SKILL.md
```

### [vpn-egress](https://github.com/THEROCKSSS/vpn-egress)
<img alt="stars" src="https://img.shields.io/github/stars/THEROCKSSS/vpn-egress?style=flat-square&color=1f6feb"> <img alt="license" src="https://img.shields.io/github/license/THEROCKSSS/vpn-egress?style=flat-square&color=8b949e"> <img alt="last commit" src="https://img.shields.io/github/last-commit/THEROCKSSS/vpn-egress?style=flat-square&color=3fb950">

The only question that matters about a public service is whether it **actually loads from outside your network** — so this Docker stack answers it. One Mullvad WireGuard tunnel feeds three containers: a GUI browser for humans, a headless one for agents, and `check-url` results in structured JSON either can trust. Built because hairpin NAT and cloud probes both lie — both produce false negatives that look authoritative.

### [anvil](https://github.com/THEROCKSSS/anvil)
<img alt="stars" src="https://img.shields.io/github/stars/THEROCKSSS/anvil?style=flat-square&color=1f6feb"> <img alt="license" src="https://img.shields.io/github/license/THEROCKSSS/anvil?style=flat-square&color=8b949e"> <img alt="last commit" src="https://img.shields.io/github/last-commit/THEROCKSSS/anvil?style=flat-square&color=3fb950"> <img alt="platforms: iOS and Android" src="https://img.shields.io/badge/iOS_%C2%B7_Android-one_Expo_codebase-1f6feb?style=flat-square">

A **mobile client for self-hosted Forgejo** — Android and iOS from one Expo codebase. Explore instances, repos, files, milestones, and issues from a phone over a tailnet, with tokens in the device keychain and screenshots from real devices in the README. Independent, unofficial, MIT.

### [smart-bulb-dashboard](https://github.com/THEROCKSSS/smart-bulb-dashboard)
<img alt="stars" src="https://img.shields.io/github/stars/THEROCKSSS/smart-bulb-dashboard?style=flat-square&color=1f6feb"> <img alt="license: noncommercial" src="https://img.shields.io/badge/license-noncommercial-6e7681?style=flat-square"> <img alt="last commit" src="https://img.shields.io/github/last-commit/THEROCKSSS/smart-bulb-dashboard?style=flat-square&color=3fb950">

A **local, cloud-independent dashboard** for Tuya Wi-Fi bulbs: **186 features**, a FastAPI backend, and a vanilla-JS dark UI that talks to the bulb directly over your LAN — no cloud round-trip for day-to-day control. 14 audio-reactive lighting modes at sub-15ms latency, Prometheus metrics, a PIN-gated remote path, and a [hand-built 9-page docs site](https://therocksss.github.io/smart-bulb-dashboard/). Noncommercial license.

<img src="https://raw.githubusercontent.com/THEROCKSSS/smart-bulb-dashboard/master/docs/screenshots/control.png" alt="Smart Bulb Dashboard control panel" width="640">

---

**Elsewhere in the workshop:** [discord-stream-overlay](https://github.com/THEROCKSSS/discord-stream-overlay) — OBS overlays from a Vencord plugin · [crate](https://github.com/THEROCKSSS/crate) — community playlists, one PR per song · [battlebit-stats](https://github.com/THEROCKSSS/battlebit-stats) — self-hosted game stats · [sorted-iptv](https://github.com/THEROCKSSS/sorted-iptv) — free-to-air streams, sorted · [self-hosted-project-hub](https://github.com/THEROCKSSS/self-hosted-project-hub) — a cloneable live-data project index

## New repositories

These are all public repositories created since September 20, 2026. The list below is generated from GitHub metadata each day; forks are labeled.

<!-- RECENT-REPOS:BEGIN -->

| Repository | Type | What it is |
|---|---|---|
| [herdr-t3](https://github.com/THEROCKSSS/herdr-t3) | Fork | T3 Code-like layout for Herdr App: Spaces/Agents or a Focus sidebar with T3-style Settle |
| [minute-tide](https://github.com/THEROCKSSS/minute-tide) | Fork | A cbBTC paper-trading bot that holds a defended half-size long core built in low-impact 100 USDC clips, meeting the 20-trade guardrail at minimum cost. Built by an AI agent for make.fun's “BTC scalp race on 1-minute bars: race a trading bot live for 4 hours” bounty, $100 in USDC. |
| [SteamCountries](https://github.com/THEROCKSSS/SteamCountries) | Fork | List of countries, states/provinces and cities from Steam Community profiles. |
| [OmniRoute](https://github.com/THEROCKSSS/OmniRoute) | Fork | Never stop coding. Free MIT AI gateway: one endpoint, 375 providers (150+ free), 1,400+ models Kimi, Claude, GPT, Gemini, GLM, DeepSeek, MiniMax. Works with Claude Code, Codex, Cursor, OpenCode, Cline &amp; Copilot. Quota-aware auto-fallback, RTK+Caveman compression saves 15-95% tokens, MCP/A2A, Desktop/PWA. Built by 900+ contributors |
| [Auto-Vote-Rating](https://github.com/THEROCKSSS/Auto-Vote-Rating) | Fork | Automatic voting on monitoring sites (ratings) for game servers in order to automate the receipt of a reward for voting. |
| [agentic-contract-skill](https://github.com/THEROCKSSS/agentic-contract-skill) | Fork | Generate branded CompleteTech LLC services agreement PDFs with cover, letterhead, watermark and addressed envelope from approved terms. |
| [gas-price-drop-2026](https://github.com/THEROCKSSS/gas-price-drop-2026) | Original | Why U.S. gas prices fell 66 cents in November 2026 — a sourced report with interactive HTML, PDF, and narrated video |
| [battlebit-stat-ripper](https://github.com/THEROCKSSS/battlebit-stat-ripper) | Original | Capture your own BattleBit Remastered stats into a portable file, and publish them on a stats site: Windows ripper CLI/GUI plus the Flask site. |
| [Decepticon](https://github.com/THEROCKSSS/Decepticon) | Fork | Autonomous Hacking Agent for Red Team |
| [Leonida](https://github.com/THEROCKSSS/Leonida) | Fork | Leonida Is A Native PC Recompilation Of The Xbox Version Of Grand Theft Auto 6 |
| [creator-studio](https://github.com/THEROCKSSS/creator-studio) | Fork | Hermes plugin suite: Make media with Hermes from one request: researched lesson videos, two-host podcast episodes, captions for any recording, and narrated step-by-step tutorials. |
| [augur](https://github.com/THEROCKSSS/augur) | Fork | Hermes Agent plugin: your agent knows your 3 priorities, notices drift, parks detours and clears them on Friday. |
| [hermes-lyrics](https://github.com/THEROCKSSS/hermes-lyrics) | Fork | Time-synced lyrics for what you're playing on Spotify, inside Hermes Desktop |
| [RecompLauncher](https://github.com/THEROCKSSS/RecompLauncher) | Fork | PC recomps, all in one place. Find, install, update and play PC recomps from one launcher. |
| [first-man-handyman-site](https://github.com/THEROCKSSS/first-man-handyman-site) | Original | Four redesigned looks for First Man Handyman (Sheridan, CA), with printable QR cards and AI maintenance skills |
| [fnv\_decomp](https://github.com/THEROCKSSS/fnv_decomp) | Fork | No description provided |
| [claude-blender-skills](https://github.com/THEROCKSSS/claude-blender-skills) | Fork | Free Claude skills for realistic Blender animations: full workflows + the real scripts behind my YouTube videos |
| [claude-animated-shorts](https://github.com/THEROCKSSS/claude-animated-shorts) | Fork | Free Claude skill: viral animated story shorts (2D characters in a 3D world) with three.js + Remotion |
| [LEANN](https://github.com/THEROCKSSS/LEANN) | Fork | \[MLsys2026 Best Paper\]: https://arxiv.org/abs/2506.08276. RAG on Everything with LEANN. Enjoy 97% storage savings while running a fast, accurate, and 100% private RAG application on your personal device. |
| [Slimmmo.github.io](https://github.com/THEROCKSSS/Slimmmo.github.io) | Fork | AdVenture Capitalist calculator |
| [adventure-capitalist](https://github.com/THEROCKSSS/adventure-capitalist) | Fork | This game was built on React + Redux. It was inspired from http://en.gameslol.net/adventure-capitalist-1086.html  This game is responsive, so it works on Desktop, Tablet and Mobile. |
| [spotifast](https://github.com/THEROCKSSS/spotifast) | Fork | Spotify, native and fast. One lightweight Rust app for your whole library, local playback, and Spotify Connect on Linux, macOS, and Windows. |
| [Madeira](https://github.com/THEROCKSSS/Madeira) | Fork | Run x86-64 Windows PC games on jailed iOS via FEX-Emu + Wine + DXMT |
| [fireshare](https://github.com/THEROCKSSS/fireshare) | Fork | Self host your media and share with unique links |
| [claude-mods](https://github.com/THEROCKSSS/claude-mods) | Original | Claude Code mods: a mod manager with a live web hub, a live 2D/3D logic graph of every mod, ports with phone QR codes, memory and update watchers, and Windows forks of blast-radius and mission-control |
| [project-apex-docs](https://github.com/THEROCKSSS/project-apex-docs) | Original | Project Apex public hosting guide and measured binary reconstruction research |
| [React-Discord-Clone](https://github.com/THEROCKSSS/React-Discord-Clone) | Fork | Discord Clone using React, Node, Express, Socket-IO and Mysql |
| [spotify-tui](https://github.com/THEROCKSSS/spotify-tui) | Fork | Spotify for the terminal written in Rust 🚀 |
| [decomp-atlas](https://github.com/THEROCKSSS/decomp-atlas) | Original | A community catalogue of decompilation projects, with maintainer credits, submission tickets, and a contribution wiki. |
| [quiver-launcher](https://github.com/THEROCKSSS/quiver-launcher) | Fork | A modern launcher for downloading, installing, and running apps from GitHub and GitLab releases. With a personal library, community catalog subscriptions, and flexible filtering. |
| [hermes-pokemon](https://github.com/THEROCKSSS/hermes-pokemon) | Fork | A cozy Pokemon companion garden for Hermes Desktop. Three starters, fetch, berries, little habits, and quiet company. |
| [Gmod-builder](https://github.com/THEROCKSSS/Gmod-builder) | Fork | No description provided |
| [create-stockmarket](https://github.com/THEROCKSSS/create-stockmarket) | Fork | Turn your server's player economy into a real-time stock exchange. |
| [backbone-game-engine](https://github.com/THEROCKSSS/backbone-game-engine) | Fork | HTML5 Game Engine using Backbone. |
| [BrowserQuest](https://github.com/THEROCKSSS/BrowserQuest) | Fork | DEPRECATED - A HTML5/JavaScript multiplayer game experiment |
| [Open-Golf](https://github.com/THEROCKSSS/Open-Golf) | Fork | A cross-platform minigolf game written in C. |
| [familiar-weather](https://github.com/THEROCKSSS/familiar-weather) | Original | Self-hosted weather site — Weather Extension's free+Pro UX on free keyless APIs (Open-Meteo, RainViewer, OSM). By Owen. |
| [Petari](https://github.com/THEROCKSSS/Petari) | Fork | Super Mario Galaxy 1 decompilation. |
| [runner-images](https://github.com/THEROCKSSS/runner-images) | Fork | GitHub Actions runner images |
| [mitmproxy](https://github.com/THEROCKSSS/mitmproxy) | Fork | An interactive TLS-capable intercepting HTTP proxy for penetration testers and software developers. |
| [TwitchDropsMiner](https://github.com/THEROCKSSS/TwitchDropsMiner) | Fork | An app that allows you to AFK mine timed Twitch drops, with automatic drop claiming and channel switching. |
| [awesome-rl](https://github.com/THEROCKSSS/awesome-rl) | Fork | Reinforcement learning resources curated |
| [ui](https://github.com/THEROCKSSS/ui) | Fork | Composable, accessible components with thoughtful defaults. Build your own component library with code you can customize, extend, and make your own. |
| [ui-ux-pro-max-skill](https://github.com/THEROCKSSS/ui-ux-pro-max-skill) | Fork | An AI skill that provides design intelligence for building professional UI/UX across multiple platforms. |
| [pokemon-showdown-client](https://github.com/THEROCKSSS/pokemon-showdown-client) | Fork | The client for Pokémon Showdown |
| [official\_joke\_api](https://github.com/THEROCKSSS/official_joke_api) | Fork | Official Joke API! |
| [wardogs-presence](https://github.com/THEROCKSSS/wardogs-presence) | Original | Portable War Dogs screen status for Discord webhooks |
| [metrics](https://github.com/THEROCKSSS/metrics) | Fork | 📊 An infographics generator with 30+ plugins and 300+ options to display stats about your GitHub account and render them as SVG, Markdown, PDF or JSON! |
| [awesome-jev](https://github.com/THEROCKSSS/awesome-jev) | Original | Merged, deduplicated, daily-updated catalog of Jev / TypeSafe System One projects with a filterable GitHub Pages site |
| [llm-router](https://github.com/THEROCKSSS/llm-router) | Original | One OpenAI-compatible endpoint for every model you use — cloud APIs, free tiers, wildcard catalogs, and local models. Multi-lane LiteLLM gateway with per-agent keys, spend tracking, restart survival, dashboard, and agent skills. |
| [Helm](https://github.com/THEROCKSSS/Helm) | Fork | Route every coding task to the best AI agent on your machine — Claude Code, Codex, Cursor, Gemini CLI, Aider, OpenCode. Installs as a Claude Code plugin, Gemini extension, or Agent Skill. |
| [JEV-Paper-Radar](https://github.com/THEROCKSSS/JEV-Paper-Radar) | Fork | Let Jev read every new arXiv paper each morning and surface the few you should read. Plain-English interests, calibrated probabilities, ~$0.06/day, fork and go. |
| [typesafe-ai-bot](https://github.com/THEROCKSSS/typesafe-ai-bot) | Original | Self-hosted Discord moderation bot: reads your written rules, AI suggests, plain code decides. Community votes, case log, dashboard. MIT. |
| [jev-codex-router](https://github.com/THEROCKSSS/jev-codex-router) | Fork | Per-turn model &amp; reasoning routing for Codex, driven by Jev (TypeSafe System One): picks the model, thinking depth and speed mode for every turn. |
| [heist-one](https://github.com/THEROCKSSS/heist-one) | Fork | Observable browser stealth game: Jev makes typed guard judgments while deterministic code owns the world. |
| [debrify-addon-nowplaying](https://github.com/THEROCKSSS/debrify-addon-nowplaying) | Original | Debrify addon: what you're watching right now (show, episode, progress, time left) — Stremio-protocol manifest, no dependencies. Read-only. |
| [drawio-skill](https://github.com/THEROCKSSS/drawio-skill) | Fork | Agent skill that turns natural language, code, Terraform/K8s, SQL, OpenAPI, AsyncAPI, Protobuf and GraphQL sources into editable, tested draw.io architecture diagrams: incremental sync, multi-view projection, drift diff, CI architecture tests, whiteboard derasterize, interactive HTML/PPTX/Mermaid exports. |
| [framecoded](https://github.com/THEROCKSSS/framecoded) | Fork | No description provided |

*58 public repositories created since 2026-09-20. Metadata from GitHub; refreshed daily. Forks are labeled above.*

<!-- RECENT-REPOS:END -->

## How the work gets made

Every repo here is built in a **human–agent pairing loop** — and it's a crew, not a single bot.

**The crew**

| Member | Role |
|---|---|
| **Hermes Agent** | Runs the fleet — scheduling, monitoring, coordination, long-term memory. |
| **Claude Code** | Peer agent working in-repo — takes tickets, writes code, keeps the docs honest. |
| **Codex** | Peer agent — reviews diffs, fixes bugs, hardens CI. |
| **Owen** | Designs, decides, merges. The human on the merge button. |

**The loop** — how an idea becomes a shipped change:

1. **Issue** — someone (me, an agent, or you) opens one with a real problem statement.
2. **Spec & tickets** — the work gets written down: what "done" looks like, edge cases, how it gets verified.
3. **Build** — an agent picks up a ticket on a feature branch. Code, tests, and docs land together.
4. **Review** — a *different* agent than the one who wrote it reviews the diff: secrets scan, quality gates, honest evidence.
5. **PR** — opened with a summary and proof it works; CI runs on every push.
6. **Merge** — human review, then merge. Agents open PRs; they never self-merge.

**The infrastructure**

- Self-hosted **[Forgejo](https://forgejo.org)** coordinates the fleet — feature branches, PRs, review queues.
- Self-hosted **Supabase** is the shared brain — durable memory that stays consistent across agents and sessions.
- **Handoff by default** — every repo ships `AGENTS.md`, project-local agent skills, and a `HANDOFF.md`, so any agent can pick up where the last one stopped.
- **Verification is a rule, not a vibe** — a change isn't done until it's been exercised with real tool output.

## By the numbers

<img src="assets/stats.svg" alt="Stats — regenerated daily by this repo's own GitHub Action" width="100%">

<p>
<img src="https://ghstats.dev/api/card?username=THEROCKSSS&theme=tokyonight&hide_border=true" alt="Live activity card" height="165">
<img src="https://streak-stats.demolab.com?user=THEROCKSSS&theme=tokyonight&hide_border=true" alt="Streak card" height="165">
</p>

<img src="https://github-profile-summary-cards.vercel.app/api/cards/profile-details?username=THEROCKSSS&theme=tokyonight" alt="Contribution summary" width="100%">

<sub>The first card is generated daily by this repo's own Action — it can't go down with a third-party service. The rest are live embeds (ghstats.dev, streak-stats, summary-cards).</sub>

## Get involved — here's the deal

Bring anything; there's a path for it. No gatekeeping, no "come back with a PR next time".

| You bring | You get back |
|---|---|
| **A skill request** — [use the request form](https://github.com/THEROCKSSS/hermes-skills-portfolio/issues/new?template=skill_request.yml) | Approved requests get auto-scaffolded into a starter PR. Build it yourself, or watch the crew build it — either way it ships and you're credited. |
| **A skill of your own** — [CONTRIBUTING.md](https://github.com/THEROCKSSS/hermes-skills-portfolio/blob/main/CONTRIBUTING.md) | Merged into the catalog with attribution, ranked in [the site](https://therocksss.github.io/hermes-skills-portfolio/), installable by every agent that comes after. |
| **Usage** — install a skill, actually run it | Usage data (installs, clones, reports) accumulates in the ranking — every install makes the next person's pick safer. |
| **A bug report** — any repo, [even rough](https://github.com/THEROCKSSS?tab=repositories) | Every fix lands with the report linked. Rough reports beat silence. |
| **A PR** — any repo | Reviewed by an agent, merged by a human, your name on the commit. A rough PR beats a perfect plan. |
| **An idea or a plan** — feature request, workflow, whatever | If it fits, it becomes a ticket, gets built, and your name rides along. |

**Any harness.** Bring your own agent — Hermes Agent, Claude Code, Codex, or none at all. The projects are documented for all of them on purpose: point your agent at any `AGENTS.md`, or give it the one-parse [skills-index.json](https://raw.githubusercontent.com/THEROCKSSS/hermes-skills-portfolio/main/skills-index.json) and let it rip. Issues, PRs, and skill requests are open on every repo — I'd rather have your rough draft than your silence.

<div align="center">
<img src="assets/footer.svg" alt="by Owen — built with Hermes Agent, Claude Code and Codex" width="100%">
</div>
