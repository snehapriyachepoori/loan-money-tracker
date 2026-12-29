# Who does what: people, tools and models together

Version 1, 28 December 2026. A design for the invented Meridian Bank. **Nothing here is built.** Roles, reporting lines and days are proposals; a real bank must confirm them.

## 1. One rule
**Every loan has one named owner: its loan manager.** The tool never owns a loan. It prepares; a person acts and decides.

## 2. The borrower's status card
Everyone who is allowed sees the same card. It always answers six questions.

| Part of the card | Example: L4328 on 30 November 2026 |
|---|---|
| Where is the money? | Paid Rs 21,42,000. Explained Rs 20,19,000. **Not explained Rs 1,23,000** |
| Repayments? | None recorded in our data |
| What is wrong? | 9 weighing machines billed, 3 seen |
| Honest reason, if any? | None recorded |
| Who acts next? | Loan manager (**our data has no name for this**) |
| By when? | **Not recorded** |

### Status words
| Status | Meaning | Who acts |
|---|---|---|
| **On track** | Proof matches, or nothing is due | Nobody |
| **Waiting** | Not late enough yet, or a small open question | Tool watches the date |
| **Ask** | Something is not explained | Loan manager |
| **Help** | Honest business in difficulty | Collections and credit risk |
| **Special review** | A strong sign, such as circular money | Fraud team only |
| **Closed** | Repaid, or finally decided | Kept in history |

A person sets Help, Special review and Closed. "Late repayment" is always shown apart from "money not explained".

## 3. One real practice loan, month by month
Made by `experiments/monthly_status_one_loan.py`.

| Month end, 2026 | Paid, Rs | Explained | Not explained | Waiting | What should happen |
|---|---|---|---|---|---|
| June | 7,71,750 | 0 | 0 | 7,71,750 | Wait: not due yet |
| July | 21,42,000 | 3,45,000 | 0 | 17,97,000 | 5 sealing machines seen |
| August | 21,42,000 | 13,51,000 | 0 | 7,91,000 | Packing machines proved |
| **September** | 21,42,000 | 20,19,000 | **1,23,000** | 0 | **Ask: where are 6 weighing machines?** |
| October | 21,42,000 | 20,19,000 | **1,23,000** | 0 | **No action recorded. Should go higher** |
| November | 21,42,000 | 20,19,000 | **1,23,000** | 0 | **Still no action recorded** |

**The tool could find the difference in September. Without an owner, a date and a follow-up, finding it would change nothing.**

## 4. Who and what works at each point

| Point | Tool or model | Person | Who has the last word |
|---|---|---|---|
| 1. Promise | Form checks that nothing is empty | Loan manager writes; credit risk approves | **Credit risk** |
| 2. Before payment | Rules: seller, price, account | Operations | **Operations.** The tool never releases or blocks money by itself |
| 3. Papers arrive | **AI** reads letters and bills | Loan manager confirms | **Person** |
| 4. Every day | **Rules** compare and update the status | IT watches that data arrived | Rules, for sums only |
| 5. Who first? | Rules now; our **ML model** later | Loan manager may change the order and say why | **Loan manager** |
| 6. Prepare | **AI agent** collects facts and drafts a question | Loan manager edits and sends | **Loan manager** |
| 7. Ask and visit | Follow-up list keeps date and answer | Loan manager; an outside checker for large or doubtful cases | **Person** |
| 8. Not solved | Rule moves it higher | Credit risk | **Credit risk** |
| 9. Strong suspicion | Shows evidence privately | Fraud team, with compliance and legal | **People only** |
| 10. Repayment trouble | Shows the full story | Collections, with credit risk | **People only** |
| 11. Month end | Makes the reports | Management reads and acts | **Management** |

**Our own ML model has only one job: point 5, the order of checking.** Lending, collections and credit risk see its results; finance and management see totals only. All connections are in `20_bank_architecture.md`, section 3D. It is not needed for the first version.

## 5. Every day, every month, every quarter

| When | Tool | People |
|---|---|---|
| **Daily** | Load data, update status, find missed dates | Loan manager works the short list |
| **Weekly** | List of overdue follow-ups | Head of business lending clears stuck cases |
| **Monthly** | New status for every loan; totals by trade and branch | Loan manager reviews own borrowers; credit risk reviews the hard ones |
| **Every 3 months** | Missed cases and wrong flags | Credit risk changes rules; audit checks a sample, including quiet loans |
| **At renewal** | Full history | Credit risk treats it as a new loan |

## 6. Who reports to whom

| Person or team | Reports to | Why |
|---|---|---|
| Loan manager | Head of business lending | Daily work |
| Head of business lending, operations, collections, finance, marketing, IT | Management, then CEO | Normal line |
| Credit risk | Own head, then CEO, **and** the board's risk committee | Must be able to say no to sales |
| Fraud team, compliance | Own head **and** a board committee | Must be able to speak freely |
| Internal audit | The board's audit committee | Must check everyone, including management |

RBI's 2026 fraud directions ask the board's risk committee to oversee the warning system (paras 12 to 15). The other lines are our proposal.

### If nobody acts

| Time after an "Ask" (proposal) | What happens |
|---|---|
| Day 0 | Loan manager gets it, with one question and a due date |
| Day 7 | Reminder |
| Day 14 | Head of business lending sees it |
| Day 21 | Credit risk takes over |
| Day 30 | Shown to management as overdue. RBI says alerts should preferably be examined within 30 days |

### If the owner may be part of the problem
The alert does **not** go to that manager. It goes to credit risk or the fraud team. The person who approved a loan cannot close its alert alone.

## 7. Human in the loop: the five stops
The work stops here and waits for a person:
1. Before a field read by AI is used.
2. Before any message goes to a borrower.
3. Before an alert is closed.
4. Before a loan is sent for special review.
5. Before any rule or model is changed.

**Danger:** people may click "yes" without looking. So the tool shows the proof, asks for a reason, and audit checks a sample.

## 8. What is still missing
- The first practice loans have no owner, due date, action or decision. Part two (`test_loans/follow_up`) has them.
- The table on "If nobody acts" also has a reminder on day 7 and a head of lending on day 14. These two are not in the data yet.
- Days and limits need the hand test and a real loan manager.
- A manager on leave needs a named replacement.
