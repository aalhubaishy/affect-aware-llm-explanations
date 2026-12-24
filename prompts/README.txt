Prompts used in the study (exported from code/experiment/cases.py and generate_llm.py).

E1_system_prompt.txt            system prompt of E1 (and E1_T0, M2_E1)
E2_E1R_system_prompt.txt        system prompt with the ten grounding rules (E2, E1R, E2_T0, E2ID, M2_E1R, M2_E2)
E1_E1R_user_prompt_example_T*   user prompt of E1 and E1R for the first case of each task
E2_user_prompt_example_T*       user prompt of E2 and E2ID for the first case of each task
E2_output_schemas.json          JSON schemas of the E2 structured output, by task
E2ID_output_schemas.json        E2 schemas with the added participant_id field (T1, T2)

The exact prompt sent in every run is also stored in the run records
(data/explanations/*_Results.json, fields system_prompt and user_prompt).
