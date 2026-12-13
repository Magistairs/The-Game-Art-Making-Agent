# Design decisions

## 2026-12-12 Palette file: JSON of named colours
- **Decision:** a project's palette file is a JSON object of colour names to `"#rrggbb"` or `"#rrggbbaa"` strings. Every process and the setup assistant read this format; scripts take colours by name, never inline.
- **Why:** named colours keep drawing scripts readable and the palette swappable; roles or ramps can be added later without breaking it.
- **Replaces:** nothing (the placeholder chosen in PR #20, #21).
- **Refused:** a GIMP `.gpl` file, a plain list of hex colours.

## 2026-12-12 agy-sprite is unattended and optional
- **Decision:** the agy sprite process is `unattended`: the agent runs agy headless itself. It is optional: when agy is not installed or has no quota, tgma skips it and uses another process (code-drawn); no test, CI or playtester run needs agy, and no other process or milestone criterion depends on it.
- **Why:** the user wants the agent to run it without a human step, but has no paid agy plan, so agy must never block the work.
- **Replaces:** the `human-step` placeholder of PR #22 (#23).
- **Refused:** `human-step` as the default mode.

## 2026-12-12 Breakthru and Greenwood are the first users
- **Decision:** the tgma games Breakthru and Greenwood are the first real users of the art processes: each adopts them through its own tickets and design docs, and reports what fails. They are not the plugin's functional test project: functional runs use a test project inside this repository, so no run touches their repositories or spends agy quota. Breakthru (Phaser, simple shapes) covers code-drawn art; Greenwood tries image assets, animations included, in a prototype (instead of its Canvas drawing) and, if adopted, covers agy sprites and the animation process.
- **Why:** two different styles, one per M1 process, in games that are actively built.
- **Replaces:** "The first users are the tgma projects (Greenwood, Orbis)" in product.md.
- **Refused:** Orbis as a first user (a C++ tgma adoption project with no identified 2D art need); running the plugin's functional tests in the games' repositories; Greenwood keeping procedural animations with only fixed agy sprites.

## 2026-12-13 Pixel art as a declared style of code-drawn
- **Decision:** pixel art is in scope as a style of the `code-drawn` process: the drawing script draws on the project's pixel grid, with no anti-aliasing and only palette colours, and the declaration lists the style so tgma can choose it. agy pixel sprites and pixel post-processing (downscaling, palette reduction of generated images) stay out of scope. The style takes ideas from free pixel-art tools (grid format, no-smoothing rules, palette handling) but no code unless its licence is checked and permissive, and depends on none of them: Python and Pillow only.
- **Why:** a future game of the user needs pixel art, and it is the style most indie developers ask for. Free pixel-art tools for Claude Code already exist (Pixelbolt, pixel-art-gen, codeart2d), so pixel art is not the difference: the declaration and the committed recipe are.
- **Replaces:** "Simple 2D only ... Pixel art is out" (product.md Final scope, Non-goals) and "Scope: simple 2D, not pixel art" (market.md Decisions).
- **Refused:** keeping pixel art out of scope; full pixel-art support (agy pixel sprites and a pixel post-processing process). Not now: a declared process that drives a third-party pixel-art plugin (Node and an outside plugin as dependencies); to reconsider when a game needs it.
