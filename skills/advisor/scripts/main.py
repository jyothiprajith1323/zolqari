"""Offline command interface shared by the skill and terminal launcher."""

import argparse
import json
import os
import sys
from dataclasses import asdict
from pathlib import Path

if sys.version_info < (3, 11):
    sys.exit("Codex Advisor requires Python 3.11 or newer.")

sys.path.insert(0, str(Path(__file__).resolve().parent))

from config import AdvisorError, CATEGORIES, VERSION, load_config, model_id, project_root, set_state
from integration import BLOCK, codex_home, contents, digest, probe, read_manifest, regular, skill_root
from policy import EVENTS, decide


def arguments():
    parser = argparse.ArgumentParser(prog="codex-advisor", description="Local engineering routing and verification advice")
    parser.add_argument("--version", action="version", version=VERSION)
    parser.add_argument("--project", type=Path, default=Path.cwd(),
                        help="working directory for project configuration")
    commands = parser.add_subparsers(dest="action")
    for name, description in (
        ("status", "show effective settings and activation"),
        ("on", "enable the advisor"),
        ("off", "disable the advisor"),
        ("auto", "enable automatic routing in already authorized native sessions"),
        ("models", "show locally configured model capabilities"),
        ("budget", "show policy limits and official usage entry points"),
        ("doctor", "diagnose local CLI and advisor installation"),
        ("validate", "validate effective TOML configuration"),
        ("help", "show command help"),
    ):
        commands.add_parser(name, help=description)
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
    return parser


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
                if contents(root) != manifest["files"]:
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
        "enabled": config.enabled, "mode": config.mode, "verification": config.review,
        "logging": config.logging, "max_escalations": config.max_escalations,
    }


def task_output(args, config):
    if args.stdin and args.objective is not None:
        raise AdvisorError("Provide the objective as an argument or with --stdin.")
    objective = sys.stdin.read(8_001) if args.stdin else args.objective
    if not objective or not objective.strip() or len(objective) > 8_000:
        raise AdvisorError("Provide an objective from 1 to 8000 characters.")
    if args.same_failure and not args.corrected:
        raise AdvisorError("--same-failure requires --corrected.")
    if not 0 <= args.escalations <= 2 or not 0 <= args.context_tokens <= 100_000_000:
        raise AdvisorError("Invalid escalation or context count.")
    result = decide(
        config, objective, category=args.category,
        selected=model_id(args.selected_model) if args.selected_model is not None else None,
        context=args.context_tokens, event=args.event, attempted=args.corrected,
        matched_failure=args.same_failure, used=args.escalations, native=args.native_delegation,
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
    if action == "doctor":
        capabilities = probe()
        installed = installations(cwd)
        try:
            advisor = settings(load_config(cwd))
        except (AdvisorError, OSError) as error:
            advisor = {"problem": str(error) if isinstance(error, AdvisorError) else "Could not read Advisor configuration."}
        result = {"codex": capabilities, "advisor": advisor, "installations": installed}
        print(json.dumps(result, indent=2))
        return int(
            not capabilities["supported"] or "problem" in advisor
            or not any(item["present"] and item["owned"] for item in installed.values())
            or any(item.get("issue") for item in installed.values())
        )
    if action in ("on", "off", "auto"):
        result = settings(set_state(cwd, action))
    else:
        config = load_config(cwd)
        if action == "status":
            result = settings(config) | {"installations": installations(cwd), "version": VERSION}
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
                "remaining_subscription_limits": "unavailable to Advisor",
                "session_usage": "See Codex /status.",
                "account_usage": "See Codex /usage where available.",
            }
        elif action == "validate":
            result = {"valid": True, "version": VERSION}
        else:
            result = task_output(args, config)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (AdvisorError, OSError, UnicodeError) as error:
        detail = str(error) if isinstance(error, AdvisorError) else "Local file or input operation failed."
        print(f"codex-advisor: {detail}", file=sys.stderr)
        sys.exit(2)
