# The Game Making Agent: Art

A Claude Code plugin of replayable processes for simple 2D game art (pixel art drawn by code included), each with a declaration tgma can read. Design: [docs/design/product.md](../docs/design/product.md).

## Rules

- Be critical: say plainly when a better option exists, and point out what the user forgot.
- Talk to the user in `fr`, question and button text included. Write documents, issues and PRs in `en`.
- Keep features inside the current milestone.
- Every change goes through an issue and a PR. Never push to `main`.
- Stack: Python + Pillow, see [docs/design/stack.md](../docs/design/stack.md). No style, grid or palette preset; no API billed per use; never read or commit a key.
