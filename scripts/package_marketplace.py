"""Build reproducible Advisor distribution archives from the reviewed source."""

import argparse
import ast
import hashlib
import json
import re
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from manage import SOURCE, no_symlinks
from config import APP, VERSION, AdvisorError
from integration import FILES, regular
from package_plugin import package as package_native

ROOT = SOURCE.parents[1]
CORE = ("CATEGORIES", "EFFORTS", "LEVELS", "RESOURCE_LIMITS", "Model", "Config")


def content(path):
    no_symlinks(path)
    entry = regular(path)
    if entry is None:
        raise AdvisorError(f"Missing distribution source: {path.name}")
    return entry[0]


def standalone_script():
    config = content(SOURCE / "scripts/config.py").decode()
    policy = content(SOURCE / "scripts/policy.py").decode()
    sources = []
    for node in ast.parse(config).body:
        name = getattr(node, "name", None)
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
        if name in CORE:
            start = min([node.lineno, *(decorator.lineno for decorator in getattr(node, "decorator_list", []))])
            sources.append("\n".join(config.splitlines()[start - 1:node.end_lineno]))
    if len(sources) != len(CORE):
        raise AdvisorError("Standalone planner inventory changed.")
    policy = "\n".join(line for line in policy.splitlines() if not line.startswith("from config import "))
    entrypoint = content(ROOT / "marketplace/agensi/route_entrypoint.py").decode()
    result = "\n\n".join(["# Generated from the canonical routing policy. Do not edit.", "from dataclasses import dataclass, field",
                          *sources, policy, entrypoint]).encode()
    compile(result, "route.py", "exec")
    if len(result) >= 20_000:
        raise AdvisorError("Standalone routing script exceeds the Agensi script size guideline.")
    return result


def archive(destination, entries):
    with ZipFile(destination, "x", ZIP_DEFLATED, compresslevel=9) as out:
        for name, data in sorted(entries.items()):
            item = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            item.compress_type = ZIP_DEFLATED
            item.external_attr = (0o100755 if name.endswith(("bin/codex-advisor", "bin/cadv", "bin/zolqari", ".sh")) else 0o100644) << 16
            out.writestr(item, data, compresslevel=9)


def standalone_instructions():
    identity = json.loads(content(ROOT / "marketplace/metadata.json"))
    name, description = identity["name"], identity["standaloneDescription"]
    if (not isinstance(name, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9 -]{0,59}", name)
            or not isinstance(description, str) or not description.strip() or len(description) > 1024
            or len(description.splitlines()) != 1):
        raise AdvisorError("Invalid standalone marketplace display name or description.")
    template = content(ROOT / "marketplace/agensi/skill.md").decode()
    values = {"VERSION": VERSION, "PRODUCT_NAME": name, "STANDALONE_DESCRIPTION": json.dumps(description)}
    return re.sub(r"@(VERSION|PRODUCT_NAME|STANDALONE_DESCRIPTION)@", lambda item: values[item[1]], template).encode()


def build(destination, *, replace_generated=False):
    destination = destination.absolute()
    no_symlinks(destination)
    if not replace_generated and destination.exists():
        raise AdvisorError("Choose a new output directory.")
    destination.mkdir(parents=True, exist_ok=True)
    license_text = content(ROOT / "LICENSE")
    skill = {f"advisor/{name}": content(SOURCE / name) for name in FILES}
    full = {f"skills/{name}": data for name, data in skill.items()}
    full.update({name: content(ROOT / name) for name in (
        "bin/codex-advisor", "bin/cadv", "bin/zolqari", "scripts/manage.py", "scripts/install.sh", "scripts/update.sh",
        "scripts/uninstall.sh", "docs/installation.md", "docs/configuration.md",
    )})
    companion = {name: data for name, data in skill.items()
                 if name.startswith(("advisor/bin/", "advisor/scripts/"))}
    agensi = {
        "SKILL.md": standalone_instructions(),
        "scripts/route.py": standalone_script(),
    }
    with tempfile.TemporaryDirectory(prefix="advisor-package-", dir=destination.parent) as temp:
        staging = Path(temp)
        native = package_native(staging / "native")
        bundles = {
            "full": full, "skill": skill, "companion": companion, "agensi": agensi,
            "native": {p.relative_to(native).as_posix(): content(p) for p in native.rglob("*") if p.is_file()},
        }
        artifacts = []
        for kind, bundle in bundles.items():
            filename = f"{APP}-{kind}-{VERSION}.zip"
            archive(staging / filename, bundle | {"LICENSE": license_text})
            artifacts.append(filename)
        for filename in artifacts:
            target = destination / filename
            no_symlinks(target)
            (staging / filename).replace(target)
    return artifacts


def release(destination):
    """Build the five archives, then add the Agensi upload alias and checksums for a release."""
    names = build(destination)
    agensi = f"{APP}-agensi-{VERSION}.zip"
    alias = f"zolqari-agensi-{VERSION}.zip"
    (destination / alias).write_bytes(content(destination / agensi))
    names.append(alias)
    sums = "".join(f"{hashlib.sha256(content(destination / name)).hexdigest()}  {name}\n" for name in sorted(names))
    (destination / "SHA256SUMS").write_text(sums)
    return [*names, "SHA256SUMS"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="new output directory")
    args = parser.parse_args()
    try:
        print("\n".join(release(args.destination)))
    except (OSError, ValueError) as error:
        parser.exit(2, f"codex-advisor: {error}\n")
