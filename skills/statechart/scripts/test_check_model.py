"""Run with: python3 skills/statechart/scripts/test_check_model.py"""
import sys
import types
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_model  # noqa: E402


def model(**parts):
    return types.SimpleNamespace(**parts)


def labels(path):
    return [label for label, _ in path][1:]


class Check(unittest.TestCase):
    def test_finds_the_double_charge_by_the_shortest_path(self):
        ex = check_model.load_model(Path(__file__).resolve().parent.parent / "examples" / "checkout.py")
        result = check_model.check(ex)
        self.assertEqual(list(result["broken"]), ["A customer is never charged twice"])
        self.assertEqual(labels(result["broken"]["A customer is never charged twice"]),
                         ["you press pay", "the charge times out", "the app retries", "the charge succeeds"])

    def test_prefers_the_short_path_when_a_long_one_also_breaks_the_rule(self):
        steps = {"long": lambda s: {"n": s["n"] + 1} if s["n"] < 5 else None,
                 "jump": lambda s: {"n": 9} if s["n"] == 0 else None}
        result = check_model.check(model(START={"n": 0}, STEPS=steps, RULES={"small": lambda s: s["n"] < 5}))
        self.assertEqual(labels(result["broken"]["small"]), ["jump"])

    def test_two_workers_lose_an_update_only_when_their_steps_interleave(self):
        def read(i):
            return lambda s: {**s, f"seen{i}": s["total"], f"pc{i}": "read"} if s[f"pc{i}"] == "start" else None

        def write(i):
            return lambda s: {**s, "total": s[f"seen{i}"] + 1, f"pc{i}": "done"} if s[f"pc{i}"] == "read" else None
        start = {"total": 0, "seen1": 0, "seen2": 0, "pc1": "start", "pc2": "start"}
        rule = "both add one"
        result = check_model.check(model(START=start, STEPS={"1 reads": read(1), "1 writes": write(1), "2 reads": read(2), "2 writes": write(2)},
                                         RULES={rule: lambda s: not (s["pc1"] == s["pc2"] == "done") or s["total"] == 2}))
        self.assertEqual(sorted(labels(result["broken"][rule])), ["1 reads", "1 writes", "2 reads", "2 writes"])

    def test_a_state_with_no_step_out_is_a_problem_unless_it_is_an_end(self):
        steps = {"go": lambda s: {"at": "b"} if s["at"] == "a" else None}
        rules = {"ok": lambda s: True}
        self.assertIsNotNone(check_model.check(model(START={"at": "a"}, STEPS=steps, RULES=rules))["no_way_out"])
        self.assertIsNone(check_model.check(model(START={"at": "a"}, STEPS=steps, RULES=rules, is_end=lambda s: s["at"] == "b"))["no_way_out"])

    def test_a_loop_that_can_never_reach_the_end_is_reported(self):
        steps = {"to loop": lambda s: {"at": "x"} if s["at"] == "a" else None,
                 "round": lambda s: {"at": "y"} if s["at"] == "x" else ({"at": "x"} if s["at"] == "y" else None),
                 "finish": lambda s: {"at": "end"} if s["at"] == "a" else None}
        result = check_model.check(model(START={"at": "a"}, STEPS=steps, RULES={"ok": lambda s: True}, is_end=lambda s: s["at"] == "end"))
        self.assertEqual(labels(result["stuck"]), ["to loop"])

    def test_refuses_to_claim_a_full_check_past_the_limit(self):
        with self.assertRaisesRegex(check_model.BadModel, "not complete"):
            check_model.check(model(START={"n": 0}, STEPS={"up": lambda s: {"n": s["n"] + 1}}, RULES={"ok": lambda s: True}, MAX_STATES=50))

    def test_refuses_a_step_that_changes_the_state_it_was_given(self):
        def bad(s):
            s["n"] = 1
            return s
        with self.assertRaisesRegex(check_model.BadModel, "changed the state"):
            check_model.check(model(START={"n": 0}, STEPS={"bad": bad}, RULES={"ok": lambda s: True}))

    def test_names_a_step_that_never_happens(self):
        result = check_model.check(model(START={"n": 0}, STEPS={"never": lambda s: None}, RULES={"ok": lambda s: True}))
        self.assertEqual(result["never_used"], ["never"])


if __name__ == "__main__":
    unittest.main()
