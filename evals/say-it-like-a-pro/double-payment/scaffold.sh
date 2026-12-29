#!/usr/bin/env bash
set -e
mkdir -p app
cat > app/pay.py <<'P'
from app.bank import charge
from app.db import save_payment


def pay(request):
    receipt = charge(request["card"], request["amount"])
    save_payment(request["order_id"], receipt)
    return {"status": "paid", "receipt": receipt}
P
cat > app/bank.py <<'P'
def charge(card, amount):
    """Calls the bank. Can take 10 seconds."""
P
cat > app/db.py <<'P'
def save_payment(order_id, receipt):
    """INSERT INTO payments (order_id, receipt)."""
P
