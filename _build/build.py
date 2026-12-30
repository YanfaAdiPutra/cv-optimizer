"""Package this folder into the shareable cv-toolkit.zip.

Run from anywhere:

    python _build/build.py

Only the kit itself is included: the top-level files, `.claude/` and `examples/`.
Company folders, the tracker CSV and the skip list are your own applications,
so they are never packaged even if you test inside this folder. Archive paths use forward
slashes so the zip extracts correctly on macOS and Linux as well as Windows.
"""

from __future__ import annotations

import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEST = ROOT / "_build" / "cv-toolkit.zip"
ARCHIVE_ROOT = "cv-toolkit"

# Directory names that never belong in the shared package.
EXCLUDED_DIRS = {"_build", "__pycache__", ".git", ".venv", "venv"}

# Files that are working artifacts rather than part of the kit.
EXCLUDED_SUFFIXES = {".pdf", ".pyc"}
EXCLUDED_NAMES = {
    "cv-data.json",
    "profile-data.json",
    ".DS_Store",
    "Job Applications.csv",
    "_skipped-postings.json",
}

# The only folders that are part of the kit. Anything else is a company folder.
INCLUDED_DIRS = {".claude", "examples", "tests"}


def is_included(path: Path) -> bool:
    """Decide whether a file belongs in the shared package.

    Args:
        path: Absolute path to a candidate file.

    Returns:
        True when the file should be added to the archive.
    """
    if not path.is_file():
        return False
    parts = path.relative_to(ROOT).parts
    if EXCLUDED_DIRS.intersection(parts):
        return False
    if len(parts) > 1 and parts[0] not in INCLUDED_DIRS:
        return False
    if path.suffix in EXCLUDED_SUFFIXES or path.name in EXCLUDED_NAMES:
        return False
    return True


def main() -> None:
    """Write the archive and print what went into it."""
    files = sorted(p for p in ROOT.rglob("*") if is_included(p))

    DEST.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(DEST, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            arcname = f"{ARCHIVE_ROOT}/{path.relative_to(ROOT).as_posix()}"
            archive.write(path, arcname=arcname)

    for path in files:
        print(f"  + {path.relative_to(ROOT).as_posix()}")
    print(f"\n{len(files)} files -> {DEST} ({DEST.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
