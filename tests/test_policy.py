import json
import os
import subprocess
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from fixtures import REGISTRY, ROOT, environment
from scenarios import SCENARIOS, registry_config

from config import Config
from policy import classify, decide

CLI = ROOT / "bin" / "codex-advisor"


class PolicyTests(unittest.TestCase):
    def test_representative_scenarios(self):
        config = registry_config()
        for objective, evidence, category, model, effort, action in SCENARIOS:
            with self.subTest(objective=objective):
                route = decide(config, objective, **evidence)
                self.assertEqual(route["task"]["category"], category)
                self.assertEqual(route["recommendation"]["model"], model)
                self.assertEqual(route["recommendation"]["effort"], effort)
                self.assertEqual(route["action"], action)
                self.assertTrue(route["verification"])
                self.assertEqual(route["execution"], "none")

    def test_matching_checks_prefs_tools_and_context(self):
        config = replace(registry_config(), preferred_model="fixture-expert")
        self.assertEqual(decide(config, "Rename a variable")["recommendation"]["model"], "fixture-expert")
        config = replace(config, preferred_model="fixture-unknown", efforts={"trivial": "medium"})
        self.assertEqual(decide(config, "Rename a variable")["recommendation"]["model"], "fixture-balanced")
        self.assertEqual(decide(config, "REST endpoint", context=4001)["recommendation"]["model"], "current")
        no_tools = replace(config.models["fixture-balanced"], tools=False)
        config = replace(config, models={"fixture-balanced": no_tools})
        self.assertEqual(decide(config, "REST endpoint")["recommendation"]["model"], "current")
        self.assertEqual(decide(config, "Implement API", selected="vendor/custom")["recommendation"]["model"], "vendor/custom")

    def test_risk_floor_and_thresholds(self):
        config = Config(thresholds={"moderate": 3, "complex": 5}, efforts={"architecture": "low"})
        self.assertEqual(classify("Implement endpoint", config).complexity, "routine")
        self.assertEqual(classify("Implement endpoint with API and database", config).complexity, "moderate")
        route = decide(config, "Distributed system architecture")
        self.assertEqual(route["recommendation"]["effort"], "high")
        new_risk = decide(config, "Fix a typo", event="security")
        self.assertEqual(new_risk["task"]["risk"], "high")
        self.assertIn("trust boundaries", new_risk["verification"])

    def test_escalation_and_blockers(self):
        config = registry_config()
        evidence = dict(event="compiler", attempted=True, matched_failure=True)
        self.assertEqual(decide(config, "Fix a syntax error", event="compiler")["action"], "correct")
        self.assertEqual(decide(config, "Fix a syntax error", event="compiler", attempted=True)["action"], "stop")
        self.assertEqual(decide(config, "Fix a syntax error", **evidence)["action"], "escalate")
        self.assertEqual(decide(config, "Fix a syntax error", **evidence, used=2)["action"], "stop")
        self.assertEqual(decide(replace(config, max_escalations=0), "Rename a variable", **evidence)["action"], "stop")
        self.assertEqual(decide(config, "Investigate a deadlock", **evidence, used=1)["recommendation"]["effort"], "xhigh")
        for event in ("requirements", "environment", "permission", "quota"):
            self.assertEqual(decide(config, "Fix syntax error", event=event)["action"], "stop")
        self.assertEqual(decide(config, "Fix syntax error", event="pass")["action"], "complete")

    def test_advisory_only_fallback_and_native_gate(self):
        objective = "Debug a concurrency issue"
        advisory = decide(registry_config(), objective, native=True)
        self.assertEqual(advisory["delegation"], "advisory_only")
        self.assertIsNone(advisory["native_agent"])
        config = replace(registry_config(), mode="automatic")
        self.assertEqual(decide(config, objective)["delegation"], "advisory_only")
        authorized = decide(config, objective, native=True)
        self.assertEqual(authorized["delegation"], "eligible_if_authorized")
        self.assertEqual(authorized["native_agent"], "fixture_review")
        self.assertEqual(authorized["execution"], "none")
        self.assertEqual(decide(Config(mode="automatic"), objective, native=True)["recommendation"]["model"], "current")

    def test_verification_and_complex_categories(self):
        config = registry_config()
        verification = decide(config, "Perform final verification")
        self.assertEqual(verification["task"]["category"], "verification")
        self.assertEqual(verification["recommendation"]["model"], "fixture-balanced")
        self.assertEqual(decide(config, "Optimize a complex algorithm")["task"]["category"], "complex")


class CommandTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.env, self.project, self.config, _, _ = environment(Path(self.temp.name).resolve())
        self.preferences = self.config / "config.toml"

    def cli(self, *argv, data=None, ok=True):
        result = subprocess.run([str(CLI), *argv], env=self.env, cwd=self.project,
                                input=data, text=True, capture_output=True, timeout=15)
        self.assertEqual(result.returncode, 0 if ok else 2, result.stdout + result.stderr)
        return result

    def test_controls_preserve_preferences_and_respect_project(self):
        self.preferences.write_text("max_escalations = 1\n" + REGISTRY)
        initial = self.preferences.read_bytes()
        for command, enabled, mode in (("auto", True, "automatic"), ("off", False, "advisory"),
                                       ("on", True, "advisory")):
            result = json.loads(self.cli(command).stdout)
            self.assertEqual(result["enabled"], enabled)
            self.assertEqual(result["mode"], mode)
        self.assertEqual(self.preferences.read_bytes(), initial)
        self.assertEqual((self.config / "state.toml").stat().st_mode & 0o777, 0o600)
        (self.project / ".codex-advisor.toml").write_text('mode = "automatic"\nenabled = false\n')
        self.assertEqual(json.loads(self.cli("status").stdout)["mode"], "advisory")
        self.assertEqual(json.loads(self.cli("plan", "Rename a variable").stdout)["action"], "disabled")

    def test_configuration_validation_and_overrides(self):
        options = self.project / ".codex-advisor.toml"
        for bad in ("max_escalations = true", "max_escalations = 3", "enabled = 1", "unknown = true",
                    "preferred_model = 'bad identifier'", "preferred_model = 'unknown'",
                    "[thresholds]\nmoderate = 4", "[efforts]\ntrivial = 'overdrive'", "mode = 'yes'",
                    "[models.fixture-model]"):
            with self.subTest(bad=bad):
                options.write_text(bad)
                self.cli("validate", ok=False)
        options.write_text('[thresholds]\nmoderate = 3\ncomplex = 7\n[efforts]\nmoderate = "high"\n')
        self.preferences.write_text("max_escalations = 1\n" + REGISTRY)
        route = json.loads(self.cli("explain", "Implement REST endpoint").stdout)
        self.assertEqual(route["policy"]["complexity_thresholds"], {"moderate": 3, "complex": 7})
        self.assertEqual(route["recommendation"]["model"], "fixture-expert")
        self.preferences.write_text(REGISTRY.replace('fixture-expert]', '"../invalid"]'))
        self.cli("validate", ok=False)

    def test_registry_rejects_invalid_effort_and_unverified_context(self):
        for invalid in (REGISTRY.replace('"xhigh"', '"super"'), REGISTRY.replace('context_source = "Synthetic test fixture"', '')):
            self.preferences.write_text(invalid)
            self.cli("validate", ok=False)
        self.cli("plan", "Fix syntax error", "--selected-model", "--attack", ok=False)
        self.cli("plan", "Fix syntax error", "--selected-model=../bad", ok=False)
        self.cli("plan", "Fix syntax error", "--same-failure", ok=False)

    def test_privacy_logging_and_budget(self):
        self.preferences.write_text('logging = "stderr"\n')
        result = self.cli("plan", "--stdin", data="Fix a syntax error in a private example\n")
        self.assertNotIn("private example", result.stdout + result.stderr)
        self.assertEqual(set(json.loads(result.stderr)), {"category", "risk", "action"})
        self.assertEqual(list(self.config.iterdir()), [self.preferences])
        self.assertIn("unavailable", json.loads(self.cli("budget").stdout)["remaining_subscription_limits"])
        self.assertEqual(json.loads(self.cli("models").stdout)["models"], {})
        self.assertIn("plan", self.cli("help").stdout)

    def test_project_cannot_enable_logging_or_automatic_mode(self):
        (self.project / ".codex-advisor.toml").write_text('logging = "stderr"\nmode = "automatic"\n')
        status = json.loads(self.cli("status").stdout)
        self.assertEqual((status["logging"], status["mode"]), ("off", "advisory"))

    def test_nonregular_config_is_rejected(self):
        os.mkfifo(self.preferences)
        self.assertIn("regular file", self.cli("validate", ok=False).stderr)
