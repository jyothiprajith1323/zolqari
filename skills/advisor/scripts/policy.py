"""Explainable classification, capability matching, and bounded escalation."""

import re
from dataclasses import asdict, dataclass

from config import CATEGORIES, EFFORTS, LEVELS

RULES = {
    "security": r"\b(security|auth(?:entication|orization)?|privileges?|cryptography|secrets?|credentials?|oauth|trust boundary|access control)\b",
    "architecture": r"\b(architect\w*|distributed|system design|schema migration|multi[- ]service|cross[- ]component)\b",
    "debugging": r"\b(concurren\w*|deadlock|data race|memory leak|race condition|crash|root cause|repeated (?:test )?failures)\b",
    "verification": r"\b(final verification|verify (?:the )?(?:release|change)|release audit|acceptance checks|review (?:the )?diff)\b",
    "complex": r"\b(complex algorithm|performance bottleneck|unsafe code|memory safety|integration failure)\b",
    "moderate": r"\b(endpoint|refactor|integration|add (?:a )?feature|implement|database|migration)\b",
    "routine": r"\b(unit tests?|documentation|readme|changelog|small fix)\b",
    "trivial": r"\b(rename|typo|syntax error|formatting|mechanical|trivial)\b",
}
COMPONENTS = re.compile(r"\b(frontend|backend|database|client|server|worker|api|cli)\b", re.I)
AMBIGUOUS = re.compile(r"\b(ambiguous|contradict\w*|unclear|undecided|unsure)\b", re.I)
EFFORT = {name: "low" for name in CATEGORIES} | {
    "moderate": "medium", "verification": "medium", "complex": "high",
    "architecture": "high", "security": "high", "debugging": "high",
}
VERIFY = {
    "trivial": "Inspect the diff and run the smallest relevant check.",
    "routine": "Run focused tests or the relevant lint check and inspect the diff.",
    "moderate": "Run targeted tests, including integration or regression coverage where behavior crosses a boundary.",
    "complex": "Reproduce the baseline, verify the deciding invariant, and rerun targeted and affected checks.",
    "architecture": "Trace a representative path and test assumptions, failure modes, and acceptance criteria.",
    "security": "Trace trust boundaries and verify allowed and denied outcomes with defensive checks.",
    "debugging": "Reproduce the failure, test one falsifiable hypothesis, and rerun the same check and relevant regressions.",
    "verification": "Map acceptance criteria to observed results. Report checks that failed or could not run.",
}
EVENTS = ("none", "test", "compiler", "implementation", "architecture", "security",
          "acceptance", "requirements", "environment", "permission", "quota", "pass")
STOP = {
    "requirements": "Clarify conflicting or missing requirements before changing code.",
    "environment": "Resolve the environment blocker before retrying.",
    "permission": "Obtain authorization through the normal approval flow.",
    "quota": "Stop at the provider limit.",
}


@dataclass(frozen=True)
class Task:
    category: str
    complexity: str
    risk: str
    score: int
    signals: tuple[str, ...]
    ambiguous: bool


def classify(text, config, category=None):
    matched = tuple(name for name, pattern in RULES.items() if re.search(pattern, text, re.I))
    category = category or next(iter(matched), "routine")
    components = len(set(word.lower() for word in COMPONENTS.findall(text)))
    ambiguous = bool(AMBIGUOUS.search(text))
    score = {"trivial": 0, "routine": 1, "moderate": 2, "verification": 2}.get(category, 4)
    score += max(0, components - 1) + (len(text) > 2_000)
    high = {"architecture", "security", "debugging", "complex"}
    high_risk = bool(({category} | set(matched)) & high)
    complexity = "complex" if high_risk or score >= config.thresholds["complex"] else (
        "moderate" if score >= config.thresholds["moderate"] else "routine"
    )
    risk = "high" if high_risk else "medium" if ambiguous or complexity != "routine" else "low"
    signals = matched + (("multiple components",) if components > 1 else ())
    signals += (("long objective",) if len(text) > 2_000 else ())
    signals += (("ambiguous requirements",) if ambiguous else ())
    return Task(category, complexity, risk, score, signals, ambiguous)


def match_model(config, category, capability, effort, selected=None, context=0, wants_tools=True):
    eligible = []
    for name, model in config.models.items():
        if (selected and name != selected) or model.availability != "confirmed":
            continue
        if model.capability < capability or (wants_tools and not model.tools):
            continue
        if context and (model.context_tokens is None or model.context_tokens < context):
            continue
        supported = [item for item in EFFORTS if item in model.efforts and EFFORTS.index(item) >= EFFORTS.index(effort)]
        if supported:
            eligible.append((name, model, supported[0]))
    if not eligible:
        return selected, None, None
    best = min(eligible, key=lambda item: (
        item[1].cost, EFFORTS.index(item[2]), category not in item[1].categories, item[0]
    ))
    return best[0], best[2], best[1].agent


def escalation(event, matched_failure, attempted, used, limit):
    if event == "none":
        return "start", "Use the initial route."
    if event == "pass":
        return "complete", "Record the observed evidence against the acceptance criteria."
    if event in STOP:
        return "stop", STOP[event]
    if event in ("test", "compiler", "implementation", "acceptance"):
        if not attempted:
            return "correct", "Make one evidenced correction and rerun the same check."
        if not matched_failure:
            return "stop", "Establish whether the new failure has the same cause before escalating."
    if used >= limit:
        return "stop", "The configured escalation limit has been reached."
    return "escalate", "Seek one read-only diagnosis, then return the bounded plan to the original implementer."


def usage_status(remaining):
    if remaining is None:
        return {"source": "unavailable", "remaining_percent": None, "suggested_mode": None, "checkpoint": False}
    mode = "balanced" if remaining > 60 else "economy" if remaining >= 30 else "conservation"
    return {"source": "user-supplied", "remaining_percent": remaining,
            "suggested_mode": mode, "checkpoint": remaining < 15}


def resource_slots(config, active_specialists, active_heavy_jobs):
    occupancy = {"max_specialists": active_specialists, "max_heavy_jobs": active_heavy_jobs}
    slots = {}
    for key, limit in config.resources.items():
        active = occupancy[key]
        available = max(0, limit - active) if active is not None else None
        slots[key] = {"limit": limit, "active": active, "available": available if limit else 0}
    return slots


def decide(config, text, *, category=None, selected=None, context=0, event="none",
           attempted=False, matched_failure=False, used=0, native=False, usage_constrained=False,
           remaining=None, operating_mode=None, essential=False, active_specialists=None,
           independent=False, active_heavy_jobs=None):
    if not config.enabled:
        return {"enabled": False, "action": "disabled", "execution": "none"}
    if event in ("architecture", "security"):
        category = event
    task = classify(text, config, category)
    if task.ambiguous and event not in ("pass", *STOP):
        event = "requirements"
    action, reason = escalation(event, matched_failure, attempted, used, config.max_escalations)
    preset = "auto" if config.mode == "automatic" else config.policy
    usage = usage_status(remaining)
    effective = operating_mode or usage["suggested_mode"] or preset
    if usage["checkpoint"]:
        effective = "conservation"
        if not essential and action in ("start", "correct", "escalate"):
            action, reason = "checkpoint", "Record the current state and recommend pausing nonessential work."
    if effective == "auto":
        if task.risk == "high" or action == "escalate":
            effective = "quality"
        elif task.risk == "low" or usage_constrained:
            effective = "economy"
        else:
            effective = "balanced"
    capability = max(LEVELS.index(task.complexity) + 1, 3 if event in ("architecture", "security") else 1)
    level = EFFORT[task.category]
    if capability == 3:
        level = max((level, "high"), key=EFFORTS.index)
    elif capability == 2:
        level = max((level, "medium"), key=EFFORTS.index)
    preferred_effort = config.efforts.get(task.category, level)
    level = max((level, preferred_effort), key=EFFORTS.index)
    if action == "escalate":
        # A second expert consultation requires a stronger effort floor.
        if capability == 3 and used:
            level = max((level, "xhigh"), key=EFFORTS.index)
        else:
            capability = min(3, capability + 1)
            level = max((level, ("low", "medium", "high")[capability - 1]), key=EFFORTS.index)
    wants_tools = task.category != "trivial" or capability > 1
    model, effort, agent = match_model(
        config, task.category, capability, level, selected or config.preferred_model, context, wants_tools,
    )
    if not effort and selected is None and config.preferred_model:
        model, effort, agent = match_model(config, task.category, capability, level, None, context, wants_tools)
    if selected:
        rationale = "Preserve the explicitly selected model."
    elif effort:
        rationale = "Use an eligible user-preferred model or the lowest relative-cost confirmed candidate."
    else:
        rationale = "Keep the current model. No confirmed registry entry meets the requirements."
    resources = resource_slots(config, active_specialists, active_heavy_jobs)
    native_eligible = bool(
        config.mode == "automatic" and native and agent and not usage_constrained
        and resources["max_specialists"]["available"]
        and (active_specialists == 0 or independent)
        and effective != "conservation"
        and (effective != "economy" or (action == "escalate" and task.risk == "high"))
        and used < config.max_escalations
        and (action == "escalate" or (action == "start" and task.risk == "high"))
    )
    verification = VERIFY["complex" if task.risk == "high" and EFFORT[task.category] != "high"
                          else task.category]
    if action in ("start", "correct", "escalate") and (
        config.review == "always" or (effective == "quality" and task.risk != "low")
    ):
        verification += " Review the deciding risk and run a second check that covers a distinct failure mode."
    return {
        "enabled": True, "mode": config.mode, "policy": preset, "effective_policy": effective,
        "task": asdict(task),
        "recommendation": {
            "model": model or "current", "effort": effort or level,
            "availability": "user-confirmed" if effort else "unverified",
            "justification": rationale,
        },
        "delegation": "eligible_if_authorized" if native_eligible else "advisory_only",
        "native_agent": agent if native_eligible else None,
        "action": action, "reason": reason, "escalations_used": used,
        "max_escalations": config.max_escalations,
        "resources": resources, "usage": usage,
        "verification": verification,
        "focused_review": config.review == "always" or task.risk == "high" or event == "security",
        "execution": "none",
    }
