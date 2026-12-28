"""Shows the money status of one practice loan at the end of each month, using only what was known by then.
Made for loan L4328, where each machine has its own bill. It is an example, not the real tool. It never reads the answers."""
import csv, datetime as dt, pathlib, sys
D = pathlib.Path(__file__).resolve().parent.parent / 'test_loans' / 'open' / 'data'
loan = sys.argv[1] if len(sys.argv) > 1 else 'L4328'
rd = lambda f: [r for r in csv.DictReader(open(D / f'{f}.csv', encoding='utf-8-sig')) if r['loan_id'] == loan]
promises, payments, proofs, head = rd('promises'), rd('payments'), rd('proofs'), rd('loans')[0]
serials = lambda p: set(filter(None, p['serial_numbers'].split(';')))

def status(day):
    known = [p for p in proofs if p['proof_date'] <= day]
    paid = sum(int(p['amount']) for p in payments if p['paid_on'] <= day and p['direction'] == 'out')
    explained = missing = 0
    for r in promises:
        k = {x: [p for p in known if p['item'] == r['item'] and p['kind'] == x] for x in ('bill', 'delivery note', 'photo', 'visit')}
        if not k['bill']: continue
        want, each = int(r['quantity']), int(r['agreed_amount']) / int(r['quantity'])
        seen = [p for p in k['visit'] if p['what_was_seen'] == 'in place and working']
        if seen:                                   # a visit counts the machines
            n = max(int(p['quantity']) for p in seen); explained += each * n; missing += each * (want - n)
        elif k['photo'] and k['delivery note'] and serials(k['photo'][0]) == serials(k['delivery note'][0]): explained += each * want
    return paid, round(explained), round(missing), round(paid - explained - missing)

if __name__ == '__main__':
    print(loan, 'approved', head['approved_on'], 'Rs', head['approved_amount'], '| messages', len(rd('messages')), '| confirmed:', [c['result'] for c in rd('confirmations')])
    print('month end    paid  explained  not explained  waiting')
    y, m = map(int, head['approved_on'][:7].split('-'))
    while (y, m) <= (2026, 11):
        y2, m2 = (y + 1, 1) if m == 12 else (y, m + 1)
        end = (dt.date(y2, m2, 1) - dt.timedelta(1)).isoformat(); p, e, n, w = status(end)
        assert p == e + n + w and w >= 0
        print(end, f'{p:>10,} {e:>10,} {n:>10,} {w:>10,}'); y, m = y2, m2
