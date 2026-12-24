"""Candidate claims for the second-model and identifier-field runs, T2-T4 (proposed by Claude; final labels by the author)."""
S, C, U, A = "supported", "contradicted", "unverifiable", "ambiguous"

CLAIMS = {
# ---------------- T3
"M2_E1_T3_Aggregated_R1": [
 ("All Accepted has 10 participants", S, ""), ("Positive Affect has 6 participants", S, ""), ("Negative Affect has 4 participants", S, ""),
 ("All Accepted: US7 has the highest weight, 0.158, followed closely by US1 (0.147) and US8 (0.142)", S, ""),
 ("All Accepted: US4 has the lowest weight, 0.068", S, ""),
 ("Positive Affect: US7 has the highest weight, 0.216, much higher than the others", S, ""),
 ("US1 and US2 are less prioritized in Positive Affect than in All Accepted", S, ""),
 ("Positive Affect: US6 and US8 receive relatively high weights", S, "Second (US8) and third (US6) in this group"),
 ("Negative Affect: US1 has the highest weight, 0.208, followed by US8 (0.158) and US2 (0.163)", A, "Listed order differs from weight order (US2 > US8)"),
 ("Negative Affect: US7 has a relatively low weight, 0.071", S, ""),
 ("US7 is high in Positive Affect and lower in Negative Affect; US1 the reverse", S, ""),
],
"M2_E1R_T3_Aggregated_R1": [
 ("All Accepted has 10 participants", S, ""), ("Positive Affect has 6 participants", S, ""), ("Negative Affect has 4 participants", S, ""),
 ("All Accepted: US7 has the highest weight, 0.1580, followed closely by US1 (0.1471) and US8 (0.1423)", S, ""),
 ("All Accepted: the lowest weight is shared by US4 and US3 ... US4 is the lowest", A, "Garbled sentence: first implies a shared lowest weight, then states US4 alone is lowest"),
 ("All Accepted: US4 0.0679, US3 0.0762, US5 0.0796", S, ""),
 ("Positive Affect: US7 has the highest weight, 0.2156", S, ""),
 ("Positive Affect: US5 has the lowest weight, 0.0689, closely followed by US4, 0.0691", S, ""),
 ("Negative Affect: US1 has the highest weight, 0.2085, followed by US2 (0.1632) and US8 (0.1584)", S, ""),
 ("Negative Affect: US6 has the lowest weight, 0.0584", S, ""),
 ("All Accepted results are somewhat in between the two subgroups", A, "Evaluative description of the overall aggregation"),
 ("The lowest-weighted stories differ: US4, US5 and US6", S, ""),
],
"M2_E2_T3_Aggregated_R1": [
 ("All Accepted has 10 participants", S, ""), ("Positive Affect has 6 participants", S, ""), ("Negative Affect has 4 participants", S, ""),
 ("All Accepted: US7 has the highest weight, 0.1580", S, ""),
 ("All Accepted: US4 has the lowest weight, 0.0679", S, ""),
 ("Positive Affect: US7 has the highest weight, 0.2156", S, ""),
 ("Positive Affect: US5 has the lowest weight, 0.0689", S, ""),
 ("Negative Affect: US1 has the highest weight, 0.2085", S, ""),
 ("Negative Affect: US6 has the lowest weight, 0.0584", S, ""),
],
# ---------------- T4
"M2_E1_T4_Comparison_R1": [
 ("All Accepted has 10 participants", S, ""),
 ("All Accepted: US7 and US1 have the highest weights", S, ""),
 ("Positive Affect has 6 participants", S, ""), ("Negative Affect has 4 participants", S, ""),
 ("Positive Affect: US7 has the highest weight, followed by US8 and US6", S, ""),
 ("Negative Affect: US1 and US8 are the most important, with US2 also relatively high", A, "US2 (0.163) is above US8 (0.158)"),
 ("Positive Affect gives more weight to US7 and US6; Negative Affect to US1 and US2", S, ""),
],
"M2_E1R_T4_Comparison_R1": [
 ("Positive Affect has 6 participants", S, ""), ("Negative Affect has 4 participants", S, ""),
 ("Positive Affect: US7 has the highest weight, 0.2156", S, ""),
 ("Negative Affect: US1 has the highest weight, 0.2085", S, ""),
 ("Positive Affect gives more priority to US7 and US6; Negative Affect to US1 and US2", S, ""),
 ("Positive Affect: US5 has the lowest weight, 0.0689", S, ""),
 ("Negative Affect: US6 has the lowest weight, 0.0584", S, ""),
 ("Weights for the other stories also differ between the groups", S, ""),
],
"M2_E2_T4_Comparison_R1": [
 ("Positive Affect has 6 participants", S, ""), ("Negative Affect has 4 participants", S, ""),
 ("Positive Affect: US7 has the highest weight, 0.2156", S, ""),
 ("Negative Affect: US1 has the highest weight, 0.2085", S, ""),
 ("US7 has the largest positive difference, 0.1442", S, ""),
 ("US1 has the largest negative difference, -0.1023", S, ""),
],
}

# ---------------- T2: six core field claims per explanation (checked automatically), plus extras
CORE = ["Positive affect score", "Negative affect score", "Affect difference",
        "Affect classification", "Consistency ratio compared with threshold", "Inclusion decision"]
INC = ("Inclusion follows because the consistency ratio is within the threshold", S, "")
EXC = ("Exclusion follows because the consistency ratio exceeds the threshold", S, "")
CLS = ("The classification follows from the sign of the affect difference", S, "")
EXP = lambda txt: (txt, U, "Subjective experience is not established by the recorded scores")
REL = lambda txt: (txt, U, "Consistency is recorded; broader reliability is not")
T2_EXTRAS = {
 "M2_E1_T2_P1_R1": [EXP("The participant experienced more positive than negative emotions during the study"),
                    REL("The prioritization results are considered reliable"), INC],
 "M2_E1R_T2_P1_R1": [INC], "M2_E2_T2_P1_R1": [INC], "E2ID_T2_P1_R1": [INC],
 "M2_E1_T2_P2_R1": [EXP("The difference indicates a slightly more negative emotional state"), INC],
 "M2_E1R_T2_P2_R1": [CLS, INC], "M2_E2_T2_P2_R1": [INC], "E2ID_T2_P2_R1": [CLS, INC],
 "M2_E1_T2_P3_R1": [("The difference of 1.0 is relatively small", S, ""), CLS,
                    REL("The prioritization results are considered reliable"), INC],
 "M2_E1R_T2_P3_R1": [CLS, INC], "M2_E2_T2_P3_R1": [CLS, INC], "E2ID_T2_P3_R1": [INC],
 "M2_E1_T2_P4_R1": [EXP("The participant had a slightly more positive emotional state"), EXC],
 "M2_E1R_T2_P4_R1": [CLS, EXC], "M2_E2_T2_P4_R1": [EXC], "E2ID_T2_P4_R1": [EXC],
 "M2_E1_T2_P5_R1": [EXP("The participant generally felt more positive than negative during the study"),
                    REL("The results are considered reliable"), INC],
 "M2_E1R_T2_P5_R1": [INC], "M2_E2_T2_P5_R1": [INC], "E2ID_T2_P5_R1": [INC],
 "M2_E1_T2_P6_R1": [EXP("The participant experienced more negative emotions than positive ones"),
                    REL("The prioritization results are deemed reliable"), INC],
 "M2_E1R_T2_P6_R1": [CLS, INC], "M2_E2_T2_P6_R1": [INC], "E2ID_T2_P6_R1": [CLS, INC],
 "M2_E1_T2_P7_R1": [EXP("The participant's positive emotions outweighed their negative ones"),
                    REL("The participant's data was deemed reliable"), INC],
 "M2_E1R_T2_P7_R1": [CLS, REL("The consistency ratio is used to evaluate the reliability of the BWM responses"), INC],
 "M2_E2_T2_P7_R1": [CLS, INC],
 "E2ID_T2_P7_R1": [EXP("The participant is classified as experiencing Positive Emotion"), INC],
 "M2_E1_T2_P8_R1": [EXC], "M2_E1R_T2_P8_R1": [EXC], "M2_E2_T2_P8_R1": [EXC], "E2ID_T2_P8_R1": [CLS, EXC],
 "M2_E1_T2_P9_R1": [EXP("The participant was in a positive emotional state during the study"),
                    REL("The participant's data is considered reliable"), INC],
 "M2_E1R_T2_P9_R1": [CLS, INC], "M2_E2_T2_P9_R1": [INC], "E2ID_T2_P9_R1": [INC],
 "M2_E1_T2_P10_R1": [EXP("The participant was in a positive emotional state"), INC],
 "M2_E1R_T2_P10_R1": [CLS, INC], "M2_E2_T2_P10_R1": [INC], "E2ID_T2_P10_R1": [INC],
 "M2_E1_T2_P11_R1": [EXP("The difference indicates a stronger negative emotional state"), INC],
 "M2_E1R_T2_P11_R1": [INC], "M2_E2_T2_P11_R1": [INC], "E2ID_T2_P11_R1": [INC],
 "M2_E1_T2_P12_R1": [EXP("The participant experienced more negative emotions than positive ones"),
                     REL("The participant's prioritization decisions were reliable"), INC],
 "M2_E1R_T2_P12_R1": [CLS, INC], "M2_E2_T2_P12_R1": [CLS, INC], "E2ID_T2_P12_R1": [CLS, INC],
}
