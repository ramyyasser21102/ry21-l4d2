import struct
import zlib
from collections import defaultdict
from pathlib import Path

PROJECT_FOLDER = Path(__file__).parent
MOD_FOLDER = PROJECT_FOLDER / "mod"
OUTPUT_FILE = PROJECT_FOLDER / "ry21_vocalizer.vpk"

VPK_SIGNATURE = 0x55AA1234
VPK_VERSION = 1
STORED_IN_SAME_FILE = 0x7FFF
ENTRY_END = 0xFFFF


def to_vpk_string(text: str) -> bytes:
    return text.encode("ascii") + b"\0"


def pack_vpk(folder: Path) -> bytes:
    files_by_location: dict[str, dict[str, list[Path]]] = defaultdict(lambda: defaultdict(list))
    for path in sorted(p for p in folder.rglob("*") if p.is_file()):
        parent = path.parent.relative_to(folder).as_posix()
        files_by_location[path.suffix[1:]]["" if parent == "." else parent].append(path)

    tree = b""
    contents = b""
    for extension, folders in files_by_location.items():
        tree += to_vpk_string(extension)
        for parent, paths in folders.items():
            tree += to_vpk_string(parent or " ")
            for path in paths:
                content = path.read_bytes()
                tree += to_vpk_string(path.stem)
                tree += struct.pack(
                    "<IHHIIH", zlib.crc32(content), 0, STORED_IN_SAME_FILE, len(contents), len(content), ENTRY_END
                )
                contents += content
            tree += b"\0"
        tree += b"\0"
    tree += b"\0"
    return struct.pack("<III", VPK_SIGNATURE, VPK_VERSION, len(tree)) + tree + contents


if __name__ == "__main__":
    OUTPUT_FILE.write_bytes(pack_vpk(MOD_FOLDER))
    print(f"Built {OUTPUT_FILE}")
