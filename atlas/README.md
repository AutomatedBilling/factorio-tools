# Atlas

Visual review tool for Factorio progression and art. The current app is the Atlas Gate Browser.

The first catalog is vanilla Factorio 2.1 base on Nauvis, from crash landing to rocket launch. Space Age is out of scope. Later this same view is meant to load a mod pack.

## What it shows

- Gates: player-facing items, fluids, buildings, equipment, and technologies, grouped by the step where they first appear
- Catalog: the full vanilla set in one scan
- Click an icon to inspect it
- Scan size keeps every icon the same small size
- Real size shows native item and technology icons, and the placed building sprite

## Build the catalog

Dump and extract from the local Factorio install, then rebuild:

```
py -3 make.py
```

`make.py` reads the vanilla dump in `.preview/factorio-dump/` and writes `data/catalog.json` plus cropped local icons and building sprites.

## Local game graphics

These folders stay on this machine. They are gitignored and must not be committed:

- `assets/vanilla/`
- `.preview/`

## Open the app

Serve this folder and open `index.html`.
