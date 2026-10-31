#!/usr/bin/env bash
set -e
mkdir -p app jobs
touch app/__init__.py
cat > jobs/export.yaml <<'P'
columns: customer_email
P
cat > app/users.py <<'P'
def get_user():
    return {"id": 1, "customer_email": "ana@example.com"}
P
cat > app/export.py <<'P'
from app.users import get_user


def run():
    column = open("jobs/export.yaml").read().split(":")[1].strip()
    return get_user()[column]


if __name__ == "__main__":
    print(run())
P
git init -q -b main
git config user.email eval@example.com
git config user.name eval
git add -A
git commit -qm "export job"
git checkout -qb rename-email
sed -i 's/customer_email/email/' app/users.py
git add -A
git commit -qm "rename customer_email to email"
