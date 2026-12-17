# RY21's Drop & Fists

A Left 4 Dead 2 mod. One key drops the item in your hand, from any slot. When your secondary slot is empty, you fight with your fists.

## What it does

| You are holding | Press the key |
| --- | --- |
| Primary weapon, throwable, medical item, pills or adrenaline | It drops |
| Two pistols | One drops, one stays in your hand |
| One pistol, Magnum, melee weapon or chainsaw | It drops and your fists come out |
| Fists | Nothing, fists cannot be dropped |

- Nothing drops while you are knocked down, hanging, pinned, healing or reviving.
- Picking up a secondary replaces the fists.
- Infected and bots cannot drop anything.

## Install

1. Pick **one** version:

   | File | Melee weapons on the maps |
   | --- | --- |
   | `ry21_drop_fists_campaign_melee.vpk` | The usual ones of each campaign |
   | `ry21_drop_fists_all_melee.vpk` | All 13 official ones in every campaign |

2. Close the game and copy the file to `Left 4 Dead 2/left4dead2/addons/`.
3. Bind a key. Type this in the console, or add it to `left4dead2/cfg/autoexec.cfg`:

   ```
   bind "g" "scripted_user_func drop_held"
   ```

   Change `g` to any key you like.

To remove the mod, delete the file from `addons/`.

## Change the damage

The mod creates `left4dead2/ems/ry21_drop_fists.txt` the first time you start a map. Change a number, save, and restart the map. Delete the file to get the defaults back.

| Setting | Default | Meaning |
| --- | --- | --- |
| `common_damage` | 18 | Health a punch takes from a common infected, which has 50 |
| `special_damage_percent` | 25 | % of full health: Smoker, Boomer, Hunter, Spitter, Jockey |
| `charger_damage_percent` | 10 | % of full health |
| `witch_damage_percent` | 15 | % of full health |
| `tank_damage_percent` | 3 | % of full health |
| `common_stagger`, `special_stagger`, `charger_stagger`, `witch_stagger` | 1 | 1 = a punch makes them stumble, 0 = it does not |
| `tank_stagger` | 0 | Same, for the Tank |
| `push_strength` | 0 | Extra push for special infected that stumble. Try 260 |
| `log` | 0 | 1 = write every punch and drop to the console |

A punch never does more than the game's own melee damage, so very high numbers change nothing.

## Good to know

- It works in games you host, in the official campaigns. On someone else's server, the server decides.
- Custom campaigns have no fists, so the secondary cannot be dropped there. The rest still drops.
- Friends who join need the same version, or they see the fists wrongly.
- The mod replaces the 14 official campaign files. Another add-on that does the same clashes with it, and only the one higher in the add-on list works.
- In third person, punches use the frying pan swings. The game has no punch animations.
- It works with or without the Admin System add-on.

## Build it yourself

You need [uv](https://docs.astral.sh/uv/) and the game. From `drop-fists/`:

```
uv run --no-project python test_build.py
uv run --no-project python build.py
```

- **After a game update**, run `uv run --no-project python tools/make_missions.py` first. It makes the campaign files again from your game. Give it the game folder if yours is not in the default Steam location. The tests read the game from the default location.
- **To change the HUD icon**, edit `tools/icon_fists.png` (256x128) and convert it with VTFCmd from [VTFEdit Reloaded](https://github.com/Sky-rym/VTFEdit-Reloaded):

  ```
  VTFCmd.exe -file "tools\icon_fists.png" -output "mod\materials\vgui\hud" -format RGBA8888 -alphaformat RGBA8888 -version 7.2 -nomipmaps -nothumbnail -flag CLAMPS -flag CLAMPT -flag NOMIP -flag NOLOD
  ```

## Credits

- **Geebanger0**: Drop Items, the idea of dropping the held item
- **4xelm16**: Standalone Fists, which the fists and their damage started from
- **Deadlock**: Alone Fists, the fists model
- **machien_gun_joe148**: Fists as back-up melee
- **RY21**: this version and the HUD icon

The fists model and its materials belong to their author and are included with credit. If you are the author and want them removed, open an issue.
