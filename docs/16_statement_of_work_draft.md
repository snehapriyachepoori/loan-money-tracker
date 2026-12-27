# Statement of Work (SOW): "Which money is not explained yet?"

**Practice draft, version 2, 28 December 2026.** Meridian Bank is fictional. This is not a legal contract. For a real client, a lawyer must check it. Items marked **[Agree]** must be settled before signing.

An SOW is a written agreement: what we will do, what we will not do, who does what, and how both sides know it is finished.

## 1. Who
| Side | Role |
|---|---|
| Client | Meridian Bank. One sponsor who can decide **[Agree: name]** |
| Supplier | The project team **[Agree: name]** |
| Users | Loan managers, credit risk, operations |
| Independent checker | Someone who did not build it **[Agree: name]** |

## 2. The problem
Meridian has lent Rs 1,920 crore to about 6,400 businesses. After payout, no team clearly owns the check that money is used as agreed. The first suspicion comes about 14 months later.

## 3. The goal
For each loan in the test, show early and with proof how much money is **explained**, **waiting** or **not explained**, and what the bank **cannot see**. A person makes every decision.

## 4. What is included
- Business term loans and daily business loans, from just before payout until repaid. Small factories come first.
- First problems to solve (file 14): **1** unclear promise, **3** records apart, **4** seller and price, **5** found late, **14** missing events, **21** counting items.
- Term loans are followed item by item. Daily loans are judged by overall pattern.
- Follow-up: every alert has an owner, a date, a reason and a recorded ending (loops L1 to L4 in file 12).
- Our result is added to the bank's own warning system; it does not replace it. In practice this is a simple file.
- "Late" and "misuse" are always two separate results.
- Each team sees only what it needs. Marketing sees group results without names.
- Industry settings for small factories only.
- Practice data only.
- Simple screens. Correct results matter more than looks.

## 5. What is not included
- Deciding or saying that someone committed fraud
- Approving or refusing loans, or stopping a payment automatically
- Home, vehicle, personal, gold and farm loans
- In version 1: security value, guarantors, linked-borrower totals and recovery. They are planned next, not forgotten
- Changes to the bank's core system: we only read a copy
- Real customer data, until legal and security approval
- Staff targets, loan terms and sharing with other banks: only management or the law can change these

## 6. What we deliver
| No. | Deliverable | It is accepted when |
|---|---|---|
| D1 | Problem and cause documents | The sponsor confirms they describe the bank correctly |
| D2 | Data list, field by field | Every needed field has an owner and permission |
| D3 | Practice loans with known answers | The checker confirms the answers; some loans stay locked away |
| D4 | Hand-done result on the same loans | Time and mistakes are recorded |
| D5 | Tool choice, architecture and running cost | Options are compared and the sponsor agrees |
| D6 | Working first version | It passes section 7 |
| D7 | Test report, including failures | Written or confirmed by the checker |
| D8 | User guide, manual fallback and handover | A loan manager can use it without our help |

## 7. How we will judge it
Every "today" number is invented practice data. Targets marked [Agree] are fixed after D4, when we know how well people do by hand, and **before** the locked loans are opened.

| No. | Measure | Today | Target |
|---|---|---|---|
| M1 | Sums and dates that are wrong | Not measured | **0** in the test |
| M2 | Payouts that are missing from the result | Not measured | **0** in the test |
| M3 | Results that show the reason and the proof used | Not measured | **100%** |
| M4 | Fraud decisions made by the machine | None | **0** |
| M5 | Misused money that we marked, as a share of all misused money | Not measured | [Agree] |
| M6 | Honest borrowers flagged for each real case | About 22 with one simple sign | Lower than 22; [Agree] |
| M7 | Time from a missed date to a person seeing it | First suspicion about 14 months | [Agree], in days |
| M8 | Loan manager's time for each loan | Not measured | Not more than by hand |
| M9 | Running cost for each borrower, each year | Not known | [Agree]; first idea: below about Rs 800 including staff time (file 19) |
| M10 | Extra waiting time for honest payments | Not measured | [Agree], in hours |
| M11 | Alerts closed by their date, with a reason | Not measured | [Agree] |

**M5 and M6 are always shown together.** Either one alone can be made to look good.

## 8. Steps and gates
Dates are **[Agree]**. We do not promise dates before we see the data.

| Step | Work | Do not continue unless |
|---|---|---|
| 1. Understand | D1, D2 | Problem, data and permission are clear |
| 2. Prepare the test | D3, D4 | Known answers exist and targets are fixed |
| 3. Design | D5 | Cost and tools are agreed |
| 4. Build | D6 | M1 to M4 pass |
| 5. Prove | D7 on the locked loans | M5 to M11 meet the agreed targets |
| 6. Hand over | D8 | Users can work alone |

A silent trial with real bank data needs a **new SOW**.

## 9. Who must do what
| Client gives | Supplier gives |
|---|---|
| One decision maker and time with users | Clear progress, including bad news |
| Data samples and an explanation of each field | Safe handling and limited access |
| Legal and security answers | Documents that allow an independent check |
| Reply to questions within [Agree] days | Every rule and change written down |

## 10. What we assume
- The bank can give a nightly copy of its data.
- Loan letters can be read, and we may use them.
- The bank will name an owner for each loan.

If one of these is wrong, scope, cost or dates may change.

## 11. Main risks
| Risk | What we do |
|---|---|
| Practice data is easier than real life | Say so clearly; add messy cases; trial before real use |
| Honest people are blamed | Neutral words, a possible honest reason, a person decides |
| AI misreads a bill | A person confirms the important fields |
| Staff ignore the tool | Test it in their normal work |
| Private data leaks | Practice data first; least possible access; never on public GitHub |

## 12. Changes, price and ending
- **Changes:** any new request is written down with its effect on cost and time. Work starts after both sides agree.
- **Price and payment:** [Agree]. Payment follows accepted deliverables, not hours alone.
- **Ownership:** [Agree] who owns the code, the rules and the results. The bank always owns its data.
- **Audit:** the bank and its regulator may examine the work.
- **Ending:** data is returned or safely deleted. The bank gets documents to continue without us.
- **Signatures:** [Agree]

## 13. What each team expects from us (added 28 December 2026)

| Team | Its main goal | Covered before? | What we add | When |
|---|---|---|---|---|
| CEO | Safe **growth**, not only fewer losses | Partly | Show good loans made faster, next to losses avoided | Next |
| Operations | Pay quickly and correctly | Partly | Measure waiting time (M10) | Now |
| Finance | Expected loss **and money that can be recovered** | **No** | Security, guarantor, recovery result | Next |
| Credit risk | Total risk of one owner; better next loan | **No** | Linked borrowers; loop L7 | Next |
| Collections | Best way to get repaid fairly | Partly | Reason for delay now; result of changed plans later | Now and next |
| Marketing | Bring **good** customers | Partly | Loan source and one-year result, no names | Next |
| Compliance | On time, with proof | Partly | Due dates, history, consent dates | Now and before real data |
| Legal | Checks allowed by the contract | **No** | Loan conditions as data | Before real data |
| IT | Safe and stable | Partly | Roles, history, data health loop L4 | Now |
| Internal audit | Independent proof | Partly | Random sample and record of rule changes | Next |
| Borrower | Quick, fair, private treatment | Partly | Reply now; full appeal loop L5 next | Now and next |
