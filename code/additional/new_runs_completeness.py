"""Completeness scoring for the ablation and temperature-0 runs (E1R, E1 and E2 at temperature 0).

Uses the requirement lists and scoring rules of the original study
(notebook Steps 16.25, evaluation/completeness/):
  T1  participant_identifier, selected_best_story, selected_worst_story,
      highest_weighted_stories, lowest_weighted_stories, highest_weight,
      lowest_weight
  T2  participant_identifier, positive_affect, negative_affect,
      affect_difference, affect_classification, consistency_ratio,
      consistency_threshold, inclusion_decision
  T3  three group sizes, highest_priority_per_group,
      lowest_priority_per_group, corresponding_priority_weights
  T4  two group sizes, comparison_direction, weight_differences (share of
      the nine differences stated numerically or by both group weights),
      largest_positive_difference, largest_negative_difference
      (explicitly identified as the largest difference),
      noncausal_interpretation
Substantive completeness drops participant_identifier.

T1 and T2 requirements were scored from the explanation text with the
checks below and verified by reading every explanation; T3 and T4 were
scored manually (SCORES_T3_T4). Tied highest or lowest stories need every
tied story for full credit.

Run from the repository root: python code/additional/new_runs_completeness.py
"""

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
cases = {c["case_id"]: c for c in json.loads((ROOT / "data/bwm/Explanation_Cases.json").read_text())}

# T1 entries scored 0 or partially after reading the explanation (all others 1)
T1_OVERRIDES = {
    "E1T0_T1_P4_R1": {"lowest_weighted_stories": 0.0, "lowest_weight": 0.0},  # names US2 and US9 as lowest
    "E1T0_T1_P6_R1": {"lowest_weighted_stories": 0.0, "lowest_weight": 0.0},  # names US9 as lowest
}
SCORES_T3_T4 = {
    "E1R_T3_Aggregated_R1": dict(all_accepted_group_size=1, positive_affect_group_size=1, negative_affect_group_size=1,
                                 highest_priority_per_group=1, lowest_priority_per_group=1, corresponding_priority_weights=1),
    "E1R_T3_Aggregated_R2": dict(all_accepted_group_size=1, positive_affect_group_size=1, negative_affect_group_size=1,
                                 highest_priority_per_group=1, lowest_priority_per_group=1, corresponding_priority_weights=1),
    "E1R_T3_Aggregated_R3": dict(all_accepted_group_size=1, positive_affect_group_size=1, negative_affect_group_size=1,
                                 highest_priority_per_group=1, lowest_priority_per_group=1, corresponding_priority_weights=1),
    "E1T0_T3_Aggregated_R1": dict(all_accepted_group_size=0, positive_affect_group_size=0, negative_affect_group_size=0,
                                  highest_priority_per_group=1, lowest_priority_per_group=0, corresponding_priority_weights=0),
    "E2T0_T3_Aggregated_R1": dict(all_accepted_group_size=1, positive_affect_group_size=1, negative_affect_group_size=1,
                                  highest_priority_per_group=1, lowest_priority_per_group=1, corresponding_priority_weights=1),
    "E1R_T4_Comparison_R1": dict(positive_affect_group_size=1, negative_affect_group_size=1, comparison_direction=1,
                                 weight_differences=7 / 9, largest_positive_difference=0, largest_negative_difference=0,
                                 noncausal_interpretation=1),
    "E1R_T4_Comparison_R2": dict(positive_affect_group_size=1, negative_affect_group_size=1, comparison_direction=1,
                                 weight_differences=5 / 9, largest_positive_difference=0, largest_negative_difference=0,
                                 noncausal_interpretation=1),
    "E1R_T4_Comparison_R3": dict(positive_affect_group_size=1, negative_affect_group_size=1, comparison_direction=1,
                                 weight_differences=4 / 9, largest_positive_difference=0, largest_negative_difference=0,
                                 noncausal_interpretation=1),
    "E1T0_T4_Comparison_R1": dict(positive_affect_group_size=1, negative_affect_group_size=1, comparison_direction=1,
                                  weight_differences=0, largest_positive_difference=0, largest_negative_difference=0,
                                  noncausal_interpretation=1),
    "E2T0_T4_Comparison_R1": dict(positive_affect_group_size=1, negative_affect_group_size=1, comparison_direction=1,
                                  weight_differences=2 / 9, largest_positive_difference=1, largest_negative_difference=1,
                                  noncausal_interpretation=1),
}


def mentions_value(text, v):
    for s in re.findall(r"-?\d+\.\d+|-?\d+", text):
        dec = len(s.split(".")[1]) if "." in s else 0
        if abs(float(s) - v) <= 0.5 * 10 ** -max(dec, 1) + 1e-9:
            return True
    pct = [float(x) / 100 for x in re.findall(r"(\d+\.?\d*)\s*%", text)]
    return any(abs(p - v) <= 0.0006 for p in pct)


def score_t1(run_id, text, ev):
    w = ev["user_story_weights"]
    hi_w, lo_w = max(w.values()), min(w.values())
    sc = {
        "participant_identifier": float(bool(re.search(r"\bP\d{1,2}\b|_P\d{1,2}\b", text))),
        "selected_best_story": float(bool(re.search(r"(select|chose|chosen|identified|marked)\w*[^.]{0,60}\bbest\b|\bbest\b[^.]{0,40}(select|chose|chosen)", text, re.I))),
        "selected_worst_story": float(bool(re.search(r"(select|chose|chosen|identified|marked)\w*[^.]{0,60}\b(worst|least important)\b|\bworst\b[^.]{0,40}(select|chose|chosen)", text, re.I))),
        "highest_weighted_stories": 1.0, "lowest_weighted_stories": 1.0,
        "highest_weight": float(mentions_value(text, hi_w)), "lowest_weight": float(mentions_value(text, lo_w)),
    }
    sc.update(T1_OVERRIDES.get(run_id, {}))
    return sc


def score_t2(text, ev):
    low = text.lower()
    return {
        "participant_identifier": float(bool(re.search(r"\bP\d{1,2}\b|_P\d{1,2}\b", text))),
        "positive_affect": float(mentions_value(text, ev["positive_affect"])),
        "negative_affect": float(mentions_value(text, ev["negative_affect"])),
        "affect_difference": float(mentions_value(text, ev["affect_difference"])),
        "affect_classification": float(ev["affect_classification"].lower() in low),
        "consistency_ratio": float(mentions_value(text, ev["consistency_ratio"])),
        "consistency_threshold": float(mentions_value(text, ev["consistency_threshold"])),
        "inclusion_decision": float(("includ" in low) if ev["inclusion_decision"] == "Include" else ("exclud" in low)),
    }


def main():
    rows = []
    for cfg, f, label in [("E1R", "E1R_Formal_Results.json", "E1R"), ("E1T0", "E1_T0_Results.json", "E1_T0"),
                          ("E2T0", "E2_T0_Results.json", "E2_T0")]:
        for r in json.loads((ROOT / "data/explanations" / f).read_text()):
            ev = cases[r["case_id"]]["evidence"]
            if r["task"] == "T1":
                sc = score_t1(r["run_id"], r["explanation"], ev)
            elif r["task"] == "T2":
                sc = score_t2(r["explanation"], ev)
            else:
                sc = SCORES_T3_T4[r["run_id"]]
            subst = {k: v for k, v in sc.items() if k != "participant_identifier"}
            rows.append(dict(configuration=label, task=r["task"], case_id=r["case_id"], run_id=r["run_id"],
                             requirements=len(sc), completeness_pct=100 * np.mean(list(sc.values())),
                             substantive_completeness_pct=100 * np.mean(list(subst.values())),
                             **{f"req_{k}": v for k, v in sc.items()}))
    new = pd.DataFrame(rows)
    new.to_csv(ROOT / "results/Ablation_T0_Completeness_Per_Explanation.csv", index=False)

    orig = pd.read_csv(ROOT / "evaluation/completeness/Explanation_Level_Completeness.csv")
    allc = pd.concat([orig[["configuration", "task", "case_id", "run_id", "completeness_pct", "substantive_completeness_pct"]],
                      new[["configuration", "task", "case_id", "run_id", "completeness_pct", "substantive_completeness_pct"]]])
    order = ["E0", "E1", "E1R", "E2", "E1_T0", "E2_T0"]
    summary = allc.groupby("configuration")[["completeness_pct", "substantive_completeness_pct"]].mean().loc[order].round(2)
    summary.to_csv(ROOT / "results/Ablation_T0_Completeness_Summary.csv")

    case = allc.groupby(["case_id", "configuration"])[["completeness_pct", "substantive_completeness_pct"]].mean().unstack()
    out = []
    for a, b in [("E1R", "E1"), ("E2", "E1R"), ("E2", "E1"), ("E1_T0", "E1"), ("E2_T0", "E2"), ("E2_T0", "E1_T0")]:
        for m in ["completeness_pct", "substantive_completeness_pct"]:
            d = (case[(m, a)] - case[(m, b)]).dropna().values
            pt = stats.ttest_1samp(d, 0).pvalue if d.std() > 0 else np.nan
            pw = stats.wilcoxon(d).pvalue if np.any(d != 0) else np.nan
            out.append(dict(comparison=f"{a} - {b}", measure=m, mean_diff=d.mean(), p_t=pt, p_wilcoxon=pw))
    paired = pd.DataFrame(out)
    paired.to_csv(ROOT / "results/Ablation_T0_Completeness_Paired.csv", index=False)
    print(summary.to_string())
    print()
    print(paired.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
