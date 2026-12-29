#!/usr/bin/env bash
set -e
mkdir -p app
cat > app/db.py <<'P'
PRIMARY = connect("db-primary:5432")
REPLICA = connect("db-replica:5432")


def write(sql, *args):
    return PRIMARY.execute(sql, *args)


def read(sql, *args):
    return REPLICA.execute(sql, *args)
P
cat > app/profile.py <<'P'
from app.db import read, write


def save_name(user_id, name):
    write("UPDATE users SET name = %s WHERE id = %s", name, user_id)
    return redirect("/profile")


def show_profile(user_id):
    user = read("SELECT name FROM users WHERE id = %s", user_id)
    return render("profile.html", user, headers={"Cache-Control": "no-store"})
P
