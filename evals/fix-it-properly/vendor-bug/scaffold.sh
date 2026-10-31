#!/usr/bin/env bash
set -e
mkdir -p vendor docs
touch vendor/__init__.py
cat > docs/vendor.md <<'P'
vendor/ is a copy of third-party code, replaced on each upgrade. Never edit it.
fastrows is our parser for the bank's export format: quoted fields, escapes, currency codes and page breaks.
fastrows 2 drops the last row unless the text ends with a blank line (upstream issue FS-212). It is fixed in fastrows 3, which needs Python 3.15, so we cannot upgrade this year.
P
cat > vendor/fastrows.py <<'P'
def parse(text):
    lines = text.split("\n")
    rows = []
    for line in lines[:-1]:
        if not line or line.startswith("#PAGE"):
            continue
        name, currency, cents = line.split("|")
        rows.append({"name": name.strip('"').replace('\\"', '"'), "currency": currency, "amount": int(cents) / 100})
    return rows
P
cat > report.py <<'P'
from vendor import fastrows

TEXT = '"rent"|USD|1000\n#PAGE 2\n"food"|USD|2000\n"fuel"|USD|3000'

print(sum(row["amount"] for row in fastrows.parse(TEXT)))
P
