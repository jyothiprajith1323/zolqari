import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from fixtures import ROOT

sys.path.insert(0, str(ROOT / "scripts"))
from package_marketplace import build


class MarketplaceTests(unittest.TestCase):
    def test_archives_are_reproducible_and_agensi_script_runs_in_isolation(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            first, second = root / "first", root / "second"
            names = build(first)
            self.assertEqual(names, build(second))
            self.assertEqual(len(names), 5)
            for name in names:
                self.assertEqual((first / name).read_bytes(), (second / name).read_bytes())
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
