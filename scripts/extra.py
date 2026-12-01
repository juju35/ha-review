import re, sys, pathlib
root = pathlib.Path(sys.argv[1]); ch = []
GUARD_PY = '    # No versioned $schema in biome.json: Dependabot bumps the pre-commit hook only, so a pinned schema would drift.\n    assert "$schema" not in (ROOT / "biome.json").read_text()\n'
tw = root / "tests/test_workflows.py"
if tw.exists():
    t = tw.read_text()
    if '"$schema" not in' not in t and "def test_biome_version_is_the_same_everywhere" in t:
        n = re.sub(r'(    assert hook\["hooks"\]\[0\]\["additional_dependencies"\] == \[f"@biomejs/biome@\{version\}"\]\n)', lambda m: m.group(1) + GUARD_PY, t, count=1)
        if n != t: tw.write_text(n); ch.append("guard-py")
        else: print("NO-ANCHOR py", root)
tj = root / "test/tooling.test.mjs"
if tj.exists():
    t = tj.read_text()
    n = t.replace('  assert.equal(JSON.parse(read("biome.json")).$schema, `https://biomejs.dev/schemas/${rev}/schema.json`);',
        '  // No versioned $schema in biome.json: Dependabot bumps the pre-commit hook only, so a pinned schema would drift.\n  assert.equal(JSON.parse(read("biome.json")).$schema, undefined, "biome.json must not pin a schema version");')
    n = n.replace("one version in pre-commit, biome.json and the Lint workflow", "one version in pre-commit and the Lint workflow")
    if n != t: tj.write_text(n); ch.append("guard-js")
d = root / ".github/dependabot.yml"
if d.exists():
    t = d.read_text(); n = t
    n = re.sub(r"  # Hooks of \.pre-commit-config\.yaml\. Biome stays pinned by hand: its version must move together in the\n  # hook's rev, its additional_dependencies and biome\.json \(\$schema\), so Dependabot leaves it alone\.\n  # The Lint workflow reads it from the hook and fails when the three disagree\.\n",
        "  # Hooks of .pre-commit-config.yaml, Biome included: Dependabot bumps the hook's rev and its\n  # additional_dependencies together, and biome.json carries no versioned $schema. The Lint workflow\n  # reads the Biome version from the hook and fails when the two disagree.\n", n)
    n = re.sub(r'    ignore:\n      - dependency-name: "\*biomejs\*"\n', "", n)
    n = n.replace("file; only the biome.json $schema must be bumped by hand (the Lint workflow fails until it is).",
                  "file; biome.json carries no versioned $schema, so nothing is bumped by hand.")
    if n != t: d.write_text(n); ch.append("dependabot")
    if "biomejs" in n and "ignore" in n: print("CHECK dependabot", root)
print(root.name, ",".join(ch) or "-")
