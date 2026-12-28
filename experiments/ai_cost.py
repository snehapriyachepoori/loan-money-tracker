"""Works out the monthly AI cost for four sizes. Usage is OUR GUESS. Prices were read on 28 December 2026.
Left out: staff, storage, network, backup of data, security work, tax and the cost of building."""
import json, pathlib
RUPEES = 92.89                                        # 1 US dollar, 24 December 2026, frankfurter.dev
SERVER = {'small': 0.9664, 'large': 5.5256}           # dollars an hour, AWS Mumbai g6.xlarge (1 GPU) and g6.12xlarge (4 GPUs), from doit.com
OUTSIDE = {'Claude Haiku 5.5': (0.10, 0.50), 'Claude Sonnet 5.6': (2, 10)}   # dollars for a million tokens read, written
ALL_MONTH, OFFICE = 730, 22 * 10                      # hours
PAPER, QUESTION = (1500, 200), (6000, 600)            # tokens read, written. One question = about 3 calls to the model
# size: borrowers, managers, questions a manager asks in a day, own server plan [(server, how many, hours)]
SIZES = {'Practice': (120, 1, 20, []), 'First version': (700, 10, 10, [('small', 1, OFFICE)]),
         'Full bank': (6400, 91, 10, [('small', 2, ALL_MONTH)]), 'Bank 10 times larger': (64000, 914, 10, [('large', 2, ALL_MONTH)])}

def work():
    out = {}
    for name, (people, managers, asks, plan) in SIZES.items():
        papers, questions = people, managers * asks * 22    # one new paper for each borrower a month
        read = papers * PAPER[0] + questions * QUESTION[0]; wrote = papers * PAPER[1] + questions * QUESTION[1]
        own = sum(SERVER[s] * n * h for s, n, h in plan) * RUPEES
        out[name] = {'borrowers': people, 'managers': managers, 'papers': papers, 'questions': questions, 'million_tokens_read': round(read / 1e6, 1), 'million_tokens_written': round(wrote / 1e6, 2),
                     'own_rs_month': round(own), 'own_rs_borrower_year': round(own * 12 / people),
                     **{k: round((read * a + wrote * b) / 1e6 * RUPEES) for k, (a, b) in OUTSIDE.items()}}
    return out

if __name__ == '__main__':
    r = work(); (pathlib.Path(__file__).resolve().parent / 'ai_cost_results.json').write_text(json.dumps(r, indent=1), encoding='utf-8', newline='\n')
    for k, v in r.items(): print(k, v)
