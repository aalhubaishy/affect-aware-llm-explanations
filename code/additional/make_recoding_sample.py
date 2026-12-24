"""Blinded re-coding sample for intra-rater and independent-LLM agreement.

Draws 30 LLM explanations (15 E1, 15 E2) with a fixed seed. Claims that
were not supported are rare (50 of 1,005 eligible E1/E2 claims), and
kappa is unstable when one category dominates, so E1 explanations that
contain at least one non-supported claim are deliberately over-sampled
(13 of the 15 E1 explanations: 3 with a contradicted claim, 4 with an
ambiguous claim, 6 with an unverifiable claim). This is reported with the results.

The sheet keeps the original claim segmentation fixed (one row per
eligible atomic claim), so agreement measures classification only.
Configuration labels, run identifiers and original classifications are
removed and rows are shuffled. The key file links each row back and
must not be opened until re-coding is finished.

Run from the repository root:  python code/additional/make_recoding_sample.py
Writes
  evaluation/recoding/Recoding_Sheet_BLINDED.xlsx  (to code)
  evaluation/recoding/Recoding_Key_DO_NOT_OPEN.csv (for compute_agreement.py)
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from claim_register import build  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "evaluation" / "recoding"
SEED = 20261204


def explanations():
    rows = {}
    for f, col in [("E1_Formal_Results.json", "explanation"), ("E2_Formal_Results.json", "final_explanation")]:
        for r in json.loads((ROOT / "data/explanations" / f).read_text()):
            rows[r["run_id"]] = r[col]
    return rows


def main():
    rng = np.random.default_rng(SEED)
    reg = build()
    reg = reg[reg.configuration.isin(["E1", "E2"])]
    labels = reg.groupby("run_id").label.apply(set)
    runs = reg[["run_id", "configuration", "task"]].drop_duplicates().set_index("run_id")
    runs["contradicted"] = labels.apply(lambda s: "contradicted" in s)
    runs["ambiguous"] = labels.apply(lambda s: "ambiguous" in s) & ~runs.contradicted
    runs["unverifiable"] = labels.apply(lambda s: "unverifiable" in s)
    runs["all_supported"] = labels.apply(lambda s: s == {"supported"})
    runs = runs.reset_index()

    def draw(df, n):
        return df.sample(n=min(n, len(df)), random_state=int(rng.integers(1e9)))

    e1 = runs[runs.configuration == "E1"]
    e2 = runs[runs.configuration == "E2"]
    picks = pd.concat([
        draw(e1[e1.contradicted], 3),
        draw(e1[e1.ambiguous & (e1.task == "T1")], 3),
        draw(e1[e1.unverifiable], 6),
        draw(e1[e1.ambiguous & (e1.task == "T3")], 1),
        draw(e1[e1.all_supported & (e1.task == "T1")], 1),
        draw(e1[e1.all_supported & (e1.task == "T4")], 1),
        draw(e2[e2.task == "T1"], 6),
        draw(e2[e2.task == "T2"], 7),
        draw(e2[e2.task == "T3"], 1),
        draw(e2[e2.task == "T4"], 1),
    ])
    assert len(picks) == 30 and picks.run_id.is_unique

    order = picks.sample(frac=1, random_state=SEED).run_id.tolist()
    sample_id = {run: f"S{i + 1:02d}" for i, run in enumerate(order)}
    cases = {c["case_id"]: c for c in json.loads((ROOT / "data/bwm/Explanation_Cases.json").read_text())}
    text = explanations()

    sheet_expl, sheet_claims, key = [], [], []
    for run in order:
        sid = sample_id[run]
        case_id = run[3:].rsplit("_R", 1)[0]
        sheet_expl.append({"sample_id": sid, "task": run[3:5],
                           "evidence": json.dumps(cases[case_id]["evidence"], indent=1),
                           "explanation": text[run]})
        claims = reg[reg.run_id == run].sample(frac=1, random_state=SEED)
        for j, (_, c) in enumerate(claims.iterrows(), start=1):
            item = f"{sid}-C{j:02d}"
            sheet_claims.append({"item_id": item, "sample_id": sid, "task": run[3:5],
                                 "claim": c.claim, "classification": "", "note": ""})
            key.append({"item_id": item, "sample_id": sid, "run_id": run,
                        "configuration": c.configuration, "claim_id": c.claim_id,
                        "original_label": c.label})

    OUT.mkdir(parents=True, exist_ok=True)
    instructions = pd.DataFrame({"Instructions": [
        "Code each claim in sheet 'Claims' against the evidence for its sample in sheet 'Explanations'.",
        "Use the frozen protocol (evaluation/protocols/Factual_Faithfulness_Coding_Protocol_v1.json).",
        "classification must be one of: supported, contradicted, unverifiable, ambiguous.",
        "supported = directly established or logically justified by the evidence;",
        "contradicted = inconsistent with the evidence;",
        "unverifiable = the evidence neither establishes nor contradicts it;",
        "ambiguous = wording admits a supported and an unsupported reading.",
        "Do not consult earlier claim registers, results or the key file while coding.",
    ]})
    with pd.ExcelWriter(OUT / "Recoding_Sheet_BLINDED.xlsx") as w:
        instructions.to_excel(w, sheet_name="Instructions", index=False)
        pd.DataFrame(sheet_expl).to_excel(w, sheet_name="Explanations", index=False)
        pd.DataFrame(sheet_claims).to_excel(w, sheet_name="Claims", index=False)
    pd.DataFrame(key).to_csv(OUT / "Recoding_Key_DO_NOT_OPEN.csv", index=False)

    k = pd.DataFrame(key)
    print(f"{len(order)} explanations, {len(k)} claims")
    print(k.groupby(["configuration", "original_label"]).size())


if __name__ == "__main__":
    main()
