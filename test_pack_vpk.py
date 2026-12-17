import struct
import tempfile
import unittest
import zlib
from pathlib import Path

from pack_vpk import pack_vpk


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


def write_files(root: Path, contents: dict[str, bytes]) -> None:
    for path, content in contents.items():
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_bytes(content)


class PackTest(unittest.TestCase):
    def test_packed_files_read_back_unchanged(self) -> None:
        contents = {"addoninfo.txt": b"info", "scripts/a.txt": b"first", "scripts/b.lst": b"second"}
        with tempfile.TemporaryDirectory() as folder:
            write_files(Path(folder), contents)
            self.assertEqual(read_vpk(pack_vpk(Path(folder))), contents)

    def test_several_folders_become_one_package(self) -> None:
        shared = {"addoninfo.txt": b"info", "scripts/a.txt": b"first"}
        extra = {"missions/campaign1.txt": b"campaign", "scripts/b.txt": b"second"}
        with tempfile.TemporaryDirectory() as first, tempfile.TemporaryDirectory() as second:
            write_files(Path(first), shared)
            write_files(Path(second), extra)
            self.assertEqual(read_vpk(pack_vpk(Path(first), Path(second))), shared | extra)


if __name__ == "__main__":
    unittest.main()
