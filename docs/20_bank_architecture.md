# Meridian Bank: the whole architecture

Version 2, 28 December 2026. Every department was reviewed again and the model connections were added (section 3). A design, not built. Meridian and its numbers are invented. Tool choices are proposals until the hand test is done. The final short design is `fde/03_architecture.md`.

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
  E --> K[Who first? Rules now, own ML model later]:::ai --> F
  G[AI helper: tools and document search]:::ai
  DB --> G --> H
  F --> V[6. A view for each department]:::code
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

## 3. Every department, looked at afresh

Written new in version 2. The people and needs are our own practice thinking, not real interviews.

**Five parts a department can connect to:**

| Short name | What it is | What it may do |
|---|---|---|
| **Rules** | Fixed code | Count, compare, watch dates |
| **Reader** | AI that reads papers | Take facts from letters and bills; a person confirms |
| **Helper** | AI agent with tools and document search (RAG) | Answer questions with proof; draft messages |
| **Model** | Our own ML model, **later** | Say which loans may become seriously late, so people check them first |
| **Follow-up** | List and history | Keep owner, date, reason and decision |

### A. Departments that work on the loan every day

| Department | Main question | It gives | It gets | Connected to | Its last word |
|---|---|---|---|---|---|
| **Branches** | What paper is missing? | Borrower details, local knowledge | Missing papers list | Reader, Follow-up | None on alerts about its own loans |
| **Business lending** | Whom do I check today, and why? | Promise, calls, visits, **checked reason for delay** | Short list, facts, draft question | All five | Contacting the borrower |
| **Operations** | Is this payment ready? | Payment request | Ready or missing, with reason | Rules, Reader | Releasing the payment |
| **Credit risk** | Is this loan still safe? | Limits, industry settings, decisions | Unexplained money, linked risk later | Rules, Helper, **Model (owner)**, Follow-up | Hard cases and new terms |
| **Collections** | Who needs help before it is too late? | Repayments, results of new plans | Early list with the full story | Rules, Helper, **Model**, Follow-up | Help plan, with credit risk |

### B. Departments that protect the bank and the borrower

| Department | Main question | It gives | It gets | Connected to | Its last word |
|---|---|---|---|---|---|
| **Fraud and laundering** | Is this a strong suspicion? | Private decision | Circle map, linked accounts, proof | Rules, Helper, private Follow-up. **Not the model** | Sending a case for investigation |
| **Compliance** | Did we follow the rules on time? | Rules and time limits | Due dates, missing steps | Helper for rules, Follow-up | Reporting to RBI |
| **Legal** | Does the contract allow this? | Allowed checks, notice wording | Proof and the borrower's reply | Reader, Helper, Follow-up | Legal notices |
| **Internal audit** | Can I trust all this? | Findings | Read-only history, random sample, **model test results** | Follow-up, tests the Rules and **Model** | Its own independent opinion |

### C. Departments that plan and support

| Department | Main question | It gives | It gets | Connected to | Its last word |
|---|---|---|---|---|---|
| **Finance** | How much money is at risk? | Costs, losses, recovered money | Group totals; expected late loans later | Rules, **Model totals only** | Official accounts |
| **Marketing** | Which campaigns bring good loans? | Loan source | Group results by loan type and trade | Rules totals. **Not the model, no names** | Campaigns |
| **IT** | Is it safe and running? | Data copy, sign-in | Health and error reports | Runs all five | Safe running, switch-off |
| **People and training** | Where do staff need help? | Training | Common process mistakes, no names | Follow-up totals only | Training |
| **Treasury** | How much repayment money will come? | Nothing at first | Expected repayment total, later | Rules totals; **Model totals, perhaps** | Cash plans |
| **Management and board** | Are we growing safely? | Targets, decisions | Growth, unexplained money and overdue cases together | Rules totals, **Model results and mistakes** | Policy |
| **Retail lending** | Not in version 1 | Nothing | Nothing | None | None |

### D. How our own model connects

**One model, one job:** *"How likely is this loan to become seriously late in the next six months?"* It does **not** say who misused money.

| Direction | Department | Connection |
|---|---|---|
| **Teaches it** | Business lending | Checked reasons for delay |
| | Collections | What finally happened |
| | Finance | Money lost and recovered |
| **Uses each result** | Business lending, collections, credit risk | Order of checking, with the main reasons |
| **Uses totals only** | Finance, management, perhaps treasury | Group numbers, never one person |
| **Controls it** | Credit risk | Owner; approves changes |
| | Compliance and legal | Allowed use and fairness |
| | Internal audit | Independent test |
| | IT | Runs it and can switch it off |
| **Must not use it** | Marketing | A risk score must not become a selling tool |
| | Fraud team | "May be late" is not a sign of fraud |
| | Loan approval | It is made for existing loans, not for refusing new ones |

**When may it be connected?** Only after there are finished loans to learn from, it beats the fixed rules on new loans, and someone independent has tested it. Until then, **rules fill its place**.

**A trap:** if people check only loans the model chooses, it learns only from its own choices. So a few loans are chosen at random every month.

**For Finance:** these totals are for planning. Official loss accounts need their own approved method.

### E. How work passes between departments

| Situation | Path |
|---|---|
| Normal loan | Credit risk → operations → business lending → closed |
| Something is missing | Rules → business lending → borrower → proof → closed |
| Nobody acts | Follow-up → head of lending → credit risk → management |
| Honest trouble | Business lending → collections and credit risk → new plan |
| Strong suspicion | Rules → fraud team → compliance and legal. The borrower and loan manager are not told first |
| Rule or model is wrong | Any team → credit risk → audit checks the change → IT puts it in place |

### F. When departments want different things

| Conflict | What we do |
|---|---|
| Marketing wants speed; credit wants checks | Normal payments pass quickly; only unusual ones wait. Both see waiting time |
| Collections wants repayment; fraud team wants secrecy | The case is locked to the fraud team, and collections sees only "wait for instructions" |
| Finance wants low cost; audit wants more proof | Check large and unusual loans fully, and a small sample of the rest |
| Legal wants strong proof; operations cannot wait | Operations may hold a payment under the contract; the reason is recorded |

Details of days, reports and human stops are in `22_who_does_what.md`.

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
| Reading papers (Reader) | AI model, chosen later by test | Person confirms important fields |
| Helper | AI agent with read-only tools; document search inside PostgreSQL | Shows its source; drafts only; limited steps |
| Follow-up | PostgreSQL + Streamlit | No alert without an owner and date |
| Ranking (Model) | Rules first; own ML model later | Only the order of checking; section 3D |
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
7. AI reading, then the helper, then our own model compared with the rules.

### Changes to make after testing the causes (step 2)
1. A promise with **no date** gives its own warning. It must never pass quietly.
2. The check before payment uses the quote and the seller, because the bill usually comes later.
3. Some visits are chosen at random.
4. Officer workload and loan size are not warning signs. Our data does not support them.

The AI part has its own file: `25_ai_model_choice.md`. Cloud, database and sign-in: `26_cloud_database_and_sign_in.md`.

## 9. Not solved
- Cash and hidden accounts at other banks.
- Borrower, seller and checker all lying together.
- Staff targets and fear: management must act.
- Running cost: a first estimate is in file 26. Staff, security and building are not in it.
- Security, law and real bank connections: not checked by experts.
