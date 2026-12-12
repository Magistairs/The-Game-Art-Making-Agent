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
