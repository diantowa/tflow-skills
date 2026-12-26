import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


LOOKUP = Path(__file__).resolve().parents[1] / "skills/towa-mode/scripts/catalog.py"


class CatalogTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.library = self.home / ".tflow/library.json"
        self.library.parent.mkdir()

    def lookup(self, *terms):
        output = subprocess.check_output([sys.executable, "-I", LOOKUP, *terms],
                                         env={**os.environ, "HOME": str(self.home)})
        return json.loads(output)

    def test_targeted_results(self):
        entries = {f"helper-{i}": {"description": "Inspect video " + "x" * 500} for i in range(20)}
        entries["video"] = {"description": "Edit clips", "restore": "unused"}
        entries["unrelated"] = {"description": "Configure SQL"}
        self.library.write_text(json.dumps({"skills": entries}))
        result = self.lookup("VIDEO")
        self.assertEqual(result[0], {"name": "video", "description": "Edit clips"})
        self.assertLessEqual(len(result), 5)
        self.assertTrue(all(len(r["description"]) <= 180 for r in result))
        self.assertEqual(self.lookup("audio"), [])
        self.assertEqual(self.lookup("edit", "clips")[0]["name"], "video")

    def test_optional_catalog(self):
        self.assertEqual(self.lookup("docs"), [])
        self.library.write_text("{}")
        self.assertEqual(self.lookup("docs"), [])
