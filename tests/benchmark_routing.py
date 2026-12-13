"""Compare planner behavior with synthetic inputs and no model execution."""

import argparse
import json
import resource
import sys
import time
import tomllib
from pathlib import Path

from fixtures import REGISTRY, ROOT


# The legacy planner accepts only a qualitative usage constraint and has no occupancy input.
CASES = (
    # Objective, active specialists, remaining percent, essential, category, effort.
    ("Fix a typo", 0, None, False, "trivial", "low"),
    ("Implement a REST endpoint", 0, None, False, "moderate", "medium"),
    ("Review authorization boundaries", 0, None, False, "security", "high"),
    ("Diagnose a deadlock", 1, None, False, "debugging", "high"),
    ("Review authentication", 0, 23, False, "security", "high"),
    ("Review authorization", 0, 12, False, "security", "high"),
    ("Review privilege boundaries", 0, 12, True, "security", "high"),
)


def run(implementation, legacy, rounds):
    sys.path.insert(0, str(implementation / "skills" / "advisor" / "scripts"))
    from config import Config, parse_models
    from policy import decide

    config = Config(mode="automatic", models=parse_models(tomllib.loads(REGISTRY)["models"]))
    evidence = []
    for _, active, remaining, essential, _, _ in CASES:
        observations = ({"usage_constrained": remaining is not None} if legacy else
                        {"active_specialists": active, "remaining": remaining, "essential": essential})
        evidence.append({"native": True, **observations})
    start = time.perf_counter()
    for _ in range(rounds):
        routes = [decide(config, case[0], **options) for case, options in zip(CASES, evidence)]
    elapsed = time.perf_counter() - start
    eligible = []
    for case, route in zip(CASES, routes):
        objective, active, remaining, essential, category, effort = case
        assert route["task"]["category"] == category, objective
        assert route["recommendation"]["effort"] == effort, objective
        assert route["execution"] == "none", objective
        assert route["verification"], objective
        if category == "security":
            assert "trust boundaries" in route["verification"], objective
        checkpoint = not legacy and remaining is not None and remaining < 15 and not essential
        assert route["action"] == ("checkpoint" if checkpoint else "start"), objective
        should_delegate = category in ("security", "debugging") and remaining is None and (legacy or not active)
        assert (route["delegation"] == "eligible_if_authorized") == should_delegate, objective
        if should_delegate:
            eligible.append(objective)
    peak_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return {
        "decision_checks_passed": len(CASES), "decisions": rounds * len(CASES),
        "elapsed_seconds": round(elapsed, 4), "peak_rss_kib": peak_rss // 1024 if sys.platform == "darwin" else peak_rss,
        "native_candidates": eligible, "model_calls": 0, "delegated_agents": 0,
        "tokens": None, "engineering_task_tests": "not run; planner fixtures only",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--implementation", type=Path, default=ROOT)
    parser.add_argument("--legacy", action="store_true")
    parser.add_argument("--rounds", type=int, default=5_000)
    args = parser.parse_args()
    if args.rounds < 1:
        parser.error("--rounds must be positive")
    print(json.dumps(run(args.implementation.resolve(), args.legacy, args.rounds), indent=2))
