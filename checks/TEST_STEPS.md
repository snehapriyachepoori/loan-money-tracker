# How we test, and where everything is kept

All loans, people and banks here are invented.

## Steps, the same for every part we build
1. Write what must happen **before** looking at the result. The list is in [docs/24](../docs/24_ready_for_architecture.md) (T1 to T31).
2. Make a new, empty test database (`loans_test_...`). Our practice database `loans` is not changed.
3. Put in the test data, run the program, compare with what must happen.
4. Break the program on purpose, one line at a time. At least one test must fail each time.
5. Correct the real mistake. Then run **all** tests again, not only the one that failed.
6. Save the full results.

## Test data
| Data | Where | Used for |
|---|---|---|
| 120 invented loans | [test_loans/open/data](../test_loans/open/data) | All big tests |
| Known answers | [test_loans/open/answers](../test_loans/open/answers) | Only for comparing. The tool may not read them |
| Three months of follow-up | [test_loans/follow_up](../test_loans/follow_up) | People, dates, decisions |
| 54 small loans made by hand | Part 1 of [check_rules.py](check_rules.py) | Hard cases, such as day 30 and day 31 |
| Broken bank files | Made inside [check_load.py](check_load.py) | Files that must be refused |
| 80 locked loans | Not in this repo | One fair exam at the end |

The same data can be made again with the programs in `test_loans/`.

## Commands
Start the database first: `docker compose up -d --wait`

| Command | What it tests |
|---|---|
| `python checks/save_results.py` | **Everything below, and keeps the results** in `checks/test_results/<day>/` |
| `python checks/check_tables.py` | The database refuses mistakes |
| `python checks/check_load.py` | Only whole, correct bank files come in |
| `python checks/check_rules.py` | The money rules |
| `python checks/check_follow_up_data.py` | Three invented months of work |
| `python checks/break_on_purpose.py rules` or `load` | Do the tests notice a broken program? |
| `python checks/check_database.py` | Data stays after a restart. Run it alone: it restarts the database |
| `python checks/run_all.py` | Queries, practice data, links, nothing private |

## First score of the money rules
[first_score_of_the_rules.txt](test_results/2027-01-02/first_score_of_the_rules.txt) is the result **before** we corrected anything. It is the more honest score. `truth` there is part of our invented story, not about a real person.
