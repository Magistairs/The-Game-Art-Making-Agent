# Style contract

One JSON file per project that holds the facts of its style document that a script can
check, so that no process has to read them again from prose. Light direction, shading model
and mood are not in it: they stay prose in the style document.

The file is one JSON object in UTF-8. **Every field is required except `heightUnits`: the
format has no default value** (the plugin has no preset, see
[product.md](design/product.md)). No other field is allowed, at the top or inside an object,
so that a typo does not pass silently.

## Check a contract

```
python3 processes/setup/scripts/contract.py <contract.json>
```

A valid contract exits 0 and prints one summary line per kind. An invalid one exits 1 and
prints one line per problem, starting with the name of the field, such as
`kinds.icon.size`. When the file itself is not a JSON object, the one line starts with its
path.

## Check an asset

```
python3 processes/setup/scripts/check_asset.py <contract.json> <asset.png> --kind <name>
```

It prints one `ok` or `fail` line per check that applies (size, alpha, anchor, margin,
contrast, palette share, outline) and exits 1 when one fails, 2 on a usage error: unknown
kind, invalid contract or unreadable file. Palette share is a report and never fails. It
writes nothing. The thresholds are the constants at the top of the script.

## Check the kit

```
python3 processes/setup/scripts/kit_check.py <contract.json> <kit.json>
```

The kit list is a JSON array with one object per asset, its `file` (a path relative to the
list) and its `kind` (a kind name of the contract), and no other field:

```json
[
  { "file": "hero.png", "kind": "character" },
  { "file": "buildings/house.png", "kind": "building" }
]
```

It prints one table row per asset it can measure: file, kind, size of the opaque box, pixels
per game unit (height of that box divided by `heightUnits`, blank when the kind has none),
outline share (blank when `outline.colour` is `null`) and palette share, both measured as by
`check_asset.py`. Then come the failures:

- `fail scale`: the pixels per game unit differ from `unit` by more than 10 %;
- `fail outline`: the outline share is under half the median of the assets of the same kind
  (skipped when `outline.colour` is `null`);
- `fail palette`: the palette share is more than 10 points under the median of the kit.

A missing or unreadable file, an unknown kind or an image with no opaque pixel is one `error`
line and counts as a failed asset; the others are still measured. The last line gives the
counts. It exits 1 when an asset fails, 0 otherwise, and 2 on a usage error: invalid contract
or kit list. It writes nothing. The thresholds are the constants at the top of the script.

The outline and palette checks compare the assets with each other: a kind with one asset
cannot fail `outline`, and a fault shared by most of the kit does not show. Run
`check_asset.py` on each asset too.

## Fields

| Field | Type | Definition |
|---|---|---|
| `palette` | string | Path of the project's palette file, relative to the contract. The file has the form of [setup step 3](../processes/setup/SKILL.md): one JSON object of colour names to `#rrggbb` or `#rrggbbaa` strings. |
| `view` | string | View angle: `side`, `top-down` or `three-quarter`. |
| `pixelArt` | true or false | Whether the assets are pixel art. |
| `unit` | positive whole number | Pixels of one game unit on screen, for example the side of a tile. |
| `ground` | string | Name of the palette colour of the ground the assets stand on. |
| `outline` | object | The two fields below. |
| `outline.colour` | string or `null` | Name of the palette colour of the outline, or `null`. |
| `outline.width` | whole number, 0 or more | Width of the outline, in pixels. |
| `kinds` | object | Asset kind name (chosen by the project) to the three fields below. |
| `kinds.<name>.size` | `[width, height]` | Size of the asset in pixels, two positive whole numbers. |
| `kinds.<name>.anchor` | string | Point of the image placed on the game position: `bottom-centre` or `centre`. |
| `kinds.<name>.heightUnits` | positive number, optional | Height of the drawn subject, in game units. |

## Example

An illustration of the format, not values to reuse:

```json
{
  "palette": "palette.json",
  "view": "three-quarter",
  "pixelArt": true,
  "unit": 16,
  "ground": "grass",
  "outline": { "colour": "ink", "width": 1 },
  "kinds": {
    "character": { "size": [16, 24], "anchor": "bottom-centre", "heightUnits": 1.5 },
    "icon": { "size": [16, 16], "anchor": "centre" }
  }
}
```
