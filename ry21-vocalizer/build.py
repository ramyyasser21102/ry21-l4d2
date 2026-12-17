import sys
from pathlib import Path

PROJECT_FOLDER = Path(__file__).parent
sys.path.append(str(PROJECT_FOLDER.parent))

from pack_vpk import pack_vpk

MOD_FOLDER = PROJECT_FOLDER / "mod"
OUTPUT_FILE = PROJECT_FOLDER / "ry21_vocalizer.vpk"


if __name__ == "__main__":
    OUTPUT_FILE.write_bytes(pack_vpk(MOD_FOLDER))
    print(f"Built {OUTPUT_FILE}")
