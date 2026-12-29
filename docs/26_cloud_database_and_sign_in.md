# Cloud, database and sign-in on AWS

Version 1, 28 December 2026. **A design. Nothing is created in AWS, and no code here has been run.** Meridian Bank is invented. A real bank's security, legal and compliance teams must check this.

## 1. Short answer
- The loan tracker gets **its own database**, separate from the bank's main system. It receives a read-only copy.
- We write it once, with **PostgreSQL and Docker**. The same app runs on a laptop, on AWS or inside a bank.
- Staff use the **bank's own sign-in**. We never keep their passwords.
- **Practice stays on the laptop.** AWS is used for a short demo, then removed.

## 2. One app, three places

| Part | Laptop (practice) | AWS (our cloud design) | Bank's own building |
|---|---|---|---|
| App and rules | Docker | Amazon ECS on Fargate (runs Docker boxes) | Docker on bank servers |
| Database | PostgreSQL in Docker | **Amazon RDS for PostgreSQL** | PostgreSQL |
| Bills and letters | Folder | Amazon S3, private | Bank file storage |
| Sign-in | Test users | Bank's sign-in system | Bank's sign-in system |
| Passwords and keys | `.env` file, never in GitHub | Secrets Manager and KMS | Bank's own vault |
| AI model | Ollama | vLLM on our own GPU server | vLLM |
| History of actions | Table | Table + CloudTrail and CloudWatch | Table + bank's log system |

Only the settings change, not the rules. This lets us serve a bank that refuses cloud.

## 3. The AWS picture

```mermaid
flowchart TB
  classDef data fill:#F1EFE8,stroke:#5F5E5A,color:#2C2C2A
  classDef code fill:#E1F5EE,stroke:#0F6E56,color:#04342C
  classDef ai fill:#EEEDFE,stroke:#534AB7,color:#26215C
  classDef guard fill:#FAECE7,stroke:#993C1D,color:#4A1B0C
  U[Bank staff]:::guard --> S[Bank sign-in with second check]:::guard
  S --> L[Load balancer: bank network only]:::guard
  B[Bank systems]:::data -->|nightly copy, private line| J
  subgraph AWS[Bank's own AWS account, Mumbai]
    L --> A[App in Docker: ECS]:::code
    J[Nightly load job]:::code --> D
    A --> D[(Loan database: RDS)]:::data
    A --> F[(Bills and letters: S3)]:::data
    A --> M[AI model on GPU server]:::ai
    D --- D2[(Live second copy, another building)]:::data
    K[Keys: KMS]:::guard -.locks.-> D
    K -.locks.-> F
    H[History and alarms]:::guard
    A --> H
  end
  D -->|locked backup| X[(Hyderabad)]:::data
```

- The database has **no public address**. Only the app and the load job can reach it.
- Practice, test and real use have **three separate AWS accounts**. Real customer data never goes into practice or test.
- The model cannot reach the database by itself. It asks our app, and the app checks permission.

## 4. Two different sign-ins
People often mix these.

| | Staff using the tool | Engineers running AWS |
|---|---|---|
| **Who** | Loan manager, credit risk, auditor | IT team |
| **Where** | Bank's sign-in system | AWS IAM Identity Center, joined to the bank's sign-in |
| **Second check (MFA)** | Yes | Always; a passkey or security key is best |
| **What they may do** | Decided by our app and database | Decided by AWS roles |
| **How long** | Short session | Short session; no permanent keys |
| **Leaves the bank** | Bank closes the account; our access stops too | Same |

The app signs in to the database with a **15-minute pass**, not a saved password. The AWS master ("root") user is locked away and not used for daily work.

## 5. Who may see and change what (gap G5)

| Role | Sees | Changes | Cannot |
|---|---|---|---|
| Loan manager | Own borrowers | Calls, visits, answers | Close their own loan's alert alone |
| Branch | Missing papers for own branch | Adds papers | See alert details |
| Operations | Payments waiting | Ready or hold, with reason | See special review cases |
| Credit risk | All business loans | Decisions, limits | Change history |
| Collections | Loans in the help list | Help plan | See special review cases |
| Fraud team | Special review cases and proof | Private decision | |
| Finance, management | Totals only | Nothing | See names |
| Marketing | Group results | Nothing | See names or risk |
| Internal audit | Everything, read only | Nothing | |
| AI helper | **Only what the person asking may see** | Drafts only | Send, pay, close |
| IT engineer | System health | Settings, by approved change | See customer data in daily work |

**Emergency access:** two people approve, it ends by itself, and audit sees it.

### Three locks, one behind another
1. **App:** checks the role before every action.
2. **Database:** hides rows the person may not see, even if the app has a mistake.
3. **History:** records who saw or changed what. It can only be added to.

Example of lock 2. **The real locks are in `db/schema.sql`; tested in our practice database on 29 December 2026, not in AWS.**

```sql
ALTER TABLE loans ENABLE ROW LEVEL SECURITY;
ALTER TABLE loans FORCE ROW LEVEL SECURITY;   -- the table's owner must obey too

CREATE POLICY manager_own_loans ON loans FOR SELECT TO loan_app
USING (manager_id = current_setting('app.user_id', true));

BEGIN;
SELECT set_config('app.user_id', 'M07', true); -- true = only for this one request
SELECT loan_id FROM loans;                     -- only M07's loans
COMMIT;

GRANT SELECT ON history TO loan_app;           -- the database writes history by itself; the app cannot
```

**Limits of this lock:** a database superuser still sees everything, so the app must never use one. The app also tells the database who is asking, so a broken app could give the wrong name. That is why all three locks are needed.

## 6. What RBI's rules ask, and our answer
From the [2025 outsourcing directions for commercial banks](https://taxguru.in/rbi/rbi-commercial-banks-managing-risks-outsourcing-directions-2025.html). We read a copy on TaxGuru, not on RBI's site. **This is not legal advice.**

| RBI asks (our words) | Para | Our design |
|---|---|---|
| Cloud is possible, with conditions: a cloud policy and risk check of the provider | 92(i)-(vi) | Bank must do this **before** any real data |
| The bank stays responsible | 9, 17, 63 | Bank owns the AWS account |
| Data only in India, where rules require it | 69(vi) | Mumbai, backup in Hyderabad |
| **The bank controls the keys and the key hardware** | 92(vii)(b) | Bank-managed KMS key. **Open:** compliance must say if this is enough, or if AWS CloudHSM is needed |
| Roles, least access, separate duties, second check | 92(viii) | Sections 4 and 5 |
| Bank's data kept apart from others | 26, 27, 65, 92(vii)(c) | One separate system for each bank, never shared |
| Cloud logs join the bank's security watch | 92(xi) | Logs sent to the bank's team |
| Provider's cyber incident told to RBI within 6 hours of detection | 56 | Alarm and a named person, day and night |
| Bank, its auditors and RBI may inspect | 34, 69, 76 | Must be in the contract |
| Plan for failure, leaving and safe deletion | 79-83, 92(xiv)-(xvi) | Section 7 |

RBI's [2026 cybersecurity directions](https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=13643) also cover access (104-112), action history (93-96) and recovery (163-174). **We could read these parts only as a summary**, so somebody must read them fully.

## 7. When something goes wrong (gap G6)

| Problem | What happens |
|---|---|
| Nightly file is late | Yesterday's list stays, with a clear "old data" mark. No new alert is raised from it |
| File is wrong or half empty | Counts and totals must match the bank's. If not, the whole file is refused |
| Same file comes twice | Nothing changes |
| Main database stops | Second copy takes over. It is only for this; it does not make reading faster |
| All of Mumbai stops | Restore from Hyderabad. **First targets:** back in 4 hours, at most 15 minutes of data lost. The bank must set the real ones |
| Someone deletes data | Go back to an earlier minute; keep a locked copy too |
| Key is switched off | **Database stops working.** Two people are needed to touch a key |
| AI stops | Rules, lists and reports still work |
| Bank leaves AWS | Take out PostgreSQL data and Docker boxes, run elsewhere, then prove the old data is destroyed |

A backup is trusted only after we **practise restoring** it, at least twice a year.

**How long to keep data:** not decided. The bank's legal team must set it for each kind.

## 8. Cost on AWS
Prices are from [AWS's public price list](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonRDS/current/ap-south-1/index.csv) for Mumbai. Sizes are our guess. Program: `experiments/cloud_cost.py`.

| Size | Database, disk and backup | App, network and keys | AI server | Total a month | One borrower, a year |
|---|---|---|---|---|---|
| Practice on laptop | Rs 0 | Rs 0 | Rs 0 | **Rs 0 extra** | |
| Practice database on AWS, 10 hours | Rs 263 | Rs 0 | Laptop | **Rs 263** | |
| Same, forgotten and left on | Rs 1,667 | Rs 0 | Laptop | **Rs 1,667** | |
| First version, 700 borrowers | Rs 12,982 | Rs 15,287 | Rs 19,749 | **Rs 48,018** | **Rs 823** |
| Full bank, 6,400 borrowers | Rs 39,113 | Rs 19,412 | Rs 1,31,063 | **Rs 1,89,588** | **Rs 355** |

**What we learn**
- The first version is **already above our Rs 800 limit**, because few borrowers share the cost. The full bank is below it.
- **Left out:** tax, staff, support, logs, security services, the test copy, a private line and building. The real cost will be higher.
- No users does not mean no cost. A cloud database is charged **by the hour while it is on**.

## 9. Our AI on AWS: two choices

| | Our own GPU server | Amazon Bedrock (AWS runs the model) |
|---|---|---|
| Control | Highest | Less |
| Cost when quiet | Full price | Mostly pay for use |
| Data | Stays in our private network | AWS says it does not share content with model makers. Some modes may keep it to check for abuse |
| Place | Mumbai | Depends on the model: some run in Mumbai, others move between Indian regions or the world |
| Choice | **Chosen for the design** | Worth testing for the **first version**, where our own server is costly |

If Bedrock is tested: use only a model that stays in India, choose the mode that keeps nothing, and get the bank's approval.

## 10. Using our own AWS account for practice
The plan is complete here. **Whether we really run it is decided later.** If yes, do it only after the tool works in Docker.
1. Check that the account still works. AWS's newer **free plan** lasts at most 6 months, or until the credits end. Older accounts have different rules.
2. Look at credits left, and when they end.
3. Turn on the second check for the root user. Never make access keys for it.
4. Set a spending alert, for example USD 5. **An alert only warns; it does not stop the cost.**
5. Create everything from code, show the demo with **invented data only**, then delete everything.
6. Look at the bill the next day.

**Trap:** a stopped RDS database **starts again by itself after 7 days**, and its disk is charged even while stopped. So delete it; do not only stop it.

## 11. Decisions (part of gap G7)

| No. | Choice | We refused | Why | Look again if |
|---|---|---|---|---|
| D1 | Separate database | Working inside the main bank system | Cannot harm the bank's daily work | The bank needs live data |
| D2 | PostgreSQL on RDS | Aurora, DynamoDB | Same database on laptop, cloud and bank; enough for our size | Reading becomes slow |
| D3 | ECS on Fargate | Kubernetes (EKS) | Fewer parts for a small team | The bank already uses Kubernetes |
| D4 | One system for each bank | All banks sharing one | Easier to keep apart and to delete | Many small customers |
| D5 | Bank's sign-in | Our own passwords | One place to add and remove people | Never |
| D6 | Mumbai + Hyderabad | A region outside India | Data stays in India | Compliance says otherwise |
| D7 | Docker first, AWS later | Starting on AWS | No cost while learning | The tool works in Docker |

## 12. Tests for step 5

| No. | Test | Must be |
|---|---|---|
| T20 | Manager A asks for manager B's loan: by screen, by AI helper, and straight in the database | Refused in all three |
| T21 | Try to change or delete history | Refused |
| T22 | A person who left tries to sign in | Refused |
| T23 | Two people use the app at once | Neither sees the other's loans |
| T24 | Load a half-empty file | Refused; old list stays, marked old |
| T25 | Delete the practice database and restore it | All rows back, within the target time |
| T26 | Reach the database from the internet | Impossible |

## Sources for AWS facts
[Database encryption](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Overview.Encryption.html) · [second copy](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZSingleStandby.html) · [15-minute pass](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.IAMDBAuth.html) · [stopping a database](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_StopInstance.html) · [safe sign-in](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html) · [Bedrock data](https://docs.aws.amazon.com/bedrock/latest/userguide/data-retention.html) · [Bedrock places](https://docs.aws.amazon.com/bedrock/latest/userguide/models-region-compatibility.html) · [free plan](https://aws.amazon.com/free/free-tier-faqs/) · [row locks in PostgreSQL](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)
