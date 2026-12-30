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
