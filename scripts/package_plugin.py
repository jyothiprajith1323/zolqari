"""Export a local Codex marketplace from this checkout's reviewed inventory."""

import argparse
import json
import shutil
from pathlib import Path

from manage import SOURCE, no_symlinks
from config import APP, VERSION, AdvisorError, atomic_write
from integration import FILES, MARKETPLACE, PLUGIN_SCHEMA, regular

CATALOG = ".agents/plugins/marketplace.json"


def package(destination):
    destination = destination.absolute()
    no_symlinks(destination)
    sources = {f"skills/advisor/{name}": SOURCE / name for name in FILES}
    sources.update({name: SOURCE.parents[1] / name for name in ("plugin.json", "LICENSE")})
    bundle = {}
    for name, source in sources.items():
        no_symlinks(source)
        entry = regular(source)
        if entry is None:
            raise AdvisorError(f"Plugin source file missing: {name}")
        bundle[name] = entry[0]
    manifest = json.loads(bundle["plugin.json"])
    if (not isinstance(manifest, dict) or set(manifest) != {"$schema", "name", "version", "description"}
            or (manifest["$schema"], manifest["name"], manifest["version"]) != (PLUGIN_SCHEMA, APP, VERSION)
            or not isinstance(manifest["description"], str) or not manifest["description"].strip()):
        raise AdvisorError("Plugin manifest does not match the Advisor bundle.")
    catalog = {
        "name": MARKETPLACE,
        "plugins": [{
            "name": APP,
            "source": {"source": "local", "path": f"./plugins/{APP}"},
            "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
            "category": "Productivity",
        }],
    }
    destination.mkdir(mode=0o700)
    try:
        for name, data in bundle.items():
            path = destination / "plugins" / APP / name
            path.parent.mkdir(parents=True, exist_ok=True)
            atomic_write(path, data, 0o755 if name == "skills/advisor/bin/codex-advisor" else 0o644)
        path = destination / CATALOG
        path.parent.mkdir(parents=True)
        atomic_write(path, (json.dumps(catalog, indent=2) + "\n").encode(), 0o644)
    except BaseException:
        shutil.rmtree(destination)
        raise
    return destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="new directory under an existing parent")
    args = parser.parse_args()
    try:
        print(package(args.destination))
    except (OSError, ValueError) as error:
        parser.exit(2, f"codex-advisor: {error}\n")
