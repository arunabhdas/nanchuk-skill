# Contributing to Nanchuk Skill

Thank you for considering a contribution. Open an issue or submit a pull request after the public GitHub repository is published.

## Development

1. Fork and clone the repository.
2. Run `python3 -m unittest discover -s tests -v` (requires no browser or network).
3. Run `python3 scripts/package_release.py` and inspect `dist/skill.zip`.
4. For renderer changes, install FFmpeg, Python dependencies and Playwright Chromium via `bash scripts/setup_runtime.sh`; test a 3-second export on a project whose original SVGs and approvals are complete.
5. Update `README.md`, `USAGE.md` and `references/production-spec.md` when behavior or file formats change.

## Guidelines

- Preserve the `/nanchuk-skill` entry point and `name: nanchuk-skill` in `SKILL.md`.
- Never bypass script/design/storyboard approval gates for final export.
- Keep source SVGs original and self-contained: no hotlinked assets, existing show characters, or stock images.
- Do not fabricate historical citations, sponsor claims, engagement numbers or earnings.
- Keep standalone project files outside the installed skill repository.
- Do not commit API keys, credentials, private transcripts, created videos, `.venv` or generated project output.
- Document script flags and add regression tests for meaningful changes.

## Licensing

By contributing, you agree to license your contribution under the repository's MIT License. The copyright holder line may be updated by the repository owner before its initial public release.
