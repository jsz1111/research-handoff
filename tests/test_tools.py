"""Smoke tests for the portable distribution."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1] / "thesis-experiment"


class Tools(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        (self.root / "README.md").write_text("# Test\n## 当前任务\nCheck data", encoding="utf8")

    def invoke(self, script, *args, code=0):
        r = subprocess.run([sys.executable, "-X", "utf8", SKILL / "scripts" / script,
                            self.root, *args], capture_output=True, encoding="utf8")
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        return r.stdout

    def test_customization(self):
        args = ("init_project_skill.py", "README.md", "当前任务", "README.md")
        self.invoke(*args)
        path = self.root / ".agents/skills/research-decision-record/SKILL.md"
        self.assertNotIn("{{", path.read_text(encoding="utf8"))
        path.write_text("custom", encoding="utf8")
        self.invoke(*args, code=2)
        self.assertEqual(path.read_text(encoding="utf8"), "custom")

    def test_invalid_entry(self):
        for heading, path in [("missing", "README.md"), ("当前任务", "../README.md")]:
            self.invoke("init_project_skill.py", "README.md", heading, path, code=2)
        self.assertFalse((self.root / ".agents").exists())

    def test_readonly_audit(self):
        self.invoke("check_project.py")
        self.assertEqual(len(list(self.root.iterdir())), 1)
        (self.root / "README.md").write_text("[x](missing.md)", encoding="utf8")
        self.assertIn("断链", self.invoke("check_project.py", code=1))

    def test_result_without_run(self):
        (self.root / "results").mkdir()
        (self.root / "results/summary.csv").write_text("run_id,metric,value\nR1,test,1\n", encoding="utf8")
        self.assertIn("R1", self.invoke("check_project.py", code=1))

    def test_reminder(self):
        for event in ["SessionStart", "UserPromptSubmit", "PreCompact", "Stop"]:
            r = subprocess.run([sys.executable, "-X", "utf8", SKILL / "assets/hooks/decision.py"],
                               input=json.dumps({"hook_event_name": event, "prompt": "private text"}),
                               capture_output=True, encoding="utf8", check=True)
            self.assertEqual(bool(json.loads(r.stdout)), event != "Stop")
            self.assertNotIn("private text", r.stdout)
