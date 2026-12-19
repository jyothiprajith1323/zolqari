import hashlib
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
from package_marketplace import build, content, release, standalone_instructions, standalone_script
from config import Config
from policy import decide


class MarketplaceTests(unittest.TestCase):
    def test_marketplace_slug_is_separate_from_display_name_and_local_identifiers(self):
        config = ROOT / "marketplace/metadata.json"
        identity = json.loads(content(config))
        with patch("package_marketplace.content", side_effect=lambda path: (
            json.dumps({**identity, "name": "Preview Brand"}).encode() if path == config else content(path)
        )):
            self.assertIn(b"\n# Preview Brand\n", standalone_instructions())
            self.assertIn(b"\nname: zolqari\n", standalone_instructions())
        self.assertIn(b"\n# Zolqari\n", standalone_instructions())
        self.assertIn(b"\nname: advisor\n", content(ROOT / "skills/advisor/SKILL.md"))
        self.assertEqual(json.loads(content(ROOT / "plugin.json"))["name"], "codex-advisor")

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

    def test_standalone_planner_rejects_oversized_and_invalid_requests(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            names = build(root / "out")
            candidate = next(name for name in names if "-agensi-" in name)
            with ZipFile(root / "out" / candidate) as archive:
                script = root / "route.py"
                script.write_bytes(archive.read("scripts/route.py"))

            def run(payload):
                return subprocess.run([sys.executable, "-I", str(script)], cwd=root, env={}, input=payload,
                                      text=True, capture_output=True, timeout=5)

            valid = '{"objective":"Rename a variable"}'
            accepted = run(valid.ljust(20_000))
            self.assertEqual(accepted.returncode, 0, accepted.stderr)
            self.assertEqual(json.loads(accepted.stdout)["execution"], "none")
            invalid = {
                "one over": valid.ljust(20_001),
                "trailing data past limit": valid.ljust(20_001) + "JUNK",
                "objective too long": json.dumps({"objective": "x" * 8_001}),
                "malformed": '{"objective":"Rename a variable"',
                "array": '["Rename a variable"]',
                "null": "null",
                "boolean percentage": '{"objective":"Rename a variable","remaining_percent":true}',
                "text percentage": '{"objective":"Rename a variable","remaining_percent":"23"}',
                "negative percentage": '{"objective":"Rename a variable","remaining_percent":-1}',
                "percentage over 100": '{"objective":"Rename a variable","remaining_percent":101}',
                "NaN percentage": '{"objective":"Rename a variable","remaining_percent":NaN}',
                "infinite percentage": '{"objective":"Rename a variable","remaining_percent":1e400}',
                "match without correction": '{"objective":"Rename a variable","same_failure":true}',
                "unknown field": '{"objective":"Rename a variable","model":"x"}',
            }
            for label, payload in invalid.items():
                with self.subTest(label):
                    result = run(payload)
                    self.assertEqual((result.returncode, result.stdout), (2, ""))
                    self.assertEqual(result.stderr, "Provide a valid routing request as JSON on stdin.\n")

    def test_extracted_planner_matches_canonical_policy_without_execution(self):
        rename = "Rename a variable"
        deadlock = "Investigate a deadlock in the queue worker"
        failed = {"objective": deadlock, "event": "test", "corrected": True, "same_failure": True}
        cases = (
            ({"objective": rename}, "start"),
            ({"objective": "Implement a REST endpoint"}, "start"),
            (failed, "escalate"),
            (failed | {"same_failure": False}, "stop"),
            ({"objective": rename, "event": "permission"}, "stop"),
            ({"objective": rename, "event": "quota"}, "stop"),
            ({"objective": "Change the authorization checks", "remaining_percent": 23}, "start"),
        )
        options = {"corrected": "attempted", "same_failure": "matched_failure", "escalations": "used",
                   "remaining_percent": "remaining", "event": "event"}
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            script = root / "route.py"
            script.write_bytes(standalone_script())
            for request, action in cases:
                with self.subTest(request):
                    result = subprocess.run([sys.executable, "-I", str(script)], cwd=root, env={},
                                            input=json.dumps(request), text=True, capture_output=True,
                                            timeout=5, check=True)
                    actual = json.loads(result.stdout)
                    expected = decide(Config(), request["objective"],
                                      **{options[key]: value for key, value in request.items() if key in options})
                    self.assertEqual(actual, json.loads(json.dumps(expected)))
                    self.assertEqual((actual["action"], actual["execution"], actual["delegation"],
                                      actual["native_agent"]), (action, "none", "advisory_only", None))

    def test_release_adds_identical_upload_alias_and_verifiable_checksums(self):
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp).resolve() / "release"
            names = release(out)
            self.assertEqual(sorted(names), sorted(item.name for item in out.iterdir()))
            self.assertEqual(sum(name.startswith("codex-advisor-") for name in names), 5)
            self.assertEqual((out / "zolqari-agensi-0.2.0.zip").read_bytes(),
                             (out / "codex-advisor-agensi-0.2.0.zip").read_bytes())
            listed = dict(line.split("  ")[::-1] for line in (out / "SHA256SUMS").read_text().splitlines())
            self.assertEqual(set(listed), set(names) - {"SHA256SUMS"})
            for name, digest in listed.items():
                self.assertEqual(hashlib.sha256((out / name).read_bytes()).hexdigest(), digest)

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
