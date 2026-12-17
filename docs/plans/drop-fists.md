# RY21's Drop & Fists

## Context

One mod made from two Workshop add-ons, Drop Items and Standalone Fists. One key drops the held item from any slot. Fists appear when the secondary slot is empty and cannot be dropped. Terms are in `GLOSSARY.md`. The slot decision is in `docs/adr/0001-fists-use-the-secondary-slot.md`.

## Behaviour

| Situation | Result |
| --- | --- |
| `scripted_user_func drop_held` with a primary, throwable, medical item or pickup in hand | It is dropped |
| Pistol pair in hand | One pistol drops, one stays |
| Single pistol, Magnum, melee weapon or chainsaw in hand | It is dropped and fists appear |
| Fists in hand | Nothing |
| Knocked down, hanging, pinned, healing or reviving | Nothing |
| Infected or bot | Nothing |
| Picking up a secondary while having fists | It replaces the fists, which vanish |
| Custom campaign, secondary in hand | Nothing, because fists do not exist there |
| Fists placed on the map by the game | Replaced with a random melee weapon from the list of that version |
| Player goes idle with fists | The bot keeps them until the player is back |

- Campaign start: the normal pistol.
- Modes: all, in games you host.
- Damage defaults: 18 to common infected; 25% of maximum health to specials, 10% Charger, 15% Witch, 3% Tank. All stagger except the Tank.

## Two versions

Both hold the same scripts and models. Only the melee list in the 14 campaign files differs. Install one of them.

| Package | Melee weapons in each campaign |
| --- | --- |
| `ry21_drop_fists_campaign_melee.vpk` | The campaign's usual ones, plus fists |
| `ry21_drop_fists_all_melee.vpk` | All 13 official ones, plus fists |

## Files in `drop-fists/`

| Path | Holds |
| --- | --- |
| `mod/addoninfo.txt` | Name, version 1.0, credits |
| `mod/scripts/vscripts/` | A small `*_addon.nut` loader, plus our own scripts for dropping, fists, damage and settings, in English |
| `mod/scripts/melee/` | `fists_backup.txt` and the manifest, without the riot shield. In third person the fists use the official frying pan swings and shove, because the punch animations they came with are not in the game |
| `campaign_melee/missions/`, `all_melee/missions/` | The 14 official campaign files for each version |
| `mod/models/`, `mod/materials/` | The fists model and the materials it uses |
| `tools/icon_fists.png` | The HUD icon, drawn by RY21, in the colour and proportions of the official ones. VTFCmd (VTFEdit Reloaded) turns it into `icon_fists.vtf`: RGBA8888, version 7.2, no mipmaps, no thumbnail, clamped |
| `tools/make_missions.py` | Regenerates both sets of campaign files from the installed game, so a game update is one command |
| `build.py`, `test_build.py` | Build both packages, and tests |

- `pack_vpk` moves from `ry21-vocalizer/build.py` to a shared `pack_vpk.py` at the repo root, so both mods use one copy. The vocalizer must build to an identical file.
- Settings file: `left4dead2/ems/ry21_drop_fists.txt`, created on first run and read at each map start. Damage and stagger per enemy type, push strength, and a log switch that is off.

## Left out

Riot shield, voice menus, extra pistol slot, third-person punch animations, the three unused glove textures (17 MB), and mode scripts such as `coop.nut`, which the original author linked to crashes.

## Steps

1. **Prototype in game first.** A throwaway script answers what the files cannot:
   - Does the command reach the script in co-op and versus without a mode script, and next to Admin System?
   - Can one pistol be taken from a pair, and does the hand model update?
   - Does the game keep the fists through a map change and after being revived?
   If an answer breaks the design, stop and ask.
2. Shared `pack_vpk.py`, with the vocalizer build unchanged.
3. Tests first, then campaign files, melee files, model files and add-on info.
4. Scripts: settings, fists, damage, drop.
5. `ry21-config`: `bind "g" "scripted_user_func drop_held"` in a new `custom.cfg`, which runs after all other files and holds tweaks to turn on and off.
6. README: the mod, its bind line, how to experiment with the settings, credits, and the new rule for other people's work.
7. Install with the game closed. You turn off the two Workshop add-ons.

## Credits

Geebanger0 (Drop Items), 4xelm16 (Standalone Fists), Deadlock (Alone Fists, the model), machien_gun_joe148 (Fists as back-up melee).

## Verification

Automatic:
- Each campaign file equals the game's own, except for its melee list: the usual one plus fists, or all 13 plus fists.
- The two packages differ only in their campaign files.
- The package holds no riot shield, voice menu, pistol or mode script files.
- Every material the model needs is in the package.
- The vocalizer still builds to an identical file. The config check passes.

There is no way to run the game's scripts outside the game, so these are checked by hand:
1. Local campaign: drop one item from each slot, then pick it up again.
2. Pistol pair: two presses leave you with fists. A third does nothing.
3. Pick up a melee weapon, a Magnum and a chainsaw with fists out. No fists stay on the floor.
4. Press the key while knocked down, hanging, pinned, healing and reviving. Nothing drops.
5. Change map with fists. Go idle and come back with fists. Get defibrillated.
6. Hit each enemy type, change a number in the settings file, restart the map and compare.
7. Local versus: survivors can drop, infected cannot.
8. A custom campaign: the secondary stays, the rest drops.
9. Read `console.log` for script errors.

## Risks

- Only one add-on can replace a campaign file. Another one that does so wins or loses by its place in the add-on list, and fists disappear if ours loses.
- Workshop add-on 2239816060, currently on, replaces all 14 campaign files. It puts every melee weapon and the riot shield in every campaign and allows female Boomers in two or more of them. The two cannot both apply, so it must be turned off. The all-melee version replaces it, without the riot shield and the female Boomer change.
- Friends need the same version, or they see the fists wrongly.
- The model belongs to its author. It is published with credit but without permission, so it must be easy to remove.
