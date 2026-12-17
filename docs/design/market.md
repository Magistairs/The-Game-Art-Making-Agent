# Market

Researched 2026-12-12 from directory listings (not the tools' own repositories): every
claim below is an **estimate** unless a link says otherwise. No sales or user figures.

## Target audience

Solo developers using Claude Code without art skills, with or without tgma, making 2D
games that need assets which work together in play: pixel art first, seen top-down or at 3/4,
with characters, buildings and tiles of one kit, and 2D animation. Flat shapes and simple
illustration stay covered. First users: the tgma games Breakthru, Greenwood and Sunquest.

## Comparable tools

- **SpriteForge** — hosted, paid per sprite; plans a coherent kit (hero, enemies, items,
  tiles) from the game and quotes one price. Pixel art.
  [mcpservers.org](https://mcpservers.org/servers/www-spriteforge-tech-game-kit).
  Take: planning a coherent asset kit from the game design.
- **SpriteCook** — hosted, MCP tools and workflow skills.
  [spritecook.ai](https://www.spritecook.ai/claude). Take: nothing beyond SpriteForge.
- **sprite-forge** (skill) — five pipelines, per-use providers (Retro Diffusion, fal),
  profile runner. [skills.sh](https://www.skills.sh/tdimino/claude-code-minoan/sprite-forge).
  Take: profiles that keep a style between runs.
- **game-creator `add-assets`** — code-only pixel art for browser games, no key.
  [claudemarketplaces.com](https://claudemarketplaces.com/skills/opusgamelabs/game-creator/add-assets).
  Take: code-drawn art as a zero-setup option.
- **pixelforge-mcp** — MIT, Node MCP server, Gemini image models with the user's key;
  crop, background removal, downscale, sheet splitting.
  [Claude Marketplaces](https://claudemarketplaces.com/mcp/freema/pixelforge-mcp).
  Take: the post-processing steps.
- **restyle-sprites** — restyles sprites from a style reference, then alpha cleanup and
  palette quantization. [link](https://gh.r-mj.com/lx-0/restyle-sprites). Take: a style
  reference plus palette limits as the consistency levers.

## What works / what we take

Post-processing (background removal, palette mapping, sheet splitting); a style reference
and a palette as the consistency levers; planning a coherent kit from the game design.

## What we improve

Almost every tool targets pixel art, one asset at a time; free code-drawn pixel tools exist
(Pixelbolt, pixel-art-gen, codeart2d), so pixel art alone is not our difference. Since M3,
the assets of one game are made to fit together: a style contract per project, checks by
script that every asset and the whole kit share its view, scale, outline and palette,
animation and transition tiles in the same grid, and a scene mock-up at real scale. Image
models already give beautiful renders with no link to gameplay; we do not compete there.

## What we ignore

Pixel art by scaling, blurring or approximating an image (left to dedicated tools such as
pixelforge-mcp, which a project can use beside this plugin); standalone illustrations (splash
screens, key art); hosted credits; providers billed per use.

## What we do differently

A machine-readable declaration per process (unattended or human, cost and keys, licence,
styles, verification), so tgma can choose; every asset committed with its recipe so it can
be made again; assets and kits checked by script against the project's style contract (M3).

## What this tool brings

Replayable game assets that work together in play (pixel art first, coherent kits, 2D
animation, top-down and 3/4 views) for agent-made games, choosable by tgma, with no billing.

## Conclusions

M1 is unchanged: the declaration format is the difference, and M1 proves it. The kit
planning idea goes to the setup assistant, after M1. Since 2026-12-14 the goal is game
assets that work together in play ([decisions.md](decisions.md)); M3 proved it with one
coherent top-down pixel-art kit (accepted on 2026-12-16).

## Decisions

- Post-processing: our own process with local scripts, no third-party MCP.
- Coherent kit planning: in the setup assistant, after M1.
- Scope: game assets that work together in play, pixel art first (2026-12-14, see
  [decisions.md](decisions.md)), drawn by code (`code-drawn`: exact, free, replayed from a script)
  or read from a committed agy image, one pixel per drawn block (`agy-sprite`: richer look, agy
  quota) (2026-12-16); no approximate conversion of an image to pixel art; no standalone
  illustrations.
- pixelforge-mcp: beside this plugin, no link; a pixel-art project installs it itself.

## Platforms

Claude Code plugin (`claude-plugin`), Linux and Windows.

## Business model

Free.

## Licence

Source code published, source-available under the [plugin licence](../../LICENSE), Apache 2.0 with the Commons Clause: use, modify and share, no selling. Assets produced by the processes belong to each project; this
licence does not cover them.
