"""Readability scores (notebook Step 617), plus a masked variant.

The original scores were computed with textstat 0.7.13
(flesch_reading_ease, flesch_kincaid_grade, lexicon_count, sentence_count).

The masked variant replaces decimal numbers, percentages and story or
participant codes (US7, P12) with a single ordinary word before scoring,
because the Flesch syllable heuristics treat such tokens unreliably in
short, number-dense explanations.

Usage:
    python code/experiment/readability.py \
        data/explanations/Combined_Explanation_Evaluation.csv \
        results/Readability_Masked.csv
"""

import re
import sys

import pandas as pd
import textstat

NUMBER = re.compile(r"[-+]?\d*\.\d+%?|[-+]?\d+%|\b\d+\b")
CODE = re.compile(r"\b(?:US|P)\d+\b")


def mask(text):
    text = CODE.sub("item", text)
    return NUMBER.sub("value", text)


def score(df, column="explanation"):
    out = df.copy()
    out["RD_FRE"] = out[column].apply(textstat.flesch_reading_ease)
    out["RD_FKGL"] = out[column].apply(textstat.flesch_kincaid_grade)
    out["word_count"] = out[column].apply(textstat.lexicon_count)
    out["sentence_count"] = out[column].apply(textstat.sentence_count)
    masked = out[column].apply(mask)
    out["RD_FRE_masked"] = masked.apply(textstat.flesch_reading_ease)
    out["RD_FKGL_masked"] = masked.apply(textstat.flesch_kincaid_grade)
    out["mean_sentence_length"] = out["word_count"] / out["sentence_count"]
    return out


if __name__ == "__main__":
    print("textstat", textstat.__version__)
    df = pd.read_csv(sys.argv[1], dtype=str, keep_default_na=False)
    result = score(df)
    result.to_csv(sys.argv[2], index=False)
    print(result.groupby("configuration")[
        ["RD_FRE", "RD_FKGL", "RD_FRE_masked", "RD_FKGL_masked",
         "word_count", "mean_sentence_length"]].mean().round(2))
