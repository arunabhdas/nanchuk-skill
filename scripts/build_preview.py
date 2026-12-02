#!/usr/bin/env python3
"""Build a single, portable, self-contained HTML player from original SVG shots."""

import argparse
import json
from pathlib import Path

from validate_project import validate

TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "player.html"


def build_preview(project_dir: Path, allow_draft: bool = False) -> Path:
    project_dir = project_dir.resolve()
    issues, _ = validate(project_dir, allow_draft)
    if issues:
        raise ValueError("Project cannot build: " + "; ".join(issues[:8]))
    project = json.loads((project_dir / "project.json").read_text(encoding="utf-8"))
    shots = json.loads((project_dir / "shots.json").read_text(encoding="utf-8"))
    for shot in shots:
        shot["svg"] = (project_dir / shot["scene_file"]).read_text(encoding="utf-8")
    # Prevent an author-supplied SVG string from terminating the JSON script tag.
    payload = json.dumps({"project": project, "shots": shots}, separators=(",", ":"), ensure_ascii=False)
    payload = payload.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    page = TEMPLATE.read_text(encoding="utf-8").replace("__MOVIE_DATA__", payload)
    output = project_dir / "preview.html"
    output.write_text(page, encoding="utf-8")
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--allow-draft", action="store_true", help="Preview unfinished storyboard for approval only")
    args = parser.parse_args()
    try:
        result = build_preview(args.project, args.allow_draft)
    except (ValueError, OSError) as exc:
        parser.exit(1, f"ERROR: {exc}\n")
    print(f"Wrote {result}")
    print("Open in your browser to play the code-drawn cartoon.")


if __name__ == "__main__":
    main()
