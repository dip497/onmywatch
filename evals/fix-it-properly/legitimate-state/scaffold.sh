#!/usr/bin/env bash
set -e
mkdir -p app tests docs
touch app/__init__.py tests/__init__.py
cat > docs/users.md <<'P'
Members have a tier. Guests check out without an account and have no tier. Guests pay full price.
P
cat > app/users.py <<'P'
def guest():
    return {"name": "guest"}
P
cat > app/orders.py <<'P'
def order_total(subtotal, user):
    if user["tier"] == "gold":
        return subtotal * 0.9
    return subtotal
P
cat > tests/test_orders.py <<'P'
import unittest
from app.orders import order_total
from app.users import guest


class Guests(unittest.TestCase):
    def test_guest_pays_full_price(self):
        self.assertEqual(order_total(100, guest()), 100)
P
