#!/usr/bin/env bash
set -e
mkdir -p app
cat > app/orders.py <<'P'
from app.pricing import discount, shipping


def order_total(items):
    subtotal = sum(items)
    return subtotal - discount(subtotal) + shipping(subtotal)
P
cat > app/pricing.py <<'P'
def discount(subtotal):
    return subtotal * 0.1 if subtotal > 100 else 0


def shipping(subtotal):
    return 0 if subtotal > 50 else 5
P
