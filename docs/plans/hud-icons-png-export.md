# Export the draft HUD icons to PNG

## Context

The icons in `draft/hud_icons/materials/vgui/hud/` are in the game's own format, which normal image viewers and editors cannot open. PNG copies make them easy to view and edit.

The picture is in the `.vtf` file. The `.vmt` next to it is only text that tells the game how to draw it, so the export reads the 48 `.vtf` files. Each one has a matching `.vmt`.

## What I checked

- VTFCmd, the command line tool of VTFEdit Reloaded, is already installed in `C:\Program Files\VTFEdit Reloaded\`. Its help lists `-folder`, `-output` and `-exportformat`.
- All 48 icons are uncompressed with transparency, so nothing is lost in the export.
- Sizes: 256x128, 512x128 and 128x128, plus `icon_fists_blank` at 128x64.

## Steps

1. Create `draft/hud_icons/png/`. A separate folder keeps the original mod folder clean.
2. Run:

```
"C:\Program Files\VTFEdit Reloaded\VTFCmd.exe" -folder "<repo>\draft\hud_icons\materials\vgui\hud\*.vtf" -output "<repo>\draft\hud_icons\png" -exportformat "png"
```

No repo file changes. `draft/` is ignored by git, so the PNGs are not published. The originals are only read.

## Verification

- 48 PNGs, one for each `.vtf`, each with the same size as its source.
- Transparency is kept: compare every pixel of each PNG with its `.vtf`.
- Open a few to look at them, including `icon_smg_silenced`, the only one stored in a different colour order.
- The `.vtf` and `.vmt` files are unchanged (checksums before and after).

## Good to know

- The icons are white on transparent, so they look empty on a white background. Use a dark one to view them.
- `icon_fists_blank` is an empty picture, so its PNG is empty too.
