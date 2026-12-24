"""Unified register of eligible atomic claims with their final classifications.

Collects the final claim-level decisions from the per-task registers into
one table (one row per eligible claim) and checks that the per-run counts
reproduce evaluation/final/E1_E2_Per_Explanation_EF_UCR.csv exactly.

Run from the repository root:  python code/additional/claim_register.py
Writes evaluation/final/Unified_Eligible_Claim_Register.csv
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / "evaluation" / "claims"


def norm(label):
    return str(label).strip().lower()


def build():
    parts = []

    d = pd.read_csv(C / "E1_T1_Clarified_Claims.csv")
    d = d[d.eligible_for_primary_scoring == True]  # noqa: E712
    parts.append(pd.DataFrame({"run_id": d.run_id, "claim_id": d.claim_id,
                               "claim": d.atomic_claim, "label": d.adjudicated_status.map(norm)}))

    d = pd.read_csv(ROOT / "evaluation/final/E1_T2_Harmonized_Claim_Register.csv")
    d = d[d.step615_eligible == True]  # noqa: E712
    parts.append(pd.DataFrame({"run_id": d.run_id, "claim_id": d.atomic_claim_id,
                               "claim": d.atomic_claim, "label": d.step615_classification.map(norm)}))

    d = pd.read_csv(ROOT / "evaluation/adjudication/E1_T3_Eligible_Claim_Audit.csv")
    d = d[d.eligible_for_primary_scoring == True]  # noqa: E712
    parts.append(pd.DataFrame({"run_id": d.run_id, "claim_id": d.claim_id,
                               "claim": d.atomic_claim, "label": d.final_status.map(norm)}))

    d = pd.read_csv(C / "E1_T4_Claim_Level_Audit.csv")
    d = d[d.eligible_for_primary_scoring == True]  # noqa: E712
    parts.append(pd.DataFrame({"run_id": d.run_id, "claim_id": d.run_id + "_" + d.claim_number.astype(str),
                               "claim": d.atomic_claim, "label": d.final_status.map(norm)}))

    d = pd.read_csv(C / "E2_T1_Step551_Final_Claim_Results.csv")
    d = d[d.count_in_score == True]  # noqa: E712
    parts.append(pd.DataFrame({"run_id": d.run_id, "claim_id": d.claim_id,
                               "claim": d.claim_text, "label": d.reviewed_factual_status.map(norm)}))

    d = pd.read_csv(C / "E2_T2_Step554_Final_Claim_Results.csv")
    d = d[d.final_count_in_score == True]  # noqa: E712
    parts.append(pd.DataFrame({"run_id": d.run_id, "claim_id": d.atomic_claim_id,
                               "claim": d.atomic_claim, "label": d.classification.map(norm)}))

    d = pd.read_csv(C / "E2_T3_T4_Step558_Final_Claim_Results.csv")
    d = d[d.count_in_score == True]  # noqa: E712
    parts.append(pd.DataFrame({"run_id": d.run_id, "claim_id": d.atomic_claim_id,
                               "claim": d.atomic_claim, "label": d.classification.map(norm)}))

    d = pd.read_csv(C / "E0_Final_Claim_Level_Audit.csv")
    parts.append(pd.DataFrame({"run_id": d.run_id, "claim_id": d.claim_id,
                               "claim": d.atomic_claim, "label": d.verified_classification.map(norm)}))

    reg = pd.concat(parts, ignore_index=True)
    reg["configuration"] = reg.run_id.str[:2]
    reg["task"] = reg.run_id.str[3:5]
    return reg


def check(reg):
    ref = pd.read_csv(ROOT / "evaluation/final/E1_E2_Per_Explanation_EF_UCR.csv").set_index("run_id")
    got = reg[reg.configuration != "E0"].groupby("run_id").agg(
        eligible_claims=("label", "size"), supported_claims=("label", lambda s: (s == "supported").sum()))
    got = got.reindex(ref.index).fillna(0).astype(int)
    bad = (got != ref[["eligible_claims", "supported_claims"]]).any(axis=1)
    return int((~bad).sum()), len(ref), list(ref.index[bad])


if __name__ == "__main__":
    reg = build()
    ok, n, bad = check(reg)
    print(f"Per-run eligible/supported counts reproduced: {ok}/{n}", bad[:10])
    print(reg.groupby(["configuration", "label"]).size().unstack(fill_value=0))
    reg.to_csv(ROOT / "evaluation/final/Unified_Eligible_Claim_Register.csv", index=False)
