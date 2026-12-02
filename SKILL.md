---
name: nanchuk-skill
description: Create original history cartoons with SVG art, approved scripts and storyboards, HTML previews, MP4 export, and optional sponsor research. Use for /nanchuk-skill or historical shorts.
---

# Nanchuk Skill — original cartoon production director

Turn a historical event, legend or topic into an **original 1080×1920 vertical cartoon** built entirely from code-drawn SVG. Default runtime: **60 seconds**. Allow a 10-second test cut. Draw motion at **12 unique frames per second** and export a broadly compatible 30 fps MP4 (each drawn frame repeated). Never copy art from an existing show/channel, use stock images, AI image generation, image URLs, `<image>` tags, or existing character IP. Historical people who are no longer living may be depicted. Do not depict living real people.

**Read** [references/production-spec.md](references/production-spec.md) before planning art or scenes. This file defines the asset contract and acceptance tests. Scripts are beside this SKILL.md; resolve paths relative to this skill's folder, not the working directory. The project's output directory is separate from the skill installation.

## Stage 0 — intake (no drawing)

Ask these **four questions together** in the first reply, filling in any answers already supplied as `/nanchuk-skill` arguments and asking only for what is missing:
1. Story: exact event/legend, or a topic? For only a topic, propose **five** one-line story pitches, each with a twist, then allow selection.
2. Runtime: **60 seconds** (default) or **10-second test**?
3. Captions-only or a user-recorded voiceover based on the script?
4. Which page and niche is it for (e.g. history comedy, science history, mysteries)?

Do not draw or initialize a project until story direction is chosen. If the user supplies all four, proceed without redundant questions. Once the story is chosen, create its project scaffold **once, before Stage 1**, using the command below; the project directory stores all drafts, approvals and final outputs. Never reinitialize an existing story directory.

```bash
python3 /ABSOLUTE/PATH/TO/nanchuk-skill/scripts/new_project.py --slug your-story-slug --title "Your Story" --seconds 60 --out-dir "$HOME/nanchuk-projects"
```

Use `--seconds 10` for a short test. The scaffold provides placeholder files only and cannot pass final validation. Resolve the Python executable according to the Runtime note in Stage 4.

## Stage 1 — historical script (approval gate 1)

Use available web research to check names, dates and places **against credible sources**. Never invent citations, sponsor examples, or historical facts. Separate legend/dramatization from documented fact. Write ~**150 spoken words** for a 60-second story (or ~25 for 10 seconds), using short active sentences and concrete actions:
- First line: present-tense close-up in the strangest moment (never an establishing wide shot).
- Then who we follow, what they want, what goes wrong, and the twist.
- Close on a short memorable line, not a generic moral.
- Offer **three titles**, each under eight words.

Save `script.md` with story text, titles, sources including URLs and access date, and clearly labeled fictionalizations. **Stop for explicit approval** before any character drawing. Do not report an unverified event as fact.

## Stage 2 — art direction (approval gate 2)

Write `design.md` showing every character in **front and side views** using code-drawn SVG; include **three distinct backgrounds** and a locked **eight-color HEX palette** with exactly **two bright accents**. Style: black ink outlines with varied widths, flat opaque fills, expressive angular faces, strong readable silhouettes, long shadows, subtle SVG procedural noise, big shapes readable on a phone. Design a fresh cast for each story. Show a design sheet (`design-sheet.html` or SVG) that the user can inspect. **Stop for approval** before shots.

## Stage 3 — storyboard (approval gate 3)

Create **18–22 shots** for a 60-second story, each **2–4 seconds**, adding up exactly to the runtime. For 10 seconds, use 3–5 shots. List for every shot: shot number, associated script line, framing (wide/medium/close-up/extreme close-up), camera move (push-in/pull-out/pan-left/pan-right/hold), and exactly one primary moving element. **Shot 1 must be a close-up or extreme close-up.** Generate one distinct still for every shot in a numbered grid via `scripts/contact_sheet.py PROJECT_DIR --allow-draft` (storyboard review is intentionally pre-approval). **Stop for approval** before production.

Update the existing project's scaffolded `shots.json` (20 placeholders for a 60-second story, four for a 10-second test) and create the numbered storyboard. **Replace every placeholder SVG and shot field** with approved artwork and storyboard before final export. Keep all work in the project folder, never in the installed skill. Do not call a placeholder video finished.

## Stage 4 — animation and export

Create original SVGs at `shots/01.svg` ... with an outer `<svg width="1080" height="1920" viewBox="0 0 1080 1920">` and motion-target element IDs. Update `shots.json` and `project.json` to match [production-spec.md](references/production-spec.md). Provide **2–4 word captions per cue**, bold yellow `#F4C543` with black outline in the lower third. Every cut plays a quiet, code-synthesized drum tap. The bundled preview builds **one standalone HTML file** containing only generated code and embedded SVG, scales to fit screen, and has a Play button that hides controls, counts down three seconds, plays once and holds its last frame.

```bash
python3 /ABSOLUTE/PATH/TO/nanchuk-skill/scripts/validate_project.py PROJECT_DIR
python3 /ABSOLUTE/PATH/TO/nanchuk-skill/scripts/build_preview.py PROJECT_DIR
python3 /ABSOLUTE/PATH/TO/nanchuk-skill/scripts/contact_sheet.py PROJECT_DIR
python3 /ABSOLUTE/PATH/TO/nanchuk-skill/scripts/export_video.py PROJECT_DIR
```

For voiceover, append `--voiceover /path/to/user-recorded-voice.wav` to `export_video.py`; that user recording is the only externally supplied audio. By default, MP4 includes generated percussion at every cut and captions. Export: `video.mp4` at 1080×1920 H.264/AAC with a 30 fps delivery stream and 12 fps hand-drawn motion. Keep `preview.html`, `storyboard.png`, `script.md`, `design.md`, `shots.json`, SVGs, and `video.mp4` as editable/reproducible source/output.

**Runtime**: use `SKILL_DIR/.venv/bin/python` if it exists, otherwise `python3` after verifying `playwright` and `Pillow` are installed. **Quality check**: run validator, open `preview.html`, inspect `storyboard.png` for character consistency and shot variety, export a 3-second sample with `--max-seconds 3`, then export full runtime. Confirm file exists and `ffprobe` reports 1080×1920, H.264, expected length and audio. Fix failures before marking finished. Export requires `ffmpeg`, Python 3 and the installed dependencies in `requirements.txt`.

## Stage 5 — sponsor prospecting (only after video approval)

If the user wants monetization, research **up to ten verified** brands sponsoring related education/history creators on Instagram, TikTok or YouTube Shorts. Each claimed sponsorship must link to a genuine example; if verification is unavailable, give fewer leads and explain. For each verified lead, draft four lines: prior campaign, the page's **actual** performance numbers (placeholders until known), proposed **$500 asking price** for a 60-second brand integration, offer to send a ten-second bespoke sample. Do not fabricate 8M views, deals, contacts or sponsorship results. The social-post claim from the source carousel is marketing, not evidence of typical earnings. Do not send pitches or post content without user approval.

## Completion

Report the story title, approval status, project path, preview path, contact-sheet path, MP4 path (if exported), verified sources, factual caveats and any outstanding TODOs. Never represent a still-image slide deck as full character animation. If tools, permissions, or network are unavailable, explain exactly which stage is blocked and preserve editable project files.
