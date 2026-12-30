"""A checkout that retries a charge after a timeout. A timed-out charge may still have gone through."""
TITLE = "Checkout With a Retry"

START = {"phase": "cart", "charged": 0, "retries": 0}


def you_press_pay(s):
    if s["phase"] == "cart":
        return {**s, "phase": "paying"}


def the_charge_succeeds(s):
    if s["phase"] == "paying":
        return {**s, "phase": "paid", "charged": s["charged"] + 1}


def the_charge_times_out(s):
    """Two outcomes the app cannot tell apart: the bank took the money, or it did not."""
    if s["phase"] == "paying" and s["retries"] < 1:
        return [{**s, "phase": "retrying", "retries": s["retries"] + 1},
                {**s, "phase": "retrying", "retries": s["retries"] + 1, "charged": s["charged"] + 1}]


def the_app_retries(s):
    if s["phase"] == "retrying":
        return {**s, "phase": "paying"}


STEPS = {"you press pay": you_press_pay, "the charge succeeds": the_charge_succeeds,
         "the charge times out": the_charge_times_out, "the app retries": the_app_retries}

RULES = {"A customer is never charged twice": lambda s: s["charged"] <= 1,
         "A paid order has been charged": lambda s: s["phase"] != "paid" or s["charged"] >= 1}


def screen(s):
    return {"Order": {"cart": "In the cart", "paying": "Paying", "retrying": "Waiting to retry", "paid": "Paid"}[s["phase"]],
            "Money taken": ["Nothing", "Once", "Twice"][s["charged"]]}


def is_end(s):
    return s["phase"] == "paid"
