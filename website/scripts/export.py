"""Export browser policy constants and test vectors from the Python planner."""

import itertools
import json
import sys
from dataclasses import replace
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE.parent
sys.path.insert(0, str(ROOT / "scripts"))
from package_marketplace import build
from config import Config, LEVELS, EFFORTS, Model, VERSION
from policy import AMBIGUOUS, COMPONENTS, EFFORT, RULES, VERIFY, decide, usage_status

PRESETS = (
    "Rename a variable", "Fix a compiler error", "Generate unit tests", "Implement a REST endpoint",
    "Debug a Rust lifetime issue", "Investigate a concurrency bug", "Design a distributed system",
    "Perform a security review",
)
CATEGORIES = ("trivial", "routine", "moderate", "complex", "architecture", "security", "debugging", "verification")


def objective_category(objective, sensitivity, complexity):
    if sensitivity:
        return "security"
    if complexity != "auto":
        return complexity
    if objective in (PRESETS[1], PRESETS[4]):
        return "trivial" if objective == PRESETS[1] else "complex"
    return None


canonical = Config(mode="automatic")
fixtures = {
    "fixture-low": Model(("low",), 1, 1, True, "confirmed"),
    "fixture-medium": Model(("medium",), 2, 2, True, "confirmed"),
    "fixture-high": Model(("high", "xhigh"), 3, 3, True, "confirmed", agent="advisor_diagnosis"),
}

modes = ["auto", "balanced", "economy", "quality", "conservation"]
usage_bands = []
for percent in range(101):
    status = usage_status(percent)
    band = {"min": percent, "suggested_mode": status["suggested_mode"], "checkpoint": status["checkpoint"]}
    if not usage_bands or any(usage_bands[-1][key] != band[key] for key in ("suggested_mode", "checkpoint")):
        usage_bands.append(band)
payload = {
    "version": VERSION, "patterns": RULES, "components": COMPONENTS.pattern, "ambiguous": AMBIGUOUS.pattern,
    "effort": EFFORT, "verify": VERIFY, "thresholds": canonical.thresholds, "presets": PRESETS,
    "efforts": EFFORTS, "levels": LEVELS, "categories": CATEGORIES, "modes": modes,
    "maxEscalations": canonical.max_escalations, "maxSpecialists": canonical.resources["max_specialists"],
    "maxHeavy": canonical.resources["max_heavy_jobs"],
    "usage": usage_bands,
    "models": [{"name": name, "capability": model.capability, "efforts": model.efforts}
               for name, model in fixtures.items()],
}
expectations = []
for objective, mode, remaining, used, resources, models in itertools.product(
    (*PRESETS, "Unclear architectural requirement"), modes, (-1, 12, 23, 45, 80), (0, 1, 2), ("free", "busy"), (0, 3)
):
    category = objective_category(objective, False, "auto")
    config = replace(canonical, models={key: replace(value, agent="advisor_security")
                     if objective == PRESETS[-1] and value.agent else value
                     for key, value in fixtures.items() if value.capability <= models})
    route = decide(config, objective, category=category, remaining=None if remaining == -1 else remaining,
                   operating_mode=None if mode == "auto" else mode, active_specialists=int(resources == "busy"),
                   native=True, event="test" if used else "none", used=max(0, used - 1),
                   attempted=bool(used), matched_failure=bool(used))
    expectations.append({
        "input": dict(objective=objective, mode=mode, remaining=remaining, failures=used, resources=resources,
                      models=models, complexity="auto", sensitive=False),
        "expected": dict(category=route["task"]["category"], effort=route["recommendation"]["effort"],
                         effective=route["effective_policy"], action=route["action"], risk=route["task"]["risk"],
                         model=route["recommendation"]["model"], agent=route["native_agent"],
                         verification=route["verification"]),
    })

generated = SITE / "src/data/generated"
generated.mkdir(parents=True, exist_ok=True)
for name, data in (("policy", payload), ("expectations", expectations)):
    (generated / f"{name}.json").write_text(json.dumps(data, separators=(",", ":")) + "\n")
download_dir = SITE / "public/downloads"
build(download_dir, replace_generated=True)
