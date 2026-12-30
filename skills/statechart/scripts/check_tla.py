"""Check a TLA+ model and show the result as a page.

Usage: python3 check_tla.py SPEC.tla [--config FILE] [--view FILE] [--out DIR] [--no-page]

Runs poteto's statechart (../poteto), which writes report.md and chart.json to DIR, then builds
chart.html from chart.json. DIR must be new or empty. SPEC.view.mjs beside the spec is used as the
view when --view is not given.

Exits 0 if every rule holds, 1 if a rule breaks, and 2 if the check could not be completed: a bad
model, a tool that is missing, or a rule that was not checked.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ENGINE = HERE.parent / "poteto"
sys.path.insert(0, str(HERE))
import page  # noqa: E402


def engine_command():
    if sys.platform == "win32":
        return ["node", "--disable-warning=ExperimentalWarning", str(ENGINE / "statechart.ts")]
    return ["sh", str(ENGINE / "statechart")]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", type=Path)
    ap.add_argument("--config", type=Path)
    ap.add_argument("--view", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--no-page", action="store_true")
    a = ap.parse_args()
    out = a.out or a.spec.with_name(a.spec.stem + "-chart")
    view = a.view or a.spec.with_name(a.spec.stem + ".view.mjs")
    command = [*engine_command(), str(a.spec), "--out", str(out)]
    if a.config:
        command += ["--config", str(a.config)]
    if a.view or view.exists():
        command += ["--view", str(view)]
    if not os.environ.get("TLA2TOOLS") and not shutil.which("npx"):
        print("NOT CHECKED: this needs Node 22.18 or later with npm (https://nodejs.org)")
        return 2
    code = subprocess.run(command).returncode
    if code not in (0, 1):
        print("NOT CHECKED: the check did not finish; the reason is above")
        return 2
    lines = (out / "report.md").read_text(encoding="utf-8").splitlines()
    never = next((line for line in lines if line.startswith("Actions that made no step: ")), None)
    if never:
        print(f"WARN {never} The model may be wrong: fix it, or say why, before you trust a rule that holds")
    if "## Rules not checked" in lines:
        print("NOT COMPLETE: some rules were not checked; report.md names them")
        code = 2
    if not a.no_page:
        print("\n".join(page.build(json.loads((out / "chart.json").read_text(encoding="utf-8")), out / "chart.html")))
    return code


if __name__ == "__main__":
    sys.exit(main())
