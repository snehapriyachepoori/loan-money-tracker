# The report: how we show the result and its proof

Version 1, 28 December 2026. **A design. The report screen, ML model and AI helper are not built.**

## 1. Four parts, never mixed

| Part | Made by | Shows | Its proof |
|---|---|---|---|
| 1. What we know | Fixed rules | What is true today | Papers, dates and the sum |
| 2. What may happen | ML model, later | A chance, with reasons | Similar past loans and its past record |
| 3. What to ask | AI helper | Short summary and draft question | A paper number beside each fact |
| 4. What we decide | A person | Action | Name, reason and date |

**A guess must never look like a fact.** So parts 1 and 2 are always apart.

## 2. Sample: loan L4328 on 30 September 2026

**Part 1. Rs 1,23,000 is not explained.** 6 of 9 weighing machines were not seen.

| Paper | What it says | Date |
|---|---|---|
| P03019 | Paid Rs 1,84,500 to the seller | 9 June |
| F00667 | Bill: 9 machines | 29 June |
| F00668 | Delivery note: 9 machines | 19 September |
| F00669 | Visit: 3 machines seen | 28 September |

Sum: Rs 1,84,500 / 9 = Rs 20,500 each. 6 x Rs 20,500 = **Rs 1,23,000**.

This proves the machines **were not seen**. It does not prove that anyone did wrong.

**Part 2. INVENTED EXAMPLE, no model exists.** "About 18 of 100 similar past loans became seriously late within 6 months. Normal is about 5." Reasons shown: repayments getting later; sales money falling.

**Part 3. Draft question.** "Our visitor saw 3 of the 9 weighing machines [F00669]. Could you tell us where the other 6 are, or send photos with their serial numbers?" Not known: why they were not seen.

**Part 4.** The loan manager writes the action, reason and next date.

## 3. How each part is made

| Step | Tool | Safety rule |
|---|---|---|
| Get papers and payments | PostgreSQL | Read only |
| Count and compare | Python rules | Same data gives the same answer |
| Give the chance, later | scikit-learn model | Tested on newer loans it never saw |
| Give the reasons | Python | They show what the model noticed, not the true cause |
| Find a line in the loan letter or policy | Document search (RAG) | Shows file and page; says "not found" if there is none |
| Collect facts and write a draft | AI helper with tool calling | Cannot send, pay, close or accuse |
| Check the draft | Python | Every amount and paper number must exist, or the draft is stopped |
| Show it | Streamlit | Each person sees only their part |

**Still weak:** a real paper number can stand beside a wrong sentence. So a person must read the draft.

## 4. "Seriously late"
Proposal: a repayment **more than 90 days overdue**. This is the usual point where Indian banks class a loan as bad. Credit risk must confirm it.

## 5. Who gets which report

| Person | Gets | Does not get |
|---|---|---|
| Loan manager | Full report for own loans | An alert about their own conduct |
| Credit risk | Full report, plus the model's past record | |
| Collections | Loans that may need help, with the story | Private fraud notes |
| Audit | Everything, plus who changed what | The right to change it |
| Finance, management | Totals | Borrower names in normal reports |
| Marketing | Group results | Names and risk scores |
| Fraud team | Private report with proof | The lateness chance |
| Borrower | A normal, polite question | The score |

## 6. After six months
Compare what the model said with what happened. Also mark the loans where the bank helped: that help may have stopped the lateness.
