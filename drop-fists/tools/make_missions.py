import re
import struct
import sys
from pathlib import Path

PROJECT_FOLDER = Path(__file__).parent.parent
GAME_FOLDER = Path("C:/Program Files (x86)/Steam/steamapps/common/Left 4 Dead 2")
FISTS = "fists_backup"
NEEDED_FILE = re.compile(r"missions/campaign\d+\.txt|scripts/melee/melee_manifest\.txt|models/survivors/anim_\w+\.mdl")
MELEE_LIST = re.compile(rb'("meleeweapons"\s+")([^"]*)"')
HEADER_LENGTHS = {1: 12, 2: 28}
STORED_IN_SAME_FILE = 0x7FFF


def read_game_files(game_folder: Path) -> dict[str, bytes]:
    index_file = game_folder / "update" / "pak01_dir.vpk"
    index = index_file.read_bytes()
    _, version, tree_length = struct.unpack("<III", index[:12])
    position = HEADER_LENGTHS[version]
    contents_start = position + tree_length
    files = {}

    def next_string() -> str:
        nonlocal position
        end = index.index(b"\0", position)
        text = index[position:end].decode("latin1")
        position = end + 1
        return text

    while extension := next_string():
        while folder := next_string():
            while name := next_string():
                _, preload, archive, offset, length, _ = struct.unpack("<IHHIIH", index[position : position + 18])
                position += 18 + preload
                path = f"{folder}/{name}.{extension}"
                if not NEEDED_FILE.fullmatch(path):
                    continue
                start = index[position - preload : position]
                if archive == STORED_IN_SAME_FILE:
                    files[path] = start + index[contents_start + offset : contents_start + offset + length]
                    continue
                with index_file.with_name(f"pak01_{archive:03d}.vpk").open("rb") as contents:
                    contents.seek(offset)
                    files[path] = start + contents.read(length)
    return files


def with_melee_weapons(campaign: bytes, weapons: list[str]) -> bytes:
    changed, count = MELEE_LIST.subn(lambda match: match[1] + ";".join(weapons).encode("ascii") + b'"', campaign)
    if count != 1:
        raise ValueError(f"Expected one melee list, found {count}")
    return changed


def make_missions(game_folder: Path) -> None:
    game_files = read_game_files(game_folder)
    manifest = game_files["scripts/melee/melee_manifest.txt"].decode("ascii")
    official_weapons = re.findall(r"scripts/melee/(\w+)\.txt", manifest)
    for path, campaign in game_files.items():
        if not path.startswith("missions/"):
            continue
        usual_weapons = MELEE_LIST.search(campaign)[2].decode("ascii").split(";")
        for version, weapons in {"campaign_melee": usual_weapons, "all_melee": official_weapons}.items():
            output_file = PROJECT_FOLDER / version / path
            output_file.parent.mkdir(parents=True, exist_ok=True)
            output_file.write_bytes(with_melee_weapons(campaign, [*weapons, FISTS]))


if __name__ == "__main__":
    make_missions(Path(sys.argv[1]) if len(sys.argv) > 1 else GAME_FOLDER)
