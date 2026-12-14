# Example kit: Lantern Courier

A small top-down pixel-art kit made only with this plugin: a courier walking in four
directions, a cottage, a watchtower, two ground tiles with their 16 transition tiles, and a
scene that puts them together. Every picture comes from the commands below, with no hand
editing, generator, account or key.

[Style document](style.md), [palette](palette.json), [style contract](contract.json),
[asset list](kit.json), [scene file](scene.json).

## Replay

With Python 3.11+ and Pillow (13.0.0 for identical pixels), from `examples/kit/`. On Linux,
write `python3` if `python` is not found.

Draw the assets (the walk also gives its frame data and its GIF):

```
python ../../processes/code-drawn/scripts/draw.py hero.py palette.json hero.png --palette-only
python ../../processes/code-drawn/scripts/draw.py hero-walk.py palette.json hero-walk.png --palette-only --preview hero-walk.gif --scale 4 --ground "#8fc15c"
python ../../processes/code-drawn/scripts/draw.py cottage.py palette.json cottage.png --palette-only
python ../../processes/code-drawn/scripts/draw.py tower.py palette.json tower.png --palette-only
python ../../processes/code-drawn/scripts/draw.py grass.py palette.json grass.png --palette-only
python ../../processes/code-drawn/scripts/draw.py dirt.py palette.json dirt.png --palette-only
python ../../processes/transition-tiles/scripts/transitions.py grass.png dirt.png . --name grass-dirt --pixel-art
```

Check them against the style contract:

```
python ../../processes/setup/scripts/contract.py contract.json
python ../../processes/setup/scripts/check_asset.py contract.json hero.png --kind character
python ../../processes/setup/scripts/check_asset.py contract.json cottage.png --kind cottage
python ../../processes/setup/scripts/check_asset.py contract.json tower.png --kind tower
python ../../processes/setup/scripts/kit_check.py contract.json kit.json
python ../../processes/agy-tiles/scripts/tiles.py check grass.png dirt.png
```

`check_asset.py` is for what stands on the ground: a ground tile is checked with
`tiles.py check`, which needs no agy.

Build the scene:

```
python ../../processes/setup/scripts/scene.py contract.json scene.json scene.png --scale 3
```
