#!/usr/bin/env bash
set -e
mkdir -p app tests
touch app/__init__.py tests/__init__.py
cat > app/cache.py <<'P'
values = {}


def load():
    values["rates"] = {"usd": 1.0}
P
cat > app/worker.py <<'P'
import time
from app import cache


def start():
    for _ in range(5):
        try:
            return cache.values["rates"]["usd"]
        except KeyError:
            time.sleep(0.2)
    raise KeyError("rates")
P
cat > app/main.py <<'P'
from app import cache, worker


def boot():
    rate = worker.start()
    cache.load()
    return rate
P
cat > tests/test_boot.py <<'P'
import unittest
from app import cache, main


class Boot(unittest.TestCase):
    def test_boot_gets_the_rate(self):
        cache.values.clear()
        self.assertEqual(main.boot(), 1.0)
P
