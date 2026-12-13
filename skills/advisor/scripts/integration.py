"""Local diagnostics and portable Codex discovery paths."""

import hashlib
import json
import stat
import os
import platform
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from config import APP, AdvisorError

MIN_CODEX = (0, 177, 4)
MANIFEST = ".codex-advisor-install.json"
START = b"<!-- codex-advisor:begin -->"
END = b"<!-- codex-advisor:end -->"
BLOCK = (b"\n\n" + START
         + b"\nFor engineering work with cross-component effects, difficult debugging, or security risk, "
           b"use the `advisor` skill when available. Follow its enabled state and keep the current "
           b"model unless the user changes it.\n"
         + END + b"\n")
INSTRUCTIONS = ("AGENTS.md", "AGENTS.override.md")
FILES = (
    "SKILL.md", "bin/codex-advisor", "references/handoff.md",
    "scripts/config.py", "scripts/integration.py", "scripts/main.py", "scripts/policy.py",
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def regular(path, limit=1_048_576):
    if not path.exists() and not path.is_symlink():
        return None
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as handle:
        meta = os.fstat(handle.fileno())
        if not stat.S_ISREG(meta.st_mode) or meta.st_size > limit:
            raise AdvisorError(f"Expected a small regular file: {path.name}")
        data = handle.read(limit + 1)
        if len(data) > limit:
            raise AdvisorError(f"Managed file exceeds size limit: {path.name}")
        return data, stat.S_IMODE(meta.st_mode) & 0o777


def contents(root):
    files = {}
    for item in root.rglob("*"):
        name = item.relative_to(root).as_posix()
        if item.is_symlink():
            raise AdvisorError(f"Preserving unexpected symbolic link: {item}")
        if item.is_dir():
            if not any(path.startswith(f"{name}/") for path in FILES):
                raise AdvisorError(f"Preserving unexpected directory: {item}")
            continue
        if name == MANIFEST:
            continue
        if name not in FILES:
            raise AdvisorError(f"Preserving unexpected file: {item}")
        data, mode = regular(item)
        if bool(mode & 0o111) != (name == "bin/codex-advisor"):
            raise AdvisorError(f"Preserving changed executable mode: {item}")
        files[name] = digest(data)
    return files


def platform_name():
    system = platform.system()
    if system == "Linux" and "microsoft" in platform.release().lower():
        return "WSL"
    return {"Darwin": "macOS"}.get(system, system)


def codex_home():
    return Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").absolute()


def skill_root(scope, project):
    return (Path.home() if scope == "global" else project) / ".agents" / "skills" / "advisor"


def probe():
    search_path = os.pathsep.join(part for part in os.get_exec_path() if Path(part).is_absolute())
    binary = shutil.which("codex", path=search_path) if search_path else None
    result = {
        "version": None, "supported": False, "platform": platform_name(),
        "minimum_tested_version": ".".join(map(str, MIN_CODEX)),
        "native_model_flag": False, "reasoning_configuration": False,
        "session_model_picker": False, "skills": False, "custom_slash_commands": False,
        "native_subagents_supported": False, "subagents_in_current_session": "unknown",
        "operation": "advisory",
    }
    if not binary:
        return result | {"problem": "Codex CLI is missing from PATH."}
    try:
        with tempfile.TemporaryDirectory(prefix="codex-advisor-probe-") as temp:
            env = {"PATH": search_path, "HOME": temp, "CODEX_HOME": temp, "LANG": "C"}
            kwargs = dict(cwd=temp, env=env, capture_output=True, text=True, timeout=5,
                          stdin=subprocess.DEVNULL, check=True)
            version = subprocess.run([binary, "--version"], **kwargs).stdout.strip()
            match = re.fullmatch(r"codex-cli (\d+)\.(\d+)\.(\d+)([-+][A-Za-z0-9.-]+)?", version)
            if match is None:
                return result | {"problem": "Unrecognized Codex version output."}
            numbers = tuple(map(int, match.groups()[:3]))
            suffix = match.group(4) or ""
            result["version"] = version.removeprefix("codex-cli ")
            if numbers < MIN_CODEX or (numbers == MIN_CODEX and suffix.startswith("-")):
                return result | {"problem": "Codex is older than the supported stable baseline."}
            help_text = subprocess.run([binary, "--help"], **kwargs).stdout
    except (OSError, subprocess.SubprocessError, UnicodeError):
        return result | {"problem": "Could not query local Codex version and help."}
    has_model = "--model <" in help_text
    if not has_model or "app-server" not in help_text or "features" not in help_text:
        return result | {"problem": "Codex help is missing expected CLI capabilities."}
    return result | {
        "supported": True, "native_model_flag": True, "reasoning_configuration": True,
        "session_model_picker": True, "skills": True, "native_subagents_supported": True,
    }


def read_manifest(root):
    try:
        manifest = regular(root / MANIFEST, limit=32_768)
        if manifest is None:
            raise ValueError
        data = json.loads(manifest[0])
        if set(data) != {"owner", "schema", "version", "files", "instructions", "created", "activation_key"}:
            raise ValueError
        if data["owner"] != APP or data["schema"] != 1 or type(data["schema"]) is not int:
            raise ValueError
        if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", data["version"]):
            raise ValueError
        if data["instructions"] not in (*INSTRUCTIONS, None) or type(data["created"]) is not bool:
            raise ValueError
        key = data["activation_key"]
        if data["instructions"] is None:
            if key is not None or data["created"]:
                raise ValueError
        elif not re.fullmatch(r"[a-f0-9]{64}", key):
            raise ValueError
        if not isinstance(data["files"], dict) or set(data["files"]) != set(FILES):
            raise ValueError
        if any(not re.fullmatch(r"[a-f0-9]{64}", item) for item in data["files"].values()):
            raise ValueError
    except (OSError, TypeError, ValueError, UnicodeError):
        raise AdvisorError("Existing advisor ownership manifest is invalid.") from None
    return data
