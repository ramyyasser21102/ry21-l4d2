# ry21-l4d2

My Left 4 Dead 2 config and mods.

## Layout

| Path | Holds | In git |
| --- | --- | --- |
| `ry21-config/cfg/` | Config files, copied to `left4dead2/cfg/` | Yes |
| `ry21-config/backup/` | My game files from before this config | Yes |
| `ry21-config/tools/` | Script that checks binds, menus and commands | Yes |
| `ry21-vocalizer/` | Radial voice menus mod | Yes |
| `docs/plans/` | Plans behind the changes | Yes |
| `draft/` | Other people's mods, kept to learn from | No |

## Layout of a mod

| Path | Holds | In git |
| --- | --- | --- |
| `<mod>/mod/` | Exactly what goes into the game: `addoninfo.txt`, `scripts/`, `materials/`, `models/` | Yes |
| `<mod>/tools/` | Scripts and data that generate files in `mod/` | Yes |
| `<mod>/build.py` | Packs `mod/` into a `.vpk` | Yes |
| `<mod>/test_build.py` | Tests for the mod and the build | Yes |
| `<mod>/*.vpk` | Built file, copied to `left4dead2/addons/` | No |

## What git ignores

1. Work by other people goes in `draft/<name>/`, untouched. It is never published.
2. Anything a script can rebuild is ignored, such as `.vpk` files.
3. Everything else is our own source and is committed.

A file that starts from someone else's work leaves `draft/` only once it is our own version, with the author credited in `addoninfo.txt`.

## Build the vocalizer

From `ry21-vocalizer/`:

```
uv run --no-project python tools/make_menus.py ../draft/ion-vocalizer mod tools/concepts.txt ../draft/helrika-vocalizer/scripts/radialmenu.txt
uv run --no-project python test_build.py
uv run --no-project python build.py
```

The first command is only needed after changing `tools/make_menus.py`, and needs the two mods in `draft/`.

## Credits

The vocalizer is based on +ion's Vocalizer, with ideas from Helrika's Vocalizer. The config is based on Ultimate Config.
