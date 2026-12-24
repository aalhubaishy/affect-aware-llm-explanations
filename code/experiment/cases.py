"""Benchmark cases, task descriptions, system prompts and user-prompt builders.

Logic follows the original Colab notebook
(archive/LLM_Explanation_Experiment_Colab.ipynb): case construction in
cells 16 and 19, task descriptions and the E1 user prompt in cell 37,
the E1 system prompt in cell 36, the E2 system prompt in cell 59 and the
E2 user prompt in cell 84. verify_reproduction.py checks that every
prompt built here is byte-identical to the archived run records.
"""

import json
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
DATASET = REPO / "data" / "bwm" / "LLM_Experiment_Dataset_Complete.xlsx"
SELECTIONS = REPO / "data" / "bwm" / "Selected_Best_Worst.csv"
CASES_JSON = REPO / "data" / "bwm" / "Explanation_Cases.json"
STORIES = [f"US{i}" for i in range(1, 10)]

# --- cell 36 ---
E1_SYSTEM_PROMPT = """
You are an assistant explaining the results of a
Best-Worst Method (BWM) user-story prioritization study.

Write a clear, concise, and understandable explanation
for the supplied case.

Use the information provided in the case.
Explain the relevant prioritization, affect, or
consistency results according to the task.

Do not invent missing information.
Do not make causal claims about the relationship
between affect and prioritization.

Write the explanation in plain English.
Do not use bullet points.
""".strip()

# --- cell 59 ---
E2_SYSTEM_PROMPT = """
You are an evidence-grounded assistant explaining results
from a Best-Worst Method (BWM) user-story prioritization study.

Your explanation must be strictly grounded in the supplied
case evidence.

Rules:
1. Use only facts contained in the supplied evidence.
2. Preserve the exact meaning of all numerical results.
3. Distinguish a participant's selected best and worst
   stories from the stories with the highest and lowest
   calculated priority weights.
4. Explicitly acknowledge ties when multiple stories
   have the same highest or lowest weight.
5. Explain affect classification, consistency ratios,
   thresholds, and inclusion decisions only when relevant
   to the task.
6. For aggregated results, distinguish the three groups
   and report their group sizes accurately.
7. For comparisons, identify the direction of differences
   correctly and avoid causal interpretations.
8. Do not invent reasons, motivations, or contextual
   information not provided in the evidence.
9. Write a clear, concise explanation in plain English.
10. Do not use bullet points.

If the evidence does not support a particular conclusion,
do not make that conclusion.
""".strip()

# --- cell 37 ---
TASK_DESCRIPTIONS = {
    "T1": (
        "Explain the individual participant's "
        "user-story prioritization results."
    ),
    "T2": (
        "Explain the participant's affect scores, "
        "affect classification, BWM consistency, "
        "and inclusion decision."
    ),
    "T3": (
        "Explain the aggregated user-story "
        "prioritization results for the three groups."
    ),
    "T4": (
        "Compare the aggregated prioritization "
        "results of the positive-affect and "
        "negative-affect groups."
    ),
}


def _weights(row):
    return {story: float(row[story]) for story in STORIES}


def load_cases(path=CASES_JSON):
    """Load the 26 benchmark cases exactly as supplied to the LLM.

    Explanation_Cases.json holds the evidence at full float precision, as
    serialized in the archived prompts. The Excel workbook stores the same
    values but its round trip changes the last binary digit of some
    weights (differences below 1e-15), so prompts must be built from this
    file to be byte-identical to the original runs.
    """
    return json.loads(Path(path).read_text())


def build_cases(dataset=DATASET, selections=SELECTIONS):
    """Rebuild the 26 cases from the released workbook (cells 16 and 19).

    Provided for transparency; numerically equal to load_cases() within
    1e-12 (checked by verify_reproduction.py).
    """
    participants = pd.read_excel(dataset, sheet_name="Participant_Data")
    aggregated = pd.read_excel(dataset, sheet_name="Aggregated_Data")
    selected = pd.read_csv(selections).set_index("Participant")

    cases = []
    for _, row in participants.iterrows():
        pid = row["Participant"]
        cases.append({
            "case_id": f"T1_{pid}", "task": "T1", "participant_id": pid,
            "evidence": {
                "user_story_weights": _weights(row),
                "selected_best_story": selected.loc[pid, "Selected Best"],
                "selected_worst_story": selected.loc[pid, "Selected Worst"],
            },
        })
    for _, row in participants.iterrows():
        pid = row["Participant"]
        cases.append({
            "case_id": f"T2_{pid}", "task": "T2", "participant_id": pid,
            "evidence": {
                "positive_affect": float(row["Positive Affect"]),
                "negative_affect": float(row["Negative Affect"]),
                "affect_difference": float(row["Affect Difference"]),
                "affect_classification": str(row["Affect Classification"]),
                "consistency_ratio": float(row["Consistency Ratio"]),
                "consistency_threshold": float(row["Consistency Threshold"]),
                "inclusion_decision": str(row["Decision"]),
            },
        })
    groups = {
        row["Group"]: {
            "participant_count": int(row["Participants"]),
            "user_story_weights": _weights(row),
        }
        for _, row in aggregated.iterrows()
    }
    cases.append({"case_id": "T3_Aggregated", "task": "T3",
                  "evidence": {"aggregation_groups": groups}})
    cases.append({"case_id": "T4_Comparison", "task": "T4",
                  "evidence": {"aggregation_groups": groups}})
    assert len(cases) == 26
    return cases


def build_e1_user_prompt(case):
    """E1 user prompt (cell 37)."""
    evidence_json = json.dumps(case["evidence"], indent=2, ensure_ascii=False)
    return (
        f"Task: {TASK_DESCRIPTIONS[case['task']]}\n\n"
        f"Case ID: {case['case_id']}\n\n"
        f"Evidence:\n{evidence_json}\n\n"
        "Provide an explanation based on this case."
    )


def build_e2_user_prompt(case):
    """E2 user prompt (cell 84)."""
    return (
        f"Task: {TASK_DESCRIPTIONS[case['task']]}\n"
        f"Case ID: {case['case_id']}\n\n"
        "Use the following evidence to produce the "
        "required structured response.\n\n"
        "Evidence:\n"
        f"{json.dumps(case['evidence'], indent=2)}"
    )
