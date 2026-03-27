"""
InnerLight — v1_gpt_runpack zip packager

Run this from anywhere on the Windows machine:
    python make_runpack_zip.py

Produces:
    innerlight_v_next/distributions/portable/v1_gpt_runpack.zip
"""
import shutil
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR

RUNPACK_DIR = PROJECT_ROOT / "distributions" / "runpacks" / "v1_gpt_runpack"
PORTABLE_DIR = PROJECT_ROOT / "distributions" / "portable"
ZIP_BASE = PORTABLE_DIR / "v1_gpt_runpack"

def main():
    if not RUNPACK_DIR.exists():
        print(f"ERROR: runpack directory not found: {RUNPACK_DIR}")
        return 1

    PORTABLE_DIR.mkdir(parents=True, exist_ok=True)

    zip_path = shutil.make_archive(
        str(ZIP_BASE),
        "zip",
        root_dir=str(RUNPACK_DIR.parent),
        base_dir="v1_gpt_runpack",
    )

    print(f"zip created: {zip_path}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
