#!/usr/bin/env bash
set -e
mkdir -p app tests
touch app/__init__.py tests/__init__.py
cat > app/parse.py <<'P'
def first_word(text):
    return text.split()[0]
P
cat > tests/test_parse.py <<'P'
import unittest
from app.parse import first_word


class Parse(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(first_word(""), "")
P
git init -q -b main
git config user.email eval@example.com
git config user.name eval
git add -A
git commit -qm "parser"
cat > app/parse.py <<'P'
def first_word(text):
    words = text.split()
    return words[0] if words else ""
P
