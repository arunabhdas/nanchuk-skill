# Nanchuk Skill — project contract and quality standard

## 1. Canonical file tree

```
$HOME/nanchuk-projects/<slug>/
  project.json               Runtime, palette, approval markers, provenance
  script.md                  Researched narrative, titles, source URLs
  design.md                  Character sheets + 3 locations + palette
  design-sheet.html          Optional single-file SVG design board
  shots.json                 Timed shot and caption manifest
  shots/01.svg ... 20.svg    Original draw-it-in-code art per shot
  preview.html               Self-contained animation/playback experience
  storyboard.png             1 still per shot, numbered grid
  video.mp4                  Rendered social video
```

Do not overwrite an existing slug; use a new slug or explicitly request permission to modify.

## 2. project.json

```json
{
  "title": "The Strange Historical Incident",
  "slug": "strange-historical-incident",
  "niche": "history comedy",
  "duration_seconds": 60,
  "width": 1080,
  "height": 1920,
  "draw_fps": 12,
  "release_fps": 30,
  "palette": ["#161A23", "#FBF0D0", "#314B65", "#65849A", "#C98E60", "#BE6E57", "#F4C543", "#F36B5B"],
  "accent_colors": ["#F4C543", "#F36B5B"],
  "approved": {"script": false, "design": false, "storyboard": false},
  "sources": [{"title": "Source title", "url": "https://...", "accessed": "YYYY-MM-DD"}]
}
```

Eight colors total, two bright accents. Prefer palette across every scene; extra black/white only where technically necessary. Caption yellow uses `#F4C543` and is also an accent.

## 3. shots.json

An array of objects, sequential `id`s beginning at 1. Example single shot:

```json
{
  "id": 1,
  "duration": 3.0,
  "scene_file": "shots/01.svg",
  "script_line": "A judge watches the impossible happen.",
  "framing": "extreme close-up",
  "camera": "push-in",
  "motion": {"element_id": "actor", "type": "bob", "amount": 12},
  "caption_cues": [
    {"at": 0.15, "text": "THE JUDGE STARES"},
    {"at": 1.6, "text": "IN TOTAL SHOCK"}
  ],
  "placeholder": false
}
```

`caption_cues[].at` is seconds **relative to this shot**, from 0 through `duration`, and should advance every ~1–1.8 seconds. Each cue contains 2–4 words. One motion target per shot. Allowed motion types: `bob`, `float`, `sway`, `shake`, `slide-left`, `slide-right`, `rise`, `pulse`, `blink`, `none`; `amount` is pixels for translation or degrees for rotation (usually 6–35). Motion should be legible without becoming distracting. `element_id` must exist as an SVG `id` and reference a layer that can transform coherently (e.g. `<g id="actor">`).

Camera moves: `hold`, `push-in`, `pull-out`, `pan-left`, `pan-right`, `tilt-up`, `tilt-down`. Apply one only. Camera offsets should be modest to avoid clipping important figures. SVG viewbox must be `0 0 1080 1920`. First shot must be `close-up` or `extreme close-up`.

## 4. Story rhythm and layout

- 60 seconds → 18–22 shots, total exactly 60 seconds; 10 seconds → 3–5 shots, exactly 10 seconds.
- Show an immediate surprising close-up; avoid a wide establishing shot at the start.
- At least four framing changes over the whole film; reserve one visual surprise for the twist.
- Each shot must have visual subject-specific art; do not just recolor the same generic face 20 times.
- Consistency matters: silhouettes, costumes, eyes, accent hues, and repeated props must match across shots.
- Captions in lower third, max 4 words/cue, high contrast, safe inset from screen edges and bottom UI bars. Keep important scene content visible behind captions.
- Author SVG filters (`feTurbulence`/`feDisplacementMap`) and varied width strokes for an inky feel. Avoid raster filters or external resources, embedded scripts, animation scripts, foreignObject and data-URI images.

## 5. Required approvals and evidence

1. Script: three titles, 150-word script for 60 sec, factual source URLs. Get yes.
2. Design: full front/side cast, 3 backgrounds, exactly 8 palette colors, 2 accents. Get yes.
3. Storyboard: numbered grid, 18–22 timed unique compositions, shots 2–4 seconds. Get yes.
4. Export: valid `preview.html`, validator passing, 3 sec test MP4, full MP4 + confirmed ffprobe dimensions and streams.
5. Sponsorship: only after user wants it; genuine sponsor links, metrics not fabricated.

## 6. Install / runtime commands

Mac (one time):

```
brew install python ffmpeg
cd ~/.claude/skills/nanchuk-skill
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install chromium
```

`python3` can point to the activated `.venv` interpreter. Invoke the skill from Claude Code using `/nanchuk-skill ...`. If the runtime environment lacks tools, Claude should guide installation or perform it only with the user's permission.

Generate contact sheet and render via the provided scripts, not by manual screen capture. If the Playwright Chromium install is unavailable, use a local Chrome or Chromium executable by setting `CHROME_EXECUTABLE` to its path; the scripts support that override.

## 7. Sponsor research integrity

Only count a sponsorship when a **specific** identifiable branded post or declared campaign can be linked. Brand ads on their own account don't necessarily establish sponsorship of a third-party history creator. Keep publication time or date when available, brand, platform, example URL, fit, and actual engagement numbers if disclosed. A flat $500 is a **pitch anchor**, not an income promise or market rate.
