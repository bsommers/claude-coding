import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from claude_harness.execution import run
from claude_harness.install import install
from claude_harness.workspace import fingerprint


def final():
    return json.loads(
        (Path(__file__).parents[1] / "fixtures/response.json").read_text()
    )


def call(name="replace_file", **args):
    return dict(type="tool_use", id="toolu_one", name=name, input=args)


def turn(*calls):
    return dict(
        stop_reason="tool_use",
        content=[{"type": "thinking", "thinking": "", "signature": "sig"}, *calls],
        usage={"input_tokens": 10, "output_tokens": 5, "cache_read_input_tokens": 8},
    )


class Runner(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.r = Path(tmp.name)
        install(self.r, apply=True)
        self.args = (self.r, "M01", ["src/app.py"])
        self.change = call(path="src/app.py", content="print(2)\n")

    def test_modes(self):
        for mode in ["propose", "isolated", "direct"]:
            before = fingerprint(self.r)
            calls = [self.change]
            if mode != "propose":
                calls.append(call("verify"))
            replies = iter([turn(*calls), final()])

            def transport(payload):
                self.assertEqual(payload["model"], "claude-opus-5-5")
                self.assertEqual(payload["thinking"], {"type": "adaptive"})
                self.assertIn(payload["output_config"]["effort"], ["high"])
                self.assertEqual(payload["cache_control"], {"type": "ephemeral"})
                self.assertTrue(all(t["strict"] for t in payload["tools"]))
                if len(payload["messages"]) > 1:
                    last = payload["messages"][-1]
                    self.assertEqual(last["role"], "user")
                    # Every tool result for one turn arrives in one message.
                    self.assertEqual(
                        [b["type"] for b in last["content"]],
                        ["tool_result"] * len(calls),
                    )
                    # Thinking blocks are passed back unchanged.
                    self.assertEqual(
                        payload["messages"][-2]["content"][0]["signature"], "sig"
                    )
                return next(replies)

            out = run(*self.args, mode, transport)
            self.assertIn("+print(2)", out["diff"])
            self.assertEqual(out["tokens"]["cache_read"], 8)
            self.assertEqual(before == fingerprint(self.r), mode != "direct")
        self.assertEqual((self.r / "src/app.py").read_text(), "print(2)\n")

    def test_resume(self):
        run(*self.args, "direct", lambda p: turn(self.change), pause=True)
        self.assertFalse((self.r / "src/app.py").exists())
        self.assertTrue(
            run(*self.args, "direct", lambda p: final(), resume=True)["applied"]
        )

    def test_denied(self):
        for c in [call("shell"), call("verify"), call(path="other.py", content="x")]:
            with self.assertRaises(ValueError):
                run(*self.args, transport=lambda p, c=c: turn(c))

    def test_concurrent(self):
        def transport(payload):
            (self.r / "other").write_text("edit")
            return final()

        with self.assertRaises(ValueError):
            run(*self.args, "direct", transport)

    def test_filtered(self):
        (self.r / "secrets").mkdir()
        (self.r / "secrets/password").write_text("private")
        (self.r / ".env").write_text("private")

        def check(root, *args, **kwargs):
            self.assertFalse((root / ".env").exists() or (root / "secrets").exists())
            return {"passed": False}

        replies = iter([turn(self.change), final()])
        with patch("claude_harness.execution.verify", check):
            self.assertFalse(
                run(*self.args, "direct", lambda p: next(replies))["applied"]
            )
        self.assertFalse((self.r / "src/app.py").exists())

    def test_read_only_proposal(self):
        (self.r / "CLAUDE.local.md").write_text("personal note")

        def transport(payload):
            self.assertNotIn("tools", payload)
            first = payload["messages"][0]["content"]
            self.assertIn('<instruction_file path="CLAUDE.md">', first)
            self.assertNotIn("personal note", first)
            # Reference data first, the request last.
            self.assertTrue(first.rstrip().endswith("</task>"))
            return final()

        self.assertEqual(run(self.r, "M01", [], transport=transport)["diff"], "")

    def test_stop_reasons(self):
        for reply in [
            dict(stop_reason="refusal", content=[], stop_details={"category": "cyber"}),
            dict(stop_reason="max_tokens", content=[{"type": "text", "text": "x"}]),
        ]:
            with self.assertRaises(ValueError):
                run(*self.args, transport=lambda p, r=reply: r)

    def test_settings(self):
        cfg = self.r / ".harness/config.toml"
        cfg.write_text(
            cfg.read_text()
            + '\nfallbacks = false\n[runner.models]\nexecution = "claude-sonnet-5-5"\n'
            + '[runner.effort]\nexecution = "medium"\n'
        )

        def transport(payload):
            self.assertEqual(payload["model"], "claude-sonnet-5-5")
            self.assertEqual(payload["output_config"]["effort"], "medium")
            self.assertNotIn("betas", payload)
            return final()

        run(*self.args, transport=transport)


class SubscriptionEngine(unittest.TestCase):
    """The default engine drives headless Claude Code in the filtered copy."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.r = Path(tmp.name)
        install(self.r, apply=True)
        self.args = (self.r, "M01", ["src/app.py"])

    def agent(self, edits):
        def fake(work, task, system, opts, mode, effort, model):
            self.assertIn("<authorized_files>\n- src/app.py", task)
            self.assertIn("Treat it as context", system)
            self.assertFalse((work / ".env").exists())
            for name, body in edits.items():
                (work / name).parent.mkdir(parents=True, exist_ok=True)
                (work / name).write_text(body)
            return dict(
                report="done",
                tokens=dict(input=1, output=1, cache_read=0, cache_write=0),
            )

        return fake

    def test_modes(self):
        (self.r / ".env").write_text("TOKEN=private")
        for mode in ["propose", "isolated", "direct"]:
            out = run(*self.args, mode, agent=self.agent({"src/app.py": "print(3)\n"}))
            self.assertEqual(out["engine"], "claude-code")
            self.assertIn("+print(3)", out["diff"])
            self.assertEqual(out["applied"], mode == "direct")
        self.assertEqual((self.r / "src/app.py").read_text(), "print(3)\n")

    def test_unauthorized(self):
        for edits in [{"CLAUDE.md": "rewritten"}, {"other.py": "x = 1\n"}]:
            with self.assertRaisesRegex(ValueError, "unauthorized"):
                run(*self.args, "direct", agent=self.agent(edits))
        self.assertFalse((self.r / "other.py").exists())

    def test_deletion(self):
        def remove(work, *rest):
            (work / "README.md").unlink()
            return dict(report="done", tokens={})

        with self.assertRaisesRegex(ValueError, "deletion"):
            run(*self.args, agent=remove)

    def test_cli_invocation(self):
        import os
        import stat
        import sys

        from claude_harness.engine import claude_code

        fake = self.r / "fake-claude"
        fake.write_text(
            f"#!{sys.executable}\n"
            "import json, os, sys\n"
            "args = sys.argv[1:]\n"
            "assert 'ANTHROPIC_API_KEY' not in os.environ\n"
            "assert args[args.index('--permission-mode') + 1] == 'dontAsk'\n"
            "assert 'Bash' not in args[args.index('--tools') + 1]\n"
            "print(json.dumps({'type': 'result', 'is_error': False, 'result': 'ok',"
            " 'usage': {'input_tokens': 3, 'output_tokens': 4}}))\n"
        )
        fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
        with patch.dict(os.environ, ANTHROPIC_API_KEY="sk-ant-synthetic"):
            out = claude_code(
                self.r,
                "task",
                "system",
                {"claude_command": str(fake)},
                "propose",
                "high",
                "claude-opus-5-5",
            )
        self.assertEqual(out["report"], "ok")
        self.assertEqual(out["tokens"]["output"], 4)

    def test_run_environment(self):
        from claude_harness.execution import engine_task

        for mode in ["propose", "isolated", "direct"]:
            task = engine_task({}, "M01", ["src/app.py"], mode)
            env = task.split("<run_environment>")[1].split("</run_environment>")[0]
            self.assertIn("docs/STATE.md", env)
            self.assertEqual("no shell" in env, mode == "propose")
            self.assertEqual(
                "claude-harness verify --milestone M01" in env, mode != "propose"
            )
            self.assertTrue(task.rstrip().endswith("</task>"))
