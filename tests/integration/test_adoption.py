import sys
import tempfile
import unittest
from pathlib import Path

from claude_harness.install import install
from claude_harness.instructions import discover
from claude_harness.milestones import validate
from claude_harness.state import revalidate, status, transition
from claude_harness.verification import verify
from claude_harness.workspace import read, save


class Project(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.r = Path(tmp.name)

    def test_python_tooling_guidance(self):
        for profile in ("minimal", "standard", "advanced"):
            with self.subTest(profile=profile):
                root = self.r / profile
                root.mkdir()
                install(root, profile, True)
                guidance = (root / "CLAUDE.md").read_text()
                self.assertIn("uv add", guidance)
                self.assertIn("uv run", guidance)
                self.assertFalse((root / "pyproject.toml").exists())
                self.assertFalse((root / "uv.lock").exists())

    def test_agents_md_import(self):
        (self.r / "AGENTS.md").write_text("Shared rules for every agent.")
        install(self.r, apply=True)
        self.assertIn("\n@AGENTS.md\n", (self.r / "CLAUDE.md").read_text())
        self.assertIn("AGENTS.md", discover(self.r))
        self.assertEqual(
            (self.r / "AGENTS.md").read_text(), "Shared rules for every agent."
        )

    def test_settings_profiles(self):
        import json

        for profile in ("standard", "advanced"):
            root = self.r / profile
            root.mkdir()
            install(root, profile, True)
            settings = json.loads((root / ".claude/settings.json").read_text())
            self.assertIn("Read(./.env)", settings["permissions"]["deny"])
            self.assertEqual(
                "SessionStart" in settings.get("hooks", {}), profile == "advanced"
            )

    def test_install(self):
        r = self.r
        (r / "CLAUDE.md").write_text("custom")
        self.assertIn("CLAUDE.md", install(r)["preserved"])
        self.assertFalse((r / "docs").exists())
        install(r, "minimal", True)
        self.assertFalse(install(r, apply=True)["changes"])
        install(r, "standard", True)
        self.assertTrue((r / ".claude/skills/verification/SKILL.md").exists())
        self.assertTrue((r / ".claude/agents/independent-reviewer.md").exists())
        install(r, apply=True, rollback=True)
        self.assertEqual((r / "CLAUDE.md").read_text(), "custom")
        (r / "docs/SPEC.md").write_text("edited")
        self.assertIn("docs/SPEC.md", install(r, apply=True)["preserved"])
        with self.assertRaises(ValueError):
            install(r, apply=True, rollback=True)
        self.assertEqual((r / "docs/SPEC.md").read_text(), "edited")

    def test_retrofit(self):
        r = self.r
        install(r, apply=True, legacy=True)
        self.assertEqual(validate(r)[-1], "M03")
        self.assertFalse(verify(r, "M03")["passed"])
        self.assertFalse(install(r, apply=True, legacy=True)["changes"])

    def test_state(self):
        r = self.r
        install(r, apply=True)
        with self.assertRaises(ValueError):
            transition(r, "M02", "Ready")
        for phase in ["Ready", "InProgress", "Verifying"]:
            transition(r, "M01", phase)
        transition(r, "M01", "Verified", verify(r)["record"])
        transition(r, "M01", "Completed")
        self.assertEqual(status(r)["next"], "M02")
        (r / "x").write_text("changed")
        self.assertEqual(status(r)["next"], "M01")
        self.assertEqual(revalidate(r)["next"], "M02")

    def test_invalid(self):
        r = self.r
        install(r, apply=True)
        plan = read(r, "milestones.json")
        plan["M01"]["dependencies"] = ["M02"]
        save(r, "milestones.json", plan)
        with self.assertRaises(ValueError):
            validate(r)

    def test_failures(self):
        r = self.r
        install(r, apply=True)
        p = r / ".harness/config.toml"
        base = p.read_text()
        for cmd in [
            ["missing-command-xyz"],
            [sys.executable, "-c", "exit(3)"],
            [sys.executable, "-c", "import time;time.sleep(1)"],
        ]:
            p.write_text(
                base + f"\n[checks.unit]\ncommand = {cmd!r}\ntimeout_seconds=0.05\n"
            )
            self.assertFalse(verify(r)["passed"])

    def test_bootstrap_upgrade(self):
        r = self.r
        (r / ".claude").mkdir()
        (r / ".claude/skills").symlink_to(r)
        install(r, "minimal", apply=True, bootstrap=True)
        self.assertFalse(install(r, apply=True)["changes"])
        install(r, "standard", apply=True)
        self.assertTrue((r / "starter/.claude/skills/verification/SKILL.md").exists())
        self.assertEqual(validate(r / "starter"), ["M01", "M02"])
        install(r, apply=True, rollback=True)
        self.assertFalse((r / "starter/.claude/skills/verification/SKILL.md").exists())

    def test_duplicate_plan(self):
        install(self.r, apply=True)
        path = self.r / ".harness/milestones.json"
        path.write_text('{"M01": {}, "M01": {}}')
        with self.assertRaisesRegex(ValueError, "duplicate"):
            validate(self.r)

    def test_legacy_tutorial_and_regression(self):
        import re
        import shutil

        example = Path(__file__).resolve().parents[2] / "examples/legacy-retrofit"
        shutil.copytree(example, self.r, dirs_exist_ok=True)
        install(self.r, apply=True, legacy=True)
        tutorial = (self.r / "README.md").read_text()
        body = re.search(r"'PY'\n(.*?)\nPY\n", tutorial, re.S).group(1)
        (self.r / "test_legacy.py").write_text(body)
        cfg = self.r / ".harness/config.toml"
        cfg.write_text(
            cfg.read_text()
            .replace('["@pending"]', '["python3", "-m", "unittest", "test_legacy"]')
            .replace("required = false", "required = true")
        )
        self.assertTrue(verify(self.r, baseline=True)["passed"])
        self.assertTrue(verify(self.r, "M03")["acceptance"]["M03"]["AC-003"])
        (self.r / "legacy.py").write_text("def total(x): return 1")
        failure = verify(self.r, "M03")
        self.assertFalse(failure["passed"])
        self.assertEqual(failure["regressions"], ["characterization"])
