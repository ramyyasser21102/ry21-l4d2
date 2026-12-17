import re, sys
from pathlib import Path
src, mod = Path(sys.argv[1]), Path(sys.argv[2])
t = (src / "radialmenu.txt").read_text("latin1")
SLOTS = ["Center", "North", "NorthEast", "East", "SouthEast", "South", "SouthWest", "West", "NorthWest"]
def utility(line): return [("Heal me", line, "I need healing"), ("Ammo", "PlayerSpotAmmo", "Ammo here"), ("Weapons", "PlayerSpotOtherWeapon", "Weapons here"), ("Take this", "PlayerAlertGiveItem", "Take this"), ("Healing", "PlayerHealingOther", "Healing you"), ("Cover me", "PlayerHealing", "COVER ME!"), ("Reviving", "PlayerReviveFriend", "Reviving you"), ("Pull up", "PlayerLedgeSave", "Pulling you up"), ("Alone", "PlayerLostCall", "Alone")]
def alert(here_or_clear): return [("Scream", "PlayerDeath", ""), ("Horde", "PlayerIncoming", "HORDE INCOMING!"), here_or_clear, ("Behind", "PlayerWatchOutBehind", "BEHIND YOU!"), ("Look out", "PlayerLookOut", "LOOK OUT!"), ("Careful", "PlayerWarnCareful", "Careful"), ("With you", "PlayerImWithYou", "I'm with you"), ("Coming", "PlayerToTheRescue", "Coming to help"), ("Go!", "PlayerEmphaticGo", "GO!")]
TALK = [("Ready?", "PlayerAskReady", "Ready?"), ("Laugh", "PlayerLaugh", ""), ("Nice", "PlayerNiceJob", "Nice job"), ("Agh!", "PlayerNegative", ""), ("Yes", "PlayerYes", "Yes"), ("Sorry", "PlayerSorry", "Sorry"), ("No", "PlayerNo", "No"), ("Thanks", "PlayerThanks", "Thanks"), ("Welcome", "PlayerYouAreWelcome", "You're welcome")]
MENUS = {
 "Move": ("Z: where the team goes", [("Look", "SmartLook", ""), ("Let's go", "PlayerMoveOn", "LET'S GO!"), ("Lead on", "PlayerLeadOn", "Lead on"), ("Hurry", "PlayerHurryUp", "HURRY!"), ("Run", "PlayerYellRun", "RUN!"), ("Wait", "PlayerWaitHere", "WAIT!"), ("Follow me", "PlayerFollowMe", "Follow me"), ("Back up", "PlayerBackUp", "BACK UP!"), ("Group up", "PlayerStayTogether", "Stay together")]),
 "Talk": ("X: answers and manners", TALK),
 "AlertL4D2": ("C: danger and support, for Nick, Rochelle, Coach and Ellis", alert(("Here", "PlayerAnswerLostCall", "Here"))),
 "AlertL4D1": ("C: danger and support, for Bill, Zoey, Francis and Louis", alert(("Clear", "PlayerAreaClear", "CLEAR!"))),
 "Enemies": ("V: enemies you see", [("Help", "PlayerHelp", "HELP!")] + [(n, f"PlayerWarn{n}", f"{n.upper()}!") for n in ("Tank", "Boomer", "Hunter", "Smoker", "Witch", "Spitter", "Jockey", "Charger")]),
 "UtilityL4D2": ("B: items and healing, for Nick, Rochelle, Coach and Ellis", utility("C6M1_IntotheparkNoHealth")),
 "UtilityL4D1": ("B: items and healing, for Bill, Zoey, Francis and Louis", utility("AskForHealth2")),
 "SOS": ("N: you are in trouble", [("Down", "PlayerIncapacitated", "I'M DOWN!"), ("Strangled", "PlayerGrabbedByTongue", "SMOKER HAS ME!"), ("Pounced", "ScreamWhilePounced", "HUNTER ON ME!"), ("Ridden", "SurvivorJockeyed", "JOCKEY ON ME!"), ("Bashed", "ChargerPound", "CHARGER HAS ME!"), ("Hanging", "PlayerLedgeHangMiddle", "I'M HANGING!"), ("Puked", "PlayerVomitInFace", "BOOMER GOT ME!"), ("Trapped", "CallForRescue", "LET ME OUT!"), ("Crushed", "PlayerGroundPoundedByTank", "CRUSHED!")]),
}
MENUS = {m: (note, [(l, c, "" if not msg else l.upper().rstrip("!") + "!" if msg.isupper() else l) for l, c, msg in s]) for m, (note, s) in MENUS.items()}
rule = "//" + "-" * 98
def section(title): return f"{rule}\n// {title}\n{rule}\n\n"
def slot(name, command, label): return f'\t\t"{name}"\n\t\t{{\n\t\t\t"command"\t"{command}"\n\t\t\t"text"\t\t"{label}"\n\t\t}}\n'
def menu(name, slots, note="", state="Survivor,Alive"):
    return (f"\t// {note}\n" if note else "") + f'\t"{name},{state}"\n\t{{\n' + "".join(slot(*s) for s in slots) + "\t}\n\n"
out = f"""{rule}
// RY21's Vocalizer: Radial Menus
// Based on +ion's Vocalizer, with ideas from Helrika's Vocalizer. Every line is one of the
// game's own, so no server needs this addon. The host menus at the end also need Admin System. Some lines of one survivor only play on certain
// maps or in certain situations.
//
// Each slot has a command (what happens) and a text (the label you see).
//
// Menus ending in Team open while MOUSE4 is held. They also write to team chat.
// To change a message, edit it in both command (after say_team) and text.
// Keep vocalize last: the game adds a number to the end, and vocalize does not work without it.
// To stop a slot writing to chat, delete say_team, its message and the ; from the command.
//
// Then run build.py and copy ry21_vocalizer.vpk to left4dead2/addons with the game closed.
{rule}

"RadialMenu"
{{

"""
out += section("Voice only")
for name, (note, slots) in MENUS.items(): out += menu(name, [(s, f"vocalize {line}", label) for s, (label, line, _) in zip(SLOTS, slots, strict=True)], note)
out += section("Voice and team chat (MOUSE4 held)")
for name, (_, slots) in MENUS.items(): out += menu(name + "Team", [(s, f"say_team {msg}; vocalize {line}" if msg else f"vocalize {line}", msg or label) for s, (label, line, msg) in zip(SLOTS, slots, strict=True)])
WHO = [("North", "Zoey", "Z", 1), ("NorthEast", "Coach", "C", 2), ("East", "Nick", "N", 2), ("SouthEast", "Ellis", "E", 2), ("South", "Rochelle", "R", 2), ("SouthWest", "Louis", "L", 1), ("West", "Bill", "B", 1), ("NorthWest", "Francis", "F", 1)]
def read(name): 
    body = re.search(rf'\n\t"{name}"\s*\{{(.*?)\n\t\}}', t, re.S).group(1)
    return re.findall(r'"(\w+)"\s*\{\s*"command"\s*"([^"]*)"\s*"text"\s*"([^"]*)"', body)
tls = Path(sys.argv[4]).read_text("latin1")
ZOEY7 = []
for s, label in zip(SLOTS, ("What?", "Good luck", "Don't care", "Sure?", "Hold off", "Head there", "Worth", "Encourage Louis", "Zombie pilot"), strict=True):
    found = {re.sub(r"\s+", " ", c.strip()) for b in re.findall(r'"Z\d+,Survivor,Alive"\s*\{(.*?)\n\t\}', tls, re.S) for c, x in re.findall(r'"command"\s*"([^"]*)"\s*"text"\s*"([^"]*)"', b) if x.lower() == label.lower()}
    assert len(found) == 1, (label, found)
    ZOEY7.append((s, found.pop(), {"Worth": "Worth it"}.get(label, label)))
native = {l.split(":")[0] for l in Path(sys.argv[3]).read_text().splitlines()}
out += section("Lines of one survivor (pick yours with F4)")
dropped = []
for _, who, letter, _ in WHO:
    for n in range(1, 8):
        slots = ZOEY7 if (letter, n) == ("Z", 7) else read(f"{letter}{n},Survivor,Alive"); keep = [s for s in slots if s[1].split()[-1].lower() in native]
        if len(keep) != len(slots): dropped.append((f"{letter}{n}", [s[2] for s in slots if s not in keep]))
        if keep: out += menu(f"{letter}{n}", keep, who if n == 1 else "")
out += section("Survivor selection (F4)")
for state in ("Survivor,Alive", "Survivor,Dead", "Spectator"):
    orig = {s: (c, x) for s, c, x in read(f"Characters,{state}")}
    slots = [("Center", *orig["Center"])] if "Center" in orig else []
    for s, who, letter, game in WHO:
        assert orig[s][1] == who, (state, s)
        command = "; ".join(f"alias +ch{n} " + f"+mouse_menu {letter}{n}" for n in range(1, 8))
        command += f"; game_l4d{game}; none"
        assert len(command) < 500
        slots.append((s, command, who))
    out += menu("Characters", slots, state=state)
HOST_MENUS = {
 "Revive": ("H: pick up a downed survivor, or bring a dead one back to you", "scripted_user_func revive,{0}; scripted_user_func respawn,{0}; none", "Revive all"),
 "Heal": ("MOUSE4 and H: full health", "scripted_user_func health,{0},perm; scripted_user_func give,{0},health; none", "Heal all"),
 "AddBot": ("J: add a bot where you look. Centre: bring back every missing survivor", "scripted_user_func survivor,{0}; none", "Missing bots"),
 "KickBot": ("MOUSE4 and J: kick a bot, centre is all. Players always stay", "scripted_user_func kick_bot,{0}; none", "Kick all bots"),
}
out += section("For the host, needs the Admin System addon")
for name, (note, command, everyone) in HOST_MENUS.items():
    centre = ("Center", "scripted_user_func missing_bots; none" if name == "AddBot" else command.format("all"), everyone)
    slots = [centre] + [(s, command.format(who.lower()), who) for s, who, _, _ in WHO]
    for state in ("Survivor,Alive", "Survivor,Dead"): out += menu(name, slots, note if state == "Survivor,Alive" else "", state)
out = out.rstrip("\n") + "\n}\n"
(mod / "scripts/radialmenu.txt").write_text(out, encoding="ascii", newline="\n")
k = (mod / "scripts/kb_act.lst").read_text("latin1")
head = k[:k.index('"+teamchat"')]
head += '"+teamchat"\t"Hold: menus also write to team chat"\n' + "".join(f'"+voc_{a}"\t"{b}"\n' for a, b in (("move", "Move"), ("talk", "Talk"), ("alert", "Alert"), ("enemies", "Enemies"), ("utility", "Utility"), ("sos", "SOS"), ("revive", "Revive or heal (host)"), ("bots", "Add or kick bots (host)")))
head += '"+mouse_menu Characters"\t"Pick your survivor"\n' + "".join(f'"+ch{n}; alias -ch{n} -mouse_menu"\t"Your survivor {n}"\n' for n in range(1, 8))
(mod / "scripts/kb_act.lst").write_text(head, encoding="ascii", newline="\n")
print("dropped host-only slots:", dropped); print("menus:", len(re.findall(r'\n\t"[^"]+"\n\t\{', out)))
