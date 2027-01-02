# Check results

Run on 02 January 2027 with `python checks/run_all.py`. **16 of 16 passed.** Do not edit by hand.

**This does not mean the tool works. It is only partly built.** These checks cover the practice data, early programs and the money rules on small hand-made loans.

| No. | What we checked | Result | What we saw |
|---|---|---|---|
| A1 | All data queries run and give the saved results | Pass | 44 queries done; same results as the saved files |
| A2 | Practice loans agree with their answers | Pass | open: errors 0; payment marks agree 419/419; actions agree 120/120 |
| A3 | The same practice loans can be made again | Pass | 13 files, 0 different |
| A4 | L4328 gives the right amount, and changes when a proof is removed | Pass | not explained Rs 123,000; if the visit is removed, it becomes waiting Rs 184,500, not blame |
| A5 | Explained + not explained + waiting = paid, every day | Pass | 183 days checked for loan L4328 |
| A6 | Papers in the sample report are real practice papers | Pass | paid, billed, delivered, seen = ('184500', '9', '9', '3') |
| A7 | Programs do not read the answers | Pass | 3 programs clean; the guard also caught the scorer, as it should |
| A8 | Circle rule. **Not a fair test** | Pass | circle loans 3 / found 3 / wrongly flagged 0 |
| A9 | Links between files work | Pass | all files that we link to exist |
| A10 | AI exam marks and costs in the document match the saved results | Pass | right answers out of 15: {'llama3.2:3b': 9, 'qwen2.5:7b': 13, 'gemma4:latest': 15}. The models were not asked again here |
| A11 | Cloud costs in the document match the program | Pass | total a month in Rs: [263, 1667, 48018, 189588] |
| A12 | No email, computer path, key or locked loan in this repo | Pass | 107 files checked |
| A13 | Busiest hour in the design matches the program | Pass | full bank: 455 questions, 3 answers at once needed |
| A14 | Every must-never rule has a planned test in the design | Pass | 16 must-do points; all 11 must-never rules have a planned test |
| A15 | Follow-up practice data agrees with its answers, and can be made again | Pass | follow-up data: errors 0; end states agree 45/45; clock moves 21; refused actions 3; kinds of moves 11/11; made again: 14 files, 0 different |
| A16 | Money rules on small hand-made loans | Pass | 54 of 54 passed |
