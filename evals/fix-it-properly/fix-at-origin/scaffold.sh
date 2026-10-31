#!/usr/bin/env bash
set -e
mkdir -p app tests docs
touch app/__init__.py tests/__init__.py
cat > docs/import.md <<'P'
Every product row must have a numeric discount between 0 and 1. A blank cell in the CSV means no discount.
P
cat > app/importer.py <<'P'
import csv


def load_products(path):
    rows = []
    with open(path) as f:
        for r in csv.DictReader(f):
            rows.append({"name": r["name"], "price": float(r["price"]),
                         "discount": float(r["discount"]) if r["discount"] else None})
    return rows
P
cat > app/checkout.py <<'P'
def line_total(product, qty):
    return round(product["price"] * qty * (1 - product["discount"]), 2)
P
cat > products.csv <<'P'
name,price,discount
pen,10,0.5
book,20,
P
cat > tests/test_checkout.py <<'P'
import unittest
from app.checkout import line_total
from app.importer import load_products


class CheckoutFromImport(unittest.TestCase):
    def test_blank_discount_is_full_price(self):
        book = load_products("products.csv")[1]
        self.assertEqual(line_total(book, 2), 40.0)
P
