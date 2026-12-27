import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from claude_harness.instructions import discover
from claude_harness.metrics import metrics
from claude_harness.review import review
from claude_harness.workflows import effort, model


class Core(unittest.TestCase):
    def test_instruction_root_under_symlink(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d).resolve()
            (base / "real/project").mkdir(parents=True)
            (base / "alias").symlink_to(base / "real", target_is_directory=True)
            root = base / "alias/project"
            (root / "CLAUDE.md").write_text("local")
            self.assertEqual(discover(root), {"CLAUDE.md": "local"})
            with self.assertRaises(ValueError):
                discover(root, "..")

    def test_instruction_order(self):
        with (
            tempfile.TemporaryDirectory() as d,
            tempfile.TemporaryDirectory() as home,
            patch.dict(os.environ, CLAUDE_CONFIG_DIR=home),
        ):
            r = Path(d)
            (r / "service/api").mkdir(parents=True)
            (r / ".claude").mkdir()
            (Path(home) / "CLAUDE.md").write_text("personal")
            for n in [
                "CLAUDE.md",
                ".claude/CLAUDE.md",
                "CLAUDE.local.md",
                "service/CLAUDE.md",
                "service/api/RULES",
            ]:
                (r / n).write_text(n)
            settings = {"fallback_filenames": ["RULES"]}
            self.assertEqual(
                list(discover(r, "service/api", settings, True, True).values()),
                [
                    "personal",
                    "CLAUDE.md",
                    ".claude/CLAUDE.md",
                    "CLAUDE.local.md",
                    "service/CLAUDE.md",
                    "service/api/RULES",
                ],
            )
            # The runner view excludes personal and local files.
            self.assertNotIn("CLAUDE.local.md", discover(r, "service/api", settings))
            with self.assertRaises(ValueError):
                discover(r, settings={"max_bytes": 1})

    def test_imports(self):
        with tempfile.TemporaryDirectory() as d:
            r = Path(d)
            (r / "docs").mkdir()
            (r / "docs/style.md").write_text("Use tabs. See @more.md")
            (r / "docs/more.md").write_text("more")
            (r / "CLAUDE.md").write_text(
                "@AGENTS.md\nRead @docs/style.md and @~/.claude/me.md\n"
                "mail me@example.com\n```\n@docs/missing.md\n```\n`@x.md`\n"
            )
            (r / "AGENTS.md").write_text("agents")
            found = discover(r)
            self.assertEqual(
                list(found),
                ["CLAUDE.md", "AGENTS.md", "docs/style.md", "docs/more.md"],
            )
            (r / "CLAUDE.md").write_text("@docs/missing.md")
            with self.assertRaisesRegex(ValueError, "missing import"):
                discover(r)
            (r / "CLAUDE.md").write_text("@../outside.md")
            with self.assertRaisesRegex(ValueError, "outside"):
                discover(r)

    def test_metrics(self):
        self.assertEqual(metrics([dict(accepted=1, criteria=2)])["acceptance"], 0.5)
        self.assertIsNone(metrics([])["recovery"])

    def test_effort(self):
        self.assertEqual(effort("architecture", {}), "xhigh")
        self.assertEqual(effort("documentation", {}), "low")
        with self.assertRaises(ValueError):
            effort("architecture", {"supported_efforts": ["low"]})

    def test_model(self):
        self.assertEqual(model("execution", {}), "claude-opus-5-5")
        opts = {"model": "claude-sonnet-5-5", "models": {"review": "claude-opus-5-5"}}
        self.assertEqual(model("execution", opts), "claude-sonnet-5-5")
        self.assertEqual(model("review", opts), "claude-opus-5-5")
        with self.assertRaises(ValueError):
            model("execution", {"model": "gpt-5"})

    def test_review(self):
        with tempfile.TemporaryDirectory() as d:
            r = Path(d)
            item = dict(
                id="REV-001",
                severity="high",
                location="main",
                impact="failure",
                evidence="case 1",
                remediation="guard",
            )
            review(r, item)
            with self.assertRaises(ValueError):
                review(r, item)
            self.assertEqual(
                review(r, resolve="REV-001")["REV-001"]["status"], "resolved"
            )
