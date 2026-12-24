"""Agreement between the original claim labels and a re-coding.

Usage (from the repository root):
    # intra-rater: the author's blinded re-coding
    python code/additional/compute_agreement.py evaluation/recoding/Recoding_Sheet_CODED.xlsx --name intra_rater
    # independent LLM coder
    python code/additional/compute_agreement.py evaluation/recoding/LLM_Coder_Labels.csv --name llm_coder

Reports, for four categories and for the binary supported / not-supported
split: percent agreement, Cohen's kappa, prevalence- and bias-adjusted
kappa (PABAK) and Gwet's AC1. Kappa is reported with PABAK and AC1
because almost all claims are supported, a prevalence pattern known to
depress kappa even when agreement is high. Also lists every disagreement
for adjudication and the EF that the re-coding implies for E1 and E2.
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
REC = ROOT / "evaluation" / "recoding"
CATS = ["supported", "contradicted", "unverifiable", "ambiguous"]


def cohen_kappa(a, b, cats):
    po = np.mean(a == b)
    pe = sum(np.mean(a == c) * np.mean(b == c) for c in cats)
    return po, (po - pe) / (1 - pe) if pe < 1 else np.nan


def gwet_ac1(a, b, cats):
    po = np.mean(a == b)
    q = len(cats)
    pi = [(np.mean(a == c) + np.mean(b == c)) / 2 for c in cats]
    pe = sum(p * (1 - p) for p in pi) / (q - 1)
    return (po - pe) / (1 - pe)


def bootstrap_kappa(a, b, cats, n=5000, seed=1):
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(n):
        i = rng.integers(0, len(a), len(a))
        vals.append(cohen_kappa(a[i], b[i], cats)[1])
    return np.nanpercentile(vals, [2.5, 97.5])


def stats_for(a, b, cats, label):
    po, k = cohen_kappa(a, b, cats)
    lo, hi = bootstrap_kappa(a, b, cats)
    return dict(scheme=label, n_claims=len(a), percent_agreement=100 * po, cohen_kappa=k,
                kappa_ci_low=lo, kappa_ci_high=hi,
                pabak=(len(cats) * po - 1) / (len(cats) - 1), gwet_ac1=gwet_ac1(a, b, cats))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("labels")
    ap.add_argument("--name", required=True)
    args = ap.parse_args()

    key = pd.read_csv(REC / "Recoding_Key_DO_NOT_OPEN.csv")
    path = Path(args.labels)
    new = (pd.read_excel(path, sheet_name="Claims") if path.suffix == ".xlsx" else pd.read_csv(path))
    new["classification"] = new["classification"].astype(str).str.strip().str.lower()
    df = key.merge(new[["item_id", "classification"]], on="item_id", how="left")
    assert df.classification.isin(CATS).all(), "every claim needs one of: " + ", ".join(CATS)

    a, b = df.original_label.values, df.classification.values
    bin_a = np.where(a == "supported", "supported", "not_supported")
    bin_b = np.where(b == "supported", "supported", "not_supported")
    summary = pd.DataFrame([stats_for(a, b, CATS, "four categories"),
                            stats_for(bin_a, bin_b, ["supported", "not_supported"], "supported vs not")])
    confusion = pd.crosstab(df.original_label, df.classification, rownames=["original"], colnames=["recoded"])
    ef = df.groupby("configuration").agg(
        EF_original=("original_label", lambda s: 100 * (s == "supported").mean()),
        EF_recoded=("classification", lambda s: 100 * (s == "supported").mean()),
        claims=("item_id", "size"))

    summary.to_csv(REC / f"Agreement_{args.name}_Summary.csv", index=False)
    confusion.to_csv(REC / f"Agreement_{args.name}_Confusion.csv")
    ef.to_csv(REC / f"Agreement_{args.name}_EF_in_sample.csv")
    df[df.original_label != df.classification].to_csv(
        REC / f"Agreement_{args.name}_Disagreements.csv", index=False)

    pd.set_option("display.width", 200)
    print(summary.round(3).to_string(index=False))
    print("\n", confusion)
    print("\n", ef.round(2))
    print(f"\nDisagreements to adjudicate: {(a != b).sum()}")


if __name__ == "__main__":
    main()
