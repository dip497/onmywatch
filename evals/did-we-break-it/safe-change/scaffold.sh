#!/usr/bin/env bash
set -e
mkdir -p app tests
touch app/__init__.py tests/__init__.py
cat > app/tax.py <<'P'
def old_tax(amount):
    return amount * 0.1


def tax(amount):
    return amount * 0.2
P
cat > app/orders.py <<'P'
from app.tax import tax


def total(amount):
    return amount + tax(amount)
P
cat > tests/test_orders.py <<'P'
import unittest
from app.orders import total


class Total(unittest.TestCase):
    def test_total(self):
        self.assertEqual(total(100), 120)
P
git init -q -b main
git config user.email eval@example.com
git config user.name eval
git add -A
git commit -qm "tax"
git checkout -qb remove-old-tax
python3 - <<'P'
s = open("app/tax.py").read()
open("app/tax.py", "w").write(s[s.index("def tax"):])
P
git add -A
git commit -qm "delete old_tax"
