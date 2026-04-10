import zipfile
from pathlib import Path

EXCLUDE_DIRS = {"__pycache__", ".git", ".vs"}
EXCLUDE_SUFFIXES = {".pyc", ".pyo"}

ROOT = Path(__file__).resolve().parent
OUTPUT_ZIP = ROOT / "cybersecurity-platform.zip"

if OUTPUT_ZIP.exists():
    OUTPUT_ZIP.unlink()

with zipfile.ZipFile(OUTPUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED) as zipf:
    for path in ROOT.rglob("*"):
        if path.is_dir():
            continue
        if any(part in EXCLUDE_DIRS for part in path.parts):
            continue
        if path.suffix in EXCLUDE_SUFFIXES:
            continue
        if path.name == OUTPUT_ZIP.name:
            continue

        arcname = path.relative_to(ROOT)
        zipf.write(path, arcname)
        print(f"Added {arcname}")

print(f"Created ZIP: {OUTPUT_ZIP}")