#!/usr/bin/env python3
"""Check the complete original SVG cartoon against the storyboard contract."""

import argparse
import hashlib
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

MOTIONS = {"bob", "float", "sway", "shake", "slide-left", "slide-right", "rise", "pulse", "blink", "none"}
CAMERAS = {"hold", "push-in", "pull-out", "pan-left", "pan-right", "tilt-up", "tilt-down"}
FRAMINGS = {"wide", "medium", "close-up", "extreme close-up"}
DISALLOWED = {"script", "image", "foreignObject", "iframe", "video", "audio", "animate", "animateTransform", "set"}
HEX_COLOR = re.compile(r"^#[A-Fa-f0-9]{6}$")


def validate(directory: Path, allow_draft: bool = False) -> tuple[list[str], list[str]]:
    issues: list[str] = []
    warnings: list[str] = []
    try:
        config = json.loads((directory / "project.json").read_text(encoding="utf-8"))
        shots = json.loads((directory / "shots.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        return [f"Missing/invalid project.json or shots.json: {e}"], warnings

    def problem(msg: str):
        issues.append(msg)

    total = config.get("duration_seconds")
    if total not in (10, 60):
        problem("duration_seconds must be 10 or 60")
    for key, expected in (("width", 1080), ("height", 1920), ("draw_fps", 12), ("release_fps", 30)):
        if config.get(key) != expected:
            problem(f"{key} must be {expected}")

    palette = config.get("palette", [])
    accents = config.get("accent_colors", [])
    if not isinstance(palette, list) or len(palette) != 8 or len(set(palette)) != 8 or any(not isinstance(v, str) or not HEX_COLOR.fullmatch(v) for v in palette):
        problem("palette must contain exactly 8 unique #RRGGBB values")
    if not isinstance(accents, list) or len(accents) != 2 or len(set(accents)) != 2 or any(v not in palette for v in accents):
        problem("accent_colors must contain exactly two unique palette colors")
    if "#F4C543" not in accents:
        problem("caption yellow #F4C543 must be an accent color")
    approvals = config.get("approved", {})
    for key in ("script", "design", "storyboard"):
        if not approvals.get(key, False) and not allow_draft:
            problem(f"approval missing: approved.{key} must be true after the user approves")
    if not isinstance(shots, list):
        return ["shots.json must contain a JSON array"], warnings
    low, high = (18, 22) if total == 60 else (3, 5)
    if not (low <= len(shots) <= high):
        problem(f"expected {low}-{high} shots for {total} seconds, got {len(shots)}")

    art_hashes: list[str] = []
    count_seconds = 0.0
    framing_changes = 0
    last_framing = None
    for idx, shot in enumerate(shots, 1):
        prefix = f"shot {idx}: "
        if not isinstance(shot, dict):
            problem(prefix + "not a JSON object")
            continue
        if shot.get("id") != idx:
            problem(prefix + "ids must be sequential, starting at 1")
        duration = shot.get("duration")
        if not isinstance(duration, (float, int)) or not 2 <= duration <= 4:
            problem(prefix + "duration must be between 2 and 4 seconds")
            duration = 0
        if abs(duration * 12 - round(duration * 12)) > 0.0001:
            problem(prefix + "duration must be a multiple of 1/12 seconds for exact frame boundaries")
        count_seconds += duration

        framing = shot.get("framing")
        if framing not in FRAMINGS:
            problem(prefix + f"unsupported framing: {framing}")
        if idx == 1 and framing not in {"close-up", "extreme close-up"}:
            problem(prefix + "must open with a close-up")
        if last_framing and framing != last_framing:
            framing_changes += 1
        last_framing = framing
        if shot.get("camera") not in CAMERAS:
            problem(prefix + f"unsupported camera move: {shot.get('camera')}")
        if (not shot.get("script_line") or "TODO" in shot.get("script_line", "")) and not allow_draft:
            problem(prefix + "replace TODO with approved script beat")
        if shot.get("placeholder") and not allow_draft:
            problem(prefix + "placeholder must be false and SVG must be original story art")

        motion = shot.get("motion", {})
        motion_type = motion.get("type") if isinstance(motion, dict) else None
        if motion_type not in MOTIONS:
            problem(prefix + "invalid motion type")
        amount = motion.get("amount", 0) if isinstance(motion, dict) else 0
        if not isinstance(amount, (int, float)) or not -250 <= amount <= 250:
            problem(prefix + "motion amount must be numeric between -250 and 250")
        cues = shot.get("caption_cues", [])
        if not isinstance(cues, list) or not cues:
            problem(prefix + "missing caption cues")
            cues = []
        last_at = -1.0
        for cue in cues:
            if not isinstance(cue, dict):
                problem(prefix + "invalid caption cue")
                continue
            at, caption = cue.get("at"), cue.get("text", "")
            if not isinstance(at, (int, float)) or not (0 <= at < duration) or at <= last_at:
                problem(prefix + "caption cue 'at' must ascend and fall within shot")
            else:
                last_at = at
            if not isinstance(caption, str) or not (2 <= len(caption.split()) <= 4):
                problem(prefix + "every caption cue must contain 2–4 words")

        relative_path = shot.get("scene_file", "")
        if not isinstance(relative_path, str) or not relative_path.endswith(".svg"):
            problem(prefix + "scene_file must name a local SVG")
            continue
        candidate = (directory / relative_path).resolve()
        if not candidate.is_relative_to(directory.resolve()):
            problem(prefix + "scene_file must stay inside this project")
            continue
        if not candidate.is_file():
            problem(prefix + f"missing SVG: {relative_path}")
            continue
        try:
            contents = candidate.read_text(encoding="utf-8")
            root = ET.fromstring(contents)
            art_hashes.append(hashlib.sha256(contents.encode("utf-8")).hexdigest())
            if "STORYBOARD PLACEHOLDER" in contents and not allow_draft:
                problem(prefix + "template placeholder SVG is not allowed in finished cartoon")
        except (OSError, ET.ParseError) as exc:
            problem(prefix + f"SVG parse error: {exc}")
            continue
        if root.tag.rsplit("}", 1)[-1] != "svg":
            problem(prefix + "scene root must be <svg>")
        if root.attrib.get("viewBox") != "0 0 1080 1920":
            problem(prefix + "SVG viewBox must be 0 0 1080 1920")
        ids = set()
        for el in root.iter():
            tag = el.tag.rsplit("}", 1)[-1]
            if tag in DISALLOWED:
                problem(prefix + f"disallowed SVG element: {tag}")
            ident = el.attrib.get("id")
            if ident:
                ids.add(ident)
            for attr, value in el.attrib.items():
                if attr.rsplit("}", 1)[-1] in {"href", "src"} and not value.startswith("#"):
                    problem(prefix + "external linked assets are prohibited")
                if re.search(r"(?:https?://|data:image|javascript:)", value, re.I):
                    problem(prefix + f"external/unsafe reference in attribute: {attr}")
        if motion_type != "none" and motion.get("element_id", "") not in ids:
            problem(prefix + f"motion.element_id={motion.get('element_id')!r} absent from SVG IDs")

    if total and abs(count_seconds - total) > 1e-5:
        problem(f"shot durations total {count_seconds:.3f}s but project duration is {total}s")
    if total == 60 and framing_changes < 4:
        warnings.append(f"Only {framing_changes} framing changes; target at least four")
    if art_hashes and len(set(art_hashes)) < math.ceil(0.7 * len(art_hashes)) and not allow_draft:
        problem("at least 70% of scenes must be distinct original SVG compositions")
    for filename in ("script.md", "design.md"):
        document = directory / filename
        if not document.exists():
            problem(f"{filename} is missing")
        elif "TODO" in document.read_text(encoding="utf-8") and not allow_draft:
            problem(f"{filename} still contains TODO placeholders")
    if not config.get("sources"):
        warnings.append("No historical research source links recorded in project.json")
    return issues, warnings


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--allow-draft", action="store_true", help="Developer diagnostics only; never use to approve final output")
    args = parser.parse_args()
    if not args.project.is_dir():
        parser.error(f"not a directory: {args.project}")
    issues, warnings = validate(args.project.resolve(), args.allow_draft)
    for msg in warnings:
        print("WARNING:", msg)
    for msg in issues:
        print("ERROR:", msg, file=sys.stderr)
    if issues:
        print(f"FAIL: {len(issues)} errors", file=sys.stderr)
        raise SystemExit(1)
    print("PASS: valid 1080x1920 SVG cartoon manifest")


if __name__ == "__main__":
    main()
