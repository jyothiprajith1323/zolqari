"""Strict, declarative Advisor configuration."""

import os
import re
import stat
import tempfile
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

VERSION = "0.1.0"
EFFORTS = ("none", "minimal", "low", "medium", "high", "xhigh", "max", "ultra")
CATEGORIES = (
    "trivial", "routine", "moderate", "complex", "architecture",
    "security", "debugging", "verification",
)
LEVELS = ("routine", "moderate", "complex")
MODEL_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/-]{0,127}", re.ASCII)
AGENT_ID = re.compile(r"[a-z][a-z0-9_-]{0,63}", re.ASCII)
APP = "codex-advisor"
LIMIT = 64 * 1024


class AdvisorError(ValueError):
    """A user-actionable Advisor failure."""


@dataclass(frozen=True)
class Model:
    efforts: tuple[str, ...]
    capability: int
    cost: int
    tools: bool
    availability: str = "unknown"
    categories: tuple[str, ...] = ()
    context_tokens: int | None = None
    context_source: str | None = None
    agent: str | None = None


@dataclass(frozen=True)
class Config:
    enabled: bool = True
    mode: str = "advisory"
    preferred_model: str | None = None
    efforts: dict = field(default_factory=dict)
    thresholds: dict = field(default_factory=lambda: {"moderate": 2, "complex": 4})
    max_escalations: int = 2
    review: str = "high-risk"
    logging: str = "off"
    models: dict[str, Model] = field(default_factory=dict)


def config_home():
    xdg = Path(os.environ.get("XDG_CONFIG_HOME", ""))
    return (xdg if xdg.is_absolute() else Path.home() / ".config") / APP


def project_root(cwd):
    for path in (cwd, *cwd.parents):
        if (path / ".git").exists():
            return path
    return cwd


def model_id(value):
    if not isinstance(value, str) or not MODEL_ID.fullmatch(value) or ".." in value:
        raise AdvisorError("Expected a model identifier such as provider/model")
    return value


def read_toml(path):
    if path.is_symlink():
        raise AdvisorError(f"Refusing symbolic link for {path.name}")
    if not path.exists():
        return {}
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as source:
        if not stat.S_ISREG(os.fstat(source.fileno()).st_mode):
            raise AdvisorError(f"{path.name} must be a regular file")
        data = source.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise AdvisorError(f"{path.name} exceeds {LIMIT} bytes")
    try:
        return tomllib.loads(data.decode())
    except (UnicodeError, tomllib.TOMLDecodeError):
        raise AdvisorError(f"Invalid TOML in {path.name}") from None


def fields(data, allowed, label):
    if not isinstance(data, dict) or data.keys() - allowed:
        raise AdvisorError(f"{label} must be a table with recognized keys")


def integer(value, lo, hi, label):
    if type(value) is not int or not lo <= value <= hi:
        raise AdvisorError(f"{label} must be an integer from {lo} to {hi}")
    return value


def choice(value, options, label):
    if not isinstance(value, str) or value not in options:
        raise AdvisorError(f"{label} must be one of {', '.join(options)}")
    return value


def boolean(value, label):
    if type(value) is not bool:
        raise AdvisorError(f"{label} must be true or false")
    return value


def options_list(value, options, label, allow_empty=False):
    if not isinstance(value, list) or (not value and not allow_empty):
        raise AdvisorError(f"{label} must be an array of supported values")
    result = tuple(choice(item, options, label) for item in value)
    if len(result) != len(set(result)):
        raise AdvisorError(f"{label} contains a duplicate")
    return result


def parse_models(table):
    if not isinstance(table, dict):
        raise AdvisorError("models must be a table")
    registry = {}
    required = {"efforts", "capability", "cost", "tools"}
    optional = {"availability", "categories", "context_tokens", "context_source", "agent"}
    for name, values in table.items():
        model_id(name)
        fields(values, required | optional, "model entry")
        if required - values.keys():
            raise AdvisorError("Each model needs efforts, capability, cost, and tools")
        context = values.get("context_tokens")
        source = values.get("context_source")
        if context is not None:
            integer(context, 1, 100_000_000, "context_tokens")
            if not isinstance(source, str) or not source.strip() or len(source) > 240:
                raise AdvisorError("context_tokens requires a short context_source")
        elif source is not None:
            raise AdvisorError("context_source requires context_tokens")
        agent = values.get("agent")
        if agent is not None and (not isinstance(agent, str) or not AGENT_ID.fullmatch(agent)):
            raise AdvisorError("agent must be a Codex custom agent name")
        registry[name] = Model(
            options_list(values["efforts"], EFFORTS, "model efforts"),
            integer(values["capability"], 1, 3, "model capability"),
            integer(values["cost"], 1, 100, "model cost"),
            boolean(values["tools"], "model tools"),
            choice(values.get("availability", "unknown"),
                   ("confirmed", "unknown", "unavailable"), "model availability"),
            options_list(values.get("categories", []), CATEGORIES, "model categories", True),
            context, source, agent,
        )
    return registry


def parse_layer(data, project=False):
    allowed = {
        "enabled", "mode", "preferred_model", "efforts", "thresholds",
        "max_escalations", "review", "logging",
    }
    fields(data, allowed if project else allowed | {"models"}, "configuration")
    result = {}
    for key, value in data.items():
        if key == "enabled":
            result[key] = boolean(value, key)
        elif key == "preferred_model":
            result[key] = model_id(value)
        elif key == "max_escalations":
            result[key] = integer(value, 0, 2, key)
        elif key == "thresholds":
            fields(value, {"moderate", "complex"}, key)
            result[key] = {k: integer(v, 1, 20, f"thresholds.{k}") for k, v in value.items()}
        elif key == "efforts":
            fields(value, set(CATEGORIES), key)
            result[key] = {k: choice(v, EFFORTS, f"efforts.{k}") for k, v in value.items()}
        elif key == "models":
            result[key] = parse_models(value)
        else:
            choices = {
                "mode": ("advisory", "automatic"),
                "review": ("high-risk", "always"),
                "logging": ("off", "stderr"),
            }
            result[key] = choice(value, choices[key], key)
    return result


def load_config(cwd, control=None):
    defaults = Config()
    user = parse_layer(read_toml(config_home() / "config.toml"))
    project = parse_layer(read_toml(project_root(cwd) / ".codex-advisor.toml"), project=True)
    if control is None:
        control = read_toml(config_home() / "state.toml")
    fields(control, {"enabled", "mode"}, "Advisor state")
    if "enabled" in control:
        boolean(control["enabled"], "state enabled")
    if "mode" in control:
        choice(control["mode"], ("advisory", "automatic"), "state mode")
    merged = {**user, **project}
    merged["enabled"] = control.get("enabled", user.get("enabled", True)) and project.get("enabled", True)
    user_mode = control.get("mode", user.get("mode", defaults.mode))
    merged["mode"] = "automatic" if user_mode == project.get("mode", user_mode) == "automatic" else "advisory"
    merged["logging"] = user.get("logging", "off") if project.get("logging") != "off" else "off"
    merged["review"] = "always" if "always" in (user.get("review"), project.get("review")) else "high-risk"
    merged["thresholds"] = defaults.thresholds | user.get("thresholds", {}) | project.get("thresholds", {})
    merged["efforts"] = user.get("efforts", {}) | project.get("efforts", {})
    if merged["thresholds"]["moderate"] >= merged["thresholds"]["complex"]:
        raise AdvisorError("thresholds.moderate must be lower than thresholds.complex")
    if "preferred_model" in merged and merged["preferred_model"] not in merged.get("models", {}):
        raise AdvisorError("preferred_model must reference the user model registry")
    return Config(**merged)


def atomic_write(path, data, mode=0o600):
    temp = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
            temp = Path(handle.name)
            os.fchmod(handle.fileno(), mode)
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp, path)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)


def set_state(cwd, action):
    state = {"enabled": action != "off"}
    if action != "off":
        state["mode"] = "automatic" if action == "auto" else "advisory"
    config = load_config(cwd, control=state)
    root = config_home()
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    path = root / "state.toml"
    read_toml(path)
    data = f"enabled = {'false' if action == 'off' else 'true'}\n"
    if "mode" in state:
        data += f'mode = "{state["mode"]}"\n'
    atomic_write(path, data.encode())
    return config
