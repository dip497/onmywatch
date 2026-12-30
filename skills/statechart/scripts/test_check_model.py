"""Run with: python3 skills/statechart/scripts/test_check_model.py"""
import sys
import types
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_model  # noqa: E402
import page  # noqa: E402
from parts import split  # noqa: E402

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def model(**parts):
    return types.SimpleNamespace(**parts)


def labels(path):
    return [label for label, _ in path][1:]


def chart_of(m):
    result = check_model.check(m)
    return check_model.chart_spec(m, result, *check_model.boxes_for(m, result["states"]))


def counter(top, limit):
    return model(START={"n": 0}, STEPS={"up": lambda s: {"n": s["n"] + 1} if s["n"] < top else None},
                 RULES={"it stays small": lambda s: s["n"] < limit}, is_end=lambda s: s["n"] == top)


class Check(unittest.TestCase):
    def test_finds_the_double_charge_by_the_shortest_path(self):
        ex = check_model.load_model(EXAMPLES / "checkout.py")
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


class Page(unittest.TestCase):
    def test_a_hospital_is_a_few_boxes_for_each_part_and_every_reason_is_the_real_one(self):
        chart = chart_of(check_model.load_model(EXAMPLES / "hospital.py"))
        self.assertGreater(len(chart["situations"]), 1000)
        parts = {p["name"]: p for p in split(chart)}
        self.assertLessEqual(max(len(p["boxes"]) for p in parts.values()), 4)
        self.assertEqual(parts["Asha"]["boxes"], ["Waiting", "In bed", "Can go home", "Gone home"])
        names, checked = chart["names"], 0
        for name, part in parts.items():
            for move in part["moves"]:
                for step in move["steps"]:
                    here = [i for i, s in enumerate(chart["situations"]) if s[names.index(name)] == part["boxes"][move["from"]]]
                    says = {i for i in here if all((chart["situations"][i][names.index(r["part"])] in r["boxes"]) != r["not"] for r in step["while"])}
                    really = {a for a, b, text in chart["moves"] if text == step["text"]
                              and chart["situations"][b][names.index(name)] == part["boxes"][move["to"]]} & set(here)
                    self.assertTrue(says == really, (name, step))
                    checked += 1
        self.assertGreater(checked, 20)

    def test_the_problem_opens_first_and_shows_what_each_step_changes(self):
        chart = chart_of(check_model.load_model(EXAMPLES / "checkout.py"))
        self.assertEqual([r["text"] for r in chart["rules"] if r["result"] == "broken"], ["A customer is never charged twice"])
        story = chart["stories"][0]
        self.assertEqual([s["text"] for s in story["steps"]], ["you press pay", "the charge times out", "the app retries", "the charge succeeds"])
        self.assertEqual((story["boxes"], story["steps"][-1]["boxes"]), (["In the cart", "Nothing"], ["Paid", "Twice"]))

    def test_without_screen_each_value_is_a_part_in_plain_words(self):
        m = model(START={"door_open": False, "people": []}, STEPS={"in": lambda s: {"door_open": True, "people": ["Ana"]}}, RULES={"ok": lambda s: True})
        chart = chart_of(m)
        self.assertEqual((chart["names"], chart["situations"]), (["Door open", "People"], [["No", "None"], ["Yes", "Ana"]]))

    def test_screen_must_name_the_same_parts_every_time(self):
        m = counter(2, 9)
        m.screen = lambda s: {"Count": s["n"]} if s["n"] else {"Counter": 0}
        with self.assertRaisesRegex(check_model.BadModel, "the same parts"):
            chart_of(m)

    def test_a_part_with_too_many_boxes_draws_the_problem_and_says_what_is_missing(self):
        chart = chart_of(counter(200, 3))
        part, = split(chart)
        self.assertEqual((part["boxes"], part["total"]), (["0", "1", "2", "3"], 201))
        self.assertIn("197 more boxes are not drawn", page.page(chart, [part]))
        self.assertTrue(any("201 boxes" in w for w in page.warnings(chart, [part])))

    def test_a_path_step_that_changes_no_box_is_a_warning(self):
        m = counter(3, 2)
        m.screen = lambda s: "Counting"
        chart = chart_of(m)
        self.assertTrue(any("changes no box" in w for w in page.warnings(chart, split(chart))))

    def test_words_from_the_model_cannot_become_page_code(self):
        m = model(START={"n": 0}, STEPS={"</script><script>x": lambda s: {"n": 1} if s["n"] == 0 else None},
                  RULES={"<b>never</b>": lambda s: s["n"] == 0}, screen=lambda s: {"<i>": f"<u>{s['n']}"})
        chart = chart_of(m)
        text = page.page(chart, split(chart))
        for bad in ("<script>x", "<b>never", "<i>", "<u>"):
            self.assertNotIn(bad, text)


if __name__ == "__main__":
    unittest.main()
