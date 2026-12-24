# Evidence-Grounded Generation of LLM Explanations for Affect-Aware Software Requirements Prioritization

Research data, evaluation records and analysis scripts accompanying the
manuscript *"Evidence-Grounded Generation of LLM Explanations for
Affect-Aware Software Requirements Prioritization: A Claim-Level
Evaluation"* (accepted for publication in *Applied Sciences*).

The study compares three ways of explaining the outcomes of an
affect-aware Best-Worst Method (BWM) requirements prioritization
experiment and evaluates the explanations at the level of individual
factual claims.

## Experimental configurations

- **E0**: deterministic template baseline
- **E1**: standard LLM prompting with the structured evidence record
- **E2**: evidence-grounded LLM generation (grounding instructions,
  structured output fields and field-level validation; the validator
  was never triggered, so no output was corrected)

Additional runs:

- **E1R**: E2 grounding rules with free-text output and no validator (ablation)
- **E1_T0 / E2_T0**: E1 and E2 at temperature 0
- **M2_E1 / M2_E1R / M2_E2**: E1, E1R and E2 with a second model family,
  Llama 4 Maverick (`meta-llama/llama-4-maverick`, via OpenRouter)
- **E2ID**: E2 with a required `participant_id` field in the T1/T2 schema

The full system prompts are stored with every run in
`data/explanations/E1_Formal_Results.json` and
`data/explanations/E2_Formal_Results.json` (fields `system_prompt`
and `user_prompt`) and are listed in `prompts/`; Table 2 of the manuscript summarizes how they differ.

## Experimental scope

| Task | Description | Cases |
|---|---|---|
| T1 | Individual prioritization | 12 |
| T2 | Affect scores and BWM consistency | 12 |
| T3 | Aggregated group results | 1 |
| T4 | Positive- versus negative-affect group comparison | 1 |

E0 produced one explanation per case; E1 and E2 produced three
repetitions per case, giving 182 explanations in the main experiment.
Additional runs added 232 explanations (E1R 78, E1_T0 26, E2_T0 26,
M2_E1/M2_E1R/M2_E2 26 each, E2ID 24), for 414 in total.

## Model and generation settings

E1 and E2 used `gpt-4.1-mini-2025-04-14` with temperature 0.7 and a
maximum of 500 output tokens. The second-model runs used
`meta-llama/llama-4-maverick` through OpenRouter with the same prompts,
schemas, validator, temperature and token limit, with provider routing
restricted to providers that enforce the JSON schema; failed or
unparsable E2 outputs received the single correction attempt of the
protocol (recorded in `first_attempt_*` and `corrected_raw_response`).

## Repository structure

```
prompts/               system prompts, example user prompts and E2 output schemas
data/
  bwm/                 anonymized BWM and I-PANAS-SF dataset (participants P1-P12),
                       case evidence as sent to the models, selected best/worst stories
  explanations/        all 414 explanations: E0; run records of E1, E2, E1R, E1_T0,
                       E2_T0, E2ID and M2_* (prompts, raw outputs, structured fields,
                       validation checks, correction attempts)
docs/protocols/        evaluation protocol and scoring clarifications
                       (recorded before the formal generation runs)
evaluation/
  protocols/           claim-level coding protocol
  claims/              claim registers by configuration and task (original runs)
  adjudication/        adjudicated claim records
  completeness/        completeness scoring
  numerical/           strict and rounding-aware numerical accuracy
  final/               finalized EF/UCR, unified claim register, readability, paired inputs
  recoding/            coding-reliability check (blinded sheet, re-coding, LLM coder, agreement)
  ablation_runs/       claim review of E1R, E1_T0, E2_T0 (candidate claims, review, key)
  second_model_runs/   claim review of M2_* and E2ID (candidate claims, review, key)
results/               result tables (see the table map below)
figures/               scripts and PDFs of Figures 3, 4 and 5
code/
  experiment/          generation and validation code (E0 templates, prompts,
                       API calls for OpenAI and OpenRouter, E2 validator, readability)
  additional/          ablation, second-model, sensitivity and reliability analyses
  *.py                 statistics verification scripts of the main experiment
archive/               original Colab notebook and the Colab cells of the second-model runs
```

## Experiment code

The experiment was originally run interactively, cell by cell, in Google
Colab. The complete notebook, with its outputs, is archived in
`archive/LLM_Explanation_Experiment_Colab.ipynb`. The modules in
`code/experiment/` contain the final version of each relevant function
from that notebook, extracted verbatim, and a script that checks them
against the archived records:

```bash
python code/experiment/verify_reproduction.py
```

| Check | Result |
|---|---|
| Cases rebuilt from the workbook match the evidence supplied to the LLM | 26/26 |
| E1 system and user prompts byte-identical to the run records | 78/78 |
| E2 system and user prompts byte-identical to the run records | 78/78 |
| E0 templates regenerate the archived explanations | 26/26 |
| E2 validator reproduces every archived check | 720/720 |
| Readability scores reproduced with textstat 0.7.13 | checked when textstat is installed |

`data/bwm/Explanation_Cases.json` holds the case evidence exactly as it
was serialized in the prompts; the Excel round trip changes the last
binary digit of some weights (differences below 1e-15), so prompts are
built from the JSON file. `data/bwm/Selected_Best_Worst.csv` lists each
participant's selected best and worst story, which the notebook read
from the original BWM worksheets.

`code/experiment/generate_llm.py` regenerates explanations for every
configuration (see "Regenerating the explanations" below).

## Reproducing the reported results

All analysis scripts work from the saved run records and evaluation files
and make no API calls. Run them from the repository root, in this order.
They were checked on a fresh copy of this archive: every script ran without
error, and every CSV and JSON file it rewrites in `results/` and
`evaluation/` came out byte-identical to the archived version.

```bash
pip install -r requirements.txt

# 0. Experiment code reproduces the archived prompts, E0 explanations and E2 checks
python code/experiment/verify_reproduction.py

# 1. Main experiment (E0, E1, E2)
python code/verify_paired_statistics.py             # paired t-tests
python code/verify_completeness_statistics.py       # completeness statistics
python code/verify_remaining_statistics.py          # remaining paired outcomes
python code/robustness_analyses.py                  # Wilcoxon/Holm, EF sensitivity,
                                                    # cluster bootstrap, precision analysis

# 2. Further analyses of the main runs
python code/additional/claim_register.py            # unified claim register (156/156 runs)
python code/additional/sensitivity_analyses.py      # informativeness, participant level,
                                                    # reliability-claim coding, P4 exclusion
python code/additional/validator_fault_injection.py # validator fault-injection test
python code/additional/make_recoding_sample.py      # blinded re-coding sample (fixed seed)
python code/additional/compute_agreement.py evaluation/recoding/Recoding_Sheet_CODED.xlsx --name intra_rater
python code/additional/compute_agreement.py evaluation/recoding/LLM_Coder_Labels.csv --name llm_coder

# 3. Ablation and temperature-0 runs (E1R, E1_T0, E2_T0)
python code/additional/screen_new_runs.py           # automatic pre-screen of the runs
python code/additional/new_runs_analysis.py         # faithfulness, paired tests (Table 13)
python code/additional/new_runs_completeness.py     # completeness (Table 13)
python code/additional/readability_paired.py        # raw and masked readability

# 4. Second model family and identifier field (M2_*, E2ID)
python code/additional/second_model_analysis.py     # Table 16

# 5. Figures 3-5 (need matplotlib, XeLaTeX and the TeX Gyre Heros font)
python figures/Figure3_EF_by_Task.py
python figures/Figure4_Paired_Differences.py
python figures/Figure5_Ablation.py
```

### Where each manuscript table and figure comes from

| Manuscript | File(s) |
|---|---|
| Table 2 (prompt elements) | `prompts/` |
| Table 5 (descriptive results) | `results/Table_1_Three_Configuration_Descriptives.csv` |
| Table 6 (numerical accuracy) | `results/Table_2_Numerical_Accuracy.csv` |
| Table 7 (precision) | `results/Table_T1_Strict_Accuracy_By_Precision.csv` |
| Table 8 (claim counts) | `evaluation/final/Unified_Eligible_Claim_Register.csv` |
| Table 9 (EF sensitivity) | `results/Table_EF_Sensitivity.csv`, `results/Sensitivity_Informativeness_and_Coding.csv` |
| Table 10 (paired E1-E2) | `results/Table_3_Paired_Statistical_Results.csv`, `results/Table_Paired_Nonparametric_Holm.csv` |
| Table 11 (T1-T2 robustness) | `results/Table_4_T1_T2_Robustness.csv` |
| Section 5.3 (participant level, P4) | `results/Sensitivity_Participant_Level.csv`, `results/Sensitivity_Excluding_P4.csv` |
| Section 5.5 (masked readability) | `results/Readability_Paired.csv`, `results/Readability_All.csv` |
| Section 5.7 (error types) | `results/E1_T2_Unverifiable_By_Type.csv` |
| Table 13 (ablation, temperature 0) | `results/Ablation_T0_Pooled.csv`, `_Paired.csv`, `_Completeness_*.csv` |
| Table 14 (coding reliability) | `evaluation/recoding/Agreement_*.csv`, `Three_Way_Comparison.csv` |
| Table 15 (validator test) | `results/Validator_Fault_Injection_Summary.csv` |
| Table 16 (Llama, E2ID) | `results/Second_Model_Pooled.csv`, `Second_Model_Paired.csv`, `Second_Model_Validation_Llama_E2_and_E2ID.csv` |
| Figures 3, 4, 5 | `figures/Figure3_EF_by_Task.*`, `Figure4_Paired_Differences.*`, `Figure5_Ablation.*` |

### Regenerating the explanations

Generation calls paid APIs and, at temperature 0.7, is stochastic, so new
runs give new text; the archived run records are what the analyses use.
The commands that produced each set of runs:

```bash
export OPENAI_API_KEY=...        # gpt-4.1-mini runs
export OPENROUTER_API_KEY=...    # Llama 4 Maverick runs
G=code/experiment/generate_llm.py; D=data/explanations
python $G --config E1  --reps 3 --out $D/E1_Formal_Results.json
python $G --config E2  --reps 3 --out $D/E2_Formal_Results.json
python $G --config E1R --reps 3 --out $D/E1R_Formal_Results.json
python $G --config E1 --temperature 0 --reps 1 --out $D/E1_T0_Results.json
python $G --config E2 --temperature 0 --reps 1 --out $D/E2_T0_Results.json
python $G --config E2ID --tasks T1,T2 --reps 1 --out $D/E2ID_Results.json
for c in E1 E1R E2; do
  python $G --provider openrouter --model meta-llama/llama-4-maverick \
    --config $c --label M2_$c --reps 1 --out $D/M2_${c}_Results.json
done
```

E0 needs no API: `code/experiment/e0_templates.py` regenerates it exactly.
The original E1 and E2 runs were made in the archived Colab notebook; the
script reproduces their prompts byte for byte (step 0 above).

### Ablation and temperature-0 runs (E1R, E1_T0, E2_T0)

130 explanations generated after the main experiment with the same model snapshot
(`gpt-4.1-mini-2025-04-14`), evidence and code as the original runs:

| Configuration | Prompt | Output | Temperature | Runs/case | Explanations |
|---|---|---|---|---|---|
| E1R | E2 system prompt + E1 user prompt | free text, no validator | 0.7 | 3 | 78 |
| E1_T0 | as E1 | free text | 0 | 1 | 26 |
| E2_T0 | as E2 | JSON + validator | 0 | 1 | 26 |

Raw outputs are in `data/explanations/`; the claim review sheets, the
key linking blinded rows to runs, and the final labels are in
`evaluation/ablation_runs/`. Candidate claim segmentations and labels
for these runs were proposed by an AI assistant (Claude Opus 5.5, Anthropic)
following the written coding rules; the author reviewed every claim in
a blinded sheet and made the final classification.

### Second model family and identifier field (M2_*, E2ID)

`data/explanations/M2_E1_Results.json`, `M2_E1R_Results.json`,
`M2_E2_Results.json` and `E2ID_Results.json` hold the 102 runs
generated with `code/experiment/generate_llm.py` (options
`--provider openrouter`, `--label`, config `E2ID`); the Colab cells used
are in `archive/Colab_Cells_Second_Model_Runs.py`. `evaluation/second_model_runs/`
holds the candidate claims (`c2_t1.py`, `c2_rest.py`), the sheet
builder, the blinded review sheet, the author's review (`_DONE`), the
final labels (`_FINAL`, one label returned to the established
convention) and the key. Results:

```
python code/additional/second_model_analysis.py   # results/Second_Model_*.csv (Table 16)
```

### Coding-reliability check

`evaluation/recoding/` holds the blinded re-coding sample (218 claims
from 30 explanations, drawn with a fixed seed), the author's blinded
re-coding, the labels and raw responses of the independent LLM coder
(`google/gemini-3.7-flash` via OpenRouter, temperature 0, see
`code/additional/llm_coder.py`), the key, and the agreement summaries.

## Claim-level coding procedure

Claim decomposition, classification, eligibility decisions and
adjudication were performed by the author following
`evaluation/protocols/Factual_Faithfulness_Coding_Protocol_v1.json`.
A general-purpose conversational LLM assistant (ChatGPT, GPT-6, OpenAI) was
used to support the stepwise organization of claim registers and to
propose candidate segmentations and classifications. Every claim was
checked by the author against the structured evidence records, and all
final decisions were made by the author. The original coding was not
blinded to configuration, and no second human coder was used; see the
coding-reliability check above for the blinded re-coding and the
independent LLM coder.

Column and file names containing step numbers (for example
`step615_classification`, `E2_T1_Step551_Final_Claim_Results.csv`)
refer to numbered steps of this stepwise review workflow. The final
decisions are in `step615_classification` and `step615_eligible` of
`evaluation/final/E1_T2_Harmonized_Claim_Register.csv`, and in the
final-status columns of the other registers.

## Limitations of this release

- Regenerating explanations may give different text from the
  archived runs because generation at temperature 0.7 is stochastic
  (and even temperature 0 is not guaranteed to be deterministic), and
  model availability can change.
- The scripts reproduce the reported statistics from the finalized
  evaluation records; they do not repeat the manual claim-level
  coding.
- Some provenance fields refer to intermediate files under
  `Evaluation_Checkpoints/`. These identifiers are kept for
  traceability; not every intermediate file is distributed.

## Data and ethics

The dataset comes from a previously published study (cited in the
manuscript). Data collection was approved by the Research Ethics
Committee of Saudi Electronic University (now Prince Musaid Bin
Abdulrahman University), approval code CCI-202510-007. Participants
are identified only by codes P1-P12; no names or contact details are
included.

## License

- Code (`code/`): MIT License, see `LICENSE`.
- Data, evaluation records, results and documentation: Creative
  Commons Attribution 4.0 International (CC BY 4.0), see
  `LICENSE-DATA`.

## Citation

Please cite the accompanying article once published. Citation details
will be added here.
