"""Explicit offline integration test against the actual installed Codex CLI."""

import json
import selectors
import shutil
import subprocess
import tempfile
from pathlib import Path

from fixtures import ROOT, environment


def run(cmd, env, cwd):
    return subprocess.run(cmd, env=env, cwd=cwd, text=True, capture_output=True,
                          timeout=30, check=True).stdout


def discover(binary, env, cwd):
    requests = (
        {"id": 1, "method": "initialize", "params": {"clientInfo": {"name": "advisor_smoke", "version": "0.1.0"}}},
        {"method": "initialized"},
        {"id": 2, "method": "skills/list", "params": {"cwds": [str(cwd)], "forceReload": True}},
    )
    with subprocess.Popen([binary, "app-server", "--listen", "stdio://"], env=env, cwd=cwd,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                          bufsize=0) as server, selectors.DefaultSelector() as selector:
        selector.register(server.stdout, selectors.EVENT_READ)
        try:
            for request in requests:
                server.stdin.write((json.dumps(request) + "\n").encode())
                if "id" not in request:
                    continue
                for _ in range(100):
                    if not selector.select(10):
                        raise AssertionError("Timed out waiting for a Codex app-server response.")
                    line = server.stdout.readline()
                    if not line:
                        raise AssertionError("Codex app-server stopped unexpectedly.")
                    reply = json.loads(line)
                    if reply.get("id") == request["id"]:
                        if "result" not in reply:
                            raise AssertionError("Codex app-server rejected the request.")
                        break
                else:
                    raise AssertionError("Missing Codex app-server response.")
            return [skill for entry in reply["result"]["data"] for skill in entry["skills"]]
        finally:
            server.terminate()
            try:
                server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server.kill()


def check():
    binary = shutil.which("codex")
    if binary is None:
        raise SystemExit("Live integration requires a real Codex installation.")
    with tempfile.TemporaryDirectory(prefix="codex-advisor-live-") as temp:
        env, cwd, _, codex_home, _ = environment(Path(temp).resolve(), real=True)
        version = run([binary, "--version"], env, cwd).strip()
        for scope, options, destination in (
            ("global", ["--global", "--allow-global-instructions"], Path(env["HOME"])),
            ("project", ["--project", str(cwd)], cwd),
        ):
            instructions = (codex_home if scope == "global" else cwd) / "AGENTS.md"
            instructions.write_bytes(b"# Existing fixture guidance\n")
            run(["bash", str(ROOT / "scripts/install.sh"), *options, "--persistent"], env, cwd)
            skill = destination / ".agents/skills/advisor/SKILL.md"
            discovered = [item for item in discover(binary, env, cwd) if item["name"] == "advisor"]
            assert len(discovered) == 1 and Path(discovered[0]["path"]) == skill
            assert discovered[0].get("enabled", True)
            prompt = run([binary, "debug", "prompt-input", "Fixture task"], env, cwd)
            assert "codex-advisor:begin" in prompt and "Existing fixture guidance" in prompt
            assert "- advisor: (file:" in prompt
            cli = skill.parent / "bin/codex-advisor"
            assert json.loads(run([cli, "doctor"], env, cwd))["installations"][scope]["persistent"]
            run(["bash", str(ROOT / "scripts/uninstall.sh"), *options], env, cwd)
            assert instructions.read_bytes() == b"# Existing fixture guidance\n"
            assert not any(item["name"] == "advisor" for item in discover(binary, env, cwd))
            prompt = run([binary, "debug", "prompt-input", "Fixture task"], env, cwd)
            assert "codex-advisor:begin" not in prompt and "- advisor: (file:" not in prompt
            print(f"{version}: {scope} skill discovery, prompt activation, and removal passed.")


if __name__ == "__main__":
    check()
