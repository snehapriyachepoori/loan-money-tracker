# FDE step 3: How will we solve it?

Final design for practice, 28 December 2026. **Partly built**: see `00_status.md`. Meridian Bank is invented. A real bank must confirm sections marked **[Bank]**.

This page joins all earlier design files. Details: [whole bank](../docs/20_bank_architecture.md), [people](../docs/22_who_does_what.md), [report](../docs/23_report_with_proof.md), [AI model](../docs/25_ai_model_choice.md), [cloud and sign-in](../docs/26_cloud_database_and_sign_in.md).

## 1. The design in one minute
Every night the tool gets a **copy** of loan data. **Fixed rules** split each payment into *explained*, *not explained* or *waiting*. Anything unclear goes to **one named person with a date**. **AI** reads papers, finds policy lines and drafts questions. **A person decides.** Every action is kept in a history that nobody can change.

## 2. The picture

```mermaid
flowchart TB
  classDef data fill:#F1EFE8,stroke:#5F5E5A,color:#2C2C2A
  classDef code fill:#E1F5EE,stroke:#0F6E56,color:#04342C
  classDef ai fill:#EEEDFE,stroke:#534AB7,color:#26215C
  classDef person fill:#FAECE7,stroke:#993C1D,color:#4A1B0C
  B[Bank files, every night]:::data --> C[1. Check the file]:::code
  C -->|bad file: refuse| X[Old list stays, marked old]:::code
  C --> D[(2. PostgreSQL)]:::data
  P[Bills and letters]:::data --> R[3. AI reads]:::ai --> Y[Person confirms]:::person --> D
  D --> M[4. Money rules and dates]:::code --> F[5. Follow-up list]:::code
  Q[Payment waiting to go out]:::data --> K[6. Check before payment]:::code --> O[Operations decides]:::person
  D --> K
  F --> S[7. Screen for each role]:::code --> U[Loan manager acts]:::person --> D
  U --> H[8. AI helper]:::ai
  H --> T[Read-only tools and document search]:::code --> D
  H --> V[Check numbers and papers]:::code --> U
  D --> A[(9. History: add only)]:::data
```

Grey = data. Green = fixed code. Purple = AI. Orange = person.

## 3. What the design must do

| No. | Must do | From | Answer in the design | Test |
|---|---|---|---|---|
| R1 | Count every payment once | V1 | Payment number is unique in the database | T1, T2, T18 |
| R2 | Parts always add up to the money paid | V2 | Rule stops if they do not | T1 |
| R3 | Show proof for every result | V3 | Each result keeps its paper numbers | T3 |
| R4 | Never say or decide "fraud" | V4 | The word is not a status; drafts are checked | T4 |
| R5 | Show an accepted delay beside the difference | V5, C6 | Reason is part of the result | T5 |
| R6 | Missing data is not guilt | V6 | Status "cannot see" and "old data" | T6, T24 |
| R7 | Never join by name alone | V7, C11 | Match by account or ID | T7 |
| R8 | See only what the job needs | V8 | Three locks | T8, T20, T23 |
| R9 | Nobody changes old records quietly | V9 | History is add only | T9, T21 |
| R10 | One person cannot approve, check and close | V10 | Rule in code | T10 |
| R11 | Keep strong suspicion private | V11 | Separate case list | T11 |
| R12 | Warn when a promise has no date or seller | C1 | "Incomplete promise" warning | T27 |
| R13 | Every question has one owner and one date | C2, C5 | Database refuses it otherwise | T12, T28 |
| R14 | Check before money leaves | C4 | Receiver, price, account, same serial number | T29 |
| R15 | Someone outside counts, partly by luck | C14 | Random visit list each month | T30 |
| R16 | Work when AI is stopped | Our rule | Rules never call AI | T31 |

V = things that must never happen, in [step 1](01_problem_definition.md). C = causes, in [step 2](02_cause_effect.md). T1 to T19 are in [file 24](../docs/24_ready_for_architecture.md), T20 to T26 in [file 26](../docs/26_cloud_database_and_sign_in.md).

New tests: **T27** promise without a date gives a warning. **T28** a question without an owner is refused. **T29** a payment to a wrong account is marked "not ready". **T30** quiet loans are also chosen for visits. **T31** stop the AI: list and report still work.

## 4. Which method for which job

| Job | Method | Why not AI for all |
|---|---|---|
| Add, compare, watch dates | **Python rules** | A sum must be the same every time |
| Find facts | **SQL** | Exact |
| Read a messy bill | **AI**, then a person | Words come in many shapes |
| Find a line in a policy | **RAG**: search first, then answer | The answer must show its page |
| Collect facts and draft | **AI helper with tools**, at most 5 calls | Questions differ each time |
| Whom to check first | **Rules now**, own ML model later | No finished loans to learn from yet |
| Decide | **Person** | Someone must be responsible |

**How free is the AI?** It may choose which read-only tool to use. It may not write to the loan data, send, pay or close. We use **one** helper, not many agents.

## 5. The tables
21 tables. 18 are in `db/schema.sql`. `balances`, `set_aside` and `private_signs` came with numbered changes in `db/changes`. Also `staff`, `confirmations` and `usual_prices`.

| Table | Keeps | Important rule |
|---|---|---|
| `borrowers`, `sellers` | Who they are | Joined by ID or account |
| `loans` | Amount, type, manager | One manager at a time |
| `promises` | Item, number, price, seller, date | Missing date is allowed, but **marked** |
| `payments` | Money out and back | Payment number is unique |
| `proofs` | Bills, notes, photos, visits | Who gave it; who confirmed it |
| `messages` | Reasons from the borrower | Accepted or not, and by whom |
| `repayments`, `monthly_figures` | Money coming back; sales, stock | Late is kept apart from not explained |
| `results` | Explained, not explained, waiting, cannot see | Day, rule version, paper numbers |
| `follow_ups` | Owner, due date, state, decision, reason | No owner or date = refused |
| `private_signs` | Strong signs found by the rules | Fraud team and audit only. A person decides if it becomes a case |
| `private_cases` | Strong suspicion | Fraud team and audit only |
| `documents` | Policy and loan letters in small parts | File, page, version |
| `history` | Who did what, and when | Add only |
| `loads` | Each delivery from the bank, counts, result | Same delivery twice = nothing changes |
| `set_aside` | Bank rows that could not go in, with the reason | Never lost; closed when a good copy comes |

The first practice loans had no owner, due date, action, decision, balance or future repayments (gap G9). They are now in `test_loans/follow_up`, for December 2026 to February 2027.

## 6. The life of a question

```mermaid
stateDiagram-v2
  [*] --> New: rule finds something
  New --> Asked: manager asks
  New --> Higher: nobody asked by the date
  Asked --> Answered: borrower replies
  Asked --> Higher: no answer by the date
  Answered --> Closed: second person agrees
  Answered --> Higher: nobody decided by the date
  Answered --> Watching: reason accepted, new date
  Watching --> New: date passes, no proof
  Watching --> Answered: the promised paper came
  Higher --> Closed: credit risk decides
  Closed --> New: new facts arrive
```

Only a person moves a question to Closed or Watching. Only the clock moves it to Higher.

**Changed while building:** a question that nobody touched could stay New for ever, so it can now move Higher. "Private" was a state; the manager would have seen it. It is now a separate table that only the fraud team and audit can read. The practice data showed a third gap: a borrower who kept a promise had to be asked again. Now a person can move Watching to Answered when the paper comes.

## 7. The AI helper's tools

| Tool | Gives | Limit |
|---|---|---|
| `get_money_status(loan, day)` | Four amounts and paper numbers | Only loans this person may see |
| `get_proofs(loan, item)` | Papers for one item | Same |
| `get_follow_ups(loan)` | Open questions and dates | Never shows private cases |
| `search_documents(question)` | Policy lines with file and page | At most 5 lines |

**Guards, all in code:** who is asking comes from sign-in, never from the AI. Unknown tools and wrong inputs are refused. At most 5 calls and 60 seconds. Every number and paper in the draft must exist in the facts. Text inside a letter is treated as **information, never as an order**. There is a switch to turn AI off.

## 8. The busiest hour (gap G3)
Program: `experiments/busy_hour.py`. A simulation, using our guesses: 10 questions a day for each manager, double at month end, a quarter of them in one hour, 7 seconds for one answer. **[Bank]**

| | First version | Full bank | 10 times larger |
|---|---|---|---|
| Questions in the busiest hour | 50 | 455 | 4,570 |
| Answers written at the same time, needed | 2 | **3** | 13 |
| 95 of 100 people wait less than | 9.5 s | 9.7 s | 9.7 s |
| New papers on the busiest night | 140 | 1,280 | 12,800 |
| Time to read them one by one | 0.5 h | 4.6 h | 46.2 h, so 8 readers |

**What we learn**
- With only **1** answer at a time, the full bank would wait about **95 seconds**. With 3, under 10.
- We plan for **6** at the full bank: 3 on each of two servers, so one may stop.
- Rules are not the problem. One loan's sum took less than a thousandth of a second in our small test, where the data was already in memory.
- **Not proved:** 7 seconds for one answer is a target. Our laptop needs about 10. A real server must be measured.

## 9. Late, wrong or missing data (gap G6)

| Check on each file | If it fails |
|---|---|
| Did it come before 5 in the morning? | Old list stays, with "data of yesterday" |
| Are rows and total money the same as the bank's control note? | Refuse the whole file |
| Same file as before? | Do nothing |
| Is a day missing between our last data and this delivery? | Refuse the whole delivery |
| Older than what we have? | Refuse the whole delivery |
| Unknown loan? | Put that row aside for a person |
| Unknown account? | **Let it in.** It is a fact we want to see |
| Old payment comes again with other details? | Put aside. The first one stays |
| Date in the future, or amount below zero? | Put aside |
| More than 5% of rows put aside, and at least 5 rows? | Refuse the whole delivery |

Built on 29 December 2026 in `app/load.py`. One delivery is 12 files and a control note; if one file is refused, all are. The 5 in the morning alarm is not built.

The numbers 5 in the morning and 5% are proposals. **[Bank]** While data is old, **no new question is sent about anybody.**

## 10. Who sees it, and how long we keep it (gap G5)
Who may see and change: [file 26, section 5](../docs/26_cloud_database_and_sign_in.md).

| Data | Our proposal | Who must decide |
|---|---|---|
| Loan facts, papers, decisions, history | As long as the bank keeps the loan file | Legal and compliance |
| AI questions and drafts | 1 year | Compliance |
| Bills given to the AI | Not kept by the AI program | IT |
| Practice data | Until the project ends | Us |

**No law was checked for these times. They are not legal advice.**

## 11. The three choices for the whole design

| | A. Separate tool, rules first, AI helps | B. AI agent does most of the work | C. Change the bank's main system |
|---|---|---|---|
| Correct and repeatable (30) | 9 | 4 | 8 |
| Safe and private (25) | 8 | 5 | 5 |
| Quick to build (15) | 7 | 8 | 1 |
| Cost (15) | 7 | 5 | 2 |
| Fits other banks (15) | 9 | 8 | 1 |
| **Total of 10** | **8.2** | **5.6** | **4.3** |

The points are our own judgement. **A wins** because money sums must be right every time. We would think again if a bank refused every separate tool.

## 12. Tools

| Need | Practice | Real bank |
|---|---|---|
| Language | Python | Same |
| Database and search | PostgreSQL with pgvector, in Docker | Amazon RDS, or the bank's own |
| Screen | Streamlit | Streamlit first; the bank may want its own |
| AI | Ollama with `gemma4` | vLLM; model chosen by a bigger exam |
| AI helper | Plain Python loop first | LangGraph only if the steps grow |
| Tests | pytest | Same, on every change |
| Packing | Docker Compose | ECS, or the bank's servers |
| Watching | Log table | CloudWatch and the bank's team |

**Why no LangGraph at first?** Our helper has one simple loop with 4 tools. In SetuHaul we used LangGraph for a longer talk. Here plain Python is easier to read and test.

## 13. Is step 3 finished?

| Check | Result |
|---|---|
| Every must-do has a part of the design and a test | Yes, R1 to R16 |
| Choices compared | Yes, section 11 and the [decision list](03_decision_register.md) |
| Busiest hour | Yes, simulated with guesses |
| Cost | AI and cloud estimated. **Staff, security and support are not** |
| Data late or wrong | Yes |
| How long to keep data | Proposal only; legal must decide |
| Build and test guide | [Written](03_build_and_test_guide.md) |
| Real banker, lawyer, security expert | **No. Still missing** |

**Result: good enough to build for practice. Not good enough for real customer data.**
