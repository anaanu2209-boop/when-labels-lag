"""Regression checks for a first-time setup. No Docker daemon needed here."""
from pathlib import Path
import unittest
from unittest.mock import Mock, patch
from urllib.parse import urlencode

from lab import run
from tools import setup


class Onboarding(unittest.TestCase):
    def test_guided_outputs_match_this_revision(self):
        guide = (setup.ROOT / "SETUP.md").read_text(encoding="utf-8")
        agent = (setup.ROOT / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("`setup`", agent.lower())
        self.assertIn("SETUP.md", agent)
        base = f"http://127.0.0.1:{setup.DEFAULT}/{setup.SLUG}/poc"
        for case in setup.TOUR["cases"]:
            with self.subTest(case=case["name"]):
                args = tuple((key, str(value)) for key, value in case["controls"].items())
                result = run(setup.SLUG, args)
                self.assertTrue(setup.check_case(result, case))
                self.assertIn(base + ("?" + urlencode(args) if args else ""), guide)
                with self.assertRaises(setup.SetupError):
                    setup.check_case(dict(result, project="another-study"), case)

    def test_missing_docker_and_compose(self):
        with patch.object(setup.shutil, "which", return_value=None):
            with self.assertRaisesRegex(setup.SetupError, "Install Docker"):
                setup.preflight()
        with patch.object(setup.shutil, "which", return_value="docker"), \
             patch.object(setup, "command", side_effect=setup.SetupError("missing plugin")):
            with self.assertRaisesRegex(setup.SetupError, "update Docker Compose"):
                setup.preflight()

    def test_remote_daemon_and_stopped_engine(self):
        for endpoint, failure in (("ssh://host", "local Docker"), ("unix:///local", "unreachable")):
            with self.subTest(endpoint=endpoint), \
                 patch.dict(setup.os.environ, {"DOCKER_HOST": endpoint, "DOCKER_CONTEXT": ""}), \
                 patch.object(setup.shutil, "which", return_value="docker"), \
                 patch.object(setup, "command", side_effect=["2", "--wait-timeout", setup.SetupError("offline")]):
                with self.assertRaisesRegex(setup.SetupError, failure):
                    setup.preflight()

    def test_socket_denial_is_distinct_from_a_stopped_engine(self):
        with patch.dict(setup.os.environ, {"DOCKER_HOST": "unix:///local", "DOCKER_CONTEXT": ""}), \
             patch.object(setup.shutil, "which", return_value="docker"), \
             patch.object(setup, "command", side_effect=["2", "--wait-timeout", setup.SetupError("permission denied")]):
            with self.assertRaisesRegex(setup.SetupError, "Docker access denied"):
                setup.preflight()

    def test_busy_port_and_other_checkout(self):
        with patch.object(setup.socket, "socket") as client:
            client.return_value.__enter__.return_value.bind.side_effect = OSError("occupied")
            with self.assertRaisesRegex(setup.SetupError, "unavailable"):
                setup.check_port(18080)
        with patch.object(setup, "command", return_value=str(Path.cwd().parent / "other-copy")):
            with self.assertRaisesRegex(setup.SetupError, "different checkout"):
                setup.check_owner(Mock(return_value="abc123"))

    def test_alternate_port_keeps_its_own_project(self):
        with patch.object(setup, "command") as call:
            setup.stack(18080)("ps")
            self.assertIn(setup.TOUR["compose"] + "-p18080", call.call_args.args[0])
            self.assertEqual(call.call_args.kwargs["env"]["STUDY_PORT"], "18080")
