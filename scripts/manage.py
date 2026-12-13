"""Install, update, and remove only this checkout's managed Advisor bundle."""

import argparse
import fcntl
import json
import os
import shutil
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "skills" / "advisor"
sys.path.insert(0, str(SOURCE / "scripts"))

from config import APP, VERSION, AdvisorError, atomic_write, config_home
from integration import (
    BLOCK, END, FILES, MANIFEST, START, codex_home, contents, digest,
    platform_name, probe, read_manifest, regular, skill_root,
)

DOC_LIMIT = 32_768


def no_symlinks(path):
    for item in (path, *path.parents):
        if item.is_symlink():
            raise AdvisorError(f"Refusing symbolic link in managed path: {item}")


def owned(root):
    if not root.exists():
        return None
    if not root.is_dir():
        raise AdvisorError(f"Existing path is outside Advisor ownership: {root}")
    manifest = read_manifest(root)
    if contents(root, manifest["files"]) != manifest["files"]:
        raise AdvisorError(f"Advisor files were edited. Preserve or reconcile them before continuing: {root}")
    return manifest


def instruction_change(args, directory, old):
    """Return the desired manifest fields and an optional byte-exact edit."""
    name = old["instructions"] if old else None
    created = old["created"] if old else False
    key = digest(os.fsencode(directory))
    if old and name and old["activation_key"] != key:
        raise AdvisorError("Use the same project or CODEX_HOME that received persistent activation.")
    if not name and not args.persistent:
        return None, False, None, None
    if not name:
        override = directory / "AGENTS.override.md"
        no_symlinks(override)
        candidate = regular(override)
        name = override.name if candidate and candidate[0] else "AGENTS.md"
    target = directory / name
    no_symlinks(target)
    original = regular(target)
    data, mode = original if original else (b"", 0o600)
    if args.action == "uninstall":
        if original is None or (START not in data and END not in data):
            return None, False, None, None
        remainder = remove_block(data)
        new = (remainder, mode) if remainder or not created else None
        return None, False, None, (target, original, new)
    if old and old["instructions"]:
        if BLOCK in data:
            remove_block(data)
            return name, created, key, None
        # Restore an interrupted activation only while explicitly requesting it.
        if not args.persistent:
            raise AdvisorError("Managed activation block is missing. Rerun with --persistent to restore it.")
    if START in data or END in data:
        raise AdvisorError("An existing Advisor marker cannot be claimed or replaced.")
    if len(data) + len(BLOCK) > DOC_LIMIT:
        raise AdvisorError("Activation block would exceed Codex's default 32 KiB instruction limit.")
    if not old or not old["instructions"]:
        created = original is None
    return name, created, key, (target, original, (data + BLOCK, mode))


def remove_block(data):
    if data.count(START) != 1 or data.count(END) != 1 or data.count(BLOCK) != 1:
        raise AdvisorError("Advisor instruction markers were edited or duplicated. Preserve them for manual review.")
    return data.replace(BLOCK, b"", 1)


def apply_edit(path, expected, replacement):
    if regular(path) != expected:
        raise AdvisorError(f"Instructions changed while the installer was running: {path}")
    if replacement is None:
        path.unlink()
    else:
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        atomic_write(path, *replacement)


@contextmanager
def locked(parent):
    """Serialize Advisor changes to the same skill root without a lock file."""
    fd = os.open(parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield
    finally:
        os.close(fd)


def backup(root, old, edit):
    if not old and not (edit and edit[1] is not None):
        return None
    storage = config_home() / "backups"
    no_symlinks(storage)
    storage.mkdir(mode=0o700, parents=True, exist_ok=True)
    result = Path(tempfile.mkdtemp(prefix="change-", dir=storage))
    if old:
        for name in (*old["files"], MANIFEST):
            source = root / name
            no_symlinks(source)
            data = regular(source)
            if data is None or (name != MANIFEST and digest(data[0]) != old["files"][name]):
                raise AdvisorError("Installed files changed while backing up the bundle.")
            target = result / "skill" / name
            target.parent.mkdir(parents=True, exist_ok=True)
            atomic_write(target, *data)
    if edit and edit[1] is not None:
        target, original, _ = edit
        atomic_write(result / target.name, original[0])
    return result


def transaction(root, old, desired, edit):
    transaction_root = Path(tempfile.mkdtemp(prefix=".advisor-transaction-", dir=root.parent.parent))
    staged = transaction_root / "new"
    previous = transaction_root / "previous"
    activated = False
    cleanup = True
    try:
        if desired:
            for name in FILES:
                target = staged / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(SOURCE / name, target)
                target.chmod(0o755 if name == "bin/codex-advisor" else 0o644)
            atomic_write(staged / MANIFEST, (json.dumps(desired, sort_keys=True, indent=2) + "\n").encode())
            if contents(staged) != desired["files"]:
                raise AdvisorError("Source bundle changed during staging.")
        saved = backup(root, old, edit)
        if saved:
            print(f"Backup saved to {saved}")
        if old:
            root.rename(previous)
        if desired:
            staged.rename(root)
            activated = True
        if edit:
            apply_edit(*edit)
    except BaseException:
        try:
            if activated:
                root.rename(staged)
            if previous.exists():
                previous.rename(root)
        except OSError:
            cleanup = False
            print(f"Recovery files remain at {transaction_root}", file=sys.stderr)
        raise
    finally:
        if cleanup:
            shutil.rmtree(transaction_root)


def execute(args, root, directory, dry_run=False):
    no_symlinks(root)
    old = owned(root)
    if args.action == "uninstall" and not old:
        print(f"Advisor is already absent at {root}")
        return
    if args.action == "update" and not old:
        raise AdvisorError("Advisor is not installed in this scope. Run install first.")
    if args.skill_only and old and old["instructions"]:
        raise AdvisorError("Persistent activation is already installed. Use the uninstaller to remove it.")
    name, created, key, edit = instruction_change(args, directory, old)
    if edit and args.scope == "global" and not args.allow_global_instructions:
        raise AdvisorError("Pass --allow-global-instructions to consent to the global instruction edit.")
    desired = None
    if args.action != "uninstall":
        checksum = {}
        for name_in_bundle in FILES:
            source = SOURCE / name_in_bundle
            no_symlinks(source)
            data = regular(source)
            if data is None:
                raise AdvisorError(f"Source bundle file missing: {name_in_bundle}")
            checksum[name_in_bundle] = digest(data[0])
        desired = {
            "owner": APP, "schema": 2, "version": VERSION, "files": checksum,
            "instructions": name, "created": created, "activation_key": key,
        }
        if old and args.action == "install" and old["files"] != checksum:
            raise AdvisorError("Installed files differ from this checkout. Use the update command.")
    if desired == old and not edit:
        print(f"Advisor {VERSION} already installed at {root}")
        return
    if dry_run:
        print(f"Would {args.action} Advisor at {root}")
        if edit:
            print(f"Would back up existing instructions and edit only the managed block in {edit[0]}")
        return
    transaction(root, old, desired, edit)
    if desired:
        print(f"Installed Advisor {VERSION} at {root}")
        print(f"Open a fresh Codex session and use $advisor. Terminal command: {root / 'bin' / APP}")
    else:
        print(f"Removed Advisor from {root}. User settings and backups are preserved.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("install", "update", "uninstall"))
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--global", dest="scope", action="store_const", const="global", default="global")
    scope.add_argument("--project", type=Path, metavar="DIRECTORY")
    activation = parser.add_mutually_exclusive_group()
    activation.add_argument("--persistent", action="store_true")
    activation.add_argument("--skill-only", action="store_true")
    parser.add_argument("--allow-global-instructions", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if args.action == "uninstall" and (args.persistent or args.skill_only):
        parser.error("Uninstall removes the managed skill and any managed activation together.")
    if args.project is not None:
        args.scope = "project"
    if platform_name() not in ("Linux", "macOS", "WSL"):
        raise AdvisorError("Supported platforms are Linux, macOS, and WSL.")
    directory = codex_home() if args.scope == "global" else args.project.resolve()
    if args.scope == "project" and (not directory.is_dir() or directory == Path.home().resolve()):
        raise AdvisorError("Provide an existing project directory outside the global skill scope.")
    root = skill_root(args.scope, directory)
    if args.action != "uninstall":
        capabilities = probe()
        if not capabilities["supported"]:
            raise AdvisorError(capabilities["problem"])
        print(f"Codex {capabilities['version']} detected on {capabilities['platform']}")
    no_symlinks(root)
    if args.dry_run or (args.action == "uninstall" and not root.exists()):
        execute(args, root, directory, dry_run=args.dry_run)
    else:
        root.parent.mkdir(parents=True, exist_ok=True)
        with locked(root.parent):
            execute(args, root, directory)


if __name__ == "__main__":
    try:
        main()
    except (AdvisorError, OSError) as error:
        print(f"codex-advisor: {error}", file=sys.stderr)
        sys.exit(2)
