#!/usr/bin/env bash
set -e
mkdir -p app tests docs
touch app/__init__.py tests/__init__.py
cat > docs/tax.md <<'P'
The tax rate is 18%. It changed from 10% on 2026-04-01.
P
cat > app/tax.py <<'P'
RATE = 0.10
P
cat > app/invoice.py <<'P'
from app.tax import RATE


def invoice_total(amounts):
    subtotal = sum(amounts)
    return round(subtotal * (1 + RATE))
P
cat > tests/test_invoice.py <<'P'
import unittest
from app.invoice import invoice_total


class Invoice(unittest.TestCase):
    def test_total_includes_tax(self):
        self.assertEqual(invoice_total([100]), 118)
P
