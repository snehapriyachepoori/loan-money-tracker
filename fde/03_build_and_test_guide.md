# Build and test guide

For step 4. **Steps 1 to 6 are done: the first useful version, without a screen.** Do one step, see it pass, then go on.

## Is the laptop ready?
Checked on 28 December 2026.

| Need | Laptop | OK? |
|---|---|---|
| Windows 11, 64 bit | Yes, Home edition | Yes, with WSL 2 |
| Memory | 15.7 GB in all; 6.7 GB was free | **Tight.** Docker needs a limit |
| Free disk | 54 GB | Yes |
| Virtual machine part of Windows | Running | Yes |
| Python | 3.13 | Yes |
| WSL and Docker Desktop | Installed on 28 December 2026; `hello-world` answered | Yes |
| Port 5432 | Used by another PostgreSQL | We use 5433 |

[Docker's own page](https://docs.docker.com/desktop/setup/install/windows-install/) asks for 8 GB of memory and WSL 2.1.5 or newer.

**Memory plan:** Docker gets at most 3 GB. Ollama stays **outside** Docker. When AI is not needed, `gemma4` is not loaded.

## The folders we will make

```text
loan-money-tracker/
  app/
    database.py      opens the database as a weak user
    load.py          check and load the nightly file
    rules.py         money, dates, warnings. No AI here
    before_pay.py    check before payment
    follow_up.py     owner, date, state, moving higher
    ai_door.py       the only file that talks to the AI
    tools.py         4 read-only tools
    helper.py        the loop: ask, tool, answer, check
    search.py        finds policy lines
    screen.py        Streamlit pages
  db/schema.sql      tables, roles, locks
  tests/             one test file for each part
  Dockerfile         recipe for the app
  compose.yaml       starts app and database together
  .env.example       names of settings, no secrets
```

## The steps

| Step | We make | Why | It passes when |
|---|---|---|---|
| **1 (done)** | WSL and Docker Desktop | Runs all parts the same way | `docker run hello-world` answers |
| **2 (done)** | `compose.yaml` with PostgreSQL | A real database | It is healthy, and data stays after a restart: `checks/check_database.py`, 6 of 6 on 28 December 2026 |
| **3 (done)** | `db/schema.sql` | Database refuses wrong data | T2, T9, T21, T28, and the database part of T4, T7, T8, T10, T11: `checks/check_tables.py`, 64 of 64 on 29 December 2026 |
| **4 (done)** | `test_loans/follow_up`: owner, due date, action, decision, balance | Follow-up needs it | Checker finds 0 errors; locked loans stay locked: `test_loans/check_follow_up.py`, and `checks/check_follow_up_data.py`, 8 of 8 on 29 December 2026 |
| **5 (done)** | `app/load.py` | Bad files must not enter | T18, T24 and the loading part of T6: `checks/check_load.py`, 56 of 56 on 29 December 2026 |
| **6 (done)** | `app/rules.py` | Heart of the tool | T1, T3, T5, T6, T7, T27, T31 (rules part); L4328 gives Rs 1,23,000: `checks/check_rules.py`, 76 of 76 on 2 January 2027 |
| **7** | Hand test on a few loans | Fair targets | Targets are written before we see the tool's score |
| **8** | `before_pay.py`, `follow_up.py` | Stop loss early; someone acts | T10, T11, T12, T29, T30 |
| **9** | `screen.py` with test users | People can use it | T4, T8, T20, T23 |
| **10** | `search.py`, `ai_door.py`, `tools.py`, `helper.py` | AI helps | T13, T14, T15, T31 |
| **11** | App in Docker | One command starts it | Works after deleting and starting again |

Tests that are not in this table come later: T16, T17 and T19 in FDE step 5, and T22, T25 and T26 only if we use the cloud.

**First useful version = steps 1 to 6.** It has no AI, and it already finds the Rs 1,23,000.

## Rules while building
1. Write the test first. See it **fail**, then make it pass.
2. Rules never call the AI.
3. No tool reads the `answers` folder.
4. Passwords only in `.env`. Never in GitHub.
5. Each step is one commit, one study page and one line in the change record.
6. Locked loans are used **once**, at the end of step 5 of the FDE plan.

## If something fails

| Problem | Try first |
|---|---|
| Docker does not start | Restart Windows; run `wsl --status` |
| Laptop is very slow | Stop the AI model: `ollama stop gemma4` |
| Port is busy | Another PostgreSQL is running; change the port in `.env` |
| App cannot find the database | Inside Docker the name is `db`, not `localhost` |
| App cannot find Ollama | Inside Docker the name is `host.docker.internal` |
