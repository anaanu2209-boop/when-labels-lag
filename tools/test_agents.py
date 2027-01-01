"""Offline checks for the project instructions shipped with Git and ZIP copies."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


class AgentInstructions(unittest.TestCase):
    def test_native_imports_resolve_to_shared_instructions(self):
        # These are literal text imports, so they also work in non-Git extractions.
        for filename, directive in (("CLAUDE.md", "@AGENTS.md"), ("GEMINI.md", "@./AGENTS.md")):
            with self.subTest(filename=filename):
                lines = read(filename).splitlines()
                self.assertIn(directive, lines)
                target = ROOT / directive[1:]
                self.assertTrue(target.samefile(ROOT / "AGENTS.md"))
                self.assertFalse((ROOT / filename).is_symlink())

    def test_cursor_and_copilot_route_without_file_selection(self):
        cursor = read(".cursor/rules/setup.mdc")
        prefix, header, body = cursor.split("---", 2)
        self.assertEqual(prefix, "")
        self.assertIn("alwaysApply: true", header.splitlines())
        for instructions in (body, read(".github/copilot-instructions.md")):
            for trigger in ("setup", "resume"):
                if f"## When the user types `{trigger}`" in read("AGENTS.md"):
                    self.assertIn(f"`{trigger}`", instructions)
            for name in ("AGENTS.md", "SETUP.md"):
                self.assertIn(name, instructions)

    def test_one_project_guide_and_fallback(self):
        shared = read("AGENTS.md")
        self.assertIn("## When the user types `setup`", shared)
        self.assertNotIn("in a Codex prompt", shared)
        self.assertIn("SETUP.md", shared)
        self.assertIn("tools/setup.py", read("SETUP.md"))
        for filename in ("README.md", "SETUP.md", "START-HERE.html"):
            with self.subTest(filename=filename):
                text = read(filename)
                for term in ("Codex", "Claude Code", "Gemini CLI", "Cursor", "GitHub Copilot",
                             "Read AGENTS.md and follow SETUP.md", "Docker is ready"):
                    self.assertIn(term, text)
