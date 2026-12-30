"""Collect one pull request, a base...head range, or start a plan, in a work folder for build.py."""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path


def git(*args, check=True):
    done = subprocess.run(["git", *args], capture_output=True)
    if check and done.returncode:
        sys.exit("git %s failed:\n%s" % (args[0], done.stderr.decode("utf-8", "replace")))
    return done.stdout.decode("utf-8", "replace")


def changed_files(base, head):
    parts = git("diff", "-M", "--numstat", "-z", base, head).split("\0")
    files, i = [], 0
    while i < len(parts) and parts[i]:
        added, deleted, path = parts[i].lstrip("\n").split("\t", 2)
        entry = {"path": path, "added": added, "deleted": deleted}
        if not path:
            entry["renamed_from"], entry["path"] = parts[i + 1], parts[i + 2]
            i += 2
        files.append(entry)
        i += 1
    return files


def from_merge_commit(number, remote):
    """Azure DevOps removes the pull request ref after the merge, but names the commit after the pull request."""
    merges = git("log", "--remotes=" + remote, "--grep=^Merged PR %s:" % number, "--format=%H %P", "--date-order").splitlines()
    if not merges:
        sys.exit("Pull request %s is neither open and free of conflicts, nor merged in a branch fetched here. Run "
                 "'git fetch %s' and try again, or give its two sides as <base>...<head>." % (number, remote))
    merge, base, *source = merges[0].split()
    print("Already merged. CHECK that this is the right one, pull request numbers were reused when the server moved:")
    for i, line in enumerate(merges):
        print("  %s %s" % ("using:" if i == 0 else "other:", git("log", "-1", "--format=%h %cs %s", line.split()[0]).strip()))
    print("For another one, run again with <commit>^1...<commit>. Fill in target in pr.json yourself.")
    return base, merge, source[0] if source else merge, git("log", "-1", "--format=%s", merge).strip()


def from_pull_request(number, remote):
    ref = "refs/pull/%s/merge" % number
    found = git("ls-remote", remote, ref).split()
    if not found:
        return from_merge_commit(number, remote)
    git("fetch", "-q", "--no-write-fetch-head", remote, ref)
    merge = found[0]
    return merge + "^1", merge, git("rev-parse", merge + "^2").strip(), git("log", "-1", "--format=%s", merge).strip()


def write_starter(page, number, target, commit, buttons):
    starter = {"work_item": "", "title": "", "pr": number, "target": target, "commit": commit,
               "palette": {"ink": "", "sky": "", "accent": ""},
               "states": [{"id": s, "button": b, "heading": "", "caption": ""}
                          for s, b in zip(("before", "after"), buttons)],
               "chapters": [], "notice": [], "questions": [], "loose_ends": "", "other_files": {}}
    page.write_text(json.dumps(starter, indent=2, ensure_ascii=False), encoding="utf-8")


def start_plan(name, out):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name):
        sys.exit("Give the plan a short name without spaces, such as bug-515 or report-export.")
    out = out or Path.home() / "Downloads" / "pr-picture" / ("plan-" + name)
    if (out / "files.json").exists() and not json.loads((out / "files.json").read_text(encoding="utf-8")).get("plan"):
        sys.exit("%s already holds a pull request. Choose another folder." % out)
    out.mkdir(parents=True, exist_ok=True)
    collected = {"plan": True, "commit": "", "files": []}
    (out / "files.json").write_text(json.dumps(collected, indent=1), encoding="utf-8")
    if not (out / "pr.json").exists():
        write_starter(out / "pr.json", None, "", "", ("Today", "After the change"))
    print("Work folder: %s\nSave the full plan or ticket text there as plan.md." % out)


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", nargs="?", help="pull request number, pull request link, or base...head")
    parser.add_argument("--plan", metavar="NAME", help="start a page for a plan or ticket that has no code yet")
    parser.add_argument("--remote", default="origin")
    parser.add_argument("--out", type=Path, help="work folder")
    args = parser.parse_args()
    if bool(args.plan) == bool(args.target):
        parser.error("give a pull request or range, or --plan <name>")
    if args.plan:
        return start_plan(args.plan, args.out)

    pull = re.fullmatch(r"(?:https?://\S+/_git/([^/?]+)/pullrequest/)?(\d+)(?:[/?#]\S*)?", args.target)
    if pull:
        repo, number = pull.groups()
        if repo and not git("remote", "get-url", args.remote).strip().rstrip("/").endswith("/" + repo):
            sys.exit("This pull request belongs to %s. Run this from a clone of that repository." % repo)
        base, tree, head, subject = from_pull_request(number, args.remote)
        name = "PR-" + number
    elif "..." in args.target:
        left, right = args.target.split("...", 1)
        head = tree = git("rev-parse", "--verify", (right or "HEAD") + "^{commit}").strip()
        base = git("merge-base", left, head).strip()
        number, subject = None, git("log", "-1", "--format=%s", head).strip()
        name = "range-" + head[:10]
    else:
        sys.exit("Give a pull request number, its link, or base...head.")

    out = args.out or Path.home() / "Downloads" / "pr-picture" / name
    out.mkdir(parents=True, exist_ok=True)
    files = changed_files(base, tree)
    if not files:
        sys.exit("Nothing changed between the two sides.")
    commits = git("log", "--no-merges", "--format=%h %s", "%s..%s" % (base, head)).splitlines()
    collected = {"pr": number, "commit": head, "subject": subject, "commits": commits, "files": files}
    (out / "files.json").write_text(json.dumps(collected, indent=1, ensure_ascii=False), encoding="utf-8")
    (out / "diff.patch").write_text(git("diff", "-M", base, tree), encoding="utf-8")

    page = out / "pr.json"
    if page.exists():
        old = json.loads(page.read_text(encoding="utf-8"))
        if old.get("commit") != head:
            print("WARNING: pr.json was written for %s, the pull request is now at %s. Read what changed, "
                  "then update pr.json and its commit." % (str(old.get("commit"))[:11], head[:11]))
    else:
        into = re.search(r" into (\S+)$", subject)
        write_starter(page, number, into.group(1) if into else "", head, ("Before the PR", "After the PR"))

    print("Work folder: %s\nCommit: %s\n%d files, %d commits" % (out, head[:11], len(files), len(commits)))
    for f in files:
        print("+%s -%s\t%s" % (f["added"], f["deleted"], f["path"]))


if __name__ == "__main__":
    main()
