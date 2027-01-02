# Test loans with known answers

Invented on 26 December 2026. No real person, business or bank. The bank looks at everything on **30 November 2026**.

| Folder | Loans | Use |
|---|---|---|
| `open/` | 120 (80 term, 40 daily) | Learn, build and correct mistakes |
| `locked_do_not_open/` | 80 (54 term, 26 daily) | One final test. A few stories exist only here |

In each folder, `data` is what the bank sees and `answers` is the truth. **No tool may read `answers`.**

## Two different answers
1. **What a careful person can say from the papers:** explained, waiting, not explained, cannot see. For term loans, every payment has these amounts.
2. **What really happened:** honest, honest failure or misuse.

They are not the same. Some honest people look strange, and one misuse in the open set has perfect papers.

## Answer rules, version 1
| Mark | Rule |
|---|---|
| Explained | Bill, **and** a visit that saw it working, or a delivery note and photo with the same serial number |
| Waiting | Not more than 30 days late, or a small mismatch, or an accepted delay. A closed box waits only until 30 days after the date |
| No date | The machine is expected 120 days after approval |
| Not explained | More than 30 days late with no good proof; not in the promise and not accepted; missing pieces; a serial number already seen in another loan |
| Cannot see | Cash |
| Price | Above the usual high price + 10%, the extra part is not explained, unless the bank accepted a reason |

| Action | Rule |
|---|---|
| Ask | Money not explained, a strong sign, or repayment more than 60 days late |
| Look | Cash, a mismatch or an old accepted delay |
| None | Nothing unusual, or not due yet |

Daily loans have no payment marks, because loan and sales money are mixed. They are judged by pattern: money going in circles, personal spending, cash, falling sales, stock that does not fit.

## Limits: read before trusting a score
- **It is too clean.** Our checker reaches 100% because it was written from the same rules. That proves the answers are consistent. It does not prove that a tool will work at a bank.
- **Too much misuse on purpose:** about 1 in 4. In a real bank it should be much rarer, so real false alarms per true case will be higher.
- **The same maker wrote the stories and will help build the tool.** Someone else should add their own cases later.
- The locked set has only 22 misuse loans, so one loan changes the score by about 5 points.

## Part two: follow-up
What people did after the questions were asked, from December 2026 to February 2027: [follow_up](follow_up/README.md).

## As a bank delivery
`python test_loans/make_delivery.py <new folder>` packs the open loans as 12 files and a control note, for `app/load.py`. The answers are never packed.

## Commands
`python make_test_loans.py open open` makes the same open set again.
`python check_test_loans.py open` checks it.
`python check_test_loans.py locked_do_not_open quiet` checks the locked set without showing answers.

Do not make the locked set again after building starts.

## In this repository
Only the `open` loans are here. The locked loans and their answers are kept privately, so the final test stays fair.
