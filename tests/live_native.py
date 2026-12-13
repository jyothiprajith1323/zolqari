"""Exercise the real local marketplace without credentials or a model provider."""

import json
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

from fixtures import ROOT, environment
from live_codex import discover, run

sys.path.insert(0, str(ROOT / "scripts"))
from package_plugin import package
from config import APP, VERSION
from integration import MARKETPLACE, PLUGIN_ID

SKILL_NAME = f"{APP}:advisor"


def install(binary, env, cwd, marketplace):
    run([binary, "plugin", "marketplace", "add", str(marketplace)], env, cwd)
    command = [binary, "plugin", "add", PLUGIN_ID, "--json"]
    return json.loads(run(command, env, cwd))


def native_check(binary, root):
    env, cwd, settings, home, _ = environment(root, real=True)
    version = run([binary, "--version"], env, cwd).strip()
    native_config = home / "config.toml"
    native_config.write_text('# Fixture comment\napproval_policy = "on-request"\nsandbox_mode = "read-only"\n')
    profile = home / "fixture.config.toml"
    profile.write_text('model_reasoning_effort = "low"\n')
    instructions = home / "AGENTS.md"
    guidance = b"# Fixture guidance\nFor difficult work, use the `codex-advisor:advisor` skill.\n"
    instructions.write_bytes(guidance)
    prefs = settings / "config.toml"
    prefs.write_text("max_escalations = 1\n")

    def codex(*args):
        return run([binary, *args], env, cwd)

    def remove():
        codex("plugin", "remove", PLUGIN_ID)
        codex("plugin", "marketplace", "remove", MARKETPLACE)

    marketplace = package(root / "market space")
    codex("plugin", "marketplace", "add", str(marketplace))
    catalog = json.loads(codex("plugin", "list", "--marketplace", MARKETPLACE, "--available", "--json"))
    assert any(p["pluginId"] == PLUGIN_ID and not p["installed"] for p in catalog["available"])
    result = json.loads(codex("plugin", "add", PLUGIN_ID, "--json"))
    cached = Path(result["installedPath"])
    installed_skill = cached / "skills/advisor/SKILL.md"
    for _ in range(2):
        matching = [s for s in discover(binary, env, cwd) if s["name"] == SKILL_NAME]
        assert len(matching) == 1 and matching[0]["enabled"] and matching[0]["pluginId"] == PLUGIN_ID
        assert Path(matching[0]["path"]) == installed_skill
    prompt = codex("debug", "prompt-input", "Fixture task")
    assert "Fixture guidance" in prompt and f"- {SKILL_NAME}: (file:" in prompt
    helper = installed_skill.parent / "bin/codex-advisor"
    doctor = json.loads(run([helper, "doctor"], env, cwd))
    assert doctor["plugin"]["cached_versions"] == [VERSION] and doctor["codex"]["native_plugin_cli"]
    assert json.loads(run([helper, "quality"], env, cwd))["policy"] == "quality"

    # A replacement and rollback use separate, immutable local marketplace exports.
    newer = package(root / "candidate")
    manifest = newer / f"plugins/{APP}/plugin.json"
    candidate = json.loads(manifest.read_bytes())
    candidate["version"] = "99.0.0"
    manifest.write_text(json.dumps(candidate))
    remove()
    assert install(binary, env, cwd, newer)["version"] == "99.0.0"
    remove()
    failed = subprocess.run([binary, "plugin", "marketplace", "add", str(root / "absent")],
                            env=env, cwd=cwd, capture_output=True, timeout=30)
    assert failed.returncode != 0
    assert install(binary, env, cwd, marketplace)["version"] == VERSION
    assert json.loads(run([helper, "status"], env, cwd))["policy"] == "quality"
    remove()
    assert not cached.exists()
    assert not any(s["name"] == SKILL_NAME for s in discover(binary, env, cwd))
    remaining = tomllib.loads(native_config.read_text())
    assert remaining.get("approval_policy") == "on-request" and remaining.get("sandbox_mode") == "read-only"
    assert "# Fixture comment" in native_config.read_text()
    assert instructions.read_bytes() == guidance and prefs.read_text() == "max_escalations = 1\n"
    assert profile.read_text() == 'model_reasoning_effort = "low"\n'
    print(f"{version}: native marketplace discovery, installation, prompt context, persisted mode, replacement, rollback, removal, and config preservation passed.")


if __name__ == "__main__":
    binary = shutil.which("codex")
    if binary is None:
        raise SystemExit("Native integration requires a real Codex installation.")
    with tempfile.TemporaryDirectory(prefix="advisor-native-") as temp:
        native_check(binary, Path(temp).resolve())
