# Vocalizer: rearrange Z, X and C (current plan)

## Context

You tried the menus and want Z's old smart look back, the X answers in places that are easier to remember, and a scream on C. Only the mod's menu file changes. Keys and config files stay as they are.

## Changes

**Z Move**: the centre **Look** goes back to the original `SmartLook`, the game's own "Look" command. Like the original, it doesn't write to team chat with MOUSE4. The "Look here" line leaves the menus.

**X Talk**, for both casts:

| Up-left | Up | Up-right |
|---|---|---|
| Clear / Here | **Laugh** | Nice |
| **Thanks** (left) | Ready? (centre) | **Welcome** (right) |
| **No** | Sorry (down) | **Yes** |

**C Alert**: the centre becomes **Scream** (`PlayerDeath`, the "Scream" from +ion's mod). **Look out** moves from the centre to down-right, where it replaces **Witch mad**. Scream is voice only with MOUSE4, like Laugh.

**Scream in versus**
- Nick, Rochelle, Coach and Ellis will be **silent in versus**: the game marks their scream "not versus", the same limit as their Laugh. It works in campaign.
- Bill, Zoey, Francis and Louis also have a scream rule without that limit.
- The only screaming command without the limit for all eight is the "GET IT OFF ME!" one, already on N as Pounced. So I would keep the real scream.

## Files

- `ry21-vocalizer/test_build.py`: one new test for the positions above.
- Menu generator `make_menus2.py` (scratchpad): reorder `TALK`, edit two slots in `Alert` and one in `Move`.
- `ry21-vocalizer/mod/scripts/radialmenu.txt`: regenerated. `mod/addoninfo.txt`: version 2.4.
- `ry21-vocalizer/ry21_vocalizer.vpk`: rebuilt with the existing `build.py`, then copied to `left4dead2/addons/` with the game closed.

## Verification

1. The new test fails first, then all tests pass after the change.
2. `check_config.py` reports only the missing screenshot key, which you chose.
3. The old and new menu files differ only in Z, X, C and their MOUSE4 versions.
4. The installed VPK is identical to the built one.
5. You try in a local campaign: Z centre while aiming at an item, X up / left / right / both lower corners, C centre and C down-right.

---

# RY21 slim L4D2 config (completed)

## Context

You want your own version of the Ultimate Config (UC): a separate slim config, a merged key map covering your action list plus the useful UC binds, UC movement, and both official and competitive play.

**Value rule**: where your live `config.cfg` and UC disagree, your live value wins. Everything else comes from UC.

**Checked**
- All UC files, your live `config.cfg` (the Steam Cloud copy is identical), `video.txt`, and the installed +ion's Vocalizer addon.
- The command, setting and key names against the game's DLLs. Six names not found there are in your engine-written `config.cfg`, so they exist.
- **Not checked**: the Valve wiki. It returned 403, the archive is blocked, and Playwright has no Chrome. Names are verified; the wiki's defaults and cheat flags are not.

## Files

New folder `ry21-l4d2-config/` beside the original, which stays untouched. No comments in the files; the file names act as sections.

```
ry21-l4d2-config/
  backup/config.cfg      copy of your current game config
  cfg/autoexec.cfg       execs the files below, then host_writeconfig
  cfg/ry21/settings.cfg  video, audio, mouse, client, crosshair, glows, net graph
  cfg/ry21/network.cfg   rate profiles
  cfg/ry21/movement.cfg  UC WASD aliases
  cfg/ry21/binds.cfg     unbindall, then the full key map
```

## Key map

**Movement and combat**

| Key | Action | Key | Action |
|---|---|---|---|
| W A S D | UC movement aliases | MOUSE1 / MOUSE2 | fire / shove |
| SHIFT / SPACE / CTRL | walk / jump / duck | MOUSE3 | zoom |
| E / R / F | use / reload / flashlight | **MOUSE4** | **voice chat** (was a second zoom; voice had no key) |
| Q / wheel | last weapon / prev, next | 1-5 | weapon slots |
| T | spray | **6-0** | **slot6-slot10**, needed for server menus |

**Vocalizer**: common menus stay near WASD. Character menus form a 3x3 grid, so position matches number.

| Key | Menu | Key | Menu |
|---|---|---|---|
| Z / X / C / V | Orders / QA / Reactions / Enemies | **I O P** | **character 1 2 3** |
| G / H | Warnings / Events | **K L ;** | **character 4 5 6** |
| B / N / **J** | Misc 1 / 2 / 3 | **, . /** | **character 7 8 9** |
| F4 | Characters | **[ ] '** and \ | **Misc 4 / 5 / 6** and NPC |

Pick your survivor in F4 once per game session. Until then the character keys do nothing (this is how the addon works).

**Game and server**

| Key | Action | Key | Action |
|---|---|---|---|
| F1 / F2 | vote yes / no | F8 | pause (`sm_pause`) |
| F3 | accept connect prompt | F9 | bonus and boss info |
| F5 | screenshot | F10 | disconnect |
| **F6** | **ready + recordfix** | F11 | third-person shoulder (was 7) |
| **F7** | **unready** | TAB | scores + detailed net graph |
| Y / U | chat / team chat | **M** | **choose team** |
| INS | recordfix | HOME | MVP stats |
| DEL | cycle crosshair colour | END | toggle own infected HP |
| PGUP | spectator HUD | PGDN | server message (`motd`) |
| - | music on/off | = | mute / your volume (0.112) |
| UP / DOWN | next / previous spectator target | PAUSE | quit game |
| ESC / ` | cancel / console | | |

`quit` is on PAUSE because it closes the game with no confirmation.

**Dropped**
- UC's 65+ numpad and nav-key chat macros, typed chat aliases and ALT layer. Your radial menus cover most of them.
- UC's `sm_match` shortcuts (type `sm_match zonemod`), arrow-key turning, viewmodel cycling and `!help` menu.
- ALT = go idle: Alt+Tab can trigger it. IDLE is still the centre of F4.

## Network

Two console words, with values from `core_rateslerpsinterps.cfg`:

- `comp`: rate 100000, cmd/update 100, interp 0, ratio 0. **Active at launch**, matching your current 100 rates.
- `official`: rate 30000, cmd 30, update 20, interp 0.1, ratio 1.

`spec` joins spectators with UC's spectator rates. `sur` and `inf` join a team and restore the last profile chosen. The remaining values come from `core_network.cfg`.

## Settings

- **Yours**: sensitivity 0.5, FOV 120, viewmodel 110 with offsets 10/2/1, gamma 1.8, volume 0.112, music 1, crosshair colours, net graph 1 (TAB shows 4 and returns to 1), `cl_downloadfilter all`.
- **From UC**: raw mouse input with no acceleration, sound mix-ahead 0.06, reduced visual clutter, glow colours, `fps_max 300` (fits your 240 Hz display).
- **Changes with your movement choice**: `dsp_volume` goes from 0.8 to 0, because UC WASD resets it on every step.
- **Left out**: `reloadfont` (forces a video mode reset at launch) and the `materials/correction` files (they replace game files).

## Steps

1. Write a throwaway check script in the scratchpad and see it fail. It checks that every action in your list is bound, no key is bound twice, every `exec` target exists, every alias used is defined, and every command name exists in the DLLs or `config.cfg`.
2. Back up the live `config.cfg`.
3. Write the five cfg files until the check passes.
4. With the game closed, copy `cfg/` into `C:\Program Files (x86)\Steam\steamapps\common\Left 4 Dead 2\left4dead2\`. You have no `autoexec.cfg` there, so nothing is overwritten.

## Verification

1. The check script passes.
2. You launch once with `-condebug`; I read `left4dead2/console.log` for unknown commands and cheat-protected settings. This also covers the wiki's missing flags.
3. In a local campaign you try WASD, one radial menu, F4 then I, TAB, voice, and `official` / `comp`.

## Good to know

- `unbindall` runs at every launch, so keys changed in the game menu last only until restart. Edit `binds.cfg` instead.
- **Rollback**: delete `cfg/autoexec.cfg` and `cfg/ry21/`, then restore `backup/config.cfg`.
- VSync is on in your `video.txt`. Turning it off in the video menu lowers input lag; this config does not touch it.
