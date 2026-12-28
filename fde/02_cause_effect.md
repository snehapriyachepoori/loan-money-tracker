# FDE step 2: Why does it happen?

28 December 2026. Built from `docs/02_cause_effect.md` (18 causes, costs and "must do" list) and 20 new queries, Q25 to Q44.
Run them: `python fde/run_queries.py`. Results: `02_evidence_results.md`. "Today" in the data is 30 November 2026.

## 1. The answer in one minute
In the practice data, **21 of 80 term loans** have a sign that a person should ask about.

The strongest finding is not "people cheat". It is this: **the bank often cannot notice, and when it could notice, no one is shown to have acted.**

- **7 machines worth Rs 30.8 lakh are invisible:** no date, no proof and no message. A "late" check can never find them (Q27). Five of them are in loans less than 110 days old and may simply not be due. **Without a date, we cannot tell.**
- **9 machines worth Rs 47.5 lakh are visibly late**, by 45 to 264 days, and no message or action is recorded (Q28).
- **All 3 shortages were found only by a visit.** The seller's delivery note said everything had arrived (Q37).

## 2. How sure can we be?

| Mark | Meaning |
|---|---|
| **Proved here** | Every example can be checked in our practice data |
| **Likely** | Some support, or a real published voice, but not proved |
| **Guess** | No data. We must ask |
| **Not supported** | We looked, and the data does not show it |

**Two warnings**
1. We made this data ourselves. "Proved here" shows that the reasoning works. **It does not prove what happens in a real bank.**
2. Groups are small. A difference between small groups can be only luck.

A **sign** means "ask". It never means "cheating".

## 3. The signs, and when they could be noticed (Q25)

| Sign | Loans | Earliest time to notice |
|---|---|---|
| Late, no proof, no accepted reason | 9 | When the date passes |
| Paid to someone outside the promise | 4 | **Before payment** |
| Same serial number in two loans | 4 | When papers arrive, by comparing loans |
| Price far above usual, no reason | 3 | **Before payment**, if a quote comes first |
| Fewer things seen than billed | 3 | Only by a visit |
| **Loans with any sign** (some have two) | **21 of 80** | |

## 4. Every cause, tested

| ID | Cause | What the data says | Against it, or its limit | Mark |
|---|---|---|---|---|
| C1 | Promise is vague | 32 machines have no date; 10 of them have no proof, and **none** can be called late (Q26, Q27) | Vague promises did **not** show more signs. They hide them | **Proved here** |
| C2 | Nobody owns the follow-up | 9 late machines, no message (Q28); no place to record an owner (Q44) | Someone may have acted without recording it | Likely |
| C3 | Records are kept apart | We needed 5 tables to explain one loan (Q20) | Not a measured harm | Likely |
| C4 | Seller and price not checked before payment | 4 wrong receivers and 3 high prices could be seen early (Q25). Linked sellers: 2 of 7 machines with a sign; older sellers: 13 of 231 (Q29) | Only 7 linked machines. May be luck | Proved here for receiver and price; **likely** for links |
| C5 | Nobody looks for what did **not** happen | The 9 late machines, 45 to 264 days (Q28) | Some reasons may be missing from our data | **Proved here** |
| C6 | No easy way to say "my plan changed" | A message moved 6 machines, Rs 36.4 lakh, from "ask" to "waiting" (Q31) | We do not know why the other 9 sent none | Likely |
| C7 | Staff fear giving bad news | No data (Q44) | Real unions' letter only | Guess |
| C8 | Loans are looked at one by one | 7 serial numbers are in two loans (Q32) | 45 accounts are used by several loans; that is **normal** for a seller | **Proved here** for serial numbers |
| C9 | Cash cannot be seen | 37 of 40 daily loans use cash; 3 use more than 30% (Q33) | Cash is normal in many trades | **Proved here** that we cannot see it; harm not proved |
| C10 | Loan and sales money mix | All 40 daily loans; money out is 2.9 times the loan (Q34) | Normal for this kind of loan | **Proved here** that it mixes; harm not proved |
| C11 | Names do not match | Name-only matching would miss 43 of 347 payments, 12% (Q35) | Matching by account solves these 43 | **Proved here** |
| C12 | Past cases are not sorted | No final results in the data (Q44) | | Guess |
| C13 | Speed and workload | Officers with 3 or more loans: 24% with a sign; others: 28% (Q36) | **Not what we expected.** But our sample shows only a few loans of each officer, not their real workload. Real unions do say it | **Not supported** by workload here |
| C14 | Proof comes from people who gain | In all 3 shortages the seller's note matched the bill. All 4 repeated serial numbers were on unvisited machines (Q37, Q38) | Only 7 cases | **Proved here**, few cases |
| C15 | Borrower not asked directly | 1 borrower did not know the loan (Q14). Never contacted: 7 of 18 with a sign; knows the loan: 13 of 52 (Q39) | That difference can easily be luck | Likely |
| C16 | Loan does not fit the business | Bigger daily loans did not have more falling sales (Q40) | Only 4 bigger loans | **Not supported** here |
| C17 | Renewal hides trouble | Falling sales: 5 of 20 renewed, 1 of 20 not renewed (Q42) | Can still be luck. Falling sales may cause the renewal | Likely |
| C18 | Banks do not share warnings | No data (Q44) | A real study supports it in part | Guess |

**Payment before the bill:** 190 of 200 seller payments came before the first bill, by about 19 days on average (Q30). Paying in advance is often normal. But it means **checking the bill is too late**. The check must use the quote and the seller.

**Other explanations we checked:** no trade or loan size explains the signs. They are between 18% and 32% in every trade (Q43).

**Late repayment is a separate matter:** 3 of 15 loans with a sign were short, and 4 of 36 without one (Q41). So we keep "late" and "not explained" apart.

## 5. Asking "why?" until we can change it

**Chain A: the invisible machine (L2212, sewing machine, Rs 10.1 lakh)**
1. Why is it not explained after 259 days? No proof came.
2. Why did nobody notice? No date was written, so nothing became late.
3. Why was there no date? The promise was accepted without one. **We can change this (C1).**

**Chain B: the missing machines (L4328, Rs 1,23,000)**
1. Why were 6 machines not noticed earlier? The bill and delivery note both said 9.
2. Why did the papers agree? The same seller wrote both.
3. Why did nobody else count? A person outside counted only on 28 September. **We can change this (C14).**
4. Why was nothing recorded after that? There is no owner or date to record. **We can change this (C2).**

## 6. What matters most

| Order | Cause | Why first | What any solution must do | Responsible |
|---|---|---|---|---|
| 1 | C1 No date or seller | Makes everything after it blind | Refuse to say "complete" when a date or seller is missing | Loan manager; rules check |
| 2 | C5, C2 No one notices or acts | Largest money: Rs 47.5 lakh | One owner, one date, and it moves higher | Rules, then a person |
| 3 | C4 No check before payment | Cheapest moment to stop a loss | Check receiver, price and links before money leaves | Rules, then operations |
| 4 | C14 Proof from people who gain | Papers can agree and still be wrong | Someone outside counts, by size and by random choice | A person |
| 5 | C8 One loan at a time | Invisible inside one loan | Compare serial numbers across loans | Rules |
| 6 | C11 Names differ | Causes false alarms | Match by account first; never join by name only | Rules |
| 7 | C6 No way to explain | Protects honest people | Borrower can give a reason; it is always shown | A person |

The full list of 20 "must do" points, the costs and 13 ways a solution can fail are in `docs/02_cause_effect.md`.

## 7. What this changes in our design
1. **"No date" becomes its own warning.** Before, it could pass quietly.
2. **The check before payment uses the quote and the seller**, not only the bill.
3. **Visits need a random part.** Seller papers can agree with each other and still be wrong.
4. Officer workload and loan size are **not** used as warning signs. Our data does not support them.
5. Many loans paying one seller is normal. It is **not** an alarm alone.

## 8. Our guesses about the bank
A real bank must confirm these. Until then, we design with them.

| No. | We assume | If it is wrong |
|---|---|---|
| B1 | The loan manager owns follow-up | The owner in every alert changes |
| B2 | The loan contract allows visits and photos | We lose our best proof |
| B3 | We get a copy of the data every night | "Daily" status becomes older |
| B4 | Operations can hold a payment for a missing check | The check before payment only gives advice |
| B5 | More than 30 days late is worth a question | Too many or too few alerts |
| B6 | More than 10% above the usual price is worth a question | Must be set for each trade |
| B7 | One manager has about 70 borrowers | Alert limits change |
| B8 | Each borrower sends about one paper a month | AI cost changes |

## 9. Step 2 checklist
| Check | Result |
|---|---|
| Every cause has a query or an honest "no data" | Yes, 18 of 18 |
| We looked for facts against each cause | Yes |
| Key numbers were worked out again without SQL | Yes, all matched |
| No tool or product chosen here | Yes |
| Confirmed by a real bank | **No** |

**Decision:** step 2 is done for a practice project. Next is step 3, the final architecture.
