import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


DETECT = Path(__file__).resolve().parents[1] / "skills/tflow-setup/scripts/detect.py"


class DetectTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def git(self, *args):
        subprocess.run(["git", "-C", self.root, *args], check=True)

    def add_files(self, *names):
        for name in names:
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()

    def detect(self):
        return json.loads(subprocess.check_output([sys.executable, "-I", DETECT, self.root]))

    def test_document_project(self):
        self.add_files("proposal.docx", "brief.PDF", "README.md")
        report = self.detect()
        self.assertEqual(report["kind"], "non-code")
        self.assertEqual(report["kind_evidence"]["artifacts"], {"document": 2})

    def test_design_project(self):
        self.add_files("mobile.fig", "export/hero.png")
        report = self.detect()
        self.assertEqual(report["kind"], "non-code")
        self.assertEqual(report["kind_evidence"]["artifacts"], {"design": 1, "image": 1})

    def test_untracked_video_and_ignored_source(self):
        self.git("init", "-q")
        self.add_files("cuts/vidéo final.MP4", "scratch.py", "node_modules/lib/main.js")
        (self.root / ".gitignore").write_text("scratch.py\n")
        report = self.detect()
        self.assertEqual(report["kind"], "non-code")
        self.assertEqual(report["media_files"], 1)
        self.assertFalse(report["kind_evidence"]["mixed"])

    def test_video_with_tooling(self):
        self.add_files("clip.mov", "package.json")
        report = self.detect()
        self.assertEqual(report["kind"], "non-code")
        self.assertEqual(report["stack"], ["node"])
        self.assertTrue(report["kind_evidence"]["mixed"])

    def test_actual_code_with_assets(self):
        self.git("init", "-q")
        self.add_files("src/main.py", "docs/example.pdf", "docs/demo.mp4", "hero.png")
        self.git("add", "src/main.py", "docs/example.pdf")
        report = self.detect()
        self.assertEqual(report["kind"], "greenfield")
        self.assertTrue(report["kind_evidence"]["mixed"])
        self.assertEqual(report["kind_evidence"]["source_files"], 1)
        self.assertEqual(report["media_files"], 1)

    def test_manifest_and_screenshot(self):
        self.add_files("package.json", "README.md", "docs/screenshot.png")
        self.assertEqual(self.detect()["kind"], "greenfield")

    def test_untracked_sources_count_for_kind_only(self):
        self.git("init", "-q")
        self.add_files("main.py", "demo.mov")
        (self.root / "main.py").write_text("# comment\n")
        report = self.detect()
        self.assertEqual(report["kind"], "greenfield")
        self.assertEqual(report["comment_density"], {})

    def test_empty_project_with_only_notes(self):
        self.add_files("README.md", "docs/notes.md")
        self.assertEqual(self.detect()["kind"], "greenfield")


if __name__ == "__main__":
    unittest.main()
