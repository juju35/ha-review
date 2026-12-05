#!/usr/bin/env python3
"""Folds status/<repo>.json (written while the chantier runs) and patches/ into progress.json."""
import datetime
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
prog = json.loads((ROOT / "progress.json").read_text())
for f in sorted((ROOT / "status").glob("*.json")):
    try:
        s = json.loads(f.read_text())
    except json.JSONDecodeError:
        continue
    repo, state = s.get("repo") or f.stem, s.get("state")
    for key in ("merged", "pr_open", "not_applicable"):
        prog[key].pop(repo, None)
    if state == "merged":
        prog["merged"][repo] = s.get("pr")
    elif state in ("pr_open", "blocked"):
        prog["pr_open"][repo] = s.get("pr")
    elif state == "not_applicable":
        prog["not_applicable"][repo] = s.get("note") or "pas de capture par navigateur"
    if s.get("note") or state == "blocked":
        prog["notes"][repo] = ("BLOQUÉ : " if state == "blocked" else "") + (s.get("note") or "")
    if repo in prog["remaining"] and state in ("merged", "not_applicable"):
        prog["remaining"].remove(repo)
prog["patched"] = sorted(p.stem for p in (ROOT / "patches").glob("*.patch"))
prog["updated"] = datetime.date.today().isoformat()
(ROOT / "progress.json").write_text(json.dumps(prog, indent=2, ensure_ascii=False) + "\n")
print(f"merged {len(prog['merged'])}, pr_open {len(prog['pr_open'])}, "
      f"not_applicable {len(prog['not_applicable'])}, remaining {len(prog['remaining'])}")
