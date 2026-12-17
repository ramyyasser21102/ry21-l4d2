import sys
from pathlib import Path

PROJECT_FOLDER = Path(__file__).parent
sys.path.append(str(PROJECT_FOLDER.parent))

from pack_vpk import pack_vpk

MOD_FOLDER = PROJECT_FOLDER / "mod"
CAMPAIGN_FOLDERS = {version: PROJECT_FOLDER / version for version in ("campaign_melee", "all_melee")}


def build_package(version: str) -> bytes:
    return pack_vpk(MOD_FOLDER, CAMPAIGN_FOLDERS[version])


if __name__ == "__main__":
    for version in CAMPAIGN_FOLDERS:
        output_file = PROJECT_FOLDER / f"ry21_drop_fists_{version}.vpk"
        output_file.write_bytes(build_package(version))
        print(f"Built {output_file}")
