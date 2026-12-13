"""Representative offline routing decisions; none perform the described task."""

import sys
import tomllib

from fixtures import REGISTRY, ROOT

sys.path.insert(0, str(ROOT / "skills" / "advisor" / "scripts"))
from config import Config, parse_models
from policy import decide

SCENARIOS = (
    ("Rename a variable", {}, "trivial", "fixture-economy", "low", "start"),
    ("Fix a simple syntax error", {}, "trivial", "fixture-economy", "low", "start"),
    ("Generate unit tests", {}, "routine", "fixture-economy", "low", "start"),
    ("Implement a REST endpoint", {}, "moderate", "fixture-balanced", "medium", "start"),
    ("Debug a concurrency issue", {}, "debugging", "fixture-expert", "high", "start"),
    ("Investigate a memory leak", {}, "debugging", "fixture-expert", "high", "start"),
    ("Design a distributed system", {}, "architecture", "fixture-expert", "high", "start"),
    ("Perform a security review", {}, "security", "fixture-expert", "high", "start"),
    ("Diagnose repeated test failures", {"event": "test", "attempted": True, "matched_failure": True},
     "debugging", "fixture-expert", "high", "escalate"),
    ("Handle an ambiguous architectural requirement", {}, "architecture", "fixture-expert", "high", "stop"),
)


def registry_config():
    return Config(models=parse_models(tomllib.loads(REGISTRY)["models"]))


def report():
    config = registry_config()
    rows = [
        "# Offline routing scenarios",
        "",
        "These fixtures exercise policy decisions with synthetic models. No described engineering task "
        "or model turn ran. The verification column records the required check. Verification of the "
        "underlying task remains unrun in every row.",
        "",
        "| Scenario | Classification | Recommended model / effort | Routing signals | Escalation decision | Verification required |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for objective, evidence, *_ in SCENARIOS:
        route = decide(config, objective, **evidence)
        task, choice = route["task"], route["recommendation"]
        signals = ", ".join(task["signals"])
        rows.append(f"| {objective} | {task['category']} ({task['risk']} risk) | "
                    f"`{choice['model']}` / {choice['effort']} | {signals}; "
                    f"{choice['justification']} | {route['action']}. {route['reason']} | {route['verification']} |")
    return "\n".join(rows) + "\n"


if __name__ == "__main__":
    target = ROOT / "docs/scenarios.md"
    if sys.argv[1:] == ["--check"]:
        if target.read_text() != report():
            sys.exit("Scenario report is stale. Run python3 tests/scenarios.py.")
    elif not sys.argv[1:]:
        target.write_text(report())
    else:
        sys.exit("Usage: scenarios.py [--check]")
