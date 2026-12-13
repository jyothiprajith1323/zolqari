import json
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest.mock import patch

from fixtures import ROOT

sys.path.insert(0, str(ROOT / "scripts"))
import package_plugin
from config import APP, VERSION, AdvisorError
from integration import AGENT_FILES, FILES, MARKETPLACE


class PluginPackageTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.output = self.root / "advisor marketplace"

    def test_catalog_and_single_inventory(self):
        package_plugin.package(self.output)
        catalog = json.loads((self.output / package_plugin.CATALOG).read_bytes())
        self.assertEqual(catalog["name"], MARKETPLACE)
        source = catalog["plugins"][0]["source"]
        self.assertEqual(source["source"], "local")
        plugin = self.output / source["path"]
        self.assertEqual(json.loads((plugin / "plugin.json").read_bytes())["version"], VERSION)
        self.assertEqual({p.relative_to(plugin).as_posix() for p in plugin.rglob("*") if p.is_file()},
                         {"plugin.json", "LICENSE", *(f"skills/advisor/{name}" for name in FILES)})
        for name in FILES:
            exported = plugin / "skills/advisor" / name
            self.assertEqual(exported.read_bytes(), (ROOT / "skills/advisor" / name).read_bytes())
            self.assertEqual(bool(exported.stat().st_mode & 0o111), name == f"bin/{APP}")
        for name in AGENT_FILES:
            role_path = plugin / "skills/advisor" / name
            role = tomllib.loads(role_path.read_text())
            self.assertEqual(set(role), {"name", "description", "developer_instructions"})
            self.assertEqual(role["name"], role_path.stem)

    def test_preexisting_destination_and_symlink_survive(self):
        existing = self.root / "existing"
        existing.mkdir()
        (existing / "keep").write_bytes(b"user data")
        self.output.symlink_to(existing, target_is_directory=True)
        with self.assertRaises(AdvisorError):
            package_plugin.package(self.output)
        with self.assertRaises(FileExistsError):
            package_plugin.package(existing)
        self.assertEqual((existing / "keep").read_bytes(), b"user data")

    def test_failed_export_cleans_up_and_can_be_retried(self):
        original = package_plugin.atomic_write

        def fail_catalog(path, data, mode):
            if path.name == "marketplace.json":
                raise OSError("injected write failure")
            original(path, data, mode)

        with patch.object(package_plugin, "atomic_write", side_effect=fail_catalog):
            with self.assertRaisesRegex(OSError, "injected write failure"):
                package_plugin.package(self.output)
        self.assertFalse(self.output.exists())
        self.assertEqual(package_plugin.package(self.output), self.output)
