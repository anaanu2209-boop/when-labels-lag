"""Offline checks for the optional Codex launcher. No account or subprocess required."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

from tools import route

MODEL = "gpt-6-luna"
CATALOG = {"models": [
    {"slug": MODEL, "visibility": "list",
     "supported_reasoning_levels": [{"effort": "low"}, {"effort": "persistent"}]},
    {"slug": "gpt-6.3-astra", "visibility": "hide",
     "supported_reasoning_levels": [{"effort": "high"}]},
    {"slug": "other", "visibility": "list", "supported_reasoning_levels": [{"effort": "low"}]},
]}
DECISION = dict(model=MODEL, effort="low", complexity="Simple", reason="Short answer", blocked=False)


class RouterTest(unittest.TestCase):
    def test_project_and_cli_intersection(self):
        protocol = route.PROTOCOL.read_text(encoding="utf-8")
        choices = route.available(protocol, CATALOG)
        self.assertEqual(list(choices), [MODEL])
        self.assertEqual(choices[MODEL]["efforts"], ["low"])
        with self.assertRaises(ValueError):
            route.available(protocol, {"models": []})

    def test_preview_and_execution_are_separate(self):
        task = "Summarise this project\n--model invalid $(untrusted)"
        calls = []

        def run(command, **kwargs):
            calls.append(command)
            if "--output-last-message" in command:
                self.assertIn("read-only", command)
                self.assertIn(json.dumps(task), kwargs["input"])
                output = Path(command[command.index("--output-last-message") + 1])
                output.write_text(json.dumps(DECISION), encoding="utf-8")
                return subprocess.CompletedProcess(command, 0)
            self.assertEqual(command, ["codex", "exec", "--model", MODEL, "--effort", "low", "-"])
            self.assertEqual(kwargs["input"], task)
            self.assertEqual(kwargs["cwd"], route.ROOT)
            self.assertFalse(kwargs.get("shell"))
            return subprocess.CompletedProcess(command, 17)

        with patch.object(subprocess, "check_output", return_value=json.dumps(CATALOG)), \
                patch.object(subprocess, "run", side_effect=run), redirect_stdout(StringIO()):
            self.assertEqual(route.main(["--list"]), 0)
            self.assertFalse(calls)
            self.assertEqual(route.main([task]), 0)
            self.assertEqual(len(calls), 1)
            self.assertEqual(route.main(["--run", task]), 17)
            self.assertEqual(len(calls), 3)

    def test_unavailable_pair_or_blocked_request_never_runs(self):
        for invalid in ({"effort": "persistent"}, {"model": "other"}, {"blocked": True}):
            with self.subTest(invalid=invalid), \
                    patch.object(subprocess, "check_output", return_value=json.dumps(CATALOG)), \
                    patch.object(route, "select", return_value={**DECISION, **invalid}), \
                    patch.object(subprocess, "run") as run:
                with self.assertRaises(ValueError):
                    route.main(["--run", "Explain a result"])
                run.assert_not_called()
