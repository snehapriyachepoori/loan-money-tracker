# What would a senior bank reviewer say is missing?

Version 1, 26 December 2026. This is our own review, written from the view of a large bank and a central bank. No real reviewer has seen it. [R] = page read, [J] = our judgement.

## 1. Gaps, most important first

| No. | Gap | Why it matters | What we do | Status |
|---|---|---|---|---|
| G1 | **No written success measures for the loan project.** File 01 is about the old payment scam topic | Nobody can say if the tool works | Measures are now in the SOW (file 16) | Drafted |
| G2 | **No data with known answers** | An algorithm cannot be tested without them | Make practice loans where we secretly know the truth. Keep some locked away for the final test | Made: 120 open, 80 locked |
| G3 | **27 problems, no first choice** | A first version that tries all will fail | The SOW chooses the core: 1, 3, 4, 5, 14, 21 | Drafted |
| G4 | **No cost of a mistake** | A missed misuse and a blamed honest person both cost something | Always show both numbers together | Drafted in SOW |
| G5 | **No business case** | A bank asks: what do we save, and what do we pay? | Compare saved loss with running cost and staff time | To do |
| G6 | **Data is not described field by field** | Real bank data is late, empty or wrong | Make a list: field, owner, how often it changes, how often it is empty, may we use it? | Drafted (file 17); a bank must confirm |
| G7 | **Law and consent are not checked** | We may not be allowed to use some data | A lawyer checks contract, privacy and data from other banks | Needs a lawyer |
| G8 | **No independent checker** | The builder should not mark their own work | Name a second person or team to test it | In SOW |
| G9 | **No plan for daily use** | A good tool that staff ignore has failed | Test inside the loan manager's normal day | To do |
| G10 | **No plan for failure** | Systems stop; results get worse over time | Manual way of working, switch-off, regular checks | At architecture |
| G11 | **No own interviews** | Published voices answered other people's questions | Talk to one loan officer and one small business owner when possible | Open |

## 2. What the central bank adds

RBI published guidance on models on **3 December 2026**. It is guidance, not a direct rule, and the page gives no start date. [R]

| What RBI says, in our words | What it means for us |
|---|---|
| Fixed rules with no statistics or prediction are not a "model", but important ones still need control (para 7) | Comparing and watching dates can stay simple |
| A score or an AI result is a model, even if the method is simple (para 7) | The moment we score a borrower, the work grows |
| A model needs an independent check, normally before use (paras 28 to 32) | G8 is not optional for that part |
| Every model must be on a list with an owner, purpose and risk level (paras 17 to 22) | Keep a small list from day one |
| An outside supplier must give enough documents, and allow audits and a safe exit (paras 43 to 47) | This belongs in our SOW if we sell to banks |
| AI needs limits on made-up answers, checks for unfairness, human control and a way to switch it off (paras 48 to 59) | A person confirms what AI reads from bills |

In the United States, the Federal Reserve replaced its 2011 model guidance on 17 April 2026 (SR 26-2). We read only the cover letter, not the full guidance. [R in part]

## 3. "The algorithm must be perfect"

No honest expert promises this for judgement work. Split the work in two:

| Kind of work | Goal |
|---|---|
| **Exact work:** sums, dates, matching a payment to a promise, saving every step | **Zero known errors.** One wrong sum means it is not ready |
| **Judgement work:** is this price strange? is this pattern normal? | **Measured errors.** Show how many it misses and how many honest people it flags. A person decides |

## 4. What comes next

1. Agree the SOW: goal, limits and how we will judge success.
2. Describe the data, field by field.
3. Make practice loans with known answers, and lock some away.
4. Do the work by hand on some loans. This is the score any tool must beat.
5. Choose the simplest tool for each job.
6. Draw the architecture.
7. Build one thin working path: promise, payment, proof, result.
8. Test it, then let it watch silently while people work as usual.
9. Use it for real only after an independent check.

## Sources
- RBI, Guidance on Regulatory Principles for Model Risk Management, 2026: https://rbi.org.in/scripts/Bs_viewcontent.aspx?Id=5240
- Federal Reserve, SR 26-2, 2026: https://www.federalreserve.gov/supervisionreg/srletters/sr2602.htm
