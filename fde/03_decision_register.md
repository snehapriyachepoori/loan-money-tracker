# All decisions in one list

28 December 2026. For each: what we chose, what we refused, why, and when to think again.

## What and how

| No. | We chose | We refused | Why | Think again if |
|---|---|---|---|---|
| D8 | Business loan money after approval | Payment scams | Banks lose their own money mostly through loans; narrow enough to finish | A bank has a bigger problem |
| D9 | "Which money is not explained?" | "Who is cheating?" | Fair, and can be proved | Never |
| D10 | Separate tool beside the bank's systems | Changing the main system | Safe, quick, fits other banks | The bank demands it inside |
| D11 | Nightly copy | Live data | Enough for daily work. The check before payment is asked at that moment | Losses happen within hours |
| D12 | Fixed rules count the money | AI counts | Same answer every time | Never |
| D13 | A person decides | Automatic decisions | A mistake can hurt an honest person | Never |
| D14 | One owner and one date for every question | A shared list | A shared job is nobody's job | Never |
| D15 | Some visits by luck | Only suspicious loans | Seller papers can agree and still be wrong | Better proof exists |

## AI

| No. | We chose | We refused | Why | Think again if |
|---|---|---|---|---|
| D16 | Ready open model inside | Making one from zero; outside service first | Data control. It is **not** cheaper | The bank approves an outside service |
| D17 | `gemma4` for practice | `qwen2.5:7b`, `llama3.2:3b` | 15 of 15 in our small exam | The bigger exam says otherwise |
| D18 | One helper, read only, 5 calls | Many agents | Easier to test and control | Work needs separate experts |
| D19 | Plain Python loop | LangGraph at the start | One short loop, 4 tools | Steps grow or must pause and continue |
| D20 | Search with normal words first, then by meaning | Meaning search only | Policy numbers and names need exact words | Tests show the other is better |
| D21 | No own ML model in version 1 | ML from the start | No finished loans to learn from | We have results, and it beats the rules |
| D22 | A small AI door in our own code | Calling Ollama from everywhere | Change the model in one place | Never |

## Data, place and safety

| No. | We chose | We refused | Why | Think again if |
|---|---|---|---|---|
| D1 to D7 | Own database, RDS, ECS, one system for each bank, bank's sign-in, India, Docker first | | See [file 26, section 11](../docs/26_cloud_database_and_sign_in.md) | |
| D23 | PostgreSQL also for document search | A separate search database | One thing to protect | Millions of documents |
| D24 | Refuse a bad file completely | Load the good half | Half data can blame honest people | The bank can mark good parts safely |
| D25 | History is add only | Editable records | Audit must trust it | Never |
| D26 | Streamlit | A big web app | Quick; looks are not the goal | Many people use it daily |
| D27 | Plan the busiest hour for 6 answers at once | 1 place | 1 place means about 95 seconds of waiting | Real use is known |
| D28 | Practice data only | Real customer data | No permission, no security check | Bank, legal and security approve |
| D29 | The database checks the rules too | Checks only in Python | Python code can have mistakes | Never |
| D30 | Two weak users: one for the app, one for the nightly job | One boss user for all | A mistake in the app then does less harm | Never |
| D31 | The database writes history by itself | The app writes it | The app could forget a line or write a false one | Never |
| D32 | Private cases are a separate, hidden table | "Private" as a state of a question | The manager would see that something is suspected | Never |
| D33 | Database changes are small numbered files, each run once | Change `schema.sql`, or make the database new | A real database has data in it and cannot be made new | Never |
| D34 | 21 days to finish a question, then 9 days for credit risk; 7 days to ask again after a broken promise | No fixed days | A forgotten question must move by itself. The days are our proposal | A real bank gives its own days |
| D35 | One delivery = 12 files together, all or nothing | Load each file alone | Payments without their visits could blame honest people | A bank cannot send them together |
| D36 | Bad rows are kept in a table for a person; never repaired by the program | Guess, or drop the row | A guess can be wrong, and a lost row is never seen | Never |
| D37 | A promise without a date is expected 120 days after approval | It waits for ever | Else it could never become late. 120 is our guess | A bank gives its own days |
| D38 | A payment joins a seller by account; without an account, name **and** amount must fit | Name only | 68 of 78 accounts had different names | Never |
| D39 | The newest visit counts, not the best one | The highest number ever seen | Machines can be moved away later | Never |
| D40 | Strong signs go to a hidden table, and the program does not open a case | Show them in the result | The manager can read the result | Never |
| D41 | If a bank row of this loan waits for a person, "not explained" becomes "cannot see" | Count anyway | Our own gap is not the borrower's fault | Never |

**Open decision:** shall we really run it on AWS? Decided later. The plan is ready.
