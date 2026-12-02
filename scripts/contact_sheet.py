#!/usr/bin/env python3
"""Create a numbered still-frame grid for every shot in the storyboard."""

import argparse
import io
import json
import math
from pathlib import Path

from build_preview import build_preview
from browser_utils import launch_chromium


def contact_sheet(directory: Path, allow_draft: bool = False) -> Path:
    from PIL import Image, ImageDraw, ImageFont
    from playwright.sync_api import sync_playwright

    directory = directory.resolve()
    preview = build_preview(directory, allow_draft)
    shots = json.loads((directory / "shots.json").read_text(encoding="utf-8"))
    thumbnail_w, thumbnail_h = 270, 480
    columns = 5 if len(shots) >= 15 else 2
    rows = math.ceil(len(shots) / columns)
    sheet = Image.new("RGB", (columns * thumbnail_w, rows * thumbnail_h), "#151821")
    try:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", 22)
    except OSError:
        font = ImageFont.load_default()

    with sync_playwright() as playwright:
        browser = launch_chromium(playwright)
        try:
            page = browser.new_page(viewport={"width": thumbnail_w, "height": thumbnail_h}, device_scale_factor=1)
            page.set_content(preview.read_text(encoding="utf-8"), wait_until="load")
            page.evaluate("window.setExportMode(0.25)")
            at = 0.0
            for idx, shot in enumerate(shots):
                page.evaluate("t => window.renderAt(t)", at + shot["duration"] * 0.50)
                shot_img = Image.open(io.BytesIO(page.screenshot(type="png"))).convert("RGB")
                if shot_img.size != (thumbnail_w, thumbnail_h):
                    raise ValueError(f"Unexpected screenshot dimensions: {shot_img.size}")
                draw = ImageDraw.Draw(shot_img)
                draw.rectangle((0, 0, 270, 39), fill="#151821")
                draw.text((10, 7), f"SHOT {idx+1:02d} • {shot['duration']:g}s", font=font, fill="#F4C543")
                x = (idx % columns) * thumbnail_w
                y = (idx // columns) * thumbnail_h
                sheet.paste(shot_img, (x, y))
                at += shot["duration"]
        finally:
            browser.close()
    output = directory / "storyboard.png"
    sheet.save(output, optimize=True)
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--allow-draft", action="store_true", help="Generate a DRAFT grid before storyboard approval")
    args = parser.parse_args()
    print(f"Wrote {contact_sheet(args.project, args.allow_draft)}")


if __name__ == "__main__":
    main()
