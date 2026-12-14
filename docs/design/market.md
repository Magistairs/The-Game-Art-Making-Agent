# Market

Researched 2026-12-12 from directory listings (not the tools' own repositories): every
claim below is an **estimate** unless a link says otherwise. No sales or user figures.

## Target audience

Solo developers using Claude Code without art skills, with or without tgma, making 2D
games in a simple non-pixel style (flat shapes, vector, simple illustration). First users:
the tgma games Breakthru and Greenwood.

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

Almost every tool targets pixel art. We cover simple non-pixel 2D, the style Greenwood
uses and that few tools serve, and pixel art drawn by code as a declared style of
`code-drawn`. Free code-drawn pixel tools exist (Pixelbolt, pixel-art-gen, codeart2d), so
pixel art alone is not our difference.

## What we ignore

Generated or post-processed pixel art (left to dedicated tools such as pixelforge-mcp,
which a project can use beside this plugin); hosted credits; providers billed per use.

## What we do differently

A machine-readable declaration per process (unattended or human, cost and keys, licence,
styles, verification), so tgma can choose; every asset committed with its recipe so it can
be made again.

## What this tool brings

Replayable simple-2D art for agent-made games, choosable by tgma, with no billing.

## Conclusions

M1 is unchanged: the declaration format is the difference, and M1 proves it. The kit
planning idea goes to the setup assistant, after M1.

## Decisions

- Post-processing: our own process with local scripts, no third-party MCP.
- Coherent kit planning: in the setup assistant, after M1.
- Scope: simple 2D, and pixel art as a `code-drawn` style (2026-12-13, see
  [decisions.md](decisions.md)); no agy pixel sprites or pixel post-processing.
- pixelforge-mcp: beside this plugin, no link; a pixel-art project installs it itself.

## Platforms

Claude Code plugin (`claude-plugin`), Linux and Windows.

## Business model

Free.

## Licence

Source code published, source-available under the [plugin licence](../../LICENSE), Apache 2.0 with the Commons Clause: use, modify and share, no selling. Assets produced by the processes belong to each project; this
licence does not cover them.
