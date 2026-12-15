import tempfile
import unittest
from arcloom_devtools import build_plugin


class Starter(unittest.TestCase):
    def test_never_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = build_plugin(tmp, "demo-notes")
            self.assertTrue((project / "src/arcloom_demo_notes.py").is_file())
            self.assertIn("Apache License", (project / "LICENSE").read_text(encoding="utf8"))
            with self.assertRaises(FileExistsError):
                build_plugin(tmp, "demo-notes")
            with self.assertRaises(ValueError):
                build_plugin(tmp, "../path")

    def test_harness_metadata_and_recipe(self):
        import json
        from arcloom_devtools import build_harness
        with tempfile.TemporaryDirectory() as tmp:
            project = build_harness(tmp, "lab-trim")
            recipe = json.loads((project / "recipe.json").read_text(encoding="utf8"))
            self.assertEqual(recipe["profile"], "lab-trim")
            meta = (project / "pyproject.toml").read_text(encoding="utf8")
            for group in ["arcloom.profiles", "arcloom.drivers"]:
                self.assertIn(group, meta)
            self.assertTrue((project / "tests/test_harness.py").is_file())
            with self.assertRaises(FileExistsError):
                build_harness(tmp, "lab-trim")
