"""Synthetic registry and an isolated fake Codex executable."""

import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = """\
[models.fixture-economy]
efforts = ["low"]
capability = 1
cost = 1
tools = true
availability = "confirmed"
categories = ["trivial", "routine"]

[models.fixture-balanced]
efforts = ["medium"]
capability = 2
cost = 2
tools = true
availability = "confirmed"
context_tokens = 4000
context_source = "Synthetic test fixture"
agent = "fixture_review"

[models.fixture-expert]
efforts = ["high", "xhigh"]
capability = 3
cost = 3
tools = true
availability = "confirmed"
agent = "fixture_review"

[models.fixture-unknown]
efforts = ["low"]
capability = 3
cost = 1
tools = true
"""


def fake_codex(path, version="0.177.4", help_ok=True):
    help_text = "--model <MODEL> app-server features" if help_ok else "--model <MODEL>"
    path.write_text(f"""#!/bin/sh
case "$1" in
    --version) printf '%s\\n' 'codex-cli {version}' ;;
    --help) printf '%s\\n' '{help_text}' ;;
    *) exit 91 ;;
esac
""")
    path.chmod(0o755)


def environment(root, real=False):
    home = root / "home with spaces"
    user_config = home / ".config" / "codex-advisor"
    codex_home = home / "custom codex home"
    project = root / "project with spaces"
    fake_bin = root / "fixture bins"
    for folder in (user_config, codex_home, project, fake_bin):
        folder.mkdir(parents=True)
    path = os.environ["PATH"] if real else str(fake_bin)
    env = {"PATH": path, "HOME": str(home), "CODEX_HOME": str(codex_home),
           "XDG_CONFIG_HOME": str(user_config.parent), "LANG": "C"}
    if not real:
        for command in ("bash", "dirname", "python3"):
            (fake_bin / command).symlink_to(shutil.which(command))
        fake_codex(fake_bin / "codex")
    assert shutil.which("bash", path=path)
    return env, project, user_config, codex_home, fake_bin
