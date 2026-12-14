# Changelog

All notable changes to this plugin are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.0.0/), and this project
follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## Unreleased

### Added
- With a style contract, `code-drawn` and `agy-sprite` run `check_asset.py` on each new still asset: `code-drawn` commits it only when the check passes, `agy-sprite` reports the result and commits it anyway; animation strips are not checked yet
- `code-drawn` pixel art now covers shading from one light, clean pixel clusters, outlines, sprites too large for a typed grid and ground tiles without a visible repeat, with a new example, a character and its ground
- `setup` asks a pixel-art project for its shades, light, outline and dithering, and builds the shades of each material in the palette
- `light.py` writes night, dusk or torch-lit variants of a pixel-art asset by moving its pixels along the palette's ramps, so no colour outside the palette appears
- `check_frames.py` checks every frame of an animation strip for holes, detached pixels, off-palette colours and size jumps. `code-drawn` now writes no animation with a hole, detached pixels or a size jump; a script sets `HOLE_PIXELS`, `ISLAND_SIZE` or `MAX_JUMP` for an effect
- With a style contract, `code-drawn` and `agy-sprite` run `check_asset.py` on each new still asset and commit it only when the check passes; `check_asset.py` does not check animation strips yet
- `motion_sheet.py` turns an animation strip into a review sheet (frames at 1x and enlarged, silhouettes, onion skin and, on request, the path of a point), and `code-drawn` reviews each animation against a motion checklist before it is done
- With a style contract, `code-drawn` and `agy-sprite` run `check_asset.py` on each new still asset and commit it only when the check passes; animation strips are not checked yet
- With a style contract, `agy-sprite` turns agy's image of a still sprite into a PNG at the size of its kind, and keeps agy's image next to it as `<name>.agy.png` or `.jpg`; this needs Pillow

## v0.2.1 (2026-12-14)

The plugin is still a work in progress: expect missing features and changes between releases.

### Security and requirements
- Pillow is pinned to 13.0.0, which fixes 30 security advisories of 12.3.0 (crafted TIFF, JPEG, PDF, GIF and other images). Python 3.11 or newer is now needed: Pillow 13 dropped Python 3.10, which reached its end of life in October 2026.

### Name and licence
- The plugin is named `tgma-art` again, and its skills are `/tgma-art:<process>`: if you installed it as `the-game-making-agent-art`, uninstall it, then run the README's install commands
- The licence changes from MIT to Apache 2.0 with the Commons Clause: you may use, modify and share the plugin, not sell it or a modified version, as a product or as a hosted or paid service; the assets you make are yours, and you may sell them
- The plugin has an icon

### Project setup and style
- `/tgma-art:setup` writes your project's style document, palette file and style contract with you, says which processes can run, plans your asset kit in the contract's kinds and makes its first asset. Names in the kit plan must be plain file names
- A style contract is a JSON file of the style facts that scripts can check (view, grid, sizes, scale, anchor, outline, ground), checked by `contract.py`
- A kit plan can name your style contract on a `Contract:` line: `plan.py check` then accepts the contract's kinds and checks each size against it
- `ramp.py` builds the shades of a material and checks those of your palette

### Code-drawn art
- `code-drawn` animations: a script with `FRAMES` and `draw(palette, frame)` gives a sprite strip, its frame data as JSON, an animated GIF preview and frame checks
- `code-drawn` variants: one script with `VARIANTS` draws every version of an object (directions, states) as one sheet, with the row of each version in its JSON; `--only` previews some of them
- `draw.py --palette-only` refuses to write an image that has a colour outside your palette
- `redraw.py` redraws every `code-drawn` asset of your project at once and says which ones changed; `--check` only reports. A drawing script needs a `draw:` line in its docstring, where `palette-only` keeps off-palette pixel art from being written
- `draw.py` reports palette mistakes and a wrong drawing function in one clear line, creates missing output folders and confirms what it wrote

### Sprites from agy
- `agy-sprite` asks agy for one image and copies it from agy's own folder into your project; it now needs Python 3.11 or newer, even for a still sprite
- `agy-sprite` follows your style document when a ticket or plan asks for another view angle or direction, and uses your game's images as references while no sprite of the set is accepted
- `agy-sprite` sprite sheets: the frames of an animation are cut, aligned on their feet, checked and shown in previews, with the frame data your game reads as JSON; sheets are PNG or JPEG, and this needs Pillow
- `agy-sprite` sheet script: sheets of several rows, one per facing direction, with a mirrored row, one frame size and checks across rows
- `agy-sprite` gives agy a free pose guide for a 4-frame side-view walk facing right; the guide script can also draw front and back walks, and arms in the side view
- The README shows example sprites and a walk cycle made with agy

### Ground tiles
- `agy-tiles` process: seamless ground textures from one agy image of materials, with a check for visible seams and uneven brightness; it needs agy and Pillow
- `tiles.py check` tells whether any finished square tile (PNG or JPEG), pixel art included, repeats without a visible seam or uneven brightness, and writes its 3x3 preview
- `transition-tiles`, a new process: builds the 16 transition tiles between two ground tiles, pixel art included, with a JSON file for your game and a preview map; free, without agy

### Checking assets and using them in a game
- `check_asset.py` checks a finished PNG against your style contract: size, placement, contrast with the ground, outline and palette share
- `kit_check.py` measures every asset of a list and reports those that disagree with your style contract's scale or with the other assets' outline and palette
- `contact_sheet.py` puts your PNG assets side by side on your game's ground colour, so you judge whether they look alike
- `scene.py` builds a mock-up of a game screen from your tiles, buildings and characters at their real size, so you judge them together as the player will see them
- `asset_data.py` writes, next to a PNG, the data file a game loads to place it, sort it and block the right tiles

## 0.2.0 (2026-12-13)

### Added
- `code-drawn` draws pixel art, on your pixel grid and with your palette colours
- `draw.py --preview` writes an enlarged copy of the image (`--scale` sets the size), and `--version` shows the Python and Pillow versions

### Changed
- The plugin is renamed from `tgma-art` to `the-game-making-agent-art`: uninstall the old name before you install the new one

## 0.1.0 (2026-12-12)

### Added
- `code-drawn` process: sprites, icons, interface elements, effects and backgrounds drawn by scripts that you keep and can run again, from your style document and palette
- `code-drawn` draws outlines and cel shading, and the agent looks at the image and corrects its script before it finishes
- `agy-sprite` process: a sprite generated by agy, with its prompt saved next to it
- Each process states in `process.json` how it runs, what it costs, its output licence, its styles and how its output is checked
- Potion and explosion examples with their scripts and palettes
