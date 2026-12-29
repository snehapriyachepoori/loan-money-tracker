# Practice story, part two: what people did

Invented on 29 December 2026. It continues the 120 open loans from **1 December 2026 to 28 February 2027**. The old loan files are not changed.

`data` is what the bank sees. `answers` is what should happen. **No tool may read `answers`.** The money rules must not read this folder at all, because a decision gives the true story away.

| File in `data` | Rows | What it is |
|---|---|---|
| `staff` | 62 | 52 loan managers and 10 others; one manager leaves on 9 December |
| `questions` | 45 | One question for a loan, with owner, amount and due date |
| `actions` | 164 | Who did what, and when. **3 of them are wrong and must be refused** |
| `new_messages`, `new_payments`, `new_proofs` | 40, 9, 13 | Replies, money that came back, new visits |
| `repayments` | 1,268 | Every coming repayment until the loan is paid |
| `balances` | 1,037 | Money in the borrower's account, every Monday. Some days are missing on purpose |
| `private_cases` | 5 | Secret. For 4 of these loans no question is asked at all |
| `manager_changes` | 1 | The loan of the manager who left gets a new manager |

| File in `answers` | Rows | What it is |
|---|---|---|
| `clock_moves` | 21 | Questions that the nightly program must move by itself |
| `end_states` | 45 | How each question stands on 28 February |
| `refused_actions` | 3 | The wrong actions |
| `repayment_warnings` | 73 | Was there enough money in the week before the repayment? |

**The clock rule (our proposal):** 21 days to finish a question. Then credit risk takes over and has 9 days more, so day 30 is overdue. If a new promised date passes with no paper, the manager gets 7 days to ask again.

**Hard cases on purpose:** a reply on the last day; a forgotten question; a promise broken twice; a question opened again; a manager who leaves; one person closing alone; a borrower with little money who still pays; a borrower with enough money who does not; a letter that gives orders to the computer; a message in Telugu and English.

## Limits
- We wrote the story **and** the answers. This proves that the data fits together. It does not prove that a tool will work in a bank.
- Everybody works neatly. Real people write unclear notes and forget to record calls.
- All first questions start on one day. A real bank must start in small groups.
- Repayments are simple: equal parts, no interest shown. Daily loans have no balance here.
- Hiding the true story in decisions is not possible. So these files cannot be used to test finding problems.

## Commands
`python test_loans/make_follow_up.py` makes the same files again.
`python test_loans/check_follow_up.py` works out every answer again from `data`.
`python checks/check_follow_up_data.py` plays the three months in a test database.
