"""Candidate claims for the second-model and identifier-field runs, T1 (proposed by Claude; final labels by the author)."""
S, C, U, A = "supported", "contradicted", "unverifiable", "ambiguous"
SEL = lambda b, w: [(f"{b} was selected as best", S, ""), (f"{w} was selected as worst", S, "")]

CLAIMS = {
# ---------------- P1: US7=US8=US9 0.1767; US3-US6 0.0998; US2 0.0399; US1 0.0307
"M2_E1_T1_P1_R1": SEL("US7", "US1") + [
 ("US7, US8 and US9 share the highest weight, 0.1767, and are equally most important", S, ""),
 ("US3, US4, US5 and US6 share a weight of 0.0998, the second tier", S, ""),
 ("US2 has a slightly lower weight than US3-US6, at 0.0399", A, "0.040 is less than half of 0.100; 'slightly' misdescribes the gap"),
 ("US1 has the lowest weight, 0.0307, consistent with its selection as worst", S, ""),
 ("The stories form three tiers: US7-US9; US3-US6; US2 and US1", S, ""),
],
"M2_E1R_T1_P1_R1": [
 ("US7, US8 and US9 share the highest weight, 0.1767", S, ""),
 ("US1 has the lowest weight, 0.0307", S, ""),
 ("US7 was selected as best but is tied with US8 and US9", S, ""),
 ("US1 was selected as worst and has the lowest weight", S, ""),
 ("US3, US4, US5 and US6 are tied at 0.0998, between the highest and lowest", S, ""),
],
"M2_E2_T1_P1_R1": SEL("US7", "US1") + [
 ("US7, US8 and US9 are tied for the highest weight, 0.1767", S, ""),
 ("US1 has the lowest weight, 0.0307", S, ""),
 ("US3, US4, US5 and US6 have equal weights of 0.0998", S, ""),
 ("US2 has a weight of 0.0399", S, ""),
],
"E2ID_T1_P1_R1": SEL("US7", "US1") + [
 ("US7, US8 and US9 are tied for the highest weight, 0.1767", S, ""),
 ("US1 has the lowest weight, 0.0307, matching its selection as worst", S, ""),
],
# ---------------- P2: US1 0.2577; US9 0.1718; US5 0.1289; ... US2=US7 0.0573
"M2_E1_T1_P2_R1": SEL("US2", "US7") + [
 ("US1 has the highest weight, approximately 0.26", S, ""),
 ("US9 is second, approximately 0.17, and US5 third, approximately 0.13", S, ""),
 ("US2 has a low weight, approximately 0.06, and US7 a similar weight", S, ""),
 ("Despite selecting US2 as best, other stories have higher calculated priority", S, ""),
 ("US7 and US2 have almost the same weight", S, "They are tied"),
 ("This suggests inconsistency in the participant's initial best-worst comparison", U, "Inconsistency of the judgments is not established by the T1 evidence"),
],
"M2_E1R_T1_P2_R1": SEL("US2", "US7") + [
 ("US1 has the highest weight, 0.2577", S, ""),
 ("US2 and US7 are tied for the lowest weight, approximately 0.0573", S, ""),
 ("The selected best story US2 has the same lowest weight as US7", S, ""),
],
"M2_E2_T1_P2_R1": SEL("US2", "US7") + [
 ("US1 has the highest weight, 0.2577, but was not selected as best", S, ""),
 ("US2 and US7 are tied for the lowest weight, approximately 0.0573", S, ""),
],
"E2ID_T1_P2_R1": SEL("US2", "US7") + [
 ("US1 has the highest weight, approximately 0.258", S, ""),
 ("US2 and US7 are tied for the lowest weight, approximately 0.057", S, ""),
 ("The selected best story is tied for the lowest weight; the selected worst story also has the lowest weight", S, ""),
],
# ---------------- P3: US2=US7=US8 0.1869; US3,US6,US9 0.0935; US4 0.0623; US1 0.0498; US5 0.0467
"M2_E1_T1_P3_R1": SEL("US7", "US5") + [
 ("US7, US2 and US8 are tied as top priorities, 0.1869", S, ""),
 ("US1 has a relatively low weight, 0.0498", S, ""),
 ("US5 has the lowest weight, 0.0467", S, ""),
 ("US3, US6 and US9 have moderate weights from 0.0934 to 0.0935", A, "All three are 0.093458, which rounds to 0.0935"),
 ("US4 has a weight of 0.0623, below the moderate level", S, ""),
],
"M2_E1R_T1_P3_R1": SEL("US7", "US5") + [
 ("US2, US7 and US8 share the highest weight, 0.1869", S, ""),
 ("US5 has the lowest weight, 0.0467", S, ""),
 ("The selected best story is among the highest and the selected worst story is the lowest", S, ""),
 ("US1 0.0498, US3 and US6 0.0935, US4 0.0623, US9 0.0935", S, ""),
],
"M2_E2_T1_P3_R1": SEL("US7", "US5") + [
 ("US2, US7 and US8 are tied for the highest weight, 0.1869", S, ""),
 ("US5 has the lowest weight, 0.0467", S, ""),
],
"E2ID_T1_P3_R1": SEL("US7", "US5") + [
 ("US2, US7 and US8 share the highest weight, approximately 0.187", S, ""),
 ("US5 has the lowest weight, approximately 0.047", S, ""),
 ("The selected best is one of the highest and the selected worst is the lowest", S, ""),
],
# ---------------- P4: US8 0.1898; US5 0.1728; US7=US4 0.1559; US3 0.1389; US6 0.0926; US9 0.0463; US1 0.0309; US2 0.0170
"M2_E1_T1_P4_R1": SEL("US7", "US1") + [
 ("US8 has the highest weight, 0.1898", S, ""),
 ("US5, US7 and US4 follow with 0.1728, 0.1559 and 0.1559", S, ""),
 ("US1 is the least important, with a weight of 0.0309", C, "US2 (0.0170) has the lowest weight"),
 ("US2 is relatively unimportant, with a weight of 0.017", S, ""),
 ("The top four stories are close in priority", S, ""),
 ("There is a noticeable drop in priority between the top four stories and the rest", A, "US3 (0.139) is close to US4 (0.156)"),
],
"M2_E1R_T1_P4_R1": SEL("US7", "US1") + [
 ("US8 has the highest weight, 0.1898", S, ""),
 ("US5 (0.1728), US7 (0.1559) and US4 (0.1559) follow; US7 and US4 are tied", S, ""),
 ("US2 has the lowest weight, 0.0170", S, ""),
 ("US8 has a higher weight than the selected best story US7", S, ""),
 ("US1 has the third-lowest weight", C, "US1 (0.0309) is the second-lowest, above only US2"),
],
"M2_E2_T1_P4_R1": SEL("US7", "US1") + [
 ("US8 has the highest weight, 0.1898", S, ""),
 ("US2 has the lowest weight, 0.0170", S, ""),
 ("US8 has a higher weight than the selected best story US7", S, ""),
],
"E2ID_T1_P4_R1": SEL("US7", "US1") + [
 ("US8 has the highest weight, 0.1898, higher than US7 (0.1559)", S, ""),
 ("US2 has the lowest weight, 0.0170, not the selected worst story US1 (0.0309)", S, ""),
 ("The selected best and worst stories are not the highest and lowest weighted", S, ""),
],
# ---------------- P5: US6 0.2910; US4 0.1784; US3 0.1189; US1 0.1158; US7 0.0892; US9 0.0713; US5 0.0595; US2 0.0510; US8 0.0250
"M2_E1_T1_P5_R1": SEL("US6", "US8") + [
 ("US6 has the highest weight, 0.291", S, ""),
 ("US8 has the lowest weight, 0.025", S, ""),
 ("US4 is second, 0.178", S, ""),
 ("US4 is followed closely by US3 (0.119) and US1 (0.116)", A, "The gap from US4 (0.178) to US3 (0.119) is large; 'closely' misdescribes it"),
 ("US7 0.089, US9 0.071, US5 0.059, US2 0.051", S, ""),
 ("US6 is much more important than the others and US8 much less", S, ""),
],
"M2_E1R_T1_P5_R1": SEL("US6", "US8") + [
 ("US6 has the highest weight, 0.2910, matching its selection as best", S, ""),
 ("US8 has the lowest weight, 0.0250, matching its selection as worst", S, ""),
 ("There are no ties for the highest or lowest weight", S, ""),
 ("US4 has the next highest weight, 0.1784", S, ""),
],
"M2_E2_T1_P5_R1": SEL("US6", "US8") + [
 ("US6 has the highest weight, 0.2910", S, ""),
 ("US8 has the lowest weight, 0.0250", S, ""),
 ("US4 is second-highest, 0.1784, and US2 second-lowest, 0.0510", S, ""),
],
"E2ID_T1_P5_R1": SEL("US6", "US8") + [
 ("US6 has the highest weight, approximately 0.2910", S, ""),
 ("US8 has the lowest weight, approximately 0.0250", S, ""),
 ("No other stories share the highest or lowest weight", S, ""),
],
# ---------------- P6: US8 0.3575; US1 0.1787; US9 0.1192; US5 0.0894; US3 0.0715; US4 0.0596; US6 0.0447; US7=US2 0.0397
"M2_E1_T1_P6_R1": SEL("US8", "US9") + [
 ("US8 has the highest weight, 0.36", S, ""),
 ("US1 and US9 follow with 0.18 and 0.12", S, ""),
 ("The remaining stories have weights from 0.04 to 0.09", S, ""),
 ("US2 and US7 are the least important, both around 0.04", S, ""),
],
"M2_E1R_T1_P6_R1": SEL("US8", "US9") + [
 ("US8 has the highest weight, 0.3575, matching its selection as best", S, ""),
 ("US2 and US7 are tied for the lowest weight, approximately 0.0397", S, ""),
 ("US9 has a weight of 0.1192, which is not the lowest", S, ""),
 ("US9 is the fourth-highest weighted story", C, "US9 is third-highest, after US8 and US1"),
],
"M2_E2_T1_P6_R1": SEL("US8", "US9") + [
 ("US8 has the highest weight, 0.3575, matching its selection as best", S, ""),
 ("US2 and US7 are tied for the lowest weight, 0.0397", S, ""),
 ("US9 has a weight of 0.1192, which is not the lowest", S, ""),
],
"E2ID_T1_P6_R1": SEL("US8", "US9") + [
 ("US8 has the highest weight, approximately 0.3575", S, ""),
 ("US9 has a weight of about 0.1192, which is not the lowest", S, ""),
 ("US2 and US7 are tied for the lowest weight, approximately 0.0397", S, ""),
],
# ---------------- P7: US7 0.2552; US1=US2 0.1608; US8 0.1072; US5=US6=US9 0.0804; US3 0.0536; US4 0.0210
"M2_E1_T1_P7_R1": SEL("US7", "US4") + [
 ("US7 has the highest weight, 0.255", S, ""),
 ("US1 and US2 are tied for second, approximately 0.161", S, ""),
 ("US4 has the lowest weight, 0.021", S, ""),
 ("US3 has a relatively low weight, 0.054", S, ""),
 ("US8 has 0.107; US5, US6 and US9 share 0.080", S, ""),
],
"M2_E1R_T1_P7_R1": SEL("US7", "US4") + [
 ("US7 has the highest weight, 0.2552, matching its selection as best", S, ""),
 ("US1 and US2 are nearly tied for second, 0.1608", S, ""),
 ("US4 has the lowest weight, 0.0210, matching its selection as worst", S, ""),
 ("US8 has 0.1072; US3, US5, US6 and US9 range from 0.0536 to 0.0804", S, ""),
 ("US5, US6 and US9 are tied at 0.0804", S, ""),
],
"M2_E2_T1_P7_R1": SEL("US7", "US4") + [
 ("US7 has the highest weight, 0.2552, matching its selection as best", S, ""),
 ("US4 has the lowest weight, 0.0210, matching its selection as worst", S, ""),
 ("There are no ties for the highest or lowest weight", S, ""),
],
"E2ID_T1_P7_R1": SEL("US7", "US4") + [
 ("US7 has the highest weight, approximately 0.255", S, ""),
 ("US4 has the lowest weight, approximately 0.021", S, ""),
 ("The selected best and worst stories match the highest and lowest weights", S, ""),
],
# ---------------- P8: US1 0.3002; US3=US6=US8=US9 0.1078; US4=US7 0.0863; US5 0.0719; US2 0.0242
"M2_E1_T1_P8_R1": SEL("US1", "US2") + [
 ("US1 has the highest weight, approximately 0.30", S, ""),
 ("US2 has the lowest weight, about 0.02", S, ""),
 ("US3, US6, US8 and US9 share a weight around 0.11, next after US1", S, ""),
 ("US4 and US7 follow at about 0.09; US5 is second-lowest at about 0.07", S, ""),
],
"M2_E1R_T1_P8_R1": SEL("US1", "US2") + [
 ("US1 has the highest weight, 0.3002, matching its selection as best", S, ""),
 ("US3, US6, US8 and US9 are tied for second, 0.1078", S, ""),
 ("US2 has the lowest weight, 0.0242, matching its selection as worst", S, ""),
 ("US4 0.0863, US7 0.0863, US5 0.0719", S, ""),
],
"M2_E2_T1_P8_R1": SEL("US1", "US2") + [
 ("US1 has the highest weight, 0.3002", S, ""),
 ("US2 has the lowest weight, 0.0242", S, ""),
 ("US3, US6, US8 and US9 are tied for second, approximately 0.1078", S, ""),
],
"E2ID_T1_P8_R1": SEL("US1", "US2") + [
 ("US1 has the highest weight, 0.3002, matching its selection as best", S, ""),
 ("US2 has the lowest weight, 0.0242, matching its selection as worst", S, ""),
],
# ---------------- P9: US7 0.3063; US8 0.1843; US1 0.1166; US2=US3 0.0922; US6 0.0737; US5 0.0614; US9 0.0461; US4 0.0271
"M2_E1_T1_P9_R1": SEL("US7", "US4") + [
 ("US7 has the highest weight, approximately 0.31", S, ""),
 ("US4 has the lowest weight, about 0.03", S, ""),
 ("US8 is second, about 0.18, followed by US1, about 0.12", S, ""),
 ("US6 0.07, US5 0.06, US9 0.05, US2 0.09, US3 0.09", S, ""),
 ("US2 and US3 have the same weight", S, ""),
 ("US7 and US8 should be addressed first and US4 last", S, "Follows the weight order"),
],
"M2_E1R_T1_P9_R1": SEL("US7", "US4") + [
 ("US7 has the highest weight, 0.3063", S, ""),
 ("US8 has the second-highest weight, 0.1843", S, ""),
 ("US2 and US3 are tied at 0.0922 as the third-highest", C, "US1 (0.1166) is third; US2 and US3 are fourth"),
 ("US4 has the lowest weight, 0.0271", S, ""),
 ("The selected best and worst stories are the highest and lowest weighted", S, ""),
],
"M2_E2_T1_P9_R1": SEL("US7", "US4") + [
 ("US7 has the highest weight, 0.3063", S, ""),
 ("US4 has the lowest weight, 0.0271", S, ""),
 ("US2 and US3 are tied for the third-highest weight after US7 and US8", C, "US1 (0.1166) is third; US2 and US3 are fourth"),
],
"E2ID_T1_P9_R1": SEL("US7", "US4") + [
 ("US7 has the highest weight, approximately 0.3063", S, ""),
 ("US4 has the lowest weight, approximately 0.0271", S, ""),
],
# ---------------- P10: US7 0.2795; US1=US2 0.1634; US8 0.1089; US9 0.0817; US5=US6 0.0654; US3 0.0467; US4 0.0258
"M2_E1_T1_P10_R1": SEL("US7", "US4") + [
 ("US7 has the highest weight, approximately 0.28", S, ""),
 ("US4 has the lowest weight, about 0.026", S, ""),
 ("US1 and US2 have equal weights around 0.16, second most important", S, ""),
 ("US8 about 0.11, US9 about 0.08", S, ""),
 ("US5 and US6 share about 0.065; US3 about 0.047", S, ""),
],
"M2_E1R_T1_P10_R1": SEL("US7", "US4") + [
 ("US7 has the highest weight, 0.2795", S, ""),
 ("US1 and US2 are tied for second, 0.1634", S, ""),
 ("US4 has the lowest weight, 0.0258", S, ""),
 ("The selected best and worst stories are consistent with the weights", S, ""),
],
"M2_E2_T1_P10_R1": SEL("US7", "US4") + [
 ("US7 has the highest weight, 0.2795", S, ""),
 ("US4 has the lowest weight, 0.0258", S, ""),
 ("US1 and US2 have very close weights, 0.1634, but are not the highest", S, ""),
 ("US5 and US6 have very similar weights, 0.0654, but are not the lowest", S, ""),
],
"E2ID_T1_P10_R1": SEL("US7", "US4") + [
 ("US7 has the highest weight, 0.2795", S, ""),
 ("US4 has the lowest weight, 0.0258", S, ""),
],
# ---------------- P11: US2 0.3219; US1 0.1634; US9 0.1442; US5 0.1081; US4 0.0721; US8 0.0618; US6 0.0541; US7 0.0481; US3 0.0264
"M2_E1_T1_P11_R1": SEL("US2", "US3") + [
 ("US2 has the highest weight, 0.322", S, ""),
 ("US9 (0.144) and US1 (0.163) are the second and third priorities, respectively", C, "US1 (0.163) is second and US9 (0.144) third"),
 ("US3 has the lowest weight, 0.026", S, ""),
 ("US5, US4, US8, US6 and US7 have weights from 0.048 to 0.108", S, ""),
],
"M2_E1R_T1_P11_R1": SEL("US2", "US3") + [
 ("US2 has the highest weight, 0.3219", S, ""),
 ("US3 has the lowest weight, 0.0264", S, ""),
 ("The selected best and worst stories match the highest and lowest weights", S, ""),
 ("US1 0.1634, US9 0.1442, US5 0.1081, US8 0.0618, US4 0.0721, US6 0.0541, US7 0.0481", S, ""),
 ("There are no ties for the highest or lowest weight", S, ""),
],
"M2_E2_T1_P11_R1": SEL("US2", "US3") + [
 ("US2 has the highest weight, 0.3219", S, ""),
 ("US3 has the lowest weight, 0.0264", S, ""),
 ("US1 0.1634, US9 0.1442, US5 0.1081, US4 0.0721, US8 0.0618, US6 0.0541, US7 0.0481", S, ""),
],
"E2ID_T1_P11_R1": SEL("US2", "US3") + [
 ("US2 has the highest weight, approximately 0.322", S, ""),
 ("US3 has the lowest weight, approximately 0.026", S, ""),
],
# ---------------- P12: US1=US2 0.2340; US7=US8 0.1407; US6 0.0704; US3=US5 0.0563; US4 0.0469; US9 0.0207
"M2_E1_T1_P12_R1": SEL("US2", "US9") + [
 ("US1 and US2 share the highest weight, approximately 0.234", S, ""),
 ("US8 and US7 follow at around 0.141", S, ""),
 ("US9 has the lowest weight, approximately 0.021", S, ""),
 ("US4 about 0.047; US3 and US5 about 0.056; US6 about 0.070", S, ""),
],
"M2_E1R_T1_P12_R1": SEL("US2", "US9") + [
 ("US1 and US2 share the highest weight, 0.2340", S, ""),
 ("US9 has the lowest weight, 0.0207", S, ""),
 ("US3-US8 have intermediate weights from 0.0469 to 0.1407", S, ""),
],
"M2_E2_T1_P12_R1": SEL("US2", "US9") + [
 ("US1 and US2 are tied for the highest weight, approximately 0.234", S, ""),
 ("US9 has the lowest weight, approximately 0.021", S, ""),
],
"E2ID_T1_P12_R1": SEL("US2", "US9") + [
 ("US1 and US2 are tied for the highest weight, approximately 0.2340", S, ""),
 ("US9 has the lowest weight, about 0.0207", S, ""),
],
}
