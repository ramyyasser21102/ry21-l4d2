import re
import unittest

from build import MOD_FOLDER, pack_vpk
from test_pack_vpk import read_vpk

CHAT_MENUS = ("Move", "Talk", "AlertL4D2", "AlertL4D1", "Enemies", "UtilityL4D2", "UtilityL4D1", "SOS")
LONGEST_LABEL = 16
LONGEST_TACTICAL_LABEL = 10
HOST_MENUS = ("Revive", "Heal", "AddBot", "KickBot")
SLOTS = {"Center", "North", "NorthEast", "East", "SouthEast", "South", "SouthWest", "West", "NorthWest"}


def read_menus() -> dict[str, dict[str, tuple[str, str]]]:
    text = (MOD_FOLDER / "scripts/radialmenu.txt").read_text(encoding="latin1")
    return {
        name: {
            slot: (command, label)
            for slot, command, label in re.findall(
                r'"(\w+)"\s*\{\s*"command"\s*"([^"]*)"\s*"text"\s*"([^"]*)"\s*\}', body
            )
        }
        for name, body in re.findall(r'\n\t"([^"]+)"\s*\{(.*?)\n\t\}', text, re.S)
    }


class PackTest(unittest.TestCase):
    def test_mod_contains_the_menus_and_the_bot_script(self) -> None:
        self.assertEqual(
            set(read_vpk(pack_vpk(MOD_FOLDER))),
            {
                "addoninfo.txt",
                "scripts/radialmenu.txt",
                "scripts/kb_act.lst",
                "scripts/vscripts/director_base_addon.nut",
                "scripts/vscripts/ry21_vocalizer/bots.nut",
            },
        )


class MenuTest(unittest.TestCase):
    def test_chat_menus_match_voice_menus_slot_by_slot(self) -> None:
        menus = read_menus()
        for name in CHAT_MENUS:
            voice = menus[f"{name},Survivor,Alive"]
            chat = menus[f"{name}Team,Survivor,Alive"]
            self.assertEqual(set(voice), SLOTS)
            self.assertEqual(set(chat), SLOTS)
            for slot, (command, label) in chat.items():
                with self.subTest(menu=name, slot=slot):
                    chat_part, _, vocalize = command.rpartition("; ")
                    message = chat_part.removeprefix("say_team ")
                    self.assertEqual(vocalize, voice[slot][0])
                    self.assertEqual(label, message or voice[slot][1])

    def test_tactical_labels_are_short_and_chat_says_the_same(self) -> None:
        menus = read_menus()
        for name in CHAT_MENUS:
            for slot, (_, label) in menus[f"{name},Survivor,Alive"].items():
                with self.subTest(menu=name, slot=slot):
                    self.assertLessEqual(len(label), LONGEST_TACTICAL_LABEL)
                    chat_label = menus[f"{name}Team,Survivor,Alive"][slot][1]
                    self.assertEqual(chat_label.rstrip("!").lower(), label.rstrip("!").lower())

    def test_no_line_is_in_two_tactical_menus(self) -> None:
        menus = read_menus()
        lines = [
            command
            for name in CHAT_MENUS
            if not name.endswith("L4D1")
            for command, _ in menus[f"{name},Survivor,Alive"].values()
        ]
        self.assertEqual(len(lines), len(set(lines)))

    def test_clear_never_plays_the_defib_lines(self) -> None:
        menus = read_menus()
        self.assertEqual(menus["AlertL4D1,Survivor,Alive"]["NorthEast"], ("vocalize PlayerAreaClear", "Clear"))
        self.assertEqual(menus["AlertL4D2,Survivor,Alive"]["NorthEast"], ("vocalize PlayerAnswerLostCall", "Here"))

    def test_chosen_positions(self) -> None:
        menus = read_menus()
        talk = {
            "Center": "Ready?",
            "North": "Laugh",
            "NorthEast": "Nice",
            "East": "Agh!",
            "SouthEast": "Yes",
            "South": "Sorry",
            "SouthWest": "No",
            "West": "Thanks",
            "NorthWest": "Welcome",
        }
        labels = {slot: label for slot, (_, label) in menus["Talk,Survivor,Alive"].items()}
        self.assertEqual(labels, talk)
        self.assertEqual(menus["Talk,Survivor,Alive"]["East"], ("vocalize PlayerNegative", "Agh!"))
        self.assertEqual(menus["Move,Survivor,Alive"]["Center"], ("vocalize SmartLook", "Look"))
        for name in ("AlertL4D1", "AlertL4D2"):
            self.assertEqual(menus[f"{name},Survivor,Alive"]["Center"], ("vocalize PlayerDeath", "Scream"))
            self.assertEqual(menus[f"{name},Survivor,Alive"]["SouthEast"], ("vocalize PlayerLookOut", "Look out"))

    def test_voice_menus_never_write_to_chat(self) -> None:
        for name, slots in read_menus().items():
            if "Team," not in name:
                for command, _ in slots.values():
                    self.assertNotIn("say", command.split("vocalize")[0])
                    self.assertNotIn("say_team", command)

    def test_no_line_needs_the_addon_on_the_server(self) -> None:
        for name, slots in read_menus().items():
            for slot, (command, _) in slots.items():
                with self.subTest(menu=name, slot=slot):
                    self.assertNotIn("imt_", command.lower())

    def test_survivor_selection_opens_existing_menus(self) -> None:
        menus = read_menus()
        for name in ("Characters,Survivor,Alive", "Characters,Survivor,Dead", "Characters,Spectator"):
            for slot, (command, _) in menus[name].items():
                targets = re.findall(r"\+mouse_menu (\w+)", command)
                if slot != "Center":
                    self.assertEqual(len(targets), 7)
                for target in targets:
                    with self.subTest(menu=name, slot=slot, target=target):
                        self.assertIn(f"{target},Survivor,Alive", menus)

    def test_host_menus_follow_the_survivor_positions_and_open_when_dead(self) -> None:
        menus = read_menus()
        positions = {
            slot: label for slot, (_, label) in menus["Characters,Survivor,Alive"].items() if slot != "Center"
        }
        for name in HOST_MENUS:
            for state in ("Alive", "Dead"):
                with self.subTest(menu=name, state=state):
                    slots = menus[f"{name},Survivor,{state}"]
                    self.assertEqual(set(slots), SLOTS)
                    labels = {slot: label for slot, (_, label) in slots.items() if slot != "Center"}
                    self.assertEqual(labels, positions)

    def test_host_menus_run_the_right_command_for_each_survivor(self) -> None:
        menus = read_menus()
        commands = {
            "Revive": "scripted_user_func revive,{0}; scripted_user_func respawn,{0}; none",
            "Heal": "scripted_user_func health,{0},perm; scripted_user_func give,{0},health; none",
            "AddBot": "scripted_user_func survivor,{0}; none",
        }
        for name, command in commands.items():
            for slot, (actual, label) in menus[f"{name},Survivor,Alive"].items():
                if slot != "Center":
                    with self.subTest(menu=name, slot=slot):
                        self.assertEqual(actual, command.format(label.lower()))
        for name in ("Revive", "Heal"):
            self.assertEqual(menus[f"{name},Survivor,Alive"]["Center"][0], commands[name].format("all"))
        self.assertEqual(
            menus["AddBot,Survivor,Alive"]["Center"], ("scripted_user_func missing_bots; none", "Missing bots")
        )
        self.assertEqual(
            menus["KickBot,Survivor,Alive"]["Center"], ("scripted_user_func kick_bot,all; none", "Kick all bots")
        )

    def test_bot_script_answers_every_command_admin_system_does_not_have(self) -> None:
        script = (MOD_FOLDER / "scripts/vscripts/ry21_vocalizer/bots.nut").read_text(encoding="ascii")
        answered = set(re.findall(r'command == "(\w+)"', script))
        sent = {
            re.match(r"scripted_user_func (\w+)", command)[1]
            for name in ("AddBot", "KickBot")
            for command, _ in read_menus()[f"{name},Survivor,Alive"].values()
        }
        self.assertEqual(answered, sent - {"survivor"})

    def test_kicking_uses_the_command_that_only_takes_bots(self) -> None:
        for slot, (command, label) in read_menus()["KickBot,Survivor,Alive"].items():
            if slot != "Center":
                with self.subTest(slot=slot):
                    self.assertEqual(command, f"scripted_user_func kick_bot,{label.lower()}; none")

    def test_bot_script_knows_the_game_of_every_survivor_in_the_menu(self) -> None:
        script = (MOD_FOLDER / "scripts/vscripts/ry21_vocalizer/bots.nut").read_text(encoding="ascii")
        game_of = {name: int(game) for name, game in re.findall(r"^\t(\w+) = \{ game = (\d),", script, re.M)}
        menus = read_menus()
        games_in_f4_menu = {
            label.lower(): int(re.search(r"game_l4d(\d)", command)[1])
            for slot, (command, label) in menus["Characters,Survivor,Alive"].items()
            if slot != "Center"
        }
        self.assertEqual(game_of, games_in_f4_menu)
        numbers = re.findall(r"^\t\w+ = \{ game = (\d),.*number = (\d) \}$", script, re.M)
        self.assertEqual(sorted(numbers), [(game, number) for game in "12" for number in "0123"])

    def test_labels_are_short(self) -> None:
        for name in CHAT_MENUS:
            for menu in (name, f"{name}Team"):
                for _, label in read_menus()[f"{menu},Survivor,Alive"].values():
                    with self.subTest(menu=menu, label=label):
                        self.assertTrue(0 < len(label) <= LONGEST_LABEL)


if __name__ == "__main__":
    unittest.main()
