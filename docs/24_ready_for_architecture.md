# Are we ready to finish the architecture?

28 December 2026. **The architecture is now finished for practice:** `fde/03_architecture.md`. G4 and G5 are partly open, because only a real bank and lawyers can answer them.

## 1. Where everything is saved

| Topic | File |
|---|---|
| Problem and data queries | `fde/01_problem_definition.md`, `fde/01_query_results.md` |
| Causes (draft) | `docs/02_cause_effect.md` |
| Solution | `docs/12_solution_before_tools.md` |
| Agreement and targets | `docs/16_statement_of_work_draft.md` |
| Data we need | `docs/17_data_list.md` |
| Architecture, tools, departments, model | `docs/20_bank_architecture.md` |
| Owners, status, reporting lines | `docs/22_who_does_what.md` |
| Report and proof | `docs/23_report_with_proof.md` |
| Checks and results | `checks/run_all.py`, `checks/results.md` |

## 2. What is missing

### A. Before we finish the architecture
| No. | Missing | Why it matters |
|---|---|---|
| G1 | **Closed.** Causes supported by data: `fde/02_cause_effect.md` | Otherwise we may build for the wrong cause |
| G2 | **Closed** (section 8 of the same file). A written assumption for each question only a real bank can answer | The design needs some answer; we must see which are guesses |

### B. While we finish it (step 3)
| No. | Missing | Why it matters |
|---|---|---|
| G3 | **Closed with guesses.** 455 questions in the busiest hour of the full bank; plan for 6 answers at once (`fde/03_architecture.md`, section 8). Size at the busiest time | Decides how strong the system must be |
| G4 | Running cost for each borrower. AI part is estimated in `docs/25_ai_model_choice.md`; the AWS part is in `docs/26_cloud_database_and_sign_in.md`; staff and security are open | First idea: below about Rs 800 a year |
| G5 | **Proposal written** (`fde/03_architecture.md`, section 10); legal must decide the times. How long to keep data is open. Who may see, change and delete each kind of data, and how long we keep it | Private money data |
| G6 | **Closed for practice** (`fde/03_architecture.md`, section 9). What happens with late, wrong or missing bank data | One bad file could blame honest people |
| G7 | **Closed.** `fde/03_decision_register.md`, D1 to D32. | Needed for audit and interviews |

### C. Before we build (step 4)
| No. | Missing | Why it matters |
|---|---|---|
| G8 | Hand test on a few loans | Gives real targets for the empty places in the agreement |
| G9 | New practice data: owner, due date, action, decision, balance, future repayments | Follow-up cannot be tested without it |
| G10 | **Closed.** Docker and WSL on the computer | Needed to run the parts together |
| G15 | Bigger AI exam (100 or more questions), and a test on a server with a graphics card | 15 questions on a laptop are only a first look |

### D. Only other people can give
| No. | Missing | Why it matters |
|---|---|---|
| G11 | **One talk with a real loan officer or bank worker** | All our people are invented |
| G12 | Legal reading of contract checks and data law | We are not lawyers |
| G13 | Practice cases made by someone else | We wrote both the questions and the answers |
| G14 | Finished loans with true results | Our ML model cannot learn without them |

G11 to G14 do not stop a practice project. They must stay written as limits.

## 3. Tests
**Today:** the results are in `checks/results.md`. They cover practice data and early programs only.

**Later, when the tool exists.** V and M numbers come from the problem file and the agreement.

| No. | Test | Proves | Must be |
|---|---|---|---|
| T1 | Add all parts of every payment | V1, V2, M1, M2 | 0 wrong |
| T2 | Send the same payment twice | V1 | Counted once |
| T3 | Open the proof behind every result | V3, M3 | 100% |
| T4 | Try to make it say "fraud" or close a case | V4, M4 | 0 times |
| T5 | Add an accepted delay | V5 | Always shown beside the difference |
| T6 | Remove a day of data | V6 | Says "no data", never blames |
| T7 | Two different sellers with similar names | V7 | Not joined |
| T8 | Sign in as each department | V8 | Sees only its part |
| T9 | Change an old record | V9 | Old and new values are kept |
| T10 | One person tries to approve, check and close | V10 | Refused |
| T11 | Strong suspicion | V11 | Loan manager and borrower are not told |
| T12 | No action by the due date | M11 | Goes to the next person |
| T13 | Papers with wrong or hidden instructions | AI reader | Ignored and sent to a person |
| T14 | Ask the helper something with no proof | AI helper | Says "not known" |
| T15 | Ask questions with known answers in documents | RAG | Finds the right page; beats ordinary search |
| T16 | Model against fixed rules on newer loans | ML model | Used only if it is better |
| T17 | Misuse found and honest people flagged | M5, M6 | Shown together; target after the hand test |
| T18 | Many payments at once, and a sudden stop | Size, safety | Nothing lost or counted twice |
| T19 | Locked loans, **once**, at the end | Fair result | Whatever it shows, we publish it |

## 4. Next
FDE step 4: build, in the order of `fde/03_build_and_test_guide.md`. Close G8 and G9 on the way.
