# Data list: what we need, field by field

Version 2, 28 December 2026. SOW deliverable D2. Owners, update times and permissions are **proposals** for our practice bank. A real bank and a lawyer must confirm them.

**May we use it?** Bank = the bank's own data, still needs approval. Consent = the borrower must agree. Public = public register. Care = private or sensitive, use as little as possible.

| Table | Field | What it means | Owner | Updated | May we use it? | Common trap |
|---|---|---|---|---|---|---|
| borrowers | business_name, owner_name | Who borrowed | Branch | When changed | Bank, Care | Spelled differently elsewhere |
| borrowers | trade | Kind of business | Credit | Once | Bank | Wrong or too general |
| borrowers | started_on | Age of the business | Credit | Once | Public | Register date is not the real start |
| borrowers | address, phone | Used to find links to sellers | Branch | When changed | Care | A shared building is not proof of a link |
| loans | loan_id, borrower_id | Joins everything | Loan system | Once | Bank | Names must never be used to join |
| loans | loan_type | Term or daily | Loan system | Once | Bank | The two need different checks |
| loans | approved_amount, approved_on | The limit and the date | Credit | Once | Bank | Approved is not the same as paid |
| loans | branch, officer_id | Who handled it | Branch | Once | Care | Never blame one officer from numbers alone |
| loans | times_renewed | Old loan made new | Credit | At renewal | Bank | Renewal can hide trouble |
| promises | item, quantity | What will be bought | Credit | At approval | Bank | Free text; quantity often missing |
| promises | agreed_amount | Money for this item | Credit | At approval | Bank | Must add up to the loan |
| promises | seller_name | Who will be paid | Credit | At approval | Bank | **Empty in about 12% of test rows** |
| promises | expected_by | When it should arrive | Credit | At approval | Bank | **Empty in about 11%.** Then we use approval + 120 days |
| sellers | owner_name, address, phone | Who is behind the seller | Operations | At first payment | Public, Care | Register may be old |
| sellers | started_on | Age of the seller | Operations | At first payment | Public | A new seller can be honest |
| sellers | account_no | Best way to know the seller | Operations | At first payment | Bank, Care | One seller may have many accounts |
| payments | paid_on, direction, amount | Money out and in | Core system | Nightly | Bank | Refunds must be taken off |
| payments | party_name | Who was paid | Core system | Nightly | Bank, Care | Short forms and capitals |
| payments | party_account | Their account | Core system | Nightly | Care | **Empty in about 33%** (cash, wages, some others) |
| payments | bank_note | Text on the payment | Core system | Nightly | Bank | Written by people; can mislead |
| proofs | kind | Bill, delivery note, photo, visit | Loan manager | When received | Bank | Bill = asked for money, not delivered |
| proofs | given_by | Who gave the proof | Loan manager | When received | Bank | Proof from someone who gains is weaker |
| proofs | item, quantity | What the proof shows | Loan manager | When received | Bank | Count seen can be less than the bill |
| proofs | serial_numbers | Number on the machine | Visitor or seller | When received | Bank | Typing mistakes; same number in two loans |
| proofs | what_was_seen | Working, closed box, not there | Visitor | At the visit | Bank | A box is not a machine |
| messages | text, bank_accepted | Plan changes, delays | Loan manager | When sent | Bank, Care | Calls are never written down |
| confirmations | result | Does the borrower know the loan? | Outside the branch | After approval | Bank | "No answer" is not a bad sign alone |
| repayments | amount_due, amount_paid | Paid on time? | Collections | Nightly | Bank | Paid by a new loan looks healthy |
| monthly_figures | sales_this_year, sales_last_year | Finds seasons and falls | Credit | Monthly | Consent | Sales can be invented |
| monthly_figures | stock_reported | Goods they say they have | Borrower | Monthly | Bank | Nobody counts it |
| usual_prices | low_price, high_price | Normal price of an item | Procurement or outside | Yearly | Public | Size and brand change the price |

## Still missing
- Loans at other banks (needs consent) and company ownership links
- The approval letter as real text. Our test gives a clean table; a real bank gives a letter
- What the loan contract allows us to check (lawyer)

## Data we were missing (added 28 December 2026)
"Now" means needed for version 1. Since 29 December 2026, alerts, actions, decisions, account balance and future repayments are in `test_loans/follow_up`. The reason for delay is there only as text. The rest is still missing.

| Data | Fields | Why it matters | Owner | May we use it? | When |
|---|---|---|---|---|---|
| **Alerts** | reason, amount, owner, due date, status | Without it, nobody follows up | Credit risk | Bank | **Now** |
| **Actions** | who, date, call or visit, reply, next date | Shows what was really done | Loan manager | Bank, Care | **Now** |
| **Reason for delay** | customer late, seller late, season, illness, breakdown, permission, loan terms, used elsewhere, not known; checked or only claimed | Separates bad luck from misuse; later teaches ML | Loan manager | Care | **Now** |
| **Decision and appeal** | decision, reason, person, borrower's reply, second review | Fair treatment and proof | Credit risk | Care | **Now** |
| **Account balance** | date, balance | Alert A5 (cash is less than the next repayment) cannot work without it | Core system | Bank, Care | **Now** |
| **Future repayments** | next due dates and amounts | Also needed for A5 | Loan system | Bank | **Now** |
| **Industry settings** | accepted proof, normal delivery time, busy and slow months | Same rule does not fit every trade | Credit risk | Bank | **Now: factories only** |
| **User roles and change history** | who may see, who changed what and when | Privacy and audit | IT | Bank | **Now** |
| **Loan conditions** | allowed checks, visits, audit, changes | We may check only what is agreed | Legal | Bank | Before real data |
| **Consent** | for what, from when, until when | A loan can last longer than a consent | Compliance | Consent | Before real data |
| **Security for the loan** | item, value, date valued, who valued it, other lender's claim | Finance needs to know what can be recovered | Credit risk | Bank, public register | Next |
| **Guarantor** | who promised to repay, for how much | Another way the loan may be repaid | Credit risk | Care | Next |
| **Linked borrowers** | same owner, address, account or group | Several small loans can be one large risk | Credit risk | Public, Care | Next |
| **Loan source** | branch, campaign or agent | Shows where good and weak loans come from | Marketing | Bank | Next |
| **Final result** | repaid, changed plan, written off, money recovered | Needed for learning and Finance | Collections, Finance | Bank | Before ML |
| **Month-by-month history** | what the bank knew in each month | Stops ML from seeing the future | IT | Bank | Before ML |
| **Staff minutes and tool cost** | time for each check, yearly cost | Needed to prove value | Operations, Finance | Bank | At the hand test |
