# Retrospective: M2, first use and free checks of agy sprite sheets (#109)

Written by the improver at the milestone gate, from runs, PR comments and the interactive
session of 2026-12-13.

## What worked

- Unattended runs were clean: 9 implementer runs on Claude (sonnet), 0 failures or blocks,
  0 cross-review rejections; security 9 runs, designer 3, playtester 2, all without failure.
- Testing agy by hand first paid off. One interactive session found the four gaps of
  `agy-sprite` (shell commands refused headless, image only in agy's own folder, extra
  variants eating quota, no sheet post-processing) before any ticket was written; #98, #99
  and #101 then landed in one pass each.
- The "exactly once, no shell" instruction gave one image per run, against 3 to 4 before.
- Free checks after each agy image (`sheet.py`, `tiles.py`) let quota go to drawing only.

## What slowed the agents

- Base conflicts on shared design docs: PR #112 was sent back twice (`docs/design/tests.md`,
  `README.md`, `product.md`), PRs #114 and #116 once, because parallel tickets edited the
  same docs. Kit #1432 covers the `Depends on` line between such tickets.
- PR #119 (CI plugin validation) was flagged blocking by security twice: the ticket asked
  for an npm download in CI, which only the human can accept. Kit #1555 covers telling such
  requested widenings apart from flaws.
- #117 failed in 1 turn on the free OpenRouter model (daily request limit, HTTP 429), then
  ran on Claude. The metrics count it as no failure (kit #1590).
- 4 single refused calls (gh pr list, gh run list, two greps whose regex holds `|`, kit #1487).

## What the session taught (now in `agy-sprite`)

- Three side-view images were spent on a game whose art direction is 3/4 top-down: the
  style document now wins over the ticket.
- agy walk sheets repeat one leg pose (frame 3 = 1, 4 = 2) and pass the `feet` check;
  rewording, a pose guide and a frame reference all failed. The skill now says to look and
  to stop. A pose guide (#100, duplicated by #120) fixes layout and scale only.
- Images with no game reference were judged generic and unusable; with the game's tiles as
  reference they matched.

## Open for the human

- Scope: `product.md` puts agy pixel art and pixel post-processing out of scope, but the
  session found agy images snapped by code to a 64 px grid and palette useful for a
  hi-bit game. Keep it out, or record a change with `/tgma:design`.
- #100 and #120 are the same ticket: close one at triage.
