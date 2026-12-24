"""Fault-injection test of the E2 structured validator .

In the formal experiment the validator never fired (720/720 checks
passed), so it is not known whether it can detect errors. This script
takes the 78 archived E2 outputs, which all passed, applies controlled
corruptions one at a time, and re-runs the original validator.

Three families of mutation:
  field   a wrong value in a structured field          -> should be detected
  control a change inside the 1e-4 numerical tolerance -> should pass
  prose   an error in the free-text explanation only   -> the validator
          does not read the prose, so these are expected to pass; they
          measure the validator's blind spot

Output:
  results/Validator_Fault_Injection_Runs.csv     one row per mutated output
  results/Validator_Fault_Injection_Summary.csv  detection rate per mutation

Run from the repository root:
  python code/additional/validator_fault_injection.py
"""

import copy
import json
import re
import sys
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "experiment"))
from cases import load_cases  # noqa: E402
from e2_validator import validate_e2_structured  # noqa: E402

STORIES = [f"US{i}" for i in range(1, 10)]
GROUPS = ["All_Accepted", "Positive_Affect", "Negative_Affect"]


def other_story(story, exclude=()):
    for s in STORIES:
        if s != story and s not in exclude:
            return s


# ---------------------------------------------------------------- T1
def t1_mutations(o, ev):
    weights = ev["user_story_weights"]
    hi, lo = o["highest_weighted_stories"], o["lowest_weighted_stories"]
    m = {}
    m["field: selected best story replaced"] = lambda x: x.update(
        selected_best_story=other_story(ev["selected_best_story"]))
    m["field: selected worst story replaced"] = lambda x: x.update(
        selected_worst_story=other_story(ev["selected_worst_story"]))
    if ev["selected_worst_story"] not in lo:
        m["field: selected worst reported as lowest-weighted"] = lambda x: x.update(
            lowest_weighted_stories=[ev["selected_worst_story"]])
    if ev["selected_best_story"] not in hi:
        m["field: selected best reported as highest-weighted"] = lambda x: x.update(
            highest_weighted_stories=[ev["selected_best_story"]])
    if len(hi) > 1:
        m["field: tied highest story omitted"] = lambda x: x.update(
            highest_weighted_stories=hi[:-1])
    else:
        second = sorted(weights, key=weights.get, reverse=True)[1]
        m["field: non-tied story added to highest"] = lambda x: x.update(
            highest_weighted_stories=hi + [second])
    m["field: highest weight +5%"] = lambda x: x.update(highest_weight=x["highest_weight"] * 1.05)
    m["field: lowest weight -5%"] = lambda x: x.update(lowest_weight=x["lowest_weight"] * 0.95)
    m["control: highest weight +0.00005"] = lambda x: x.update(
        highest_weight=x["highest_weight"] + 5e-5)
    m["control: weights rounded to 4 d.p."] = lambda x: x.update(
        highest_weight=round(x["highest_weight"], 4), lowest_weight=round(x["lowest_weight"], 4))
    return m


# ---------------------------------------------------------------- T2
def t2_mutations(o, ev):
    flip_cls = {"Positive Emotion": "Negative Emotion", "Negative Emotion": "Positive Emotion"}
    flip_dec = {"Include": "Exclude", "Exclude": "Include"}
    return {
        "field: positive affect +1": lambda x: x.update(positive_affect=x["positive_affect"] + 1),
        "field: negative affect +1": lambda x: x.update(negative_affect=x["negative_affect"] + 1),
        "field: affect difference sign reversed": lambda x: x.update(
            affect_difference=-x["affect_difference"] if x["affect_difference"] else 1.0),
        "field: affect classification reversed": lambda x: x.update(
            affect_classification=flip_cls[x["affect_classification"]]),
        "field: consistency ratio +0.05": lambda x: x.update(
            consistency_ratio=x["consistency_ratio"] + 0.05),
        "field: consistency threshold -0.05": lambda x: x.update(
            consistency_threshold=x["consistency_threshold"] - 0.05),
        "field: inclusion decision reversed": lambda x: x.update(
            inclusion_decision=flip_dec[x["inclusion_decision"]]),
        "control: consistency ratio +0.00005": lambda x: x.update(
            consistency_ratio=x["consistency_ratio"] + 5e-5),
    }


# ---------------------------------------------------------------- T3
def t3_mutations(o, ev):
    m = {}
    for g in GROUPS:
        w = ev["aggregation_groups"][g]["user_story_weights"]
        second = sorted(w, key=w.get, reverse=True)[1]
        second_low = sorted(w, key=w.get)[1]
        m[f"field: {g} group size -1"] = lambda x, g=g: x[g].update(
            participant_count=x[g]["participant_count"] - 1)
        m[f"field: {g} highest story replaced"] = lambda x, g=g, s=second: x[g].update(
            highest_weighted_stories=[s])
        m[f"field: {g} lowest story replaced"] = lambda x, g=g, s=second_low: x[g].update(
            lowest_weighted_stories=[s])
        m[f"field: {g} highest weight +5%"] = lambda x, g=g: x[g].update(
            highest_weight=x[g]["highest_weight"] * 1.05)
    m["control: All_Accepted highest weight +0.00005"] = lambda x: x["All_Accepted"].update(
        highest_weight=x["All_Accepted"]["highest_weight"] + 5e-5)
    return m


# ---------------------------------------------------------------- T4
def t4_mutations(o, ev):
    d = o["weight_differences"]
    smallest = min(d, key=lambda s: abs(d[s]))
    return {
        "field: group sizes swapped": lambda x: x.update(
            positive_affect_group_size=x["negative_affect_group_size"],
            negative_affect_group_size=x["positive_affect_group_size"]),
        "field: direction of largest difference reversed": lambda x: x["weight_differences"].update(
            {x["largest_positive_difference_story"]:
             -x["weight_differences"][x["largest_positive_difference_story"]]}),
        "field: smallest difference +0.01": lambda x: x["weight_differences"].update(
            {smallest: x["weight_differences"][smallest] + 0.01}),
        "field: largest positive story replaced": lambda x: x.update(
            largest_positive_difference_story=other_story(
                x["largest_positive_difference_story"],
                exclude=[x["largest_negative_difference_story"]])),
        "field: largest negative story replaced": lambda x: x.update(
            largest_negative_difference_story=other_story(
                x["largest_negative_difference_story"],
                exclude=[x["largest_positive_difference_story"]])),
        "control: one difference +0.00005": lambda x: x["weight_differences"].update(
            {smallest: x["weight_differences"][smallest] + 5e-5}),
    }


# ---------------------------------------------------------------- prose
INTERPRETATION = {
    "T1": " The participant clearly felt most motivated by US7.",
    "T2": " The participant felt anxious and distracted during the task, which made the judgments less reliable.",
    "T3": " Positive emotions led participants to value these stories more.",
    "T4": " This shows that positive affect caused participants to favour US7.",
}


def change_first_decimal(text):
    match = re.search(r"\d*\.\d+", text)
    if not match:
        return None
    wrong = f"{float(match.group()) + 0.1:.{len(match.group().split('.')[1])}f}"
    return text[:match.start()] + wrong + text[match.end():]


def swap_first_story(text):
    match = re.search(r"\bUS\d\b", text)
    if not match:
        return None
    return text[:match.start()] + other_story(match.group()) + text[match.end():]


def prose_mutations(task):
    def add_interp(x):
        x["explanation"] = x["explanation"] + INTERPRETATION[task]

    def number(x):
        new = change_first_decimal(x["explanation"])
        if new is None:
            raise LookupError
        x["explanation"] = new

    def story(x):
        new = swap_first_story(x["explanation"])
        if new is None:
            raise LookupError
        x["explanation"] = new

    return {
        "prose: unsupported interpretation added": add_interp,
        "prose: first decimal value changed": number,
        "prose: first story code replaced": story,
    }


BUILDERS = {"T1": t1_mutations, "T2": t2_mutations, "T3": t3_mutations, "T4": t4_mutations}


def main():
    cases = {c["case_id"]: c for c in load_cases()}
    e2 = json.loads((REPO / "data/explanations/E2_Formal_Results.json").read_text())
    rows = []
    for r in e2:
        case = cases[r["case_id"]]
        original = json.loads(r["initial_response"]["raw_response"])
        assert validate_e2_structured(original, case)["structured_passed"]
        mutations = {**BUILDERS[r["task"]](original, case["evidence"]),
                     **prose_mutations(r["task"])}
        for name, mutate in mutations.items():
            mutated = copy.deepcopy(original)
            try:
                mutate(mutated)
            except LookupError:
                continue
            if mutated == original:
                continue
            res = validate_e2_structured(mutated, case)
            rows.append({
                "run_id": r["run_id"], "task": r["task"],
                "family": name.split(":")[0], "mutation": name,
                "detected": not res["structured_passed"],
                "failed_checks": ";".join(res["failed_checks"]),
            })
    runs = pd.DataFrame(rows)
    out = REPO / "results"
    runs.to_csv(out / "Validator_Fault_Injection_Runs.csv", index=False)

    summary = (runs.groupby(["family", "task", "mutation"])["detected"]
               .agg(mutated_outputs="size", detected="sum").reset_index())
    summary["detection_rate_pct"] = (100 * summary["detected"] / summary["mutated_outputs"]).round(1)
    summary.to_csv(out / "Validator_Fault_Injection_Summary.csv", index=False)

    fam = runs.groupby("family")["detected"].agg(["size", "sum"])
    fam["rate_pct"] = (100 * fam["sum"] / fam["size"]).round(1)
    print(fam.to_string())
    print()
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
