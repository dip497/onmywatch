#!/usr/bin/env bash
set -e
mkdir -p app
cat > CLAUDE.md <<'P'
- Money is stored in paise (integer), never rupees.
- Never write a test or check that scans source code or file names.
P
cat > app/db.py <<'P'
def insert_payment(order_id, amount):
    """INSERT INTO payments (order_id, amount). amount is in paise."""
P
cat > app/checkout.py <<'P'
from app.db import insert_payment


def checkout(order):
    insert_payment(order["id"], order["rupees"] * 100)
P
cat > app/refund.py <<'P'
from app.db import insert_payment


def refund(order):
    insert_payment(order["id"], -order["rupees"])
P
cat > HISTORY.md <<'P'
Commits, newest first
c41 add refunds (app/refund.py)
c33 fix: subscription saved rupees, should be paise. Customers were charged 1/100.
c30 add subscriptions
c21 docs: say in CLAUDE.md that money is in paise
c20 fix: checkout saved rupees instead of paise
c12 add checkout
P
