# Check results

Run on 28 December 2026 with `python checks/run_all.py`. **10 of 10 passed.** Do not edit by hand.

**This does not mean the tool works. The tool is not built yet.** These checks cover the practice data and small early programs.

| No. | What we checked | Result | What we saw |
|---|---|---|---|
| A1 | All data queries run and give the saved results | Pass | 24 queries done; same results as the saved file |
| A2 | Practice loans agree with their answers | Pass | open: errors 0; payment marks agree 419/419; actions agree 120/120 |
| A3 | The same practice loans can be made again | Pass | 13 files, 0 different |
| A4 | L4328 gives the right amount, and changes when a proof is removed | Pass | not explained Rs 123,000; if the visit is removed, it becomes waiting Rs 184,500, not blame |
| A5 | Explained + not explained + waiting = paid, every day | Pass | 183 days checked for loan L4328 |
| A6 | Papers in the sample report are real practice papers | Pass | paid, billed, delivered, seen = ('184500', '9', '9', '3') |
| A7 | Programs do not read the answers | Pass | 3 programs clean; the guard also caught the scorer, as it should |
| A8 | Circle rule. **Not a fair test** | Pass | circle loans 3 / found 3 / wrongly flagged 0 |
| A9 | Links between files work | Pass | all files that we link to exist |
| A10 | No email, computer path, key or locked loan in this repo | Pass | 39 files checked |
