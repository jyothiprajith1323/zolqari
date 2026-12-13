import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fixtures import ROOT, environment, fake_codex

sys.path.insert(0, str(ROOT / "scripts"))
import manage
from integration import LEGACY_FILES


class InstallationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.env, self.project, self.settings, self.codex, self.fake = environment(self.root)
        self.local_skill = self.project / ".agents/skills/advisor"
        self.global_skill = Path(self.env["HOME"]) / ".agents/skills/advisor"

    def shell(self, action, *args, code=0, src=ROOT):
        result = subprocess.run(["bash", str(src / f"scripts/{action}.sh"), *args],
                                env=self.env, cwd=self.project, text=True, capture_output=True, timeout=20)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def test_fresh_repeat_dry_run_and_uninstall_without_codex(self):
        self.shell("install", "--global", "--skill-only", "--dry-run")
        self.assertFalse(self.global_skill.parent.exists())
        self.shell("install", "--global", "--skill-only")
        manifest = self.global_skill / manage.MANIFEST
        initial = manifest.stat()
        self.assertIn("already installed", self.shell("install"))
        self.assertEqual(initial.st_mtime_ns, manifest.stat().st_mtime_ns)
        (self.fake / "codex").unlink()
        self.shell("uninstall")
        self.assertFalse(self.global_skill.exists())
        self.assertIn("already absent", self.shell("uninstall"))

    def test_global_consent_preservation_override_and_custom_home(self):
        native_config = self.codex / "config.toml"
        native_config.write_text("do-not-touch")
        base = self.codex / "AGENTS.md"
        base.write_text("base")
        override = self.codex / "AGENTS.override.md"
        original = b"Override guidance\r\nKeep exact bytes"
        override.write_bytes(original)
        override.chmod(0o640)
        self.assertIn("consent", self.shell("install", "--persistent", code=2))
        self.assertFalse(self.global_skill.exists())
        self.shell("install", "--persistent", "--allow-global-instructions", "--dry-run")
        self.assertEqual(override.read_bytes(), original)
        self.shell("install", "--persistent", "--allow-global-instructions")
        self.assertEqual(override.read_bytes(), original + manage.BLOCK)
        self.assertEqual(override.stat().st_mode & 0o777, 0o640)
        self.assertEqual(base.read_text(), "base")
        self.assertEqual(native_config.read_text(), "do-not-touch")
        self.assertFalse((Path(self.env["HOME"]) / ".codex").exists())
        self.assertIn("consent", self.shell("uninstall", code=2))
        override.write_bytes(override.read_bytes() + b"\nLater user edit\n")
        self.shell("uninstall", "--allow-global-instructions")
        self.assertEqual(override.read_bytes(), original + b"\nLater user edit\n")
        self.assertEqual(override.stat().st_mode & 0o777, 0o640)
        backups = {p.read_bytes() for p in self.settings.glob("backups/*/AGENTS.override.md")}
        self.assertIn(original, backups)

    def test_project_persistent_create_existing_empty_and_teardown(self):
        args = ("--project", str(self.project))
        instructions = self.project / "AGENTS.md"
        self.shell("install", *args, "--persistent")
        self.assertIn(manage.BLOCK, instructions.read_bytes())
        self.shell("uninstall", *args)
        self.assertFalse(instructions.exists())
        instructions.touch()
        (self.project / "AGENTS.override.md").touch()
        self.shell("install", *args, "--persistent")
        self.shell("uninstall", *args)
        self.assertEqual(instructions.read_bytes(), b"")
        self.assertTrue((self.project / "AGENTS.override.md").exists())

    def test_update_preserves_existing_preferences_and_instruction_block(self):
        args = ("--project", str(self.project))
        cfg = self.settings / "config.toml"
        cfg.write_text("max_escalations = 0")
        self.shell("install", *args, "--persistent")
        initial = (self.project / "AGENTS.md").read_bytes()
        variant = self.root / "updated source with spaces"
        for directory in ("skills", "scripts"):
            shutil.copytree(ROOT / directory, variant / directory)
        handoff = variant / "skills/advisor/references/handoff.md"
        handoff.write_bytes(handoff.read_bytes() + b"\nUpdated documentation.\n")
        self.shell("install", *args, code=2, src=variant)
        self.shell("update", *args, src=variant)
        self.assertTrue((self.local_skill / "references/handoff.md").read_bytes().endswith(b"Updated documentation.\n"))
        self.assertEqual((self.project / "AGENTS.md").read_bytes(), initial)
        self.assertEqual(cfg.read_text(), "max_escalations = 0")
        self.assertFalse(any(self.project.glob(".agents/.advisor-transaction-*")))

    def test_schema_one_install_upgrades_and_can_be_removed(self):
        args = ("--project", str(self.project))
        self.shell("install", *args, "--persistent")
        manifest_path = self.local_skill / manage.MANIFEST
        manifest = json.loads(manifest_path.read_bytes())
        manifest.update(schema=1, version="0.1.0",
                        files={name: manifest["files"][name] for name in LEGACY_FILES})
        manifest_path.write_text(json.dumps(manifest))
        shutil.rmtree(self.local_skill / "references/agents")
        instructions = self.project / "AGENTS.md"
        initial = instructions.read_bytes()
        self.shell("update", *args)
        self.assertEqual(json.loads(manifest_path.read_bytes())["schema"], 2)
        self.assertEqual(instructions.read_bytes(), initial)
        backups = list(self.settings.glob("backups/*/skill"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(manage.contents(backups[0], LEGACY_FILES), manifest["files"])
        self.shell("uninstall", *args)
        self.assertFalse(self.local_skill.exists())

    def test_missing_unsupported_and_incomplete_codex(self):
        executable = self.fake / "codex"
        fake_codex(executable, "0.177.3")
        self.assertIn("older", self.shell("install", code=2))
        fake_codex(executable, "0.177.4-alpha.1")
        self.assertIn("older", self.shell("install", code=2))
        fake_codex(executable, help_ok=False)
        self.assertIn("missing expected", self.shell("install", code=2))
        executable.unlink()
        self.assertIn("missing", self.shell("install", code=2))
        self.assertFalse(self.global_skill.exists())

    def test_preserve_unknown_edits_and_reject_links(self):
        args = ("--project", str(self.project))
        self.shell("install", *args, "--persistent")
        unrelated = self.local_skill / "my-file.txt"
        unrelated.write_text("retain")
        self.assertIn("Preserving unexpected", self.shell("uninstall", *args, code=2))
        self.assertEqual(unrelated.read_text(), "retain")
        unrelated.unlink()
        instructions = self.project / "AGENTS.md"
        instructions.write_bytes(instructions.read_bytes().replace(b"engineering work", b"edited guidance"))
        self.assertIn("edited or duplicated", self.shell("uninstall", *args, code=2))
        self.assertTrue(self.local_skill.is_dir())
        other = self.root / "elsewhere"
        other.mkdir()
        self.global_skill.parent.parent.symlink_to(other, target_is_directory=True)
        self.assertIn("symbolic link", self.shell("install", code=2))
        self.assertEqual(list(other.iterdir()), [])

    def test_failure_recovery_restores_previous_skill(self):
        self.shell("install", "--project", str(self.project))
        original = (self.local_skill / manage.MANIFEST).read_bytes()
        args = argparse.Namespace(action="install", scope="project", persistent=True, skill_only=False,
                                  allow_global_instructions=False)
        with patch.dict(os.environ, self.env, clear=True), patch.object(
            manage, "apply_edit", side_effect=OSError("injected write failure")
        ):
            with self.assertRaisesRegex(OSError, "injected write failure"):
                manage.execute(args, self.local_skill, self.project)
        self.assertEqual((self.local_skill / manage.MANIFEST).read_bytes(), original)
        self.assertFalse((self.project / "AGENTS.md").exists())
        self.assertFalse(any(self.project.glob(".agents/.advisor-transaction-*")))
        self.shell("install", "--project", str(self.project), "--persistent")
        self.assertIn(manage.BLOCK, (self.project / "AGENTS.md").read_bytes())

    def test_doctor_diagnoses_configuration_and_discovery(self):
        args = ("--project", str(self.project))
        self.shell("install", *args, "--persistent")
        cli = self.local_skill / "bin/codex-advisor"
        def doctor():
            return subprocess.run([cli, "doctor"], env=self.env, cwd=self.project,
                                  text=True, capture_output=True, timeout=15)
        result = doctor()
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertTrue(report["codex"]["native_model_flag"])
        self.assertEqual(report["codex"]["subagents_in_current_session"], "unknown")
        self.assertFalse(report["codex"]["custom_slash_commands"])
        self.assertTrue(report["installations"]["project"]["persistent"])
        (self.settings / "config.toml").write_text("[malformed")
        result = doctor()
        self.assertEqual(result.returncode, 1)
        self.assertIn("Invalid TOML", json.loads(result.stdout)["advisor"]["problem"])

    def test_workspace_lock_blocks_concurrent_changes(self):
        self.shell("install")
        with manage.locked(self.global_skill.parent):
            self.shell("uninstall", code=2)
        self.assertTrue(self.global_skill.exists())
        self.shell("uninstall")
