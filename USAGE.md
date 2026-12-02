# Nanchuk Skill - Usage Guide

This guide is for people running **`/nanchuk-skill` in Claude Code**. For installation, public GitHub publishing, and Claude web upload instructions, see [README.md](README.md). Nanchuk is an approval-gated workflow: Claude performs the creative work, and you approve the script, art direction, and storyboard before a final video is produced.

## Contents

1. [First run](#1-first-run)
2. [Prompt examples](#2-prompt-examples)
3. [Production stages](#3-production-stages)
4. [Project files](#4-project-files)
5. [Build and render manually](#5-build-and-render-manually)
6. [Voiceovers and captions](#6-voiceovers-and-captions)
7. [Sponsor research](#7-sponsor-research)
8. [Repeatability, updates, and migration](#8-repeatability-updates-and-migration)
9. [Troubleshooting](#9-troubleshooting)

## 1. First run

Verify that Claude Code and FFmpeg are installed:

```bash
claude --version
python3 --version
ffmpeg -version
ffprobe -version
```

For a personal installation, `~/.claude/skills/nanchuk-skill/` must contain `SKILL.md`, `assets/`, `references/`, and `scripts/`. Run `bash ~/.claude/skills/nanchuk-skill/scripts/setup_runtime.sh` once after installing and again if requirements change.

Work **outside** the skill directory so generated stories are not mixed into the downloaded Git repository:

```bash
mkdir -p "$HOME/nanchuk-projects"
cd "$HOME/nanchuk-projects"
claude
```

At the **Claude Code prompt** (not the shell), type:

```text
/nanchuk-skill Make a 60-second history-comedy cartoon about the Great Molasses Flood (Boston, 1919). Captions only. For my quirky history Shorts page.
```

If the skill doesn't appear, start a new Claude Code session and check that `~/.claude/skills/nanchuk-skill/SKILL.md` exists with `name: nanchuk-skill` in its YAML header. If your skill is stored in a project's `.claude/skills` instead, start Claude in that project.

## 2. Prompt examples

### Full 60-second historical short

```text
/nanchuk-skill Tell the story of the 1919 Great Molasses Flood in Boston.
60 seconds. Captions only. Niche: surprising true history. Verify claims
with credible sources; dramatic inventions must be identified as such.
```

### Quick 10-second test animation

```text
/nanchuk-skill Create a 10-second test cartoon about a fictional medieval
messenger who discovers the castle gate is painted onto a wall.
Captions only. Niche: comedy/history-inspired fiction. Keep it clearly fictional.
```

### Ask Claude to pitch ideas

```text
/nanchuk-skill Niche: weird inventions of the past. Propose five possible
stories, each with a one-line twist. Default 60 seconds, captions only.
```

### Voiceover version

```text
/nanchuk-skill Create a 60-second cartoon about the 1859 Carrington Event.
I will record a voiceover from the approved script. Niche: science history.
```

For a historical claim, Claude should search credible sources and include accessible source links in `script.md`. If browsing is unavailable, it must say so and refrain from inventing verification. Fictional stories should be marked as fiction rather than sourced as real history.

## 3. Production stages

| Stage | You provide | Claude creates | Approval |
| --- | --- | --- | --- |
| Intake | Event/topic, 10 or 60 sec, captions or voiceover, niche | Five pitches if you provided only a topic | Select story |
| Script | Direction and optional factual constraints | Researched script, three titles, source list | Reply `Approve script` |
| Look | Feedback on art style and readability | SVG front/side views, three backgrounds, eight HEX colors | Reply `Approve design` |
| Shots | Feedback on framing and pacing | 18-22 shots (or 3-5 for a test), timed shot manifest, storyboard PNG | Reply `Approve storyboard` |
| Animation | Optional voice recording | Original SVG animation, HTML preview, test MP4 and full MP4 | Review playback |
| Sponsorship | Your page's real metrics, if you want sponsorship | Verified brand leads and pitch drafts | Request explicitly |

Approvals are *manual* and must come from you. Claude records them in `project.json` under `approved.script`, `approved.design`, and `approved.storyboard` after you approve; the validator requires those fields to be true for final export. Say exactly what needs revision before approving; it should not jump to the next stage on its own.

The animation is generated from **vector SVG**, not a slide show. Each planned shot identifies an SVG file, a camera move, one primary animated element, and captions. The default preview plays with a three-second countdown; the final export is created by the included Python/Chromium/FFmpeg pipeline.

The storyboard is a *draft* artifact while you are deciding whether to approve. The contact-sheet builder accepts `--allow-draft` only for this review stage. Do not use draft mode to bypass final validation.

## 4. Project files

A typical story lives in `~/nanchuk-projects/molasses-flood-1919/`:

```text
molasses-flood-1919/
  project.json          # Runtime, palette, approvals, and sources
  script.md             # Titles, narrative, sources, dramatizations
  design.md             # Character/setting guidelines
  design-sheet.html     # Character & color art board (when authored)
  shots.json            # All shot timings, camera moves, captions
  shots/
    01.svg              # Original editable SVG for shot 1
    02.svg
    ...
  storyboard.png        # Numbered contact sheet
  preview.html          # Self-contained local preview
  video.mp4             # Final video (after validation/render)
```

The full project stays separate from the installed skill; it can be backed up or committed independently. The `project.json` example and exact `shots.json` field contract are documented in [references/production-spec.md](references/production-spec.md).

## 5. Build and render manually

Claude normally runs these tools for you. To run them yourself, set paths:

```bash
SKILL="$HOME/.claude/skills/nanchuk-skill"
PROJECT="$HOME/nanchuk-projects/molasses-flood-1919"
PYTHON="$SKILL/.venv/bin/python"
```

**Create a new project scaffold** only if Claude hasn't already initialized one:

```bash
"$PYTHON" "$SKILL/scripts/new_project.py" \
  --slug molasses-flood-1919 \
  --title "The Great Molasses Flood" \
  --seconds 60 \
  --out-dir "$HOME/nanchuk-projects"
```

The skill should create the scaffold immediately after story selection and before drafting the script; do **not** rerun this command if the folder already exists. The scaffold is **not finished art**. It intentionally creates marked placeholder scenes that must be replaced before final export. It refuses to overwrite an existing story directory. For a short test, set `--seconds 10`.

**During storyboard review only**, produce a draft contact sheet:

```bash
"$PYTHON" "$SKILL/scripts/contact_sheet.py" "$PROJECT" --allow-draft
```

**After script, design, and storyboard approvals, and after replacing all placeholders**, run:

```bash
"$PYTHON" "$SKILL/scripts/validate_project.py" "$PROJECT"
"$PYTHON" "$SKILL/scripts/build_preview.py" "$PROJECT"
"$PYTHON" "$SKILL/scripts/contact_sheet.py" "$PROJECT"
"$PYTHON" "$SKILL/scripts/export_video.py" "$PROJECT" --max-seconds 3
"$PYTHON" "$SKILL/scripts/export_video.py" "$PROJECT"
```

Use `--max-seconds 3` for a fast visual QA sample before rendering the entire 60 seconds. This requires enough memory and disk space for vector screenshots and H.264 encoding. The code uses 12 rendered animation frames per second, duplicated during encoding to 30 fps, so motion has an intentional hand-drawn cadence.

**Preview** `preview.html` by opening it in your browser; verify scene pacing, character consistency, legible captions, composition, correct ordering, and no clipping. `storyboard.png` shows one numbered still per shot. Do not claim that a placeholder passes final quality checks.

**Validate the MP4**:

```bash
ffprobe -v error -show_entries \
  stream=codec_type,codec_name,width,height,r_frame_rate \
  -of json "$PROJECT/video.mp4"
```

The output should include H.264 video at 1080x1920 and AAC audio. For a complete verification, compare the video duration with 60 or 10 seconds as appropriate.

## 6. Voiceovers and captions

Nanchuk uses 2-4 word caption cues and a high-contrast golden yellow (`#F4C543`) with a dark outline in the lower third. A short synthesized, code-generated percussion cue is placed at scene cuts; this does not rely on external sound files.

If you choose voiceover mode, record the narration from the approved script and export with:

```bash
"$PYTHON" "$SKILL/scripts/export_video.py" "$PROJECT" \
  --voiceover "/absolute/path/to/voiceover.wav"
```

The pipeline mixes the recorded audio with the quiet cut percussion. Use a file type FFmpeg can read. Check your recording's length and levels; a recording longer than the configured runtime will be trimmed to the video length.

## 7. Sponsor research

**Only after completing the cartoon**, ask:

```text
Use nanchuk-skill's sponsor research step for this video. Find up to ten
verifiable relevant sponsors. Include links to genuine sponsored examples,
and draft pitches. My page has [actual followers], [actual median views],
and [actual engagement]. If you can't verify a campaign, don't claim it.
```

The `$500` mentioned in the source workflow is a **hypothetical asking price**, not confirmed market pricing or a guaranteed return. The skill must never invent campaign examples, sponsorship rates, contacts, followers, or earnings. It does not post content or contact brands without approval.

## 8. Repeatability, updates, and migration

Every new cartoon is a **new project folder**, with separate research, artwork, approvals, and export. Use a unique slug each time (for example `carrington-event-1859`). Claude should not overwrite an existing project unless you authorize it. You can start a fresh Claude session for each production; your source artifacts persist in the project folder.

To **update an installation cloned from GitHub**:

```bash
git -C "$HOME/.claude/skills/nanchuk-skill" pull --ff-only
bash "$HOME/.claude/skills/nanchuk-skill/scripts/setup_runtime.sh"
```

Then restart Claude Code. If you installed from a release ZIP rather than Git, replace the installed folder with a newer release and reinstall runtime requirements. Always review updates before running third-party code.

**Migrating from `history-cartoon`:** the old skill, if installed, is independent. Install `nanchuk-skill` alongside it and invoke `/nanchuk-skill`. Your old story folders remain usable; point the manual tools at their existing paths. After confirming the replacement works, you may archive the previous `~/.claude/skills/history-cartoon` directory, but do not delete projects or sources.

## 9. Troubleshooting

**`/nanchuk-skill` is not recognized.** Check `~/.claude/skills/nanchuk-skill/SKILL.md` (or your project's `.claude/skills/nanchuk-skill/SKILL.md`); restart Claude Code; type `/` to inspect commands; run `/doctor` if necessary.

**`ffmpeg` or `ffprobe` is missing.** macOS: `brew install ffmpeg`. Ubuntu/Debian: `sudo apt-get install ffmpeg`. Confirm both executables are on `PATH`.

**`playwright` is missing / Chromium cannot launch.** Re-run `bash .../scripts/setup_runtime.sh`. On Linux, install browser dependencies with `python -m playwright install --with-deps chromium` using the skill venv interpreter. You can alternatively set `CHROME_EXECUTABLE` to a compatible locally installed Chrome/Chromium binary.

**Video export says `approval missing` / `placeholder`.** This is intentional. Approve the script, design and storyboard, update `project.json`, and replace all example SVGs and TODO content. Final export must not use `--allow-draft`.

**Storyboard looks repetitive.** Ask Claude to redesign specific shots with new compositions and distinct SVG silhouettes before approving. The validator checks basic uniqueness, but visual quality still needs human review.

**Fonts or captions look clipped.** Inspect the HTML preview on a phone-sized viewport; keep all captions inside the safe lower-third region and update SVG scale before export.

**You are using Claude on the web, not Claude Code.** You may upload the skill ZIP and use its writing/storyboard guidance when skill execution is enabled. Running the included MP4 toolchain depends on the remote execution environment. If you cannot access FFmpeg and Chromium there, export using Claude Code on a machine that has those tools installed.
