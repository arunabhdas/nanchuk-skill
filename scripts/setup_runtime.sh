#!/usr/bin/env bash
# Install the local Nanchuk renderer's Python dependencies and Playwright Chromium.
# This deliberately does not install system package managers or alter PATH globally.
set -euo pipefail

SKILL_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if ! command -v python3 >/dev/null 2>&1; then
  echo 'ERROR: Python 3 is required. Install Python 3.10+.' >&2
  exit 1
fi

if ! python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)'; then
  echo 'ERROR: Python 3.10 or newer is required.' >&2
  exit 1
fi

if ! command -v ffmpeg >/dev/null 2>&1 || ! command -v ffprobe >/dev/null 2>&1; then
  echo 'ERROR: FFmpeg and ffprobe are required.' >&2
  echo 'macOS: brew install ffmpeg' >&2
  echo 'Ubuntu/Debian: sudo apt-get install ffmpeg' >&2
  exit 1
fi

python3 -m venv "$SKILL_ROOT/.venv"
PYTHON="$SKILL_ROOT/.venv/bin/python"
"$PYTHON" -m pip install -r "$SKILL_ROOT/requirements.txt"
"$PYTHON" -m playwright install chromium

echo
echo "Nanchuk renderer ready: $PYTHON"
echo 'Open a fresh Claude Code session and invoke /nanchuk-skill.'
echo 'Linux users: if Chromium cannot launch, run:'
echo "  \"$PYTHON\" -m playwright install --with-deps chromium"
