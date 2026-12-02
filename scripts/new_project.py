#!/usr/bin/env python3
"""Scaffold a per-story SVG cartoon with deliberately unapproved placeholder scenes."""

import argparse
import datetime
import json
import re
from pathlib import Path

PALETTE = ["#161A23", "#FBF0D0", "#314B65", "#65849A", "#C98E60", "#BE6E57", "#F4C543", "#F36B5B"]


def make_placeholder(number: int, title: str) -> str:
    # All primitives are literal inline SVG; no raster asset or external reference.
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">
  <defs>
    <filter id="grain" x="0" y="0" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.4" numOctaves="2" seed="{number}" stitchTiles="stitch" result="n"/>
      <feColorMatrix in="n" type="saturate" values="0" result="gray"/>
      <feComponentTransfer in="gray"><feFuncA type="linear" slope="0.10"/></feComponentTransfer>
    </filter>
  </defs>
  <rect width="1080" height="1920" fill="#314B65"/>
  <circle cx="810" cy="300" r="240" fill="#F4C543" opacity="0.8"/>
  <path d="M0 1320 Q270 1140 540 1340 T1080 1310 L1080 1920 L0 1920Z" fill="#161A23"/>
  <g id="actor">
    <path d="M420 890 Q315 630 550 540 Q810 625 670 915 L690 1260 Q550 1340 410 1250Z" stroke="#161A23" stroke-width="32" stroke-linejoin="round" fill="#C98E60"/>
    <path d="M445 800 L510 745 L505 835Z M645 800 L570 745 L575 835Z" fill="#161A23"/>
    <path d="M490 930 Q540 1000 610 930" fill="none" stroke="#161A23" stroke-width="20" stroke-linecap="round"/>
    <path d="M370 1110 Q520 1190 700 1110" fill="none" stroke="#FBF0D0" stroke-width="22"/>
  </g>
  <text x="540" y="1450" text-anchor="middle" fill="#FBF0D0" font-size="86" font-weight="900" font-family="sans-serif">STORYBOARD PLACEHOLDER</text>
  <text x="540" y="1540" text-anchor="middle" fill="#F4C543" font-size="58" font-weight="700" font-family="sans-serif">SHOT {number:02d}</text>
  <rect width="1080" height="1920" filter="url(#grain)" opacity="0.12"/>
</svg>
'''


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slug", required=True, help="Lowercase kebab-case story identifier")
    parser.add_argument("--title", required=True)
    parser.add_argument("--out-dir", default="~/nanchuk-projects", help="Parent folder for all stories")
    parser.add_argument("--seconds", type=int, choices=[10, 60], default=60)
    args = parser.parse_args()

    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", args.slug):
        parser.error("--slug must use lowercase kebab-case, e.g. molasses-flood-1919")

    base = Path(args.out_dir).expanduser().resolve()
    dest = base / args.slug
    if dest.exists():
        parser.error(f"refusing to overwrite existing story directory: {dest}")
    (dest / "shots").mkdir(parents=True)

    count = 20 if args.seconds == 60 else 4
    duration = args.seconds / count
    project = {
        "title": args.title,
        "slug": args.slug,
        "niche": "history storytelling",
        "duration_seconds": args.seconds,
        "width": 1080,
        "height": 1920,
        "draw_fps": 12,
        "release_fps": 30,
        "palette": PALETTE,
        "accent_colors": ["#F4C543", "#F36B5B"],
        "approved": {"script": False, "design": False, "storyboard": False},
        "sources": [],
    }
    (dest / "project.json").write_text(json.dumps(project, indent=2) + "\n", encoding="utf-8")
    (dest / "script.md").write_text(
        f"# {args.title}\n\n## Three title options\n1. TODO\n2. TODO\n3. TODO\n\n## Script\nTODO: research and draft the {args.seconds}s narrative.\n\n## Verified sources\nTODO: URLs and access dates.\n\n## Dramatizations\nNone documented yet.\n",
        encoding="utf-8",
    )
    (dest / "design.md").write_text(
        f"# {args.title}: cast and locations\n\n## Character front / side views\nTODO: draw original views for every character.\n\n## Three background concepts\nTODO.\n\n## Locked palette\n" + ", ".join(PALETTE) + "\n\nBright accents: #F4C543 and #F36B5B\n",
        encoding="utf-8",
    )

    shots = []
    for index in range(1, count + 1):
        scene = f"shots/{index:02d}.svg"
        (dest / scene).write_text(make_placeholder(index, args.title), encoding="utf-8")
        shots.append({
            "id": index,
            "duration": duration,
            "scene_file": scene,
            "script_line": "TODO: replace with a specific script beat",
            "framing": "close-up" if index == 1 else ["medium", "wide", "close-up", "extreme close-up"][(index - 2) % 4],
            "camera": ["push-in", "pan-left", "hold", "pan-right"][(index - 1) % 4],
            "motion": {"element_id": "actor", "type": "bob", "amount": 12},
            "caption_cues": [
                {"at": 0.15, "text": "DRAFT FRAME ONLY"},
                {"at": round(duration / 2, 3), "text": "REPLACE THIS SHOT"},
            ],
            "placeholder": True,
        })
    (dest / "shots.json").write_text(json.dumps(shots, indent=2) + "\n", encoding="utf-8")
    print(f"Scaffolded {count} draft shots at {dest}")
    print("Next: research -> approve script -> approve design -> approve storyboard -> replace ALL placeholders.")
    print("Placeholder content cannot pass finished-project validation.")


if __name__ == "__main__":
    main()
