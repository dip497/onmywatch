"""Collect one pull request, or a base...head range, into a work folder for build.py."""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path


def git(*args):
    done = subprocess.run(["git", *args], capture_output=True)
    if done.returncode:
        sys.exit("git %s failed:\n%s" % (args[0], done.stderr.decode("utf-8", "replace")))
    return done.stdout.decode("utf-8", "replace")


def diff(*args):
    return git("diff", "--no-ext-diff", "--no-color", "-M", *args)


def common_commit(left, right):
    done = subprocess.run(["git", "merge-base", left, right], capture_output=True, text=True)
    if done.returncode:
        sys.exit("No common commit of %s and %s. %s\nIn a shallow clone, run 'git fetch --unshallow' and try again."
                 % (left, right, done.stderr.strip()))
    return done.stdout.strip()


def changed_files(base, head):
    parts = diff("--numstat", "-z", base, head).split("\0")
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


def from_github(number, remote, address):
    """GitHub compares the pull request with the commit it shares with its target. That holds after any kind of merge."""
    if not shutil.which("gh"):
        sys.exit("A GitHub pull request needs the GitHub CLI, gh. Without it, run 'git fetch %s pull/%s/head' and give "
                 "%s/<target branch>...FETCH_HEAD, which works until the merge." % (remote, number, remote))
    done = subprocess.run(["gh", "pr", "view", number, "--repo", address, "--json",
                           "title,baseRefName,baseRefOid,headRefOid"], capture_output=True)
    if done.returncode:
        sys.exit("gh could not read pull request %s of %s:\n%s" % (number, address, done.stderr.decode("utf-8", "replace")))
    pull = json.loads(done.stdout.decode("utf-8"))
    head = pull["headRefOid"]
    git("fetch", "-q", "--no-tags", "--no-write-fetch-head", remote, "refs/pull/%s/head" % number, pull["baseRefOid"])
    return {"base": common_commit(pull["baseRefOid"], head), "tree": head, "head": head,
            "subject": pull["title"], "target": pull["baseRefName"]}


def from_azure(number, remote, merge):
    git("fetch", "-q", "--no-tags", "--no-write-fetch-head", remote, "refs/pull/%s/merge" % number)
    subject = git("log", "-1", "--format=%s", merge).strip()
    into = re.search(r" into (\S+)$", subject)
    return {"base": merge + "^1", "tree": merge, "head": git("rev-parse", merge + "^2").strip(),
            "subject": subject, "target": into.group(1) if into else ""}


def from_azure_merge(number, remote):
    """Azure DevOps removes the pull request ref after the merge, but names the commit after the pull request."""
    merges = git("log", "--remotes=" + remote, "--grep=^Merged PR %s:" % number, "--format=%H %P", "--date-order").splitlines()
    if not merges:
        sys.exit("Pull request %s is neither open and free of conflicts, nor merged in a branch fetched here. Run "
                 "'git fetch %s' and try again, or give its two sides as <base>...<head>." % (number, remote))
    merge, base, *source = merges[0].split()
    print("Already merged. CHECK that this is the right one, numbers start again when a repository moves to another server:")
    for i, line in enumerate(merges):
        print("  %s %s" % ("using:" if i == 0 else "other:", git("log", "-1", "--format=%h %cs %s", line.split()[0]).strip()))
    print("For another one, run again with <commit>^1...<commit>. Fill in target in pr.json yourself.")
    return {"base": base, "tree": merge, "head": source[0] if source else merge,
            "subject": git("log", "-1", "--format=%s", merge).strip(), "target": ""}


def from_pull_request(number, remote, address):
    """GitHub keeps refs/pull/N/head for good. Azure DevOps has only refs/pull/N/merge, and only while it is open."""
    lines = git("ls-remote", remote, "refs/pull/%s/head" % number, "refs/pull/%s/merge" % number).splitlines()
    refs = {ref.rsplit("/", 1)[-1]: commit for commit, ref in (line.split("\t") for line in lines)}
    if "head" in refs:
        return from_github(number, remote, address)
    return from_azure(number, remote, refs["merge"]) if "merge" in refs else from_azure_merge(number, remote)


def from_range(left, right):
    head = git("rev-parse", "--verify", (right or "HEAD") + "^{commit}").strip()
    return {"base": common_commit(left or "HEAD", head), "tree": head, "head": head,
            "subject": git("log", "-1", "--format=%s", head).strip(), "target": ""}


def remote_address(remote):
    """git@github.com:owner/repo.git and https://github.com/owner/repo both give github.com/owner/repo."""
    url = re.sub(r"^\w+://", "", git("remote", "get-url", remote).strip().rstrip("/"))
    return re.sub(r"\.git$", "", re.sub(r"^[^@/]+@", "", url)).replace(":", "/")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", help="pull request number, pull request link, or base...head")
    parser.add_argument("--remote", default="origin", help="the remote that has the pull request")
    parser.add_argument("--out", type=Path, help="work folder")
    args = parser.parse_args()

    azure = re.fullmatch(r"https?://(\S+?/_git/[^/?#]+)/pullrequest/(\d+)(?:[/?#]\S*)?", args.target)
    github = re.fullmatch(r"https?://([^/\s]+/[^/\s]+/[^/\s]+)/pull/(\d+)(?:[/?#]\S*)?", args.target)
    link = azure or github
    number = link.group(2) if link else args.target if args.target.isdigit() else None
    if number:
        address = remote_address(args.remote)
        parts = 2 if github else 1
        if link and link.group(1).lower().split("/")[-parts:] != address.lower().split("/")[-parts:]:
            sys.exit("This pull request belongs to %s, but the remote %s here is %s. Run this from a clone of that "
                     "repository, or name another remote with --remote." % (link.group(1), args.remote, address))
        pull = from_github(number, args.remote, link.group(1)) if github else from_pull_request(number, args.remote, address)
        name = address.rsplit("/", 1)[-1] + "-PR-" + number
    elif "..." in args.target:
        pull = from_range(*args.target.split("...", 1))
        name = Path(git("rev-parse", "--show-toplevel").strip()).name + "-range-" + pull["head"][:10]
    else:
        sys.exit("Give a pull request number, its Azure DevOps or GitHub link, or base...head.")
    base, tree, head, subject = pull["base"], pull["tree"], pull["head"], pull["subject"]

    files = changed_files(base, tree)
    if not files:
        sys.exit("Nothing changed between the two sides.")
    out = args.out or Path.home() / "Downloads" / "pr-picture" / name
    out.mkdir(parents=True, exist_ok=True)
    commits = git("log", "--no-merges", "--format=%h %s", "%s..%s" % (base, head)).splitlines()
    collected = {"pr": number, "commit": head, "subject": subject, "commits": commits, "files": files}
    (out / "files.json").write_text(json.dumps(collected, indent=1, ensure_ascii=False), encoding="utf-8")
    (out / "diff.patch").write_text(diff(base, tree), encoding="utf-8")

    page = out / "pr.json"
    if page.exists():
        old = json.loads(page.read_text(encoding="utf-8"))
        if old.get("commit") != head:
            print("WARNING: pr.json was written for %s, the pull request is now at %s. Read what changed, "
                  "then update pr.json and its commit." % (str(old.get("commit"))[:11], head[:11]))
    else:
        starter = {"work_item": "", "title": "", "pr": number, "target": pull["target"], "commit": head,
                   "palette": {"ink": "", "sky": "", "accent": ""},
                   "states": [{"id": s, "button": b, "heading": "", "caption": ""}
                              for s, b in (("before", "Before the PR"), ("after", "After the PR"))],
                   "chapters": [], "notice": [], "questions": [], "loose_ends": "", "other_files": {}}
        page.write_text(json.dumps(starter, indent=2, ensure_ascii=False), encoding="utf-8")

    print("Work folder: %s\nCommit: %s\n%d files, %d commits" % (out, head[:11], len(files), len(commits)))
    for f in files:
        print("+%s -%s\t%s" % (f["added"], f["deleted"], f["path"]))


if __name__ == "__main__":
    main()
