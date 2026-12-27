"""First try of a simple circle rule on the OPEN practice loans only.
A circle = money goes out to an account and nearly the same amount comes back from it soon after.
It reads only open/data. It never reads the answers. Scoring is in score_circle_rule.py.
Warning: the limits below were chosen after seeing how the practice circles were made, so the score is not a fair test."""
import csv, collections, datetime as dt, pathlib
B = pathlib.Path(__file__).resolve().parent.parent / 'test_loans' / 'open'
rd = lambda f: list(csv.DictReader(open(B / 'data' / f, encoding='utf-8-sig')))
D = dt.date.fromisoformat
DAYS, LOW, HIGH, TIMES = 10, .90, 1.05, 3   # chosen by us, must be tested on other data

pays = collections.defaultdict(list)
for p in rd('payments.csv'):
    if p['party_account']: pays[p['loan_id'], p['party_account']].append((D(p['paid_on']), p['direction'], float(p['amount'])))
hits = collections.defaultdict(list)
for (loan, acc), rows in pays.items():
    ins = sorted(r for r in rows if r[1] == 'in'); used = set()
    for d, way, amt in sorted(r for r in rows if r[1] != 'in'):
        for i, (d2, _, a2) in enumerate(ins):
            if i not in used and 0 <= (d2 - d).days <= DAYS and LOW <= a2 / amt <= HIGH:
                used.add(i); hits[loan].append((acc, d, amt, a2)); break
flag = {l for l, h in hits.items() if len(h) >= TIMES}

if __name__ == '__main__':
    for l in sorted(flag):
        h = hits[l]; print(l, 'pairs', len(h), 'out', round(sum(x[2] for x in h)), 'back', round(sum(x[3] for x in h)))
