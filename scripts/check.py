"""Validate the release skill bundle without requiring YAML or installing it."""

import re
import sys

sys.dont_write_bytecode = True

from manage import FILES, SOURCE, contents

front, header, body = (SOURCE / "SKILL.md").read_text().split("---", 2)
assert not front and body.strip(), "Missing skill frontmatter or instructions"
lines = header.strip().splitlines()
assert lines[0] == "name: advisor" and len(lines) == 2, "Unexpected skill metadata"
assert re.fullmatch(r"description: .{10,500}", lines[1]), "Invalid description"
assert set(contents(SOURCE, source=True)) == set(FILES), "Skill bundle does not match its inventory"
for link in re.findall(r"\]\(([^)]+)\)", body):
    assert link in FILES, f"Missing bundled skill reference: {link}"
print("Advisor skill structure and bundle inventory passed.")
