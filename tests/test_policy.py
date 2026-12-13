import json
import os
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from dataclasses import replace
from pathlib import Path

from fixtures import REGISTRY, ROOT, environment
from scenarios import SCENARIOS, registry_config

from config import Config, project_root
from integration import mcp_inventory
from policy import classify, decide, usage_status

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
        self.assertEqual(decide(config, objective, native=True)["delegation"], "advisory_only")
        authorized = decide(config, objective, native=True, active_specialists=0)
        self.assertEqual(authorized["delegation"], "eligible_if_authorized")
        self.assertEqual(authorized["native_agent"], "fixture_review")
        self.assertEqual(authorized["execution"], "none")
        self.assertEqual(decide(Config(mode="automatic"), objective, native=True)["recommendation"]["model"], "current")

    def test_resource_slots_require_capacity_and_independent_work(self):
        config = replace(registry_config(), mode="automatic")
        args = ("Debug a deadlock",)
        full = decide(config, *args, native=True, active_specialists=1, independent=True, active_heavy_jobs=1)
        self.assertEqual(full["delegation"], "advisory_only")
        self.assertEqual(full["resources"]["max_heavy_jobs"]["available"], 0)
        raised = replace(config, resources={"max_specialists": 2, "max_heavy_jobs": 0})
        blocked = decide(raised, *args, native=True, active_specialists=1)
        self.assertEqual(blocked["delegation"], "advisory_only")
        self.assertEqual(blocked["resources"]["max_heavy_jobs"]["available"], 0)
        self.assertEqual(decide(raised, *args, native=True, active_specialists=1, independent=True)["delegation"],
                         "eligible_if_authorized")
        self.assertEqual(decide(config, "Fix a typo", native=True, active_specialists=0)["delegation"],
                         "advisory_only")

    def test_usage_thresholds_checkpoint_and_verification_floors(self):
        for remaining, mode, checkpoint in (
            (None, None, False), (0, "conservation", True), (14.99, "conservation", True),
            (15, "conservation", False), (23, "conservation", False), (29.99, "conservation", False),
            (30, "economy", False), (60, "economy", False), (60.01, "balanced", False),
        ):
            with self.subTest(remaining=remaining):
                info = usage_status(remaining)
                self.assertEqual((info["suggested_mode"], info["checkpoint"]), (mode, checkpoint))
        config = replace(registry_config(), mode="automatic", review="always")
        for remaining in (23, 50):
            route = decide(config, "Review authorization", remaining=remaining, native=True, active_specialists=0)
            self.assertEqual((route["recommendation"]["effort"], route["delegation"]), ("high", "advisory_only"))
            self.assertIn("trust boundaries", route["verification"])
            self.assertIn("second check", route["verification"])
        low = decide(config, "Review authorization", remaining=14, operating_mode="quality")
        self.assertEqual((low["effective_policy"], low["action"]), ("conservation", "checkpoint"))
        essential = decide(config, "Review authorization", remaining=14, essential=True)
        self.assertEqual((essential["effective_policy"], essential["action"]), ("conservation", "start"))
        self.assertEqual(decide(config, "Fix a typo", remaining=0, event="quota")["action"], "stop")
        self.assertEqual(decide(config, "Fix a typo", remaining=0, event="pass")["action"], "complete")

    def test_verification_and_complex_categories(self):
        config = registry_config()
        verification = decide(config, "Perform final verification")
        self.assertEqual(verification["task"]["category"], "verification")
        self.assertEqual(verification["recommendation"]["model"], "fixture-balanced")
        self.assertEqual(decide(config, "Optimize a complex algorithm")["task"]["category"], "complex")

    def test_presets_and_observed_usage(self):
        config = registry_config()

        def outcome(policy, task, **kwargs):
            return decide(replace(config, policy=policy), task, **kwargs)

        task = "Implement an endpoint"
        self.assertNotIn("second check", outcome("economy", task)["verification"])
        self.assertIn("second check", outcome("quality", task)["verification"])
        self.assertEqual(outcome("auto", "Rename a variable")["effective_policy"], "economy")
        self.assertEqual(outcome("auto", task)["effective_policy"], "balanced")
        self.assertEqual(outcome("auto", task, usage_constrained=True)["effective_policy"], "economy")
        risk = "Debug a deadlock"
        limited = decide(replace(config, mode="automatic"), risk, usage_constrained=True, native=True)
        self.assertEqual(limited["effective_policy"], "quality")
        self.assertEqual(limited["recommendation"]["effort"], "high")
        self.assertEqual(limited["delegation"], "advisory_only")
        self.assertEqual(decide(replace(config, mode="automatic"), risk, event="quota")["action"], "stop")
        self.assertEqual(decide(replace(config, mode="automatic", max_escalations=0), risk,
                                native=True)["delegation"], "advisory_only")

    def test_root_ignores_placeholder_git_directories(self):
        with tempfile.TemporaryDirectory() as temp:
            parent = Path(temp).resolve()
            marker = parent / ".git"
            marker.mkdir()
            cwd = parent / "project"
            cwd.mkdir()
            self.assertEqual(project_root(cwd), cwd)
            (marker / "HEAD").write_text("ref: refs/heads/main\n")
            self.assertEqual(project_root(cwd), parent)
            (cwd / ".git").write_text("gitdir: /fixture/worktree\n")
            self.assertEqual(project_root(cwd), cwd)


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

    def test_presets_persist_through_fresh_processes_and_legacy_state_loads(self):
        state = self.config / "state.toml"
        state.write_text('enabled = true\nmode = "automatic"\n')
        self.assertEqual(json.loads(self.cli("status").stdout)["policy"], "auto")
        for command in ("economy", "quality", "conservation", "auto", "balanced"):
            self.cli(command)
            self.assertEqual(json.loads(self.cli("explain").stdout)["policy"], command)
        self.assertEqual(state.read_text(), 'enabled = true\nmode = "advisory"\n')
        self.cli("off")
        self.assertFalse(json.loads(self.cli("status").stdout)["enabled"])
        state.write_text('enabled = true\nmode = "automatic"\npolicy = "quality"\n')
        self.cli("validate", ok=False)

    def test_configuration_validation_and_overrides(self):
        options = self.project / ".codex-advisor.toml"
        for bad in ("max_escalations = true", "max_escalations = 17", "enabled = 1", "unknown = true",
                    "[resources]\nmax_heavy_jobs = -1", "[resources]\nmax_specialists = true",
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

    def test_project_cannot_raise_the_user_escalation_ceiling(self):
        self.preferences.write_text("max_escalations = 0\n")
        (self.project / ".codex-advisor.toml").write_text("max_escalations = 2\n")
        self.assertEqual(json.loads(self.cli("status").stdout)["max_escalations"], 0)

    def test_resource_configuration_and_usage_observations(self):
        preferences = self.project / ".codex-advisor.toml"
        preferences.write_text("max_escalations = 5\n[resources]\nmax_specialists = 3\nmax_heavy_jobs = 2\n")
        status = json.loads(self.cli("status").stdout)
        self.assertEqual(status["resource_limits"], {"max_specialists": 1, "max_heavy_jobs": 1})
        self.assertEqual(status["max_escalations"], 2)
        self.preferences.write_text("max_escalations = 4\n[resources]\nmax_specialists = 2\nmax_heavy_jobs = 3\n")
        status = json.loads(self.cli("status", "--remaining-percent", "23", "--active-heavy-jobs", "2").stdout)
        self.assertEqual(status["max_escalations"], 4)
        self.assertEqual(status["resources"]["max_heavy_jobs"], {"limit": 2, "active": 2, "available": 0})
        self.assertEqual(status["resources"]["max_specialists"]["available"], None)
        self.assertEqual(status["usage"]["source"], "user-supplied")
        route = json.loads(self.cli("plan", "Implement a feature", "--remaining-percent", "23",
                                    "--policy", "quality").stdout)
        self.assertEqual(route["effective_policy"], "quality")
        for invalid in ("nan", "inf", "101", "-1"):
            self.cli("budget", "--remaining-percent", invalid, ok=False)
        self.cli("status", "--active-specialists", "-1", ok=False)

    def test_doctor_mcp_inventory_redacts_configuration_and_does_not_start_servers(self):
        project = self.project / ".codex"
        project.mkdir()
        (project / "config.toml").write_text(
            '[mcp_servers.fixture_stdio]\ncommand = "/missing/secret-mcp-executable"\n'
            'args = ["private-command-argument"]\n'
            '[mcp_servers.fixture_stdio.env]\nTOKEN = "private-token"\n'
            '[mcp_servers.fixture_http]\nurl = "https://example.invalid/private-url"\n'
            '[mcp_servers.fixture_disabled]\nenabled = false\n'
        )
        with patch.dict(os.environ, self.env, clear=True):
            inventory = mcp_inventory(self.project)
        entries = inventory["layers"]["project_1"]
        self.assertFalse(entries["fixture_stdio"]["executable_discoverable"])
        self.assertEqual(entries["fixture_http"]["health"], "not probed")
        self.assertFalse(entries["fixture_disabled"]["enabled_in_layer"])
        for secret in ("secret-mcp-executable", "private-command-argument", "private-token", "private-url"):
            self.assertNotIn(secret, json.dumps(inventory))

    def test_nonregular_config_is_rejected(self):
        os.mkfifo(self.preferences)
        self.assertIn("regular file", self.cli("validate", ok=False).stderr)
