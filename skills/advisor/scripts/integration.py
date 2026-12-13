"""Local diagnostics and portable Codex discovery paths."""

import hashlib
import json
import math
import stat
import os
import platform
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from config import APP, AdvisorError, project_root, read_toml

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
LEGACY_FILES = (
    "SKILL.md", "bin/codex-advisor", "references/handoff.md",
    "scripts/config.py", "scripts/integration.py", "scripts/main.py", "scripts/policy.py",
)
AGENT_FILES = (
    "references/agents/advisor_diagnosis.toml", "references/agents/advisor_security.toml",
)
FILES = LEGACY_FILES + AGENT_FILES
MARKETPLACE = "codex-advisor-local"
PLUGIN_ID = f"{APP}@{MARKETPLACE}"
PLUGIN_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"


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


def contents(root, inventory=FILES, *, source=False):
    files = {}
    for item in root.rglob("*"):
        name = item.relative_to(root).as_posix()
        if source and item.relative_to(root).parts[:2] == ("scripts", "__pycache__"):
            continue
        if item.is_symlink():
            raise AdvisorError(f"Preserving unexpected symbolic link: {item}")
        if item.is_dir():
            if not any(path.startswith(f"{name}/") for path in inventory):
                raise AdvisorError(f"Preserving unexpected directory: {item}")
            continue
        if name == MANIFEST:
            continue
        if name not in inventory:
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


def native_cache():
    """Report this marketplace's local package, independently of active session policy."""
    cache = codex_home() / "plugins" / "cache" / MARKETPLACE / APP
    entry = {"id": PLUGIN_ID, "cached_versions": [], "session_enabled": "unknown"}
    try:
        if any(path.is_symlink() for path in (cache, *cache.parents)):
            raise AdvisorError("Plugin cache has a symbolic link in its path.")
        if cache.is_dir():
            for candidate in sorted(cache.iterdir()):
                if not re.fullmatch(r"\d+\.\d+\.\d+", candidate.name) or candidate.is_symlink():
                    continue
                manifest = regular(candidate / "plugin.json", limit=32_768)
                if manifest is None:
                    continue
                data = json.loads(manifest[0])
                skill = candidate / "skills" / "advisor" / "SKILL.md"
                if (isinstance(data, dict) and data.get("name") == APP
                        and data.get("version") == candidate.name and data.get("$schema") == PLUGIN_SCHEMA
                        and all(not path.is_symlink() for path in (skill.parent, skill.parent.parent))
                        and regular(skill) is not None):
                    entry["cached_versions"].append(candidate.name)
    except (OSError, ValueError):
        entry["issue"] = "Could not inspect the local plugin cache. Check Codex /plugins."
    return entry


def probe():
    search_path = os.pathsep.join(part for part in os.get_exec_path() if Path(part).is_absolute())
    binary = shutil.which("codex", path=search_path) if search_path else None
    result = {
        "version": None, "supported": False, "platform": platform_name(),
        "minimum_tested_version": ".".join(map(str, MIN_CODEX)),
        "native_model_flag": False, "reasoning_configuration": False,
        "session_model_picker": False, "skills": False, "custom_slash_commands": False,
        "native_plugin_cli": False,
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
        "native_plugin_cli": bool(re.search(r"(?m)^\s+plugin\s+Manage Codex plugins", help_text)),
    }


def linux_resources():
    result = {}
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            key, _, value = line.partition(":")
            if key in ("MemTotal", "MemAvailable"):
                result[key] = int(value.split()[0]) * 1024
    except (OSError, ValueError, IndexError):
        pass
    try:
        root = Path("/sys/fs/cgroup")
        for line in Path("/proc/self/cgroup").read_text().splitlines():
            if line.startswith("0::/"):
                relative = Path(line[5:])
                if not relative.is_absolute() and ".." not in relative.parts:
                    current = root / relative
                    break
        else:
            return result
        # A child cgroup can inherit a tighter CPU or memory limit from an ancestor.
        for group in (current, *current.parents):
            if group == root.parent:
                break
            try:
                quota, period = (group / "cpu.max").read_text().split()
                if quota != "max" and int(period) > 0:
                    cores = int(quota) / int(period)
                    result["cpu_quota_cores"] = min(cores, result.get("cpu_quota_cores", cores))
            except (OSError, ValueError):
                pass
            try:
                limit, used = ((group / name).read_text().strip() for name in ("memory.max", "memory.current"))
                if limit != "max":
                    ceiling = int(limit)
                    headroom = max(0, ceiling - int(used))
                    result["memory_cgroup_limit_bytes"] = min(ceiling, result.get("memory_cgroup_limit_bytes", ceiling))
                    result["memory_cgroup_headroom_bytes"] = min(headroom, result.get("memory_cgroup_headroom_bytes", headroom))
            except (OSError, ValueError):
                pass
    except OSError:
        pass
    return result


def resource_snapshot():
    cpus = os.cpu_count()
    try:
        affinity = len(os.sched_getaffinity(0))
    except (AttributeError, OSError):
        affinity = None
    counts = None
    host = {}
    if platform.system() == "Linux":
        host = linux_resources()
        buckets = {
            "codex": {"codex"},
            "build_drivers": {"cargo", "make", "gmake", "cmake", "ninja", "ninja-build", "bazel"},
            "compiler_workers": {"rustc", "cc1", "cc1plus", "gcc", "g++", "clang", "clang++", "ld", "ld.lld"},
        }
        try:
            counts = dict.fromkeys(buckets, 0)
            for proc in Path("/proc").iterdir():
                if not proc.name.isascii() or not proc.name.isdigit():
                    continue
                try:
                    if proc.stat().st_uid == os.getuid():
                        name = (proc / "comm").read_text(errors="replace").strip()
                        for bucket, names in buckets.items():
                            counts[bucket] += name in names
                except OSError:
                    continue
        except OSError:
            counts = None
    available = host.get("MemAvailable")
    headroom = host.get("memory_cgroup_headroom_bytes")
    contention = []
    if counts and counts["codex"] > 1:
        contention.append("Multiple visible Codex processes may compete for resources.")
    if counts and (counts["build_drivers"] or counts["compiler_workers"]):
        contention.append("Visible build activity. Verify ownership and available build slots before starting another build.")
    if headroom is not None and headroom < 256 * 1024 * 1024:
        contention.append("Less than 256 MiB of memory headroom in a cgroup ancestor.")
    return {
        "logical_cpus": cpus, "affinity_cpus": affinity, "cpu_quota_cores": host.get("cpu_quota_cores"),
        "memory_total_bytes": host.get("MemTotal"), "memory_available_bytes": available,
        "memory_cgroup_limit_bytes": host.get("memory_cgroup_limit_bytes"),
        "memory_cgroup_headroom_bytes": headroom, "process_counts": counts,
        "process_scope": "Same UID, visible PID namespace, executable names only. Counts are process indicators.",
        "potential_contention": contention,
    }


def mcp_inventory(cwd):
    layers = {"user": codex_home() / "config.toml"}
    root = project_root(cwd)
    directories = [path for path in (cwd, *cwd.parents) if root == path or root in path.parents]
    for index, directory in enumerate(reversed(directories)):
        layers[f"project_{index + 1}"] = directory / ".codex" / "config.toml"
    result = {}
    for layer, path in layers.items():
        try:
            if layer != "user" and path.parent.is_symlink():
                raise AdvisorError("Project Codex directory is a symbolic link.")
            config = read_toml(path)
            servers = config.get("mcp_servers", {})
            if not isinstance(servers, dict):
                raise AdvisorError("MCP configuration must be a table.")
        except (OSError, AdvisorError):
            result[layer] = {"issue": "Could not read MCP configuration."}
            continue
        if not servers:
            continue
        entries = {}
        for index, (name, server) in enumerate(servers.items()):
            label = name if re.fullmatch(r"[A-Za-z0-9_-]{1,64}", name) else f"(redacted {index + 1})"
            if not isinstance(server, dict):
                entries[label] = {"configuration": "invalid"}
                continue
            enabled = server.get("enabled", True)
            command = server.get("command")
            stdio = isinstance(command, str) and bool(command)
            http = isinstance(server.get("url"), str) and bool(server["url"])
            timeout = server.get("startup_timeout_sec")
            valid_timeout = (timeout is None or (type(timeout) is int and timeout > 0)
                             or (type(timeout) is float and math.isfinite(timeout) and timeout > 0))
            environment = server.get("env")
            search = environment.get("PATH") if isinstance(environment, dict) else None
            executable = bool(shutil.which(command, path=search if isinstance(search, str) else None)) if stdio else None
            entries[label] = {
                "enabled_in_layer": enabled if type(enabled) is bool else None,
                "transport": "stdio" if stdio else "http" if http else None,
                "startup_timeout_sec": timeout if valid_timeout else None,
                "configuration": ("invalid" if type(enabled) is not bool or (stdio and http)
                                  or not valid_timeout else "declared" if stdio or http else "override or incomplete"),
                "executable_discoverable": executable,
                "health": "not probed",
            }
        result[layer] = entries
    return {"layers": result,
            "scope": "Static declarations only. Project trust, profile, managed settings, plugin servers and session overrides may differ.",
            "runtime_health": "Inspect Codex /mcp or the connected client's MCP status."}


def read_manifest(root):
    try:
        manifest = regular(root / MANIFEST, limit=32_768)
        if manifest is None:
            raise ValueError
        data = json.loads(manifest[0])
        if set(data) != {"owner", "schema", "version", "files", "instructions", "created", "activation_key"}:
            raise ValueError
        if data["owner"] != APP or type(data["schema"]) is not int or data["schema"] not in (1, 2):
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
        expected = LEGACY_FILES if data["schema"] == 1 else FILES
        if not isinstance(data["files"], dict) or set(data["files"]) != set(expected):
            raise ValueError
        if any(not re.fullmatch(r"[a-f0-9]{64}", item) for item in data["files"].values()):
            raise ValueError
    except (OSError, TypeError, ValueError, UnicodeError):
        raise AdvisorError("Existing advisor ownership manifest is invalid.") from None
    return data
