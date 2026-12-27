# How our tool improves the bank: stages, gaps, comparison and teams

Version 1, 27 December 2026. Nothing is built yet. Meridian Bank and its numbers are invented.
Labels: [R] page read, [S] search summary only, [J] our judgement, [P] practice number.

## 1. Main result

1. **Banks already must have a warning system.** We should not sell "another alarm". We should add what it often lacks: **which promised item is not explained, and what was done about it.** [J]
2. **Our biggest missing part is follow-up:** who asks, by when, what the reason was, and what happened in the end.
3. **We do not have past customer records yet.** Without finished loans and checked reasons, there is nothing for ML to learn from.

## 2. Every stage: today, our change, tool, benefit

"Today" describes our practice bank. Benefits are hoped for, not proven.

| Stage | Today | What we add | Tool | Possible benefit | How we measure it |
|---|---|---|---|---|---|
| 1. Agree | Letter is vague | Clear list: item, amount, seller, date, proof | PostgreSQL, simple form | Fewer arguments later | Share of items with a date and a seller |
| 2. Check before paying | Seller and price get little checking | Price, seller age, shared phone or account; borrower confirms | Python rules; person calls | Problem found while money is still in the bank | Problems found before payment |
| 3. Pay | Often all at once | Pay the next part after the last one is explained | Rule shows "ready" or "not yet"; person releases | Less money at risk | Days of delay for honest people |
| 4. Collect proof | Files in many places | One place for bills, photos and visits | PostgreSQL; AI reads, person confirms | Less searching | Share of payments with proof |
| 5. Compare | Rare and by hand | Expected minus actual: items, dates, sales, repayments | Python fixed rules | Same check for every loan | Wrong sums: must be 0 |
| 6. Warn | Late, many separate signs | One alert for each borrower, with a possible honest reason | Python, daily job | Earlier and fewer alerts | Days from missed date to a person seeing it |
| 7. Choose who comes first | Manager's feeling | Rules first; ML may rank later | Python; later a small ML model | Time goes to the right loans | Real problems found in the first 20 checked |
| 8. Follow up | Calls are not written down | Owner, date, call, visit, **reason for delay**, next step | Follow-up list in PostgreSQL + Streamlit | Nothing is forgotten | Follow-ups done on time |
| 9. Decide and help | Late, reasons unclear | Person chooses: fine, help, wait or investigate | Screen + history table | Honest businesses get help sooner | Appeals and changed decisions |
| 10. Learn | Lessons stay with staff | Final result is checked and stored | PostgreSQL; later ML | Rules improve | Results on newer, unseen loans |

## 2A. Different industries need different settings

**One main engine for everyone, plus one small settings sheet for each industry.** The steps (promise, payment, proof, compare, ask) never change. What we expect, when, and which proof we accept do change. We should not build a separate tool for each industry.

This table is our own reasoning [J]. A person from each trade must check it.

| Industry | Money often buys | Best proof | Normal rhythm | Sign to ask about | Honest reason |
|---|---|---|---|---|---|
| **Small factory** (first) | Machines, material | Serial number, machine seen working, power use | Delivery, setup, then production | Machine paid for, but no production | Waiting for power or a permit |
| **Shop or trader** | Stock | Purchase bills, stock count, daily sales | Festival peaks | Stock keeps rising while sales fall | Stock bought early for a festival |
| **Restaurant** | Kitchen, rent, food | Equipment seen, food bills, many small sales | Weekends and holidays | A few large round sales | Catering order |
| **Transport** | Vehicle, repairs, fuel | Registration, insurance, trip records | Trips, repairs, slow season | Vehicle bought, no trips | Repair or waiting for a permit |
| **Building work** | Material, workers | Stage of work, dated photos, site visit | Stages; rain slows it | Money ahead of finished work | Rain, permission or a late client |
| **Services or IT** | Wages, computers, rent | Salary payments, contracts, customer bills | Monthly wages; customers pay later | No wages or contracts | New project not started |

**Each settings sheet holds:** usual items and prices, accepted proof, normal delivery time, slow and busy months, usual delay reasons, and which alerts to use.

**Rules for using it**
1. Compare a business first with **its own past**, then with similar businesses of the same trade, size and area.
2. A borrower may do two trades. Allow both, and let a person correct a wrong trade.
3. An industry is never a reason to suspect someone. It only changes what we expect.
4. If no sheet exists, use the general checks and say "limited check".
5. Record who changed a setting and why.

**What our practice data has today:** five trades, all small factories: food packing, furniture, garments, metal work and plastic parts. Even the daily loans are factories. So shops, restaurants, transport, building work and services are **not tested at all**.

**Order:** small factories first. Then shops, because they differ most from machine loans and suit daily loans. Farm loans stay outside this project, as the SOW says.

## 3. Major gaps

| No. | Gap | Why it is serious | What we do |
|---|---|---|---|
| **N1** | **No follow-up part** | An alert without action changes nothing | Add tables: alerts, actions, reasons, decisions |
| **N2** | **No link to the bank's own warning system** | RBI requires one, joined to the bank's main system | Send our result into it; do not replace it |
| **N3** | **No finished loan history** | Practice loans stop on one day. ML needs what was known then **and** what happened later | Make closed practice loans over time |
| **N4** | **"Late" and "misuse" are mixed in the word "problem"** | An honest business can be late. Misused money can still be repaid | Keep two separate results; never train one as the other |
| **N5** | **Past decisions may be wrong or unfair** | ML would copy them | Train only on checked results; test each trade and area; keep a random sample of unflagged loans for checking |
| **N6** | **No value and cost comparison** | A bank will not buy without it | See section 6 |
| **N7** | **No access rules for teams** | Private loan facts could be seen or used wrongly | See section 5 |
| **N8** | **No appeal path** | A wrong flag can hurt an honest person | Borrower sees the question, replies, and a second person reviews |
| **N9** | **No separate settings for each industry** | One rule for all would wrongly question seasonal businesses and miss others | Settings sheets, section 2A |

N1, N2, N3 and N9 come first.

### What the RBI rules mean for us [R]
Directions of 31 July 2026 for commercial banks:

| Rule, in our words | Our design |
|---|---|
| The warning system joins the bank's main or other working systems (para 17) | Read a copy; send results back in a simple file or connection |
| It uses numbers **and** other signs (para 19) | Payments and sales, plus visits and replies |
| Time to examine an alert should preferably be 30 days or less (para 14) | Every alert has an owner and a due date |
| The system must be validated (para 16) | Independent test, with results kept |
| Loan agreements must allow an audit after a red flag (para 28) | Check this at stage 1 |
| Before calling it fraud: detailed notice, at least 21 days to reply, and a reasoned decision (para 6) | Our tool never writes "fraud"; it keeps the evidence and the reply |

These do not cover small finance banks, payments banks or local area banks. A lawyer must confirm all of this.

## 4. What others already do

We read a small set of pages. This is not a full market study. Most results are the seller's own claims.

| Who | What it does | Good | Not described on the page we read | What we learn |
|---|---|---|---|---|
| **BCT rt360**, India [R, 2023] | Watches loan accounts for stress and possible money diversion | Near real time; says it serves many large Indian banks | Matching each promised item to a payment and proof. Savings are estimates | Do not compete as a general alarm |
| **Crediwatch**, India [R, 2020] | Watches companies using GST, courts, news and more; claims 190+ signs | Wide outside data | Use of the loan money; tested results | Later, buy or connect outside data |
| **Built**, US [R, 2026] | Building loans: inspect the work, then release the next part | **Closest to our idea** | General machine loans or daily shop loans. Work quality is not checked in a standard visit | Pay in steps is already normal in one industry |
| **Rabbet**, US [R] | Building loans: compares each request with the budget before payment | Clear item-by-item budget | Proof of where money went after payment | Compare with the promise **before** paying |
| **Outside monitoring agencies**, India [R, news 2025] | People follow very large loans, above Rs 250 crore at public banks | Human visits | Small businesses; measured results | Small loans need a cheaper way |
| **French bank study** [R in part, 2017] | Used account activity to predict failure within a year | ML scored 0.84, simple method 0.80, using all data (0.5 is guessing, 1 is perfect) | Misuse of money. The gap was small in some tests | Start with the simple method |
| **Tiger Analytics**, European bank [S, 2020] | ML compared with the bank's rules | Claims about twice as many failing loans caught | Misuse; false alarm numbers | Rules are a good start, not the end |

**Our possible place:** the Built and Rabbet idea, *promise, check, pay, prove*, for ordinary business loans in India, made cheap enough for smaller loans. Among the pages we read, none described exactly this. **We cannot say nobody does it.**

**Our weak side:** no real customers, no real data, no connections, no independent test. The others have years of a head start.

## 5. How each team is helped

| Team | Their problem | What they get | They must not get | Measure |
|---|---|---|---|---|
| **Loan managers** | About 70 borrowers each; many files | A short list for today, with the reason | A hidden score with no reason | Minutes per loan |
| **Credit risk** | Finds trouble late | Unexplained money by trade and branch | | Days to first warning |
| **Operations** | Pays without the full picture | "Ready" or "missing" before each payment | Power to change the promise alone | Payments sent back |
| **Collections** | Sees the problem last | Full story and earlier warning | Permission to accuse or shame | Loans helped before becoming seriously late |
| **Finance** | Losses are a surprise | Money at risk, expected repayments, cost of the tool | Personal details it does not need | Expected against real repayments |
| **Marketing** | Must grow; does not hear why loans fail | Group facts only: which loan types fit which trades | **Names or details of borrowers in trouble** | Good loans after one year, not only new loans |
| **Compliance and legal** | Needs dates and proof | History of alerts, replies and decisions | | Cases with complete records |
| **Internal audit** | Checks only samples | A list of skipped steps and changed records | Power to edit them | Missed controls found |
| **IT** | Another system to run | Read-only copy, manual fallback | | Failed daily loads |
| **Management** | Sees growth faster than risk | New loans **and** unexplained money together | A ranking used to blame one officer | Both numbers reviewed monthly |
| **Borrower** | Many repeated questions | One clear question, one place for proof, a way to reply | | Questions asked twice |

**Marketing rule:** information collected to watch a loan is not automatically free to use for selling. A lawyer must confirm what is allowed.

## 6. Is it worth the money? A simple first check [P]

Meridian's likely misuse loss is Rs 5.1 crore in the practice story.

| If the tool prevents | Loss avoided | For each of 6,400 borrowers |
|---|---|---|
| 5% | Rs 25.5 lakh | about Rs 400 |
| 10% | Rs 51 lakh | about Rs 800 |
| 20% | Rs 1.02 crore | about Rs 1,600 |

So if it prevents 10%, **all** yearly costs, including staff time, must stay below about Rs 800 for each borrower. These percentages are examples, not promises. Helping honest businesses early may add value, but we have not measured it.

## 7. How ML would use past records

1. Take finished loans, with permission.
2. For each month, use **only what the bank knew that month**. Otherwise the model sees the future and looks falsely good.
3. Learn one clear thing first: **will this loan become seriously late in the next six months?** Not "is this person cheating?"
4. Train on older loans and test on newer ones.
5. Compare rules, a simple model and a stronger model, with the same number of checks allowed.
6. Show the reasons. A person decides.
7. Keep it only if it helps. Once it scores people, model-control rules matter (file 15).

**The reason for a delay** is recorded by the manager: customer paid late, seller late, season, illness, breakdown, permission, wrong loan terms, money used elsewhere, or not known. ML can use checked reasons. It cannot discover the true reason alone.

## 8. What we will update

**Done in the documents on 28 December 2026: U1 to U5 and U10** (files 10, 12, 16, 17). The practice data and code are not changed yet.

| No. | Update | Where | When |
|---|---|---|---|
| U1 | Follow-up list, delay reasons, decisions and appeal | Solution (12), data list (17) | First |
| U2 | Place our tool **beside** the bank's warning system | SOW (16) | First |
| U3 | Due date and owner for every alert | Alerts (10), SOW (16) | First |
| U4 | Two separate results: "late" and "misuse" | Data list (17) | First |
| U5 | Team views and access rules | SOW (16) | First |
| U6 | Cost limit from section 6 | SOW, measure M9 | After the hand test |
| U7 | Closed practice loans with month-by-month history, in a **new** set | New test folder | Before ML |
| U8 | Practice letters and bills | New test folder | Before AI reading |
| U9 | ML comparison | Build | After the rules work |
| U10 | Industry settings sheet: small factories | Data list (17), solution (12) | First |
| U11 | Settings sheet and practice loans for shops | New sheet and new test folder | After factories work |

The locked test loans stay closed and unchanged.

## 9. Not known yet
- What banks already have inside, and whether they want this. Only real talks can show it.
- Real costs, and the share of loss that can be prevented.
- What the law and loan contract allow for each team.
- Whether another product already does the same. We read few pages.

## Sources
- [R] RBI fraud risk directions, 31 July 2026: https://www.rbi.org.in/SCRIPts/BS_ViewMasDirections.aspx?id=13641
- [R] BCT Digital, Business India, 2023: https://businessindia.co/amp/story/magazine/banking/bct-digital-and-the-art-of-risk-management
- [R] Crediwatch, Analytics India Magazine, 2020: https://analyticsindiamag.com/crediwatch-startup-india/
- [R] Built, draw inspections, 2026: https://getbuilt.com/blog/construction-lending-basics-draw-inspections/
- [R] Rabbet, budget monitoring: https://rabbet.com/lenders/solutions/budget-monitoring
- [R] Monitoring of large loans, Outlook Money, 2025: https://www.outlookmoney.com/banking/banks-tighten-oversight-on-big-ticket-loans-above-rs-250-crore
- [R in part] Account activity and credit risk, 2017: https://ar5iv.labs.arxiv.org/html/1707.00757
- [S] Tiger Analytics, 2020: https://www.tigeranalytics.com/perspectives/blog/credit-monitoring-for-smes-ml-driven-early-warning-solutions/
