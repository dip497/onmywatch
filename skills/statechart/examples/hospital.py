"""One bed, two patients. Each has a lab test, a medicine and a bill that move on their own.

Shows a model with many parts: thousands of situations, but no part has more than a few boxes.
"""
TITLE = "One Hospital Bed, Two Patients"

PATIENTS = ("Asha", "Ravi")
START = {"bed": "ready", "in_bed": [], **{p: {"place": "waiting", "test": "none", "medicine": "none", "bill": "open", "unbilled": False}
                                          for p in PATIENTS}}
STEPS = {}


def step(words):
    """Add one step for each patient. The step gets the patient's record and the whole hospital."""
    def add(do):
        for p in PATIENTS:
            def run(s, p=p):
                new = {**s, "in_bed": list(s["in_bed"]), p: dict(s[p])}
                return new if do(new[p], new, p) else None
            STEPS[words.format(p)] = run
        return do
    return add


@step("{} is given the bed")
def _(me, all_, p):
    if me["place"] == "waiting" and all_["bed"] == "ready":
        me["place"], all_["bed"] = "in bed", "taken"
        all_["in_bed"].append(p)
        return True


@step("the doctor orders a test for {}")
def _(me, all_, p):
    if me["place"] == "in bed" and me["test"] == "none":
        me["test"] = "ordered"
        return True


@step("the lab sends {}'s result")
def _(me, all_, p):
    if me["test"] == "ordered":
        me["test"] = "result ready"
        return True


@step("the doctor reads {}'s result")
def _(me, all_, p):
    if me["test"] == "result ready" and me["place"] != "gone home":
        me["test"] = "read"
        return True


@step("the doctor orders medicine for {}")
def _(me, all_, p):
    if me["place"] == "in bed" and me["medicine"] == "none":
        me["medicine"] = "ordered"
        return True


@step("the nurse gives {} the medicine")
def _(me, all_, p):
    if me["medicine"] == "ordered" and me["place"] != "gone home":
        me["medicine"] = "given"
        me["unbilled"] = me["bill"] != "open"
        return True


@step("the doctor says {} can go home")
def _(me, all_, p):
    if me["place"] == "in bed":
        me["place"], me["bill"] = "can go home", "closed"
        return True


@step("{} pays the bill")
def _(me, all_, p):
    if me["bill"] == "closed":
        me["bill"] = "paid"
        return True


@step("{} goes home")
def _(me, all_, p):
    if me["place"] == "can go home" and me["bill"] == "paid":
        me["place"], all_["bed"] = "gone home", "needs cleaning"
        all_["in_bed"].remove(p)
        return True


def the_bed_is_cleaned(s):
    if s["bed"] == "needs cleaning":
        return {**s, "bed": "ready"}


STEPS["the bed is cleaned"] = the_bed_is_cleaned

RULES = {
    "Two patients are never in the same bed": lambda s: len(s["in_bed"]) <= 1,
    "Nobody goes home before a doctor reads their test": lambda s: all(s[p]["place"] != "gone home" or s[p]["test"] in ("none", "read") for p in PATIENTS),
    "Every medicine given is on the bill": lambda s: not any(s[p]["unbilled"] for p in PATIENTS),
    "Nobody goes home without paying": lambda s: all(s[p]["place"] != "gone home" or s[p]["bill"] == "paid" for p in PATIENTS),
}


def screen(s):
    parts = {"Bed": s["bed"].capitalize()}
    for p in PATIENTS:
        me = s[p]
        parts[p] = me["place"].capitalize()
        parts[f"{p}'s test"] = "No test" if me["test"] == "none" else me["test"].capitalize()
        parts[f"{p}'s medicine"] = "No medicine" if me["medicine"] == "none" else me["medicine"].capitalize() + (", not on the bill" if me["unbilled"] else "")
        parts[f"{p}'s bill"] = me["bill"].capitalize()
    return parts


def is_end(s):
    return all(s[p]["place"] == "gone home" for p in PATIENTS)
