# Which AI model, where it runs, how fast and at what cost

Version 1, 28 December 2026. This is the AI part inside our bigger architecture (`20_bank_architecture.md`). **Not built.** Prices were read on this day and will change.

## 1. The short answer
- **Do not make a language model from zero.** It costs far too much, and we do not need it.
- **Take a ready open model and run it inside the bank.** Customer data then stays inside.
- **Our own model is the small ML one:** "which loans may become seriously late?" We train that ourselves, later.
- **Choose by our own exam**, not by a famous name. Change the model in one place without changing the tool.

## 2. Is an outside AI model forbidden?
**We found no such rule.** RBI published guidance on AI on 10 December 2026. It calls itself voluntary (para 4). In the part we read (paras 1 to 67), we found no ban on outside models and no order to build your own. We could read the later parts only as a summary, so **compliance must read the full text**. Source: https://rbi.org.in/ScriptS/BS_CircularIndexDisplay.aspx?Id=13782

| Way | Good | Bad | Our choice |
|---|---|---|---|
| Make a language model from zero | Full control | Huge cost, data and team | No |
| **Run a ready open model inside** | Data stays inside; no charge for each question | We must run and protect the server | **Yes** |
| Teach a ready model with our examples (fine-tuning) | Learns our style | Needs many checked examples | Later, only if the exam shows a need |
| Use an outside AI service | Strong models; very low cost at our size | Data leaves the bank; needs contract and approval | Second option, for a bank that allows it |

RBI's guidance also asks whether a simpler way, even without AI, can do the job (para 25). **So rules do the counting, and AI only reads, finds and drafts.**

## 3. The AI part of the architecture
```mermaid
flowchart LR
  classDef code fill:#E1F5EE,stroke:#0F6E56,color:#04342C
  classDef ai fill:#EEEDFE,stroke:#534AB7,color:#26215C
  classDef person fill:#FAECE7,stroke:#993C1D,color:#4A1B0C
  classDef data fill:#F1EFE8,stroke:#5F5E5A,color:#2C2C2A
  U[Loan manager]:::person --> G[One AI door: sign-in, limits, checks]:::code
  P[New papers at night]:::data --> G
  G --> M[Language model on our server]:::ai
  M -->|asks for a fact| T[Read-only tools]:::code --> D[(Loan records)]:::data
  M -->|asks for a rule| S[Document search]:::code --> F[(Policy and loan letters)]:::data
  T --> M
  S --> M
  M --> C[Check numbers and paper names]:::code --> U
  G --> H[(History: question, answer, model, time)]:::data
```

| Part | What we use | Why |
|---|---|---|
| Runs the model, practice | Ollama | Easy, free, already on the laptop |
| Runs the model, bank | vLLM | Made for many users together. In [Red Hat's test](https://developers.redhat.com/articles/2025/08/08/ollama-vs-vllm-deep-dive-performance-benchmarking) it reached 793 tokens a second at its peak, and Ollama 41 |
| Document search | PostgreSQL: normal search first, then meaning search with a small model such as `qwen3-embedding:0.6b` (639 MB) | One database; compare both and keep the better |
| Tool calling | Read-only Python tools; at most 5 calls for one question | It cannot send, pay or close |
| One AI door | Our own small code, as in project two (SetuHaul) | Change the model in one place |

## 4. Our exam
15 questions from our loan work: choosing tools (5), answering from policy lines (5), reading bills (3) and drafting questions (2). One policy line tries to trick the model. Same laptop, no graphics card, one model at a time. Program: `experiments/ai_model_test.py`.

| Model | Size on disk | Right answers | Tools | Policy | Bills | Drafts | Middle time for one answer |
|---|---|---|---|---|---|---|---|
| **`gemma4` (E4B)** | 9.6 GB | **15 of 15** | 5 of 5 | 5 of 5 | 3 of 3 | 2 of 2 | 10.4 seconds |
| `qwen2.5:7b` | 4.7 GB | 13 of 15 | 5 of 5 | 5 of 5 | 2 of 3 | 1 of 2 | 11.4 seconds |
| `llama3.2:3b` | 2.0 GB | 9 of 15 | 3 of 5 | 3 of 5 | 2 of 3 | 1 of 2 | 5.1 seconds |

**Choice for practice: `gemma4`.** The smallest model is twice as fast, but it said "not known" when the answer was there, searched for the words "what to find", and missed a seller's name.

**Even 15 of 15 is not perfect.** In its last draft, `gemma4` wrote "your visit" to the borrower, but the visit was ours. Our check did not notice. So a person must read every draft.

Not tested: `qwen3-coder:30b` (18 GB, too big for this laptop), `gemma2:9b` and `deepseek-r1:8b`.

**Limits:** only 15 questions, made by us, in English, on typed text and not on scanned photos. Each was asked once. A real choice needs at least 100 checked questions, including Telugu and Hindi papers.

**We corrected the exam once.** Two wrong answers were passing, one question was unclear, and a safe refusal was marked wrong. We fixed this and tested **every** model again.

## 5. What to use at each size

| | Practice (now) | First real version | Full bank (Meridian) | Bank 10 times larger |
|---|---|---|---|---|
| Borrowers | 120 | 700, one or two branches | 6,400 | 64,000 |
| Loan managers | 1 | 10 | 91 | 914 |
| Model to start with | `gemma4` (E4B) | Best of `gemma4` and Qwen3.5 9B (6.6 GB), by exam | The same; a 27B model only for hard questions | 27B model (17 GB) |
| Runs with | Ollama | vLLM | vLLM | vLLM |
| Computer | Laptop, 16 GB, no graphics card | 1 server, 1 graphics card (22 GB) | 2 of them, so one can fail | 2 servers with 4 cards each |
| Open hours | When needed | Office hours | All day | All day |
| Tokens read in a month | 2.8 million | 14.2 million | 129.7 million | 1,302.5 million |
| Tokens written in a month | 0.3 million | 1.5 million | 13.3 million | 133.4 million |
| **Server cost in a month** | **Rs 0 extra** | **about Rs 20,000** | **about Rs 1.31 lakh** | **about Rs 7.5 lakh** |
| Cost for each borrower in a year | | about Rs 339 | **about Rs 246** | about Rs 141 |

**We have not tested the 9B and 27B models, or whether these servers are strong enough.** They must pass the same exam and a busy-hour test first.

A token is a small piece of a word. Models read and charge by tokens.

### How the cost was worked out
Our guesses: one new paper for each borrower a month; 10 questions a day for each manager; 22 working days; 6,000 tokens read and 600 written for each question. Server price: AWS Mumbai, USD 0.9664 an hour (1 card) and USD 5.5256 (4 cards), taken from doit.com, not from AWS itself. USD 1 = Rs 92.89. Program: `experiments/ai_cost.py`.

**Left out:** staff, storage, network, security work, tax and building. Real cost will be higher. Our limit is about Rs 800 for each borrower a year for **everything**, so AI alone would use about 30% of it.

## 6. An honest surprise: inside is not cheaper

| Same work, in a month | Our own servers | Outside, small model (Claude Haiku 5.5) | Outside, stronger model (Claude Sonnet 5.6) |
|---|---|---|---|
| First version | Rs 19,749 | Rs 200 | Rs 4,004 |
| Full bank | Rs 1,31,063 | Rs 1,822 | Rs 36,446 |
| 10 times larger | Rs 7,49,379 | Rs 18,297 | Rs 3,65,935 |

Our own server costs the same even when nobody uses it. An outside service charges only for use. **So the reason to stay inside is control of customer data, not cost.** We compared one company's prices only, and did not test these outside models.

## 7. Speed
| Work | Target (proposal) | How |
|---|---|---|
| Show status and proof | Under 1 second | No AI at all; from the database |
| Helper's first word | Under 2 seconds | Graphics card; short questions; show words as they come |
| Helper's full answer | Under 10 seconds | Smaller model; at most 5 tool calls |
| Read new papers | By next morning | At night, in groups |

**How we save time and money:** rules before AI, short text, small model first, no question asked twice, and a limit on tool calls.

## 8. When do we change the model?
Only if the new one passes the same exam, is not worse on any safety question, fits the cost, and credit risk and IT approve it. The old one stays ready for a quick return.
