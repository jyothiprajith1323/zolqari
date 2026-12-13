"""Offline command interface shared by the skill and terminal launcher."""

import argparse
import json
import os
import sys
from dataclasses import asdict
from pathlib import Path

COMMAND_NAME = "zolqari" if os.environ.get("ADVISOR_INVOKED_AS") == "zolqari" else "codex-advisor"

if sys.version_info < (3, 11):
    sys.exit(f"{COMMAND_NAME} requires Python 3.11 or newer.")

sys.path.insert(0, str(Path(__file__).resolve().parent))

from config import (AdvisorError, CATEGORIES, ESCALATION_CEILING, OPERATING_MODES, PRESETS,
                    VERSION, integer, load_config, model_id, project_root, set_state)
from integration import (BLOCK, codex_home, contents, digest, mcp_inventory, native_cache, probe,
                         read_manifest, regular, resource_snapshot, skill_root)
from policy import EVENTS, decide, resource_slots, usage_status


def arguments():
    parser = argparse.ArgumentParser(prog=COMMAND_NAME, description="Local engineering routing and verification advice")
    parser.add_argument("--version", action="version", version=VERSION)
    parser.add_argument("--project", type=Path, default=Path.cwd(),
                        help="working directory for project configuration")
    commands = parser.add_subparsers(dest="action")
    for name, description in (
        ("status", "show effective settings and activation"),
        ("on", "enable the advisor"),
        ("off", "disable the advisor"),
        ("balanced", "use the default routing policy"),
        ("economy", "use focused checks and minimize additional review"),
        ("quality", "add verification for medium- and high-risk work"),
        ("conservation", "prioritize essential work and minimize overhead"),
        ("auto", "select a task policy and consider already authorized native handoffs"),
        ("models", "show locally configured model capabilities"),
        ("budget", "show policy limits and official usage entry points"),
        ("doctor", "diagnose local CLI and advisor installation"),
        ("validate", "validate effective TOML configuration"),
        ("help", "show command help"),
    ):
        command = commands.add_parser(name, help=description)
        if name in ("status", "budget", "doctor"):
            usage_arguments(command)
    for name in ("plan", "explain"):
        command = commands.add_parser(name, help="route an engineering task or failure")
        command.add_argument("objective", nargs="?")
        command.add_argument("--stdin", action="store_true", help="read the objective from standard input")
        command.add_argument("--category", choices=CATEGORIES)
        command.add_argument("--selected-model", help="preserve a model explicitly selected by the user")
        command.add_argument("--context-tokens", type=int, default=0)
        command.add_argument("--event", choices=EVENTS, default="none")
        command.add_argument("--corrected", action="store_true", help="one evidenced correction was attempted")
        command.add_argument("--same-failure", action="store_true", help="same check and normalized error after correction")
        command.add_argument("--escalations", type=int, default=0, help="upward transitions already used for this task")
        command.add_argument("--native-delegation", action="store_true",
                             help="indicate a native agent tool is exposed in this turn")
        command.add_argument("--usage-constrained", action="store_true",
                             help="indicate an observed usage constraint without claiming remaining quota")
        usage_arguments(command)
        command.add_argument("--policy", choices=OPERATING_MODES, help="select an operating mode for this task")
        command.add_argument("--essential", action="store_true", help="continue essential work at checkpoint thresholds")
        command.add_argument("--independent", action="store_true", help="indicate work independent of active specialists")
    return parser


def usage_arguments(command):
    command.add_argument("--remaining-percent", type=float, help="user-supplied remaining usage percent")
    command.add_argument("--active-specialists", type=int, help="count observed in this session's native agent view")
    command.add_argument("--active-heavy-jobs", type=int, help="count of heavy builds in the coordinated workspace")


def installations(cwd):
    entries = {}
    top = project_root(cwd)
    local = cwd
    while local != top and not skill_root("project", local).exists():
        local = local.parent
    for scope, directory in (("global", codex_home()), ("project", local)):
        root = skill_root(scope, directory)
        entry = {"present": (root / "SKILL.md").is_file(), "owned": False, "persistent": False}
        if root.is_symlink():
            entry["issue"] = "Advisor directory is a symbolic link."
        elif root.exists():
            try:
                manifest = read_manifest(root)
                entry.update(owned=True, version=manifest["version"])
                if contents(root, manifest["files"]) != manifest["files"]:
                    raise AdvisorError("Installed skill content differs from its ownership manifest.")
                if manifest["instructions"]:
                    if manifest["activation_key"] != digest(os.fsencode(directory)):
                        raise AdvisorError("The current project or CODEX_HOME differs from the activation location.")
                    target = directory / manifest["instructions"]
                    instructions = regular(target)
                    entry["persistent"] = instructions is not None and instructions[0].count(BLOCK) == 1
                    override = directory / "AGENTS.override.md"
                    if entry["persistent"] and target.name == "AGENTS.md" and (
                        override.is_symlink() or (override.is_file() and override.stat().st_size > 0)
                    ):
                        entry["persistent"] = False
                        entry["issue"] = "AGENTS.override.md may shadow the activation block."
                    if not entry["persistent"] and "issue" not in entry:
                        entry["issue"] = "Managed activation block is missing or changed."
                if not entry["present"]:
                    entry["issue"] = "Managed SKILL.md is missing."
            except (AdvisorError, OSError) as error:
                entry["issue"] = str(error) if isinstance(error, AdvisorError) else "Could not inspect installed files."
        entries[scope] = entry
    return entries


def settings(config):
    return {
        "enabled": config.enabled, "mode": config.mode, "policy": config.policy, "verification": config.review,
        "logging": config.logging, "max_escalations": config.max_escalations,
        "resource_limits": config.resources,
    }


def task_output(args, config, observations):
    if args.stdin and args.objective is not None:
        raise AdvisorError("Provide the objective as an argument or with --stdin.")
    objective = sys.stdin.read(8_001) if args.stdin else args.objective
    if args.action == "explain" and objective is None and not (
        args.category or args.selected_model is not None or args.context_tokens or args.event != "none"
        or args.corrected or args.same_failure or args.escalations or args.native_delegation
        or args.usage_constrained or args.policy or args.essential or args.independent
    ):
        return settings(config) | {
            "selection": "Auto uses risk, complexity, escalation evidence, and observed usage constraints.",
            "delegation": "A verified native role and explicit authorization are required.",
            "execution": "none",
        } | observations
    if not objective or not objective.strip() or len(objective) > 8_000:
        raise AdvisorError("Provide an objective from 1 to 8000 characters.")
    if args.same_failure and not args.corrected:
        raise AdvisorError("--same-failure requires --corrected.")
    if not 0 <= args.escalations <= ESCALATION_CEILING or not 0 <= args.context_tokens <= 100_000_000:
        raise AdvisorError("Invalid escalation or context count.")
    result = decide(
        config, objective, category=args.category,
        selected=model_id(args.selected_model) if args.selected_model is not None else None,
        context=args.context_tokens, event=args.event, attempted=args.corrected,
        matched_failure=args.same_failure, used=args.escalations, native=args.native_delegation,
        usage_constrained=args.usage_constrained,
        remaining=args.remaining_percent, operating_mode=args.policy, essential=args.essential,
        active_specialists=args.active_specialists, independent=args.independent,
        active_heavy_jobs=args.active_heavy_jobs,
    )
    if args.action == "explain" and result["enabled"]:
        result["policy"] = {
            "complexity_thresholds": config.thresholds,
            "model_matching": "Capability, tool support, confirmed availability, context, and effort precede cost.",
            "retry_rule": "One correction; escalation requires the same check and failure or a diagnosed new risk.",
        }
    if config.logging == "stderr" and result["enabled"]:
        print(json.dumps({key: result["task"][key] for key in ("category", "risk")}
                         | {"action": result["action"]}), file=sys.stderr)
    return result


def observations(args):
    remaining = getattr(args, "remaining_percent", None)
    if remaining is not None and not 0 <= remaining <= 100:
        raise AdvisorError("Remaining usage percent must be from 0 to 100.")
    specialists = getattr(args, "active_specialists", None)
    heavy_jobs = getattr(args, "active_heavy_jobs", None)
    for field, value in (("active specialists", specialists), ("active heavy jobs", heavy_jobs)):
        if value is not None:
            integer(value, 0, 1_000_000, field)
    return {"usage": usage_status(remaining)}


def observed_slots(args, config):
    return {"resources": resource_slots(config, args.active_specialists, args.active_heavy_jobs)}


def main():
    parser = arguments()
    args = parser.parse_args()
    action = args.action or "status"
    if action == "help":
        parser.print_help()
        return 0
    cwd = args.project.resolve()
    if not cwd.is_dir():
        raise AdvisorError("Project path must be an existing directory.")
    observed = observations(args)
    if action == "doctor":
        capabilities = probe()
        installed = installations(cwd)
        plugin = native_cache()
        try:
            config = load_config(cwd)
            advisor = settings(config)
            observed.update(observed_slots(args, config))
        except (AdvisorError, OSError) as error:
            advisor = {"problem": str(error) if isinstance(error, AdvisorError) else "Could not read Advisor configuration."}
        result = {"codex": capabilities, "advisor": advisor, "installations": installed, "plugin": plugin,
                  "host": resource_snapshot(), "mcp": mcp_inventory(cwd)} | observed
        print(json.dumps(result, indent=2))
        legacy_found = any(item["present"] and item["owned"] for item in installed.values())
        native_found = capabilities["native_plugin_cli"] and plugin["cached_versions"]
        return int(not capabilities["supported"] or "problem" in advisor or not (legacy_found or native_found)
                   or any(item.get("issue") for item in installed.values()) or bool(plugin.get("issue")))
    if action in ("on", "off", *PRESETS):
        result = settings(set_state(cwd, action))
    else:
        config = load_config(cwd)
        if action in ("status", "budget", "plan", "explain"):
            observed.update(observed_slots(args, config))
        if action == "status":
            result = settings(config) | {
                "installations": installations(cwd), "plugin": native_cache(), "version": VERSION,
            } | observed
        elif action == "models":
            result = {
                "source": "User Advisor configuration; account availability is unverified by Advisor.",
                "preferred_model": config.preferred_model,
                "models": {name: asdict(model) for name, model in config.models.items()},
                "codex_model_picker": "/model",
            }
        elif action == "budget":
            result = {
                "max_escalations": config.max_escalations,
                "remaining_subscription_limits": ("user-supplied observation" if args.remaining_percent is not None
                                                  else "unavailable to Advisor"),
                "session_usage": "See Codex /status.",
                "account_usage": "See Codex /usage where available.",
            } | observed
        elif action == "validate":
            result = {"valid": True, "version": VERSION}
        else:
            result = task_output(args, config, observed)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (AdvisorError, OSError, UnicodeError) as error:
        detail = str(error) if isinstance(error, AdvisorError) else "Local file or input operation failed."
        print(f"{COMMAND_NAME}: {detail}", file=sys.stderr)
        sys.exit(2)
