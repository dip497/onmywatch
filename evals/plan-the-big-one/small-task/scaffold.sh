#!/usr/bin/env bash
set -e
cat > cli.py <<'P'
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("name")
print(parser.parse_args().name)
P
