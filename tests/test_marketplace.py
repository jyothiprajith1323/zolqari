import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from fixtures import ROOT, environment

sys.path.insert(0, str(ROOT / "scripts"))
from package_marketplace import build, content, standalone_instructions


class MarketplaceTests(unittest.TestCase):
    def test_standalone_brand_can_change_without_changing_skill_id(self):
        config = ROOT / "marketplace/metadata.json"
        identity = json.loads(content(config))
        with patch("package_marketplace.content", side_effect=lambda path: (
            json.dumps({**identity, "name": "Preview Brand"}).encode() if path == config else content(path)
        )):
            self.assertIn(b"\n# Preview Brand\n", standalone_instructions())
            self.assertIn(b"\nname: codex-advisor\n", standalone_instructions())

    def test_archives_are_reproducible_and_agensi_script_runs_in_isolation(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            first, second = root / "first", root / "second"
            names = build(first)
            self.assertEqual(names, build(second))
            self.assertEqual(len(names), 5)
            for name in names:
                self.assertEqual((first / name).read_bytes(), (second / name).read_bytes())
            full = next(name for name in names if "-full-" in name)
            with ZipFile(first / full) as archive:
                self.assertEqual(archive.getinfo("bin/cadv").external_attr >> 16, 0o100755)
                self.assertEqual(archive.getinfo("bin/zolqari").external_attr >> 16, 0o100755)
            candidate = next(name for name in names if "-agensi-" in name)
            with ZipFile(first / candidate) as archive:
                self.assertEqual(set(archive.namelist()), {"SKILL.md", "scripts/route.py", "LICENSE"})
                self.assertIsNone(archive.testzip())
                script = root / "route.py"
                script.write_bytes(archive.read("scripts/route.py"))
            self.assertLess(script.stat().st_size, 20_000)
            route = {"objective": "Review authorization boundaries", "remaining_percent": 23}
            result = subprocess.run([sys.executable, "-I", str(script)], cwd=root, env={},
                                    input=json.dumps(route), text=True, capture_output=True, timeout=5, check=True)
            data = json.loads(result.stdout)
            self.assertEqual((data["execution"], data["effective_policy"], data["delegation"]),
                             ("none", "conservation", "advisory_only"))
            self.assertEqual(data["task"]["category"], "security")
            self.assertNotIn(route["objective"], result.stdout)
            rejected = subprocess.run([sys.executable, "-I", str(script)], cwd=root, env={},
                                      input='{"objective":"test","remaining_percent":true}', text=True,
                                      capture_output=True, timeout=5)
            self.assertEqual(rejected.returncode, 2)

    def test_checkout_alias_forwards_to_current_planner(self):
        options = ["plan", "Rename a variable"]
        with tempfile.TemporaryDirectory() as temp:
            env, project, _, _, _ = environment(Path(temp).resolve())
            outputs = [
                subprocess.run([str(ROOT / "bin" / command), *options], cwd=project, env=env,
                               capture_output=True, text=True, timeout=5, check=True).stdout
                for command in ("codex-advisor", "cadv", "zolqari")
            ]
            help_text = subprocess.run([str(ROOT / "bin/zolqari"), "--help"], cwd=project, env=env,
                                       capture_output=True, text=True, timeout=5, check=True).stdout
        self.assertEqual(outputs, [outputs[0]] * 3)
        self.assertIn("usage: zolqari", help_text)
