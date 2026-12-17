import re
import struct
import unittest

from build import CAMPAIGN_FOLDERS, build_package
from test_pack_vpk import read_vpk
from tools.make_missions import GAME_FOLDER, read_game_files

CAMPAIGNS = {f"missions/campaign{number}.txt" for number in range(1, 15)}
MELEE_LIST = re.compile(rb'("meleeweapons"\s+")([^"]*)"')
OFFICIAL_MELEE = {
    "baseball_bat",
    "cricket_bat",
    "crowbar",
    "electric_guitar",
    "fireaxe",
    "frying_pan",
    "golfclub",
    "katana",
    "knife",
    "machete",
    "pitchfork",
    "shovel",
    "tonfa",
}
TEXTURE_ENTRY_LENGTH = 64
ICON_WIDTH = 256
ICON_HEIGHT = 128
OFFICIAL_ICON_COLOUR = (246, 250, 246)
SURVIVOR_ANIMATIONS = ("biker", "coach", "gambler", "mechanic", "namvet", "producer", "teenangst")
EXPECTED_FILES = CAMPAIGNS | {
    "addoninfo.txt",
    "materials/vgui/hud/icon_fists.vmt",
    "materials/vgui/hud/icon_fists.vtf",
    "materials/weapons/fists/fists.vtf",
    "materials/weapons/fists/glove.vmt",
    "materials/weapons/fists/mat1.vmt",
    "materials/weapons/fists/mat2.vmt",
    "materials/weapons/fists/mat3.vmt",
    "materials/weapons/fists/skin.vmt",
    "materials/weapons/fists/sleeve.vmt",
    "models/weapons/melee/v_fists_backup.dx90.vtx",
    "models/weapons/melee/v_fists_backup.mdl",
    "models/weapons/melee/v_fists_backup.vvd",
    "models/weapons/melee/w_fists_backup.dx90.vtx",
    "models/weapons/melee/w_fists_backup.mdl",
    "models/weapons/melee/w_fists_backup.phy",
    "models/weapons/melee/w_fists_backup.vvd",
    "scripts/melee/fists_backup.txt",
    "scripts/melee/melee_manifest.txt",
    "scripts/vscripts/director_base_addon.nut",
    "scripts/vscripts/ry21_drop_fists/damage.nut",
    "scripts/vscripts/ry21_drop_fists/drop.nut",
    "scripts/vscripts/ry21_drop_fists/fists.nut",
    "scripts/vscripts/ry21_drop_fists/settings.nut",
    "scripts/vscripts/ry21_drop_fists/start.nut",
    "scripts/vscripts/scriptedmode_addon.nut",
}
SCRIPTS_FROM_THE_GAME = {"scripts/vscripts/sm_stages.nut"}
DEFAULT_SETTINGS = {
    "common_damage": 18,
    "special_damage_percent": 25,
    "charger_damage_percent": 10,
    "witch_damage_percent": 15,
    "tank_damage_percent": 3,
    "common_stagger": 1,
    "special_stagger": 1,
    "charger_stagger": 1,
    "witch_stagger": 1,
    "tank_stagger": 0,
    "push_strength": 0,
    "log": 0,
}


def melee_weapons(campaign: bytes) -> list[str]:
    lists = MELEE_LIST.findall(campaign)
    assert len(lists) == 1
    return lists[0][1].decode("ascii").split(";")


def without_melee_list(campaign: bytes) -> list[bytes]:
    return MELEE_LIST.sub(rb'\1"', campaign).splitlines()


def possible_material_paths(model: bytes) -> dict[str, set[str]]:
    def text_at(position: int) -> str:
        return model[position : model.index(b"\0", position)].decode("ascii").replace("\\", "/")

    texture_count, textures, folder_count, folders = struct.unpack("<4i", model[204:220])
    texture_starts = range(textures, textures + TEXTURE_ENTRY_LENGTH * texture_count, TEXTURE_ENTRY_LENGTH)
    names = [text_at(start + struct.unpack("<i", model[start : start + 4])[0]) for start in texture_starts]
    path_positions = struct.unpack(f"<{folder_count}i", model[folders : folders + 4 * folder_count])
    paths = [text_at(position) for position in path_positions]
    return {name: {f"materials/{path}{name}.vmt".lower() for path in paths} for name in names}


class PackageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.packages = {version: read_vpk(build_package(version)) for version in CAMPAIGN_FOLDERS}
        cls.game = read_game_files(GAME_FOLDER)

    def test_both_versions_hold_exactly_the_expected_files(self) -> None:
        self.assertEqual(set(self.packages), {"campaign_melee", "all_melee"})
        for version, package in self.packages.items():
            with self.subTest(version=version):
                self.assertEqual(set(package), EXPECTED_FILES)

    def test_versions_differ_only_in_campaign_files(self) -> None:
        campaign, every = self.packages["campaign_melee"], self.packages["all_melee"]
        self.assertEqual({path for path in campaign if campaign[path] != every[path]}, CAMPAIGNS)

    def test_campaign_files_change_only_the_melee_list(self) -> None:
        for version, package in self.packages.items():
            for path in CAMPAIGNS:
                with self.subTest(version=version, path=path):
                    self.assertEqual(without_melee_list(package[path]), without_melee_list(self.game[path]))

    def test_campaign_version_adds_fists_to_the_usual_weapons(self) -> None:
        for path in CAMPAIGNS:
            with self.subTest(path=path):
                usual = melee_weapons(self.game[path])
                self.assertEqual(melee_weapons(self.packages["campaign_melee"][path]), [*usual, "fists_backup"])

    def test_all_melee_version_has_every_official_weapon_and_fists(self) -> None:
        for path in CAMPAIGNS:
            with self.subTest(path=path):
                weapons = melee_weapons(self.packages["all_melee"][path])
                self.assertEqual(len(weapons), 14)
                self.assertEqual(set(weapons), OFFICIAL_MELEE | {"fists_backup"})

    def test_manifest_is_the_official_one_plus_fists(self) -> None:
        manifest = "scripts/melee/melee_manifest.txt"
        listed = re.compile(rb'scripts/melee/(\w+)\.txt')
        official = listed.findall(self.game[manifest])
        self.assertEqual(listed.findall(self.packages["all_melee"][manifest]), [*official, b"fists_backup"])

    def test_every_material_of_the_fists_is_in_the_package(self) -> None:
        package = self.packages["all_melee"]
        for path in [path for path in package if path.endswith(".mdl")]:
            materials = possible_material_paths(package[path])
            self.assertTrue(materials)
            for name, locations in materials.items():
                with self.subTest(model=path, material=name):
                    self.assertTrue(locations & set(package))
        for path in [path for path in package if path.endswith(".vmt")]:
            for texture in re.findall(rb'"\$basetexture"\s+"([^"]+)"', package[path]):
                with self.subTest(material=path):
                    self.assertIn(f"materials/{texture.decode('ascii')}.vtf".replace("\\", "/").lower(), set(package))

    def test_every_survivor_can_play_each_hit_and_shove(self) -> None:
        fists = self.packages["all_melee"]["scripts/melee/fists_backup.txt"]
        attacks = re.search(rb'"primaryattacks".*?"strongattacks"', fists, re.S)[0]
        shoves = re.search(rb'"secondaryattacks".*', fists, re.S)[0]
        animations = re.findall(rb'"player_activity(?:_idle)?"\s+"(\w+)"', attacks + shoves)
        self.assertEqual(len(animations), 6)
        for survivor in SURVIVOR_ANIMATIONS:
            model = self.game[f"models/survivors/anim_{survivor}.mdl"]
            for animation in animations:
                with self.subTest(survivor=survivor, animation=animation):
                    self.assertTrue(animation + b"\0" in model)

    def test_hud_icon_looks_like_the_official_ones(self) -> None:
        package = self.packages["all_melee"]
        self.assertIn(b'"file"\t"vgui/hud/icon_fists"', package["scripts/melee/fists_backup.txt"])
        icon = package["materials/vgui/hud/icon_fists.vtf"]
        self.assertEqual(struct.unpack_from("<2H", icon, 16), (ICON_WIDTH, ICON_HEIGHT))
        pixels = list(struct.iter_unpack("4B", icon[-ICON_WIDTH * ICON_HEIGHT * 4 :]))
        visible = [index for index, pixel in enumerate(pixels) if pixel[3] > 40]
        columns = [index % ICON_WIDTH for index in visible]
        rows = [index // ICON_WIDTH for index in visible]
        self.assertEqual({pixels[index][:3] for index in visible}, {OFFICIAL_ICON_COLOUR})
        self.assertGreater((max(columns) - min(columns)) / ICON_WIDTH, 0.8)
        self.assertTrue(0.6 < (max(rows) - min(rows)) / ICON_HEIGHT < 0.9)
        self.assertTrue(0.2 < len(visible) / len(pixels) < 0.6)

    def scripts(self) -> dict[str, str]:
        package = self.packages["all_melee"]
        return {path: package[path].decode("ascii") for path in package if path.endswith(".nut")}

    def test_settings_file_starts_with_the_agreed_values(self) -> None:
        settings = self.scripts()["scripts/vscripts/ry21_drop_fists/settings.nut"]
        written = re.findall(r'"(\w+) = (\d+)', settings)
        self.assertEqual({name: int(value) for name, value in written}, DEFAULT_SETTINGS)

    def test_scripts_read_only_settings_that_exist(self) -> None:
        for path, script in self.scripts().items():
            for name in re.findall(r"settings\.(\w+)", script):
                with self.subTest(script=path, setting=name):
                    self.assertIn(name, DEFAULT_SETTINGS)

    def test_every_included_script_is_in_the_package(self) -> None:
        for path, script in self.scripts().items():
            for included in re.findall(r'IncludeScript\("([^"]+)"', script):
                with self.subTest(script=path, included=included):
                    available = set(self.packages["all_melee"]) | SCRIPTS_FROM_THE_GAME
                    self.assertIn(f"scripts/vscripts/{included}.nut", available)

    def test_scripts_only_use_names_they_define(self) -> None:
        everything = "\n".join(self.scripts().values())
        defined = set(re.findall(r"::Ry21DropFists\.(\w+)\s*(?:<-|=[^=])", everything))
        defined |= set(re.findall(r"^\t+(\w+) = ", everything, re.M))
        self.assertLessEqual(set(re.findall(r"::Ry21DropFists\.(\w+)", everything)), defined)

    def test_brackets_in_scripts_are_balanced(self) -> None:
        for path, script in self.scripts().items():
            code = re.sub(r'"(?:\\.|[^"\\])*"', "", script)
            for opening, closing in ("()", "[]", "{}"):
                with self.subTest(script=path, bracket=opening):
                    self.assertEqual(code.count(opening), code.count(closing))

    def test_addon_info_names_the_mod_and_credits_every_author(self) -> None:
        info = self.packages["all_melee"]["addoninfo.txt"].decode("ascii")
        for text in ("RY21's Drop & Fists", "Geebanger0", "4xelm16", "Deadlock", "machien_gun_joe148"):
            with self.subTest(text=text):
                self.assertIn(text, info)


if __name__ == "__main__":
    unittest.main()
