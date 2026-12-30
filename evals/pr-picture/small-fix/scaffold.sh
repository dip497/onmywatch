#!/usr/bin/env bash
set -e
git init -q -b main
git config user.name eval
git config user.email eval@example.com
mkdir -p app
cat > app/reminder.py <<'P'
from app import mailer


def run(due):
    for item in due:
        mailer.send(item["owner"], "Reminder: " + item["name"])
P
cat > app/mailer.py <<'P'
def send(to, subject):
    print("mail", to, subject)
P
touch app/__init__.py
git add -A
git commit -qm "Send reminders"
git switch -qc fix-reminder
cat > app/reminder.py <<'P'
from app import mailer


def run(due):
    for item in due:
        if item.get("reminded"):
            continue
        item["reminded"] = True
        mailer.send(item["owner"], "Reminder: " + item["name"])
P
cat > app/mailer.py <<'P'
def send(to, subject):
    if not to:
        return False
    print("mail", to, subject)
    return True
P
git commit -qam "Send a reminder once, and skip a record without an owner"
mkdir page
git diff main fix-reminder > page/diff.patch
cat > page/files.json <<J
{"pr": null, "commit": "$(git rev-parse HEAD)", "subject": "$(git log -1 --format=%s)",
 "commits": ["$(git log -1 --format='%h %s')"],
 "files": [{"path": "app/mailer.py", "added": "3", "deleted": "0"}, {"path": "app/reminder.py", "added": "3", "deleted": "0"}]}
J
cat > page/pr.json <<J
{"work_item": "", "title": "", "pr": null, "target": "", "commit": "$(git rev-parse HEAD)",
 "palette": {"ink": "", "sky": "", "accent": ""},
 "states": [{"id": "before", "button": "Before the PR", "heading": "", "caption": ""},
            {"id": "after", "button": "After the PR", "heading": "", "caption": ""}],
 "chapters": [], "notice": [], "questions": [], "loose_ends": "", "other_files": {}}
J
