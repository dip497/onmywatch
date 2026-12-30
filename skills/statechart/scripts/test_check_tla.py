"""Run with: python3 skills/statechart/scripts/test_check_tla.py

Every case runs the real checker, TLA-ts, so the first run downloads it with npx. Three run at a time.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from parts import split  # noqa: E402

EXAMPLES = HERE.parent / "examples"
SPEC = (EXAMPLES / "shipping.tla").read_text()
CONFIG = (EXAMPLES / "shipping.cfg").read_text()
VIEW = (EXAMPLES / "shipping.view.mjs").read_text()
WEAK = "/\\ WF_vars(AWorkerPicksItUp) /\\ WF_vars(TheParcelShips)"
COUNTER = """---- MODULE shipping ----
EXTENDS Naturals
VARIABLES n
Init == n {start}
Up == n < {top} /\\ n' = n + 1
Again == n = {top} /\\ n' = 0
Next == Up \\/ Again
Spec == Init /\\ [][Next]_n
Small == n < {limit}
====
"""
SMALL = "SPECIFICATION Spec\nINVARIANT Small\n"
LIGHTS = """---- MODULE shipping ----
VARIABLES lamp, fan
Init == lamp = "off" /\\ fan = "off"
Lamp == lamp' = (IF lamp = "on" THEN "off" ELSE "on") /\\ UNCHANGED fan
Fan == lamp = "on" /\\ fan' = (IF fan = "on" THEN "off" ELSE "on") /\\ UNCHANGED lamp
Next == Lamp \\/ Fan
Spec == Init /\\ [][Next]_<<lamp, fan>>
NotBoth == ~(lamp = "on" /\\ fan = "on")
====
"""

KEYLESS = """---- MODULE shipping ----
EXTENDS Naturals
VARIABLES door_open, tries
Init == door_open = FALSE /\\ tries = <<0, 0>>
Try == \\E i \\in 1..2 : tries[i] < 40 /\\ tries' = [tries EXCEPT ![i] = @ + 1] /\\ UNCHANGED door_open
Open == tries[1] = 40 /\\ ~door_open /\\ door_open' = TRUE /\\ UNCHANGED tries
Next == Try \\/ Open
Spec == Init /\\ [][Next]_<<door_open, tries>>
Shut == ~door_open
====
"""

CASES = {
    "a crash every time": (SPEC, CONFIG, VIEW),
    "the crashes stop in the end": (SPEC.replace("WF_vars(TheParcelShips)", "SF_vars(TheParcelShips)"), CONFIG, VIEW),
    "nothing has to happen": (SPEC.replace(WEAK, ""), CONFIG, VIEW),
    "a sentence for no rule": (SPEC, CONFIG, VIEW.replace("PaidOrderShips:", "PaidOrderShip:")),
    "an error in a rule": (COUNTER.format(start="= 0", top=6, limit=2).replace("====", "Lookup == <<1, 2, 3>>[n + 1] > 0\n===="),
                           SMALL + "INVARIANT Lookup\n", None),
    "breaks at the start": (COUNTER.format(start="= 5", top=6, limit=3), SMALL, None),
    "two starts": (COUNTER.format(start="\\in {0, 2}", top=3, limit=9), SMALL, None),
    "a big model": (KEYLESS, "SPECIFICATION Spec\nINVARIANT Shut\nCHECK_DEADLOCK FALSE\n",
                    "export const state = (v) => ({ Door: v.door_open ? 'Open' : 'Shut', Tries: v.tries[1] === 40 ? 'All used' : 'Some left' });\n"),
    "a big model with no view": (KEYLESS, "SPECIFICATION Spec\nINVARIANT Shut\nCHECK_DEADLOCK FALSE\n", None),
    "too many states to draw": (COUNTER.format(start="= 0", top=60000, limit=2), SMALL, None),
    "too many states and no break": (COUNTER.format(start="= 0", top=60000, limit=70000), SMALL, None),
    "two things at once": (LIGHTS, "SPECIFICATION Spec\nINVARIANT NotBoth\n",
                           "export const state = (v) => ({ Lamp: v.lamp, Fan: v.fan });\n"),
    "a step that can never run": (SPEC.replace("TheWorkerCrashes ==", "TheWorkerCrashes == FALSE /\\"), CONFIG, VIEW),
    "a hidden step": (COUNTER.format(start="= 0", top=3, limit=9), SMALL,
                      "export const state = (v) => `Number ${v.n}`;\n"
                      "export const step = (a, from) => (from.n === 1 ? null : a);\n"),
}
RUNS = {}


def run(name, folder):
    spec, config, view = CASES[name]
    (folder / "shipping.tla").write_text(spec)
    (folder / "shipping.cfg").write_text(config)
    if view:
        (folder / "shipping.view.mjs").write_text(view)
    done = subprocess.run([sys.executable, str(HERE / "check_tla.py"), str(folder / "shipping.tla")],
                          capture_output=True, text=True)
    chart, page = folder / "shipping-chart/chart.json", folder / "shipping-chart/chart.html"
    return {"exit": done.returncode, "text": done.stdout + done.stderr, "has_page": page.exists(),
            "chart": json.loads(chart.read_text()) if chart.exists() else None}


def setUpModule():
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(3) as pool:
        folders = {name: Path(tmp) / str(i) for i, name in enumerate(CASES)}
        for folder in folders.values():
            folder.mkdir()
        RUNS.update(zip(CASES, pool.map(lambda name: run(name, folders[name]), CASES)))


class CheckTla(unittest.TestCase):
    def page(self, name, code):
        r = RUNS[name]
        self.assertEqual(r["exit"], code, r["text"])
        self.assertTrue(r["has_page"], r["text"])
        return r["chart"]

    def results(self, chart):
        return {r["text"]: r["result"] for r in chart["rules"]}

    def test_a_paid_order_that_never_ships_is_told_as_a_loop_in_the_readers_words(self):
        chart = self.page("a crash every time", 1)
        self.assertEqual(self.results(chart), {"Every paid order ships in the end": "broken", "Nothing is packed before you pay": "holds",
                                               "It never stops half way, with no next step": "holds"})
        story, = chart["stories"]
        self.assertEqual([s["text"] for s in story["steps"]], ["you pay", "a worker picks it up", "the worker crashes"])
        self.assertEqual((story["loop"], story["ending"]), (1, "Steps 2 to 3 can repeat forever, so this never comes true."))

    def test_the_same_rule_holds_once_the_worker_cannot_crash_every_time(self):
        chart = self.page("the crashes stop in the end", 0)
        self.assertEqual((set(self.results(chart).values()), chart["stories"]), ({"holds"}, []))

    def test_a_flow_that_just_stops_is_not_called_a_loop(self):
        story, = self.page("nothing has to happen", 1)["stories"]
        self.assertEqual((story["loop"], story["ending"]), (None, "It can stay like this forever, so this never comes true."))
        self.assertEqual(story["steps"][-1]["boxes"], ["Paid", "Waiting for a worker"])

    def test_a_sentence_for_a_rule_that_is_not_checked_is_refused(self):
        r = RUNS["a sentence for no rule"]
        self.assertEqual(r["exit"], 2)
        self.assertIn("rules names PaidOrderShip, which the config does not check", r["text"])
        self.assertIsNone(r["chart"])

    def test_a_rule_broken_at_the_start_has_a_story_of_no_steps(self):
        story, = self.page("breaks at the start", 1)["stories"]
        self.assertEqual((story["boxes"], story["steps"]), (["5"], []))

    def test_an_error_in_the_model_is_named_as_the_reason_the_page_is_not_complete(self):
        chart = self.page("an error in a rule", 2)
        self.assertEqual(self.results(chart)["Lookup"], "not checked")
        self.assertTrue(any("stopped early on an error in the model" in n for n in chart["notes"]), chart["notes"])
        self.assertFalse(any("too many" in n for n in chart["notes"]), chart["notes"])
        self.assertTrue(chart["checked"].startswith("Not every path was tried."))

    def test_every_start_is_on_the_map(self):
        part, = split(self.page("two starts", 0))
        self.assertEqual([part["boxes"][i] for i in part["starts"]], ["0", "2"])

    def test_a_big_model_still_gets_a_whole_map_of_each_part(self):
        chart = self.page("a big model", 1)
        self.assertTrue(chart["whole"])
        self.assertEqual(chart["checked"], "Every path was tried: 1,722 situations.")
        door, tries = split(chart)
        self.assertEqual((door["boxes"], tries["boxes"]), (["Shut", "Open"], ["Some left", "All used"]))
        self.assertEqual(door["moves"][0]["steps"], [{"text": "Open", "while": [{"part": "Tries", "not": False, "boxes": ["All used"]}]}])

    def test_with_no_view_each_variable_is_a_part_in_plain_words(self):
        chart = self.page("a big model with no view", 1)
        self.assertEqual((chart["names"], chart["stories"][0]["boxes"]), (["Door open", "Tries"], ["No", "0, 0"]))

    def test_past_the_limit_only_the_problem_is_drawn_and_no_reason_is_claimed(self):
        chart = self.page("too many states to draw", 1)
        self.assertIn("only the paths to the problems", chart["notes"][0])
        part, = split(chart)
        self.assertEqual(part["boxes"], ["0", "1", "2"])
        self.assertFalse(any(s["while"] for m in part["moves"] for s in m["steps"]))

    def test_past_the_limit_with_no_problem_the_page_still_says_what_holds(self):
        chart = self.page("too many states and no break", 0)
        self.assertIn("there are no maps", chart["notes"][0])
        self.assertEqual((chart["names"], set(self.results(chart).values())), ([], {"holds"}))

    def test_two_things_at_once_get_a_map_each_and_keep_their_condition(self):
        lamp, fan = split(self.page("two things at once", 1))
        self.assertEqual((lamp["name"], fan["name"]), ("Lamp", "Fan"))
        for move in fan["moves"]:
            self.assertEqual(move["steps"][0]["while"], [{"part": "Lamp", "not": False, "boxes": ["on"]}])

    def test_a_step_that_can_never_run_is_named_so_holds_is_not_trusted(self):
        chart = self.page("a step that can never run", 0)
        self.assertTrue(chart["notes"][0].startswith("Never happened: TheWorkerCrashes."))
        self.assertIn("WARN Actions that made no step: TheWorkerCrashes", RUNS["a step that can never run"]["text"])
        self.assertEqual(RUNS["the crashes stop in the end"]["chart"]["notes"], [])

    def test_a_step_the_view_hides_keeps_its_arrow(self):
        part, = split(self.page("a hidden step", 0))
        self.assertEqual(len(part["boxes"]), 4)
        self.assertIn("a step the view hides", [s["text"] for m in part["moves"] for s in m["steps"]])


if __name__ == "__main__":
    unittest.main()
