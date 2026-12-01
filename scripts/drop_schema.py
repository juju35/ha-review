import re, sys, pathlib
root = pathlib.Path(sys.argv[1]); changed = []
b = root / "biome.json"
if b.exists():
    t = b.read_text(); n = re.sub(r'^[ \t]*"\$schema"[ \t]*:[^\n]*\n', "", t, count=1, flags=re.M)
    if n != t: b.write_text(n); changed.append("biome.json")
COMMENTS = [
    ("# and the biome.json schema must carry the same version.", "# must carry the same version."),
    (" (and biome.json's $schema)", ""),
    ("npm package and the biome.json schema must follow it", "npm package must follow it"),
    (" biome.json's $schema should follow: flagged if it does not.", ""),
    (" biome.json's $schema is not bumped by Dependabot: warn when it lags.", ""),
    ("additional_dependencies pin or the biome.json $schema drifts", "additional_dependencies pin drifts"),
    (" (biome.json's $schema follows by hand)", ""),
    ("The hook's npm package and biome.json's schema must name", "The hook's npm package must name"),
    ('echo "additional_dependencies=$version rev=$rev biome.json=$schema"', 'echo "additional_dependencies=$version rev=$rev"'),
]
lint = root / ".github/workflows/lint.yml"
if lint.exists():
    t = lint.read_text(); o = t
    for a, c in COMMENTS: t = t.replace(a, c)
    # zlinky-style comment
    t = re.sub(r" Dependabot does not touch biome\.json, so\n([ \t]*)# a stale \$schema only warns \(Biome itself just warns about it\) instead of failing every Biome bump\.", "", t)
    lines = t.split("\n"); out = []; i = 0
    while i < len(lines):
        l = lines[i]
        if re.search(r'grep -qF? "[^"]*schema\.json" biome\.json', l):
            if l.rstrip().endswith("\\") or l.rstrip().endswith("||"): i += 1
            i += 1; continue
        if re.search(r"^\s*schema=\$\(sed .*biome\.json\)", l): i += 1; continue
        if re.search(r'if \[ "\$schema" != "\$version" \]', l):
            while not re.match(r"^\s*fi\s*$", lines[i]): i += 1
            i += 1; continue
        out.append(l); i += 1
    t = "\n".join(out)
    if t != o: lint.write_text(t); changed.append("lint.yml")
    if re.search(r"schema", t, re.I): print("LEFTOVER", root, [x for x in t.split("\n") if re.search("schema", x, re.I)])
tw = root / "tests/test_workflows.py"
if tw.exists():
    t = tw.read_text()
    n = re.sub(r'\n[ \t]*schema = re\.search\(r"schemas/[^\n]*\n[ \t]*assert schema == version', "", t)
    if n != t: tw.write_text(n); changed.append("test_workflows.py")
    if "schema" in n: print("LEFTOVER test", root)
print(root.name, ",".join(changed) or "-")
