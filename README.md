# Loan Money Tracker

**Which business loan money is not explained yet, and what should a person do next?**

A practice project that follows business loan money after approval. It compares what was **promised**, **paid** and **proved**.

> **Please read first:** Meridian Bank, its people and all loan data are invented. No real customer data is used. No bank, lawyer or independent tester has checked this work. It is built with help from AI (Claude).

## Status
| Step | Status |
|---|---|
| Problem | Done for practice; not confirmed by a real bank |
| Causes | [Done for practice](fde/02_cause_effect.md); 18 causes tested on invented data |
| AI model | [First test and cost](docs/25_ai_model_choice.md); [slides](slides/AI_model_choice.pptx) |
| Cloud and sign-in | [AWS design and cost](docs/26_cloud_database_and_sign_in.md); nothing is running in the cloud |
| Architecture | [Done for practice](fde/03_architecture.md), with [all decisions](fde/03_decision_register.md) and a [build and test guide](fde/03_build_and_test_guide.md); not confirmed by a real bank |
| Tests | [How we test, and the test data](checks/TEST_STEPS.md); [full results of each day](checks/test_results/) |
| Practice loans | 120 open loans with known answers, and [three months of follow-up](test_loans/follow_up/README.md) |
| Database | Runs in Docker: [21 tables](db/) that refuse mistakes |
| Loading bank files | [Works on practice data](app/load.py): a delivery goes in whole, or not at all |
| Money rules | [Work on practice data](app/rules.py): explained, not explained, waiting, cannot see |
| Screen, follow-up list, AI helper | **Not built yet** |
| Independent test | Not done |

## The idea
Promise → Check → Pay → Prove → Compare → Ask → Decide → Learn

- Fixed rules do the counting.
- AI may read papers and help find information.
- **A person makes every decision.** The tool never says "fraud".

## How good are the rules?
On the 120 open practice loans, compared with the known answers:

| | First try | After we looked at the differences |
|---|---|---|
| Term loans right to the rupee | 76 of 80 | 79 of 80 |
| Right action (ask, look, none) | 106 of 120 | 119 of 120 |

**The second score is not a fair test**, because we had seen the answers. We also wrote both the loans and the answers. The fair test is a locked set of 80 loans, used once at the end.

The rules ask about 29 of 31 misuse loans, and also about 4 of 78 honest ones. Two misuse loans were not noticed.

## Example (invented loan)
A bill shows 9 weighing machines for Rs 1,84,500. A visit finds 3. So Rs 61,500 is explained and Rs 1,23,000 is not explained yet.

## What is here
| Folder | What it holds |
|---|---|
| `fde/` | The project step by step: status, problem definition, data queries and results |
| `docs/` | Problems, causes, solution, agreement, data list and architecture |
| `test_loans/` | Practice loans, the program that makes them and the checker |
| `experiments/` | Small early tests, with their limits written down |
| `db/` | The database tables, their rules and the program that makes them |
| `checks/` | One program that runs every check, and its results |
| `slides/` | Presentation on choosing the AI model |
| `.vscode/` | One-click tasks for VS Code |

Good places to start: [the problem](fde/01_problem_definition.md), [problems and solutions](docs/14_problems_and_solutions.md), [solution](docs/12_solution_before_tools.md), [architecture](fde/03_architecture.md).

Some documents mention files by number (such as file 13) that are background notes and are not in this repository.

## Try it
Needs Python 3; nothing else to install.

```
python checks/run_all.py
python fde/run_queries.py
cd test_loans
python check_test_loans.py open
cd ..
python experiments/circle_rule_first_try.py
python experiments/score_circle_rule.py
```

The circle score is **not a fair test**: its limits were chosen after seeing how the practice circles were made.

### The database (optional)
Needs Docker. Copy `.env.example` to `.env` and write your own practice password in it. Then:

```
docker compose up -d --wait
pip install -r requirements.txt
python db/setup.py
python db/add_practice_staff.py
python test_loans/make_delivery.py incoming/2026-11-30
python app/load.py incoming/2026-11-30
python app/rules.py
python app/rules.py L4328
python checks/check_database.py
python checks/check_tables.py
python checks/check_follow_up_data.py
python checks/check_load.py
python checks/check_rules.py
docker compose stop
```
