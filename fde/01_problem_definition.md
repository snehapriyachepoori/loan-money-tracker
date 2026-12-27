# FDE step 1: What is the problem?

Version 1, 28 December 2026. Client: **Meridian Bank (invented)**.
Data seen: 120 open practice loans on 30 November 2026, India. Queries: `01_audit_queries.sql`. Results: `01_query_results.md`.

**This page says WHAT is wrong.** Reasons belong to step 2. Solutions belong to step 3.

**How to read the numbers:** Q numbers point to a query. They show what is in our **invented** data. They do not show how common a problem is in real banks.

## 1. The problem in one sentence

> **How might Meridian's loan teams know early, and with proof, which part of a business loan is not explained, so that a person can act in time, without delaying or blaming honest borrowers?**

## 2. What people see, and the bigger problem

| | |
|---|---|
| **What one manager sees** | "I paid for nine machines. Are they there?" |
| **The bigger problem** | About 6,400 borrowers, 70 for each manager, and proof spread over many places. Nobody can check every promise by hand |

### Smaller parts of the problem
1. The promise is not complete.
2. It is hard to match a payment to a promise.
3. Proof is missing, late or comes from someone who gains.
4. Something that did **not** happen is not noticed.
5. Links between loans are not seen.
6. The follow-up and its result are not recorded.

## 3. The bank's world: ten views

| View | Level | Why | Used in |
|---|---|---|---|
| Industry and business | High | The bank earns interest; one bad loan removes the profit of many good ones | Measures |
| Place | Medium | India; factories in different areas; rain and festivals change timing | Limits |
| Money | High | Meridian wrote off Rs 12 crore; about Rs 5.1 crore was likely misuse (invented) | Measures |
| Law and regulator | High | RBI has rules for warning signs and for fairness before calling something fraud | Must-never rules |
| Records and audit | High | The bank must show who did what, when and why | Must-never rules, gaps |
| Privacy and security | High | Names, phones, accounts and family spending are visible | Must-never rules, questions |
| Safety and people | Medium | Shame, pressure and unkind collection can hurt people | Must-never rules |
| Technology | High | Core system is 22 years old; facts sit in several systems | System map |
| Who decides | High | Nobody clearly owns the check after payment | Gaps, questions |
| Fairness | High | One simple sign may flag many honest people | Measures |

## 4. How the system works today

### Who is involved
| Person or team | Knows | Needs |
|---|---|---|
| Borrower | What was really bought | One clear question and time to answer |
| Seller | What was sent | To be paid correctly |
| Loan manager | The business and its story | To know whom to check first |
| Operations | Who was paid | To know if the payment fits the promise |
| Credit risk | The promise and the terms | Early signs |
| Collections | Late repayments | The full story |
| Fraud team | Strange payments | Joined evidence |
| Compliance and legal | Rules and contract | Dates, proof and the borrower's reply |

### Which place owns which fact
| Fact | Owner | Table |
|---|---|---|
| Promise | Credit | `promises` |
| Payment | Core system | `payments` |
| Proof | Loan manager | `proofs` |
| Plan change | Loan manager | `messages` |
| Seller details | Operations | `sellers` |
| Repayment | Collections | `repayments` |
| Alert, reason, decision | **Nobody in this data (Q19)** | none |

### Life of one loan
Approve → promise → pay → deliver → prove → work → repay. **Our focus is from just before "pay" until the loan is repaid.**

### What is limited?
**A person's checking time**, and **the time before money leaves**.

### How the tables join
One borrower → loan → many promises, payments, proofs and repayments. The files join by `loan_id`. A seller joins by **name** in the promise but by **account** in the payment.

**The files enforce nothing.** They would accept a payment with no loan, a repeated payment, an empty date or one serial number in two loans.

## 5. One real question, read like an FDE

*"Why has L4328 not been closed as fine?"*

| Look it up, do not ask | Ask a person |
|---|---|
| 9 weighing machines promised, billed and on the delivery note | Where are the other six? |
| The visitor saw 3 | Did the visitor see every room? |
| Rs 1,23,000 is not explained | Were they returned, moved or never sent? |

## 6. What the data shows

| ID | What we found | Result | Query | Why it matters | Level |
|---|---|---|---|---|---|
| I1 | Promise has no seller or no date | 58 of 277 machines, in 45 of 80 term loans | Q03 | We do not know whom to expect, or when | High |
| I2 | Same account, different names | 68 of 78 accounts | Q07 | Matching by name fails | High |
| I3 | Money went to someone outside the promise | 4 payments, Rs 28.5 lakh: lender, car, jewellery, furniture | Q08 | Needs a question | High |
| I4 | Receiver does not match, in a loan where some promise names no seller | 35 payments, Rs 1.21 crore | Q08 | "Cannot match" is not "wrong" | High |
| I5 | Machine over 30 days late, no proof except perhaps a bill, no accepted reason | 9 machines, Rs 47.5 lakh | Q24 | Nothing happened, so nobody noticed | High |
| I6 | Same, but the bank accepted a delay or change | 6 machines, Rs 36.4 lakh | Q24 | These must not be treated like I5 | Medium |
| I7 | Fewer things seen than billed | 3 loans, Rs 3.6 lakh | Q10 | A bill and delivery note can both be wrong | High |
| I8 | One serial number in two loans | 7 numbers, 2 pairs of loans | Q11 | Seen only when loans are compared | High |
| I9 | Bill is far above the usual price | 6 bills; 3 have an accepted reason | Q12 | High price alone proves nothing | Medium |
| I10 | No visit by the bank or an outside checker | 119 of 272 billed machines | Q21 | Remaining proof comes from the seller or borrower. Some may not be due yet | High |
| I11 | Borrower was never contacted directly | 32 of 120 loans | Q14 | One contacted borrower, L1679, did not know the loan | High |
| I12 | Repayment short or not paid | 15 of 92, in 7 loans | Q15 | May be bad luck; not proof of misuse | Medium |
| I13 | Daily-loan sales fell by 30% or more | 6 of 40 | Q17 | May be a hard season or trouble | Medium |
| I14 | Payments that look repeated | 19 groups, all in daily loans | Q05, Q23 | May be two real sales on one day | Low |
| I15 | No balance, alert owner, delay reason, decision, consent or final result | All missing | Q19 | We cannot show follow-up or learn from the past | High |

**Clean areas:** no lost rows (Q04), no repeated payment numbers (Q05), and every promise adds up exactly to its loan (Q06). **Real data would not be this tidy.**

## 7. What do we really know?

| Type | Statement |
|---|---|
| **Fact in our data** | Everything in section 6 |
| **Estimate** | Rs 5.1 crore of likely misuse, about 14 months to first suspicion: invented for Meridian |
| **Assumption** | More than 30 days late is worth a question. Test it with real managers |
| **Assumption** | More than 10% above the usual price is worth a question. Test it by trade |
| **Unknown** | How often these problems happen in real banks |
| **Unknown** | Where money goes after the seller's account |
| **Outside rule** | See section 10 |

### What this data cannot tell us
- Whether anyone planned to cheat.
- What happens with cash or at another bank.
- What happened after 30 November 2026.
- Anything about shops, transport or services: all 120 are small factories.

## 8. Size

| | Practice data | Meridian (invented) |
|---|---|---|
| Business loans | 120 | About 6,400 borrowers |
| Payments | 3,670 | Not known |
| Borrowers for each manager | Not in the data | 70 |

At the same rate, 6,400 borrowers would make very roughly 2 lakh payments in a similar period. This is a guess to prepare for size, not a measured number.

**Busy times:** month end, festival season, and many machines due in the same week. We must ask a real bank for true numbers.

## 9. Things that must never happen

| ID | Rule we can test |
|---|---|
| V1 | Every payment is counted once, never lost |
| V2 | Explained + waiting + not explained + cannot see = money paid out, after refunds |
| V3 | No result without its reason and proof |
| V4 | The system never says or decides "fraud" |
| V5 | An accepted delay or change is always shown next to the difference |
| V6 | Missing data is shown as "cannot see" or "no data", never as guilt |
| V7 | Two records are not joined only because their names look alike |
| V8 | A person sees only the private data needed for the job |
| V9 | Every change keeps who, when, old value and new value |
| V10 | The same person cannot approve, check and close one loan |
| V11 | A serious suspicion is not revealed to the borrower before the right team decides |

## 10. What is in, what is out

| In | Out |
|---|---|
| Business term loans and daily loans | Home, vehicle, personal, gold and farm loans |
| From just before payment until repaid | Deciding who gets a loan |
| Small factories first | Real customer data |

**The system never decides alone:** fraud, stopping money, closing a case, or changing loan terms.

### Outside rules
Read on RBI's page on 27 December 2026: fraud risk directions for commercial banks, dated 31 July 2026. **Not legal advice.** Meridian's compliance and legal teams must confirm them.

| Rule, in our words | Paragraph |
|---|---|
| The bank must have a warning system joined to its working systems | 17 |
| Alerts should preferably be examined within 30 days | 14 |
| Before deciding fraud: detailed notice, at least 21 days to reply, and a decision with reasons | 6 |

Personal data law (DPDP) also applies. News reports say the main duties start around May 2027. **We have not read the law itself.** Source: https://www.rbi.org.in/SCRIPts/BS_ViewMasDirections.aspx?id=13641

## 11. How we will know it is better

| Measure | Why | Today |
|---|---|---|
| Wrong sums or lost payments | Trust | Not measured; must be 0 |
| Misused money found **and** honest people wrongly flagged, together | Fairness | Not measured |
| Days from a missed date to a person seeing it | Time | About 14 months (invented) |
| Results that show reason and proof | Audit | Not measured; must be 100% |
| Minutes for each loan | Staff time | Not measured |
| Yearly cost for each borrower | Money | Not known |
| Alerts closed by their date | Rules | Not possible: no data (Q19) |

## 12. Cases, from easy to hard

| Level | Case | Loan | What it teaches |
|---|---|---|---|
| 1 | Clear promise, every machine visited | L8462 | A good loan must pass quietly |
| 2 | Seller's name is written differently | L4328 | Use the account, not only the name |
| 3 | Delay was accepted | L2567 | Late is not always wrong |
| 4 | Item was changed with permission | L4822 | A different item may be fine |
| 5 | Nine billed, three seen | L4328 | Count, do not only collect papers |
| 6 | High price with an accepted reason, and one without | L7108, L8689 | Look for the reason |
| 7 | Machine due in April, no proof | L7487 | Notice what did not happen |
| 8 | Same serial numbers in two loans | L4614, L4846 | Compare many loans |
| 9 | Borrower does not know the loan | L1679 | The person may be a victim |
| 10 | Daily loan with much lower sales | L2991 | Bad season or trouble? Only a person can judge |

## 13. Questions for a real bank

| Question | Who can answer |
|---|---|
| Who owns the check after payment today? | Business lending, credit risk |
| Which checks does the loan contract allow? | Legal |
| Which data may each team see, and for how long? | Compliance, legal |
| How are promises stored: letter, form or table? | Credit, IT |
| How many payments are made each day, and at the busiest time? | Operations, IT |
| What does your warning system already do? | Credit risk, fraud team |
| When is "late" worth a question? | Loan managers, by trade |
| How often is a flagged borrower honest? | Credit risk, audit |

## 14. Ideas kept for later
Match by account first. Record follow-up. Compare serial numbers. AI may read letters. **These belong to step 3.**

## 15. Step 1 checklist

| Check | Result |
|---|---|
| Every number from the data has a query that was run | Yes |
| Causes and solutions kept out | Yes; ideas are in section 14 |
| One-person problem and many-loans problem both covered | Yes |
| Must-never rules can be tested | Yes |
| Example loans are in the open data | Yes |
| Limits are stated | Yes |
| All ten views scored and used | Yes |
| Outside rules have a source and date | RBI yes; **DPDP only from news** |
| Confirmed by a real client | **No. Meridian is invented** |

**Decision:** good enough to start step 2 for a practice project. Not good enough for a real bank until section 13 is answered.

## Simple word list
| Word | Meaning |
|---|---|
| Term loan | A loan for a planned purpose, repaid over time |
| Daily business loan | Money taken and returned often for daily needs |
| Promise | What the borrower and bank agreed to buy |
| Proof | Something that shows it really happened |
| Explained | Good proof matches the money |
| Waiting | Not due long enough, or a small open question |
| Not explained | No good proof yet; it does **not** mean cheating |
| Cannot see | The bank has no way to know, such as cash |
| Renewal | An old loan is continued as a new one |
| Query | A question we ask the data |
