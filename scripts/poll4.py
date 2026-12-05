import json, subprocess, sys, time, glob
REPOS = sys.argv[1:]
def gh(*a):
    r = subprocess.run(["gh", "api", *a], capture_output=True, text=True)
    return r.returncode, r.stdout.strip(), r.stderr.strip()
for repo in REPOS:
    p = f"/home/claude/ha-review/status/{repo}.json"
    st = json.load(open(p))
    if st["state"] != "pr_open": continue
    n = st["pr"]
    rc, out, err = gh(f"repos/juju35/{repo}/pulls/{n}")
    pr = json.loads(out)
    if pr.get("merged"):
        st["state"] = "merged"; json.dump(st, open(p, "w")); print(repo, "already merged"); continue
    sha = pr["head"]["sha"]
    rc, out, err = gh(f"repos/juju35/{repo}/commits/{sha}/check-runs?per_page=100")
    runs = json.loads(out)["check_runs"]
    rc2, msg, _ = gh(f"repos/juju35/{repo}/commits/{sha}", "--jq", ".commit.message")
    pend = [r["name"] for r in runs if r["status"] != "completed"]
    bad = [(r["name"], r["conclusion"], r["id"]) for r in runs if r["status"] == "completed" and r["conclusion"] not in ("success", "skipped", "neutral")]
    ms = pr.get("mergeable_state")
    print(f"{repo}#{n} {sha[:7]} '{msg.splitlines()[0][:40]}' runs={len(runs)} pend={pend} bad={bad} ms={ms}")
    if runs and not pend and not bad and ms == "clean":
        rc, out, err = gh("-X", "PUT", f"repos/juju35/{repo}/pulls/{n}/merge", "-f", "merge_method=squash", "-f", f"sha={sha}",
                          "-f", f"commit_title=test: make screenshot captures reproducible (#{n})", "-F", "commit_message=@/home/claude/ha-review/pr-body.md")
        print("  MERGE", rc, out[:200], err[:200])
        if rc == 0:
            st["state"] = "merged"
            st["bot_commits"] = msg.startswith("chore: refresh screenshots")
            json.dump(st, open(p, "w"))
