# Changelog

All notable changes to this plugin are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.0.0/), and this project
follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## Unreleased

### Added
- `agy-sprite` draws a walk pose guide and gives it to agy for layout and poses

### Changed
- `draw.py` reports clearer one-line errors, creates output folders, prints a success line
- `agy-sprite` removes an earlier run's sheet files and anchors any frame
- `agy-tiles` validates arguments, creates the output folder, fails on a too-small cell

## 0.2.0 (2026-12-13)

### Added
- `agy-tiles` process: seamless ground textures from one agy image of materials
- `setup` skill: writes the project style document and palette file, checks prerequisites, plans the asset kit, makes the first asset
- `agy-sprite` process: headless run that makes one image, fetched from agy's folder
- `agy-sprite` process: splits, aligns and checks a sprite sheet returned by agy
- `code-drawn` process: pixel art style
- `draw.py` `--preview`, `--scale` and `--version` options
- agy examples (mercenary, walk cycle sheet, island)

### Changed
- Plugin renamed from `the-game-making-agent-art` to `tgma-art`: the skills are now `/tgma-art:<process>`, and an install under the old name must be replaced using the README's install command
- `agy-tiles` needs agy and Pillow; an `agy-sprite` sprite sheet now needs Pillow too
- Licence changed to Apache 2.0 with the Commons Clause (use and modify, no redistribution as a product or paid service)

### Fixed
- Script to fetch the image an agy run wrote, instead of a manual search

## 0.1.0 (2026-12-13)

### Added
- `code-drawn` process: sprites, icons, UI, effects, backgrounds drawn by Pillow scripts
- Potion and explosion examples with scripts and palettes
- Process declaration format (`process.json`) with mode, backend, cost, licence, styles, verification
- `agy-sprite` process (early version): sprite generation through agy
- README: install and choose a process (Linux and Windows)
- README: potion and explosion examples

### Changed
- Computed outlines, cel shading, looking between runs in code-drawn
- Project renamed to "The Game Making Agent: Art"
