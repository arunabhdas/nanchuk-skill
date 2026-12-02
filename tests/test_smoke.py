"""Dependency-free tests for the public skill and bundled scripts."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


class PublicSkillTests(unittest.TestCase):
    def test_skill_frontmatter_and_docs(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(skill.startswith("---\nname: nanchuk-skill\n"))
        self.assertIn("/nanchuk-skill", skill)
        self.assertIn("$HOME/nanchuk-projects/<slug>/", (ROOT / "references/production-spec.md").read_text(encoding="utf-8"))
        self.assertIn("Nanchuk Skill", (ROOT / "assets/player.html").read_text(encoding="utf-8"))
        for filename in ("README.md", "USAGE.md", "LICENSE", "references/production-spec.md"):
            with self.subTest(filename=filename):
                self.assertTrue((ROOT / filename).is_file())

    def test_60_and_10_second_scaffolds(self):
        for duration, expected_count in ((60, 20), (10, 4)):
            with self.subTest(duration=duration), tempfile.TemporaryDirectory() as temp:
                command = [sys.executable, str(ROOT / "scripts/new_project.py"),
                           "--slug", "smoke-test", "--title", "Smoke Test",
                           "--seconds", str(duration), "--out-dir", temp]
                result = subprocess.run(command, check=True, capture_output=True, text=True)
                self.assertIn("Scaffolded", result.stdout)
                project = Path(temp) / "smoke-test"
                config = json.loads((project / "project.json").read_text(encoding="utf-8"))
                shots = json.loads((project / "shots.json").read_text(encoding="utf-8"))
                self.assertEqual(config["duration_seconds"], duration)
                self.assertEqual(len(shots), expected_count)
                self.assertEqual(sum(s["duration"] for s in shots), duration)
                validator = [sys.executable, str(ROOT / "scripts/validate_project.py"), str(project)]
                draft = subprocess.run(validator + ["--allow-draft"], capture_output=True, text=True)
                self.assertEqual(draft.returncode, 0, draft.stdout + draft.stderr)
                final = subprocess.run(validator, capture_output=True, text=True)
                self.assertNotEqual(final.returncode, 0, "Unapproved placeholders must not pass validation")

    def test_release_archive_layout(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "skill.zip"
            subprocess.run([sys.executable, str(ROOT / "scripts/package_release.py"), "--output", str(output)], check=True)
            with ZipFile(output) as archive:
                members = archive.namelist()
                self.assertEqual(archive.testzip(), None)
                self.assertIn("nanchuk-skill/SKILL.md", members)
                self.assertIn("nanchuk-skill/README.md", members)
                self.assertIn("nanchuk-skill/USAGE.md", members)
                self.assertIn("nanchuk-skill/scripts/export_video.py", members)
                self.assertFalse(any("/.venv/" in m or "/dist/" in m or "/__pycache__/" in m for m in members))


if __name__ == "__main__":
    unittest.main()
