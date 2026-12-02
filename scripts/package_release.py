#!/usr/bin/env python3
"""Create a deterministic Claude-compatible ZIP: dist/skill.zip -> nanchuk-skill/."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

SKILL_NAME = "nanchuk-skill"
SKIP_DIRS = {".git", ".venv", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", "dist", ".idea"}
SKIP_NAMES = {".DS_Store", "Thumbs.db", ".coverage"}
REQUIRED = {"SKILL.md", "README.md", "USAGE.md", "LICENSE", "requirements.txt", "scripts/export_video.py", "assets/player.html"}


def pack(root: Path, output: Path) -> Path:
    root = root.resolve()
    if root.name != SKILL_NAME:
        raise ValueError(f"Repository directory must be named {SKILL_NAME}, not {root.name}")
    missing = sorted(relative for relative in REQUIRED if not (root / relative).is_file())
    if missing:
        raise ValueError(f"Missing required files: {', '.join(missing)}")
    skill_header = (root / "SKILL.md").read_text(encoding="utf-8")
    if not skill_header.startswith("---\nname: nanchuk-skill\n"):
        raise ValueError("SKILL.md frontmatter must begin with 'name: nanchuk-skill'")
    output = output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    files = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        relative = path.relative_to(root)
        if any(part in SKIP_DIRS for part in relative.parts) or path.name in SKIP_NAMES:
            continue
        if path.suffix in {".pyc", ".pyo", ".swp", ".tmp"}:
            continue
        if path == output:
            continue
        files.append((relative.as_posix(), path))
    with ZipFile(output, mode="w", compression=ZIP_DEFLATED, compresslevel=9) as zf:
        for rel, path in sorted(files):
            info = ZipInfo(f"{SKILL_NAME}/{rel}", date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = ((0o100755 if path.stat().st_mode & 0o111 else 0o100644) << 16)
            zf.writestr(info, path.read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=9)
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=None, help="Default: repository/dist/skill.zip")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    try:
        output = pack(root, args.output or root / "dist" / "skill.zip")
    except (ValueError, OSError) as exc:
        parser.exit(1, f"ERROR: {exc}\n")
    print(f"Created {output} ({output.stat().st_size} bytes)")
    print("ZIP layout: nanchuk-skill/SKILL.md + bundled assets and scripts")


if __name__ == "__main__":
    main()
