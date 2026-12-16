import re
import struct
import tempfile
import unittest
import zlib
from pathlib import Path

from build import MOD_FOLDER, pack_vpk

CHAT_MENUS = ("Move", "TalkL4D2", "TalkL4D1", "Alert", "Enemies", "UtilityL4D2", "UtilityL4D1", "SOS")
LONGEST_LABEL = 16
LONGEST_TACTICAL_LABEL = 10
SLOTS = {"Center", "North", "NorthEast", "East", "SouthEast", "South", "SouthWest", "West", "NorthWest"}


def read_vpk(vpk: bytes) -> dict[str, bytes]:
    signature, version, tree_length = struct.unpack("<III", vpk[:12])
    assert (signature, version) == (0x55AA1234, 1)
    position = 12
    files = {}

    def next_string() -> str:
        nonlocal position
        end = vpk.index(b"\0", position)
        text = vpk[position:end].decode("ascii")
        position = end + 1
        return text

    while extension := next_string():
        while folder := next_string():
            while name := next_string():
                crc, preload, archive, offset, length, terminator = struct.unpack("<IHHIIH", vpk[position : position + 18])
                position += 18
                start = 12 + tree_length + offset
                content = vpk[start : start + length]
                assert (preload, archive, terminator, crc) == (0, 0x7FFF, 0xFFFF, zlib.crc32(content))
                files[f"{folder}/{name}.{extension}".removeprefix(" /")] = content
    assert position == 12 + tree_length
    return files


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
    def test_packed_files_read_back_unchanged(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "scripts").mkdir()
            contents = {"addoninfo.txt": b"info", "scripts/a.txt": b"first", "scripts/b.lst": b"second"}
            for path, content in contents.items():
                (root / path).write_bytes(content)
            self.assertEqual(read_vpk(pack_vpk(root)), contents)

    def test_mod_contains_only_menus(self) -> None:
        self.assertEqual(
            set(read_vpk(pack_vpk(MOD_FOLDER))),
            {"addoninfo.txt", "scripts/radialmenu.txt", "scripts/kb_act.lst"},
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
        self.assertEqual(menus["TalkL4D1,Survivor,Alive"]["NorthWest"], ("vocalize PlayerAreaClear", "Clear"))
        self.assertEqual(menus["TalkL4D2,Survivor,Alive"]["NorthWest"], ("vocalize PlayerAnswerLostCall", "Here"))

    def test_chosen_positions(self) -> None:
        menus = read_menus()
        talk = {
            "Center": "Ready?",
            "North": "Laugh",
            "NorthEast": "Nice",
            "East": "Welcome",
            "SouthEast": "Yes",
            "South": "Sorry",
            "SouthWest": "No",
            "West": "Thanks",
        }
        for name in ("TalkL4D1", "TalkL4D2"):
            labels = {slot: label for slot, (_, label) in menus[f"{name},Survivor,Alive"].items()}
            self.assertEqual(labels, labels | talk)
        self.assertEqual(menus["Move,Survivor,Alive"]["Center"], ("vocalize SmartLook", "Look"))
        self.assertEqual(menus["Alert,Survivor,Alive"]["Center"], ("vocalize PlayerDeath", "Scream"))
        self.assertEqual(menus["Alert,Survivor,Alive"]["SouthEast"], ("vocalize PlayerLookOut", "Look out"))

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

    def test_labels_are_short(self) -> None:
        for name in CHAT_MENUS:
            for menu in (name, f"{name}Team"):
                for _, label in read_menus()[f"{menu},Survivor,Alive"].values():
                    with self.subTest(menu=menu, label=label):
                        self.assertTrue(0 < len(label) <= LONGEST_LABEL)


if __name__ == "__main__":
    unittest.main()
