import struct
import zlib
from collections import defaultdict
from pathlib import Path

VPK_SIGNATURE = 0x55AA1234
VPK_VERSION = 1
STORED_IN_SAME_FILE = 0x7FFF
ENTRY_END = 0xFFFF


def to_vpk_string(text: str) -> bytes:
    return text.encode("ascii") + b"\0"


def pack_vpk(*folders: Path) -> bytes:
    files_by_location: dict[str, dict[str, list[Path]]] = defaultdict(lambda: defaultdict(list))
    files = {path.relative_to(folder): path for folder in folders for path in folder.rglob("*") if path.is_file()}
    for location, path in sorted(files.items()):
        parent = location.parent.as_posix()
        files_by_location[path.suffix[1:]]["" if parent == "." else parent].append(path)

    tree = b""
    contents = b""
    for extension, parents in files_by_location.items():
        tree += to_vpk_string(extension)
        for parent, paths in parents.items():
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
