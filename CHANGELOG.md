# Changelog

All notable changes to this plugin are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.0.0/), and this project
follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## Unreleased

### Added
- Lessons from the first real agy session applied to the agy-sprite process (M2 retrospective)
- Plugin scoped to playable game assets in design docs

### Changed
- draw.py: clearer one-line errors, creates output folders, prints a success line
- agy-sprite: removes an earlier run's sheet files and anchors any frame
- tiles.py: validates arguments, creates the output folder, fails on a too-small cell
- Design docs synced with recent merges
- Plugin ID renamed to `tgma-art` (skills are now `/tgma-art:<process>`)
- agy-sprite: draws a free walk pose guide and gives it to agy
- README: dropped the tgma-art migration note
- Design docs: M2 set as the current milestone
- CI: runs `claude plugin validate` in GitHub Actions

### Fixed
- Licence: Apache 2.0 with the Commons Clause
- Script to fetch the image an agy run wrote, instead of a manual search

## 0.2.0 (2026-12-13)

### Added
- `agy-tiles` process: seamless ground textures from one agy image of materials
- `setup` skill: writes the project style document, palette file, checks prerequisites, plans the asset kit, makes the first asset
- `agy-sprite` process: headless run that makes one image, fetched from agy's folder
- `agy-sprite` process: splits, aligns and checks a sprite sheet returned by agy
- `code-drawn` process: pixel art style
- `draw.py` `--preview`, `--scale` and `--version` options
- Marketing voice document
- agy examples (mercenary, walk cycle sheet, island)

### Changed
- Plugin renamed from `the-game-making-agent-art` to `tgma-art`
- Licence changed to "use and modify only, no redistribution" (interim, before Apache 2.0 with Commons Clause)
- Runner: removed the agy model backend; agy stays a tool for images
- Design docs: describe `draw.py --preview`, `--scale`, `--version`
- Design docs: describe code-drawn pixel art, the new examples and tests
- Design docs: describe the README install instructions and the marketplace name
- Tests: every doc link and image exists, every install line matches the manifests

### Fixed
- Check the verified M1 exit criteria

## 0.1.0 (2026-12-13)

### Added
- `code-drawn` process: sprites, icons, UI, effects, backgrounds drawn by Pillow scripts
- Potion and explosion examples with scripts and palettes
- Process declaration format (`process.json`) with mode, backend, cost, licence, styles, verification
- Declaration linting in unit tests
- CI: unit tests on Linux and Windows with GitHub Actions
- Test strategy: `./tools/test.ps1`
- Design docs: code-drawn techniques, examples, character test
- Design docs: pixel art as a code-drawn style
- Project renamed to "The Game Making Agent: Art"
- Onboarding configuration
- Phase: define to production
- README: install and choose a process (Linux and Windows)
- README: show potion and explosion examples
- Computed outlines, cel shading, looking between runs in code-drawn
- Process: sprite generation through agy (early version)
- Process: code-drawn art with Pillow
- Declaration format with formatVersion
- Plugin scaffold: manifest, marketplace entry, processes folder
- Initial README
