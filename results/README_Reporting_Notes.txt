FINAL RESULTS REPORTING PACKAGE

Configurations:
E0 = deterministic template baseline (26 explanations).
E1 = standard LLM (78 explanations).
E2 = evidence-grounded LLM (78 explanations).

Table 1:
Completeness and readability are explanation-level descriptive means.
EF and UCR are pooled, claim-weighted percentages.
E0 numerical accuracy is not included because a comparable finalized
E0 accuracy score was not established.

Table 2:
Numerical accuracy uses 75 jointly evaluable E1/E2 repetitions out of 78.
The excluded repetitions are T1_P1 R3 and T3_Aggregated R1/R2.
All three have missing E1 statuses.
Raw percentages are pooled over 75 evaluable repetitions.
The paired difference and confidence interval are case-weighted
across 26 cases, not differences of pooled percentages.

Tables 3 and 4:
All paired differences are E2 minus E1.
Case-level inference uses 26 paired cases for the primary analysis
and 24 T1/T2 cases for the robustness analysis.
The three repetitions are averaged within case.
The t-test p-values in these tables are unadjusted. Wilcoxon
signed-rank tests with Holm correction are in
Table_Paired_Nonparametric_Holm.csv.
EF and UCR are exact complements, not independent outcomes.

Completeness:
Primary and substantive completeness are different scoring
operationalizations and must not be conflated.
The substantive completeness advantage in the 26-case analysis
does not persist as statistically significant in T1/T2 alone.
Primary completeness significantly favors E1 in T1/T2.

Readability:
FRE and FKGL are formula-based textual proxies, not direct
human comprehension measures.

Figures:
Figure 3 uses finalized task-level claim-weighted EF.
Figure 4 plots case-weighted E2-E1 effects.
Figure 4 omits UCR because it duplicates EF with opposite sign.
Different measurement units appear in separate panels.

Prior reporting:
Earlier T2 claim-level results were superseded by the finalized
harmonized claim register. Do not reuse superseded T2 figures.
Preserve all original T1-T4 reporting packages as audit archives.

No new statistical tests, scoring, or API calls were performed.

Mapping to the manuscript (revised version):
Table_1_Three_Configuration_Descriptives.csv -> manuscript Table 5
Table_2_Numerical_Accuracy.csv               -> manuscript Table 6
Table_3_Paired_Statistical_Results.csv       -> manuscript Table 10 (t-test columns)
Table_4_T1_T2_Robustness.csv                 -> manuscript Table 11 (t-test columns)
The manuscript figures and their scripts are in figures/ (Figures 3-5).

Robustness analyses (code/robustness_analyses.py):
Table_T1_Strict_Accuracy_By_Precision.csv -> manuscript Table 7
Table_EF_Sensitivity.csv                  -> manuscript Table 9
Pooled_EF_Bootstrap.csv                   -> Section 5.3 (bootstrap CI)
Table_Paired_Nonparametric_Holm.csv       -> Tables 10-11 (Wilcoxon, Holm)
E1_T2_Unverifiable_By_Type.csv            -> Section 5.7 claim types
