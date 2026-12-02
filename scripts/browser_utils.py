"""Shared Playwright launch helper. Uses local Chromium if CHROME_EXECUTABLE is set."""

import os


def launch_chromium(playwright):
    executable = os.environ.get("CHROME_EXECUTABLE")
    opts = {"headless": True, "args": ["--disable-gpu-sandbox", "--no-sandbox"]}
    if executable:
        opts["executable_path"] = executable
    try:
        return playwright.chromium.launch(**opts)
    except Exception as exc:
        raise RuntimeError(
            "Chromium could not launch. Run: python -m playwright install chromium, "
            "or set CHROME_EXECUTABLE to your local Chrome/Chromium binary.\n" + str(exc)
        ) from exc
