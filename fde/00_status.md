# FDE status

| Step | Question | Status | Files |
|---|---|---|---|
| 1. Problem | What is wrong? | **Done for practice** (28 Dec 2026); real bank questions open | `01_problem_definition.md`, `01_audit_queries.sql`, `01_query_results.md` |
| 2. Causes | Why does it happen? | **Done for practice** (28 Dec 2026); a real bank must confirm | `02_cause_effect.md`, `02_evidence_queries.sql`, `02_evidence_results.md` |
| 3. Architecture | How do we solve it? | **Done for practice** (28 Dec 2026); legal, security and a real bank must confirm | `03_architecture.md`, `03_decision_register.md`, `03_build_and_test_guide.md`. Details: `docs/20_bank_architecture.md`, `docs/22_who_does_what.md`, `docs/23_report_with_proof.md`, `docs/25_ai_model_choice.md`, `docs/26_cloud_database_and_sign_in.md`. Gaps: `docs/24_ready_for_architecture.md` |
| 4. Build | Does it work? | **Started.** Build steps 1 to 5 of 11 are done: Docker, the database, its tables, the follow-up practice data and the safe loading of bank files. The money rules and the screen are not built yet | `03_build_and_test_guide.md` |
| 5. Test | Can we break it? | Tool not built. Data checks: `checks/results.md`. Test plan: `docs/24_ready_for_architecture.md` | |
| 6. Observe | Will we notice problems? | Not started | |
| 7. Explain | Can the client trust it? | Not started | |
