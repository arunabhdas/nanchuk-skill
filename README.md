# Nanchuk Skill

**An open-source Claude skill for repeatable, original, hand-inked historical cartoons.**

Nanchuk Skill takes a historical event, legend, or story topic through a researched script, approved character designs, a timed storyboard, code-drawn SVG animation, a self-contained HTML preview, and a real vertical MP4. No stock footage, generated image files, or manual screen recording is required. Optional evidence-based sponsor research is available after production.

Designed for **Claude Code**. The skill follows the portable `SKILL.md` format, so people can also upload it to Claude's custom skills interface; automated local MP4 export requires a runtime with Python, Chromium, FFmpeg, and file-system access.

> Nanchuk is an independent project. Using this skill does not guarantee a particular artistic style, follower count, views, or sponsorship revenue. Claude creates and refines the original SVG illustrations in each project.

## What it does

| Stage | Deliverable | Approval required? |
| --- | --- | --- |
| 0. Story intake | Topic, length, voiceover preference, audience | Story direction |
| 1. Script | ~150 words for 60 sec, three titles, sources | Yes |
| 2. Visual design | Character front/side views, three backgrounds, eight-color palette | Yes |
| 3. Storyboard | 18-22 timed shots for 60 sec (3-5 for 10 sec) | Yes |
| 4. Video | Animated SVG + HTML preview + 1080x1920 H.264/AAC MP4 | Review output |
| 5. Sponsorship (optional) | Verified outreach prospects and pitch drafts | Only when requested |

- **Output:** 1080 x 1920 portrait, 12 individually drawn frames per second encoded as a 30 fps delivery video.
- **Original artwork:** SVG shapes authored by code; no external image files, copied cartoon characters, or stock art.
- **Reproducible:** keep the manifests, SVG source, scripts, preview, storyboard and MP4 for each project.


## Download

**[Download Nanchuk Skill — Latest Release](https://github.com/arunabhdas/nanchuk-skill/releases/latest/download/nanchuk-skill.zip)**

### Install in Claude Code

```bash
curl -fL -o skill.zip \
  https://github.com/arunabhdas/nanchuk-skill/releases/latest/download/nanchuk-skill.zip

mkdir -p ~/.claude/skills
unzip skill.zip -d ~/.claude/skills

bash ~/.claude/skills/nanchuk-skill/scripts/setup_runtime.sh
```

Restart Claude Code and run:

`/nanchuk-skill`


## Quick start: install for Claude Code (macOS or Linux)

**Requirements:** Claude Code, Git, Python 3.10+ (3.11+ recommended), FFmpeg (including ffprobe), and enough disk space for a Chromium download and rendered videos. macOS users can install prerequisites with `brew install python ffmpeg`. Ubuntu/Debian users can use `sudo apt-get install python3 python3-venv python3-pip ffmpeg git`.

After this repository is published, replace `YOUR_GITHUB_USERNAME` with the actual owner name:

```bash
mkdir -p "$HOME/.claude/skills"
git clone https://github.com/YOUR_GITHUB_USERNAME/nanchuk-skill.git \
  "$HOME/.claude/skills/nanchuk-skill"

bash "$HOME/.claude/skills/nanchuk-skill/scripts/setup_runtime.sh"
```

On Linux, if Playwright reports missing system libraries, run:

```bash
"$HOME/.claude/skills/nanchuk-skill/.venv/bin/python" -m playwright install --with-deps chromium
```

Open a **new Claude Code session** outside the installed skill folder:

```bash
mkdir -p "$HOME/nanchuk-projects"
cd "$HOME/nanchuk-projects"
claude
```

Enter this **at Claude's prompt**, not in your terminal shell:

```text
/nanchuk-skill Make a 60-second original cartoon about the Great Molasses Flood of 1919. Captions only. Niche: quirky history YouTube Shorts.
```

Claude verifies the historical details and shows you the script before creating final visuals. It pauses for your approval at each required gate. To see command availability, type `/` in Claude Code and search for `nanchuk-skill`.

For expanded examples, options, manual export commands, troubleshooting, and update instructions, see **[USAGE.md](USAGE.md)**.

## Install in a specific Claude Code project

Instead of a personal install, place the repository in your project's `.claude/skills/nanchuk-skill/` directory (for example by using `git submodule add`), run its `scripts/setup_runtime.sh`, and restart Claude Code in that project. This makes the skill available only where that directory is in scope.

## Install in Claude (web / desktop skill uploader)

1. Download `skill.zip` from this repository's GitHub Releases (once the maintainer has published a release), or create it locally with `python3 scripts/package_release.py`.
2. In Claude, open **Customize > Skills**, choose the add/create skill flow, and upload `skill.zip`.
3. Enable it and use a prompt such as "Use nanchuk-skill to storyboard the Great Molasses Flood as a 60-second historical cartoon."

The ZIP contains a single top-level `nanchuk-skill/` folder with its `SKILL.md` and all required resources. Skills in Claude require code execution to be available/enabled. **The planning, script, and storyboard instructions are portable; full video rendering depends on whether that Claude execution environment supports FFmpeg and Playwright. For reliable MP4 exporting, use Claude Code locally.**

## Repository structure

```text
nanchuk-skill/
├── SKILL.md                  # Reusable workflow and approval gates
├── README.md                 # Project overview, installation and publication
├── USAGE.md                  # Detailed prompts and operating guide
├── LICENSE                   # MIT license
├── CONTRIBUTING.md           # Open-source contribution guidance
├── agents/openai.yaml        # Optional skill display metadata
├── references/production-spec.md
├── requirements.txt          # Python runtime dependencies
├── assets/player.html        # Standalone HTML playback template
├── scripts/
│   ├── setup_runtime.sh      # Install Python + browser runtime
│   ├── new_project.py        # Make an isolated project scaffold
│   ├── validate_project.py   # Detect unfinished/invalid animations
│   ├── build_preview.py      # Generate standalone HTML
│   ├── contact_sheet.py      # Generate storyboard thumbnails
│   ├── export_video.py       # Generate H.264/AAC MP4
│   └── package_release.py    # Build a Claude-compatible skill.zip
├── tests/                    # Dependency-free smoke tests
└── .github/workflows/ci.yml # Test, package and publish releases
```

## Publish this repository on GitHub (maintainers)

These commands are for the **maintainer**, not for ordinary installers. Download and extract the GitHub-ready repository archive, then run inside the extracted `nanchuk-skill/` directory:

```bash
cd nanchuk-skill
git init -b main
git add .
git commit -m "Initial public release of nanchuk-skill"

# Requires the GitHub CLI (gh) and an authenticated GitHub account.
# Install gh first, if needed: brew install gh (macOS), or follow cli.github.com.
gh auth login
gh repo create nanchuk-skill --public --source=. --remote=origin --push
```

Alternatively, create an empty public repository named `nanchuk-skill` on github.com (without an auto-generated README), then:

```bash
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/nanchuk-skill.git
git push -u origin main
```

**Release a portable skill ZIP** after running tests:

```bash
python3 -m unittest discover -s tests -v
python3 scripts/package_release.py
git tag v0.1.0
git push origin v0.1.0
```

The included GitHub Actions release workflow publishes `dist/skill.zip` to a GitHub Release when a `v*` tag is pushed. The repository must allow GitHub Actions write access to repository contents. If automated releases are disabled, use the GitHub Releases web UI to attach the ZIP or run `gh release create v0.1.0 dist/skill.zip --title "nanchuk-skill v0.1.0" --notes "Initial public release"`.

The public GitHub URL will only work **after** you publish your repository. Replace the placeholder in example commands with its real GitHub owner; do not claim the release exists before creating it. The MIT license is included; adjust the copyright attribution to the actual owner before publication if necessary.

## Updating

```bash
git -C "$HOME/.claude/skills/nanchuk-skill" pull --ff-only
bash "$HOME/.claude/skills/nanchuk-skill/scripts/setup_runtime.sh"
```

Restart Claude Code so it can see changes to the installed skill. See [USAGE.md](USAGE.md) for how to migrate from the previous `history-cartoon` name without deleting old work.

## Support, license and security

File problems and suggestions in the repository's GitHub Issues tab after publication. Contributions are described in [CONTRIBUTING.md](CONTRIBUTING.md). Licensed under the [MIT License](LICENSE).

This skill can run local Python scripts, a headless browser, and FFmpeg. Review third-party skills and their scripts before installing them, particularly when running them on your own machine. No platform API key, cloud rendering service, or third-party marketing package is required by this repository.
