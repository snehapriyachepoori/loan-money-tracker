# Meridian Bank: the whole architecture

Version 1, 28 December 2026. A first design, not built. Meridian and its numbers are invented. Tool choices are proposals until the hand test is done.

**One idea:** keep every bank system as it is. Add one shared layer, the **loan money tracker**, that joins what each segment already knows and gives each segment only what it needs.

## 1. The whole picture

```mermaid
flowchart TB
  classDef data fill:#F1EFE8,stroke:#5F5E5A,color:#2C2C2A
  classDef code fill:#E1F5EE,stroke:#0F6E56,color:#04342C
  classDef ai fill:#EEEDFE,stroke:#534AB7,color:#26215C
  classDef person fill:#FAECE7,stroke:#993C1D,color:#4A1B0C
  O[Borrower, seller, tax returns, public registers]:::data --> R
  C[Bank systems: core, loan, payments, repayments]:::data -->|nightly read-only copy| R
  R[1. Collect and clean]:::code --> DB[(2. One loan record: promise, payment, proof)]:::data
  P[Letters and bills] --> AI[AI reads, person confirms]:::ai --> DB
  DB --> E[3. Rules: difference, dates, price, circles, industry settings]:::code
  E --> F[4. Follow-up list: owner, date, reason, decision]:::code
  F --> H[5. People: ask, visit, help, decide]:::person
  H --> DB
  F --> V[6. A view for each segment]:::code
  F --> W[Bank's own warning system]:::data
  A[Access limits and history cover every part]:::person
```

Grey = data and existing systems. Green = our fixed code. Purple = AI. Orange = people and control.

## 2. Which customer segments

| Segment | Loans, Rs crore | In our tool? | Why |
|---|---|---|---|
| **Business** | 1,920 | **Yes, first** | Purpose, sellers and proof can be followed |
| Homes | 1,200 | Later, perhaps | Money goes to one property; other risks |
| Vehicles | 720 | Later, perhaps | One item, usually registered |
| Personal | 480 | No | Often no fixed purpose to compare |
| Gold and farming | 480 | No | Need different checks |
| Depositors | 6,000 in deposits | Not checked | They are protected by better lending |

## 3. Which bank segment gives and gets what

| Segment | It gives us | We give it | What changes in its work |
|---|---|---|---|
| **Branches** | Local knowledge, borrower details | Missing papers list | Fewer repeat visits by the customer |
| **Business lending** | Promise, calls, visits | Today's short list with reasons | Checks the right loans first |
| **Credit risk** | Limits, terms, industry settings | Unexplained money by trade, early signs | Better terms on the next loan |
| **Operations** | Payment requests | "Ready" or "missing" before payment | Problem stops while money is still here |
| **Collections** | Repayments, reasons for delay | Full loan story, early signs | Helps earlier, asks less |
| **Fraud and laundering** | Its decisions | Circle map and evidence | Starts with a joined picture |
| **Compliance** | Rules and time limits | History, dates, due actions | Records are ready |
| **Legal** | What the contract allows | Evidence and the borrower's reply | Stronger, fairer notices |
| **Finance** | Tool cost, losses | Money at risk, expected against real repayments | Fewer surprises |
| **Marketing** | Which campaign brought the loan | Group results by loan type and trade, **no names** | Targets good loans, not only many loans |
| **Internal audit** | Audit questions | Read-only history of every change | Checks all skipped steps, not only samples |
| **IT** | Nightly copy, sign-in | Health report, manual fallback | Main system is not changed |
| **People and training** | Staff roles | Common process mistakes, no names | Better training |
| **Treasury** | Nothing at first | Only an expected repayment total, later | Small help with cash planning |
| **Management** | Decisions and targets | Growth **and** unexplained money together | Sees both sides |

Retail lending is not served in the first version.

## 4. How we handle circular money

**What it is:** A pays B, B pays C, and C pays A. Sales look large, but almost nothing real was sold.

**Why it hurts the bank:** false sales can win a bigger loan, a renewal, or hide that the business is failing.

| Step | What the tool does |
|---|---|
| 1. Join | Match accounts, owners, phones and addresses |
| 2. Follow | Money leaves; does nearly the same amount return soon after? |
| 3. Repeat | Once is weak. Many times is stronger |
| 4. Compare | Do goods, transport, stock, wages and power fit those sales? |
| 5. Remove | Show sales **with and without** the circle |
| 6. Send | A strong circle goes to the **fraud and laundering team first** |
| 7. Decide | A person studies it. The tool never says "fraud" |

**Why step 6 is special:** normally the loan manager asks the borrower. But if laundering may be suspected, asking could warn the person. So this path is private, and legal and compliance set the rule.

**Honest reasons:** returned goods, refunds, a business that both buys from and sells to the same company, or normal payments inside one group.

### First small test
File: `experiments/circle_rule_first_try.py`. Rule: money returns from the same account within 10 days, 90% to 105% of the amount, at least 3 times.

Result on 120 open practice loans: **found 3 of 3 circular loans, wrongly flagged 0.**

This is weak proof. The limits were chosen **after** seeing how our practice circles were made, so it is not a fair test. There are only 3 cases, we made them ourselves, they go only **A to B to A**, and the amounts are easy to see. Longer circles, mixed amounts and honest two-way trade are not tested.

### What we can see

| Circle | Can Meridian see it? |
|---|---|
| All accounts are at Meridian | Yes, with approval |
| Leaves to another bank and returns to the borrower | Only the first and last step |
| Middle steps at other banks | No, unless consent or law allows |
| Cash | No |

**Tool:** database searches are enough for short circles. A graph database is needed only if long circles become important and slow to search.

## 5. How we handle the lending problems

| Lending problem | What the architecture does | Segment that acts |
|---|---|---|
| Vague promise | Item, amount, seller, date and proof are required | Business lending, credit |
| False seller or high price | Checked before payment | Operations |
| Borrower does not know the loan | Direct confirmation from outside the branch | Operations |
| Thing not delivered, or fewer items | Date watch and count | Business lending |
| Money used for something else | Payment does not match the promise | Business lending |
| Old loan paid with a new one | Renewal is treated as a new loan and shown | Credit risk |
| Business is honestly struggling | Reason recorded, help offered early | Collections, credit |
| Nobody acts | Alert has an owner and date, then goes higher | Management |
| Targets push bad loans | Growth and unexplained money shown together | Management |

## 6. What is inside each part

| Part | Tool | Rule |
|---|---|---|
| Collect and clean | Python, nightly job | Same file loaded twice changes nothing |
| One loan record | PostgreSQL | Join by ID or account number, never by name alone |
| Rules | Python | Every result shows its reason and proof |
| Industry settings | Database table | Every change is recorded |
| Reading papers | AI model, chosen later by test | Person confirms important fields |
| Follow-up | PostgreSQL + Streamlit | No alert without an owner and date |
| Ranking | Rules first; ML later | Only the order of checking |
| History | Add-only table | Nobody can quietly change it |
| Access | Bank sign-in and roles | See only what the job needs |

**If it stops:** the bank keeps working. Staff use yesterday's list and the paper checklist. No payment is released or blocked by the tool alone.

## 7. Three ways we could build it

| Option | Good | Bad | Choice |
|---|---|---|---|
| A. Separate tool beside the bank's systems | Safe, quick, fits other banks | Data is one day old | **Chosen** |
| B. Change the bank's main system | Everything in one place | Slow, costly and risky; system is 22 years old | No |
| C. Live tracking of every payment with big-data tools | Very fast | Too much for 6,400 borrowers | Later, only if needed |

**One weak point of A:** a nightly copy is too old to check a payment leaving today. So the "ready or missing" check needs the payment request **at that moment**, by a small connection or typed in by operations.

## 8. Build order
1. Hand test and targets.
2. One loan record + difference rules.
3. Follow-up list.
4. Check before payment.
5. Circle rule, after harder test cases exist.
6. Views: loan managers, operations and credit first. Other segments later.
7. AI reading, then ML comparison.

## 9. Not solved
- Cash and hidden accounts at other banks.
- Borrower, seller and checker all lying together.
- Staff targets and fear: management must act.
- Running cost: not calculated yet.
- Security, law and real bank connections: not checked by experts.
