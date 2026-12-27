"""Works out every answer again from 'data' only and compares it with 'answers'. Checks the test, not a product.
usage: python check_test_loans.py FOLDER [quiet]     quiet = counts only, so locked answers stay hidden"""
import csv, difflib, os, sys
from collections import defaultdict as dd
from datetime import date, timedelta as td
F = sys.argv[1]; quiet = 'quiet' in sys.argv; R = date(2026, 11, 30)
rd = lambda d, n: list(csv.DictReader(open(os.path.join(F, d, n + '.csv'), encoding='utf-8-sig')))
D = lambda x: date.fromisoformat(x); N = lambda x: int(x or 0)
def by(rows, k='loan_id'):
    o = dd(list)
    for r in rows: o[r[k]].append(r)
    return o
T = {n: rd('data', n) for n in 'borrowers loans promises sellers payments proofs messages confirmations repayments monthly_figures usual_prices'.split()}
G = {n: by(T[n]) for n in 'promises payments proofs messages confirmations repayments monthly_figures'.split()}
B = {b['borrower_id']: b for b in T['borrowers']}; SA = {s['account_no']: s for s in T['sellers']}; SN = {s['seller_name']: s for s in T['sellers']}
high = {p['item']: N(p['high_price']) for p in T['usual_prices']}
first = {}                                                                 # first loan in which a serial number was SEEN
for p in sorted(T['proofs'], key=lambda p: p['proof_date']):
    if p['kind'] in ('visit', 'photo'):
        for s in filter(None, p['serial_numbers'].split(';')): first.setdefault(s, p['loan_id'])
seen_names = {}
def seller(p):
    k = (p['party_account'], p['party_name'])
    if k not in seen_names: seen_names[k] = find(p)
    return seen_names[k]
def find(p):
    if p['party_account'] in SA: return SA[p['party_account']]
    m = difflib.get_close_matches(p['party_name'].upper(), [n.upper() for n in SN], 1, .8)
    return next((s for n, s in SN.items() if m and n.upper() == m[0]), None)
def misses(L): return any(not N(r['amount_paid']) and (R - D(r['due_on'])).days > 60 for r in G['repayments'][L])

def term(l):
    L = l['loan_id']; b = B[l['borrower_id']]; items = {p['item']: p for p in G['promises'][L]}; pr = G['proofs'][L]; msg = [m for m in G['messages'][L] if m['bank_accepted'] == 'yes']
    ne = strong = look = False; res = {}; groups = dd(list); out = [p for p in G['payments'][L] if p['direction'] == 'out']
    bills = [p for p in pr if p['kind'] == 'bill']; room = {x['proof_id']: N(x['amount']) for x in bills}
    for p in out:
        s = seller(p); a = N(p['amount'])
        if p['party_name'] == 'CASH': res[p['payment_id']] = (0, 0, 0, a); look = True; continue
        c = [x for x in bills if s and x['seller_name'] == s['seller_name']]
        x = next((x for x in c if room[x['proof_id']] >= a and a in (N(x['amount']), round(N(x['amount']) * .3), N(x['amount']) - round(N(x['amount']) * .3))), None)
        if x: groups[x['proof_id']].append(p); room[x['proof_id']] -= a
        else:
            y = [q for q in items.values() if s and q['seller_name'] == s['seller_name']]
            if y and D(l['approved_on']) + td(180) > R: res[p['payment_id']] = (0, a, 0, 0)
            else: res[p['payment_id']] = (0, 0, a, 0); ne = True
    for x in bills:
        ps = groups.get(x['proof_id'], []); s = SN[x['seller_name']]; it = x['item']; amt = N(x['amount']); q = N(x['quantity'])
        if s['address'] == b['address'] or s['phone'] == b['phone']: strong = True
        promised = it in items; ok_change = any(f'buy {it} instead' in m['text'] for m in msg)
        ref = items.get(it) or next((q for q in items.values() if N(q['agreed_amount']) == amt), None)
        exp = D(ref['expected_by']) if ref and ref['expected_by'] else D(l['approved_on']) + td(120); late = exp + td(30) < R
        seen = sorted([p for p in pr if p['item'] == it and p['kind'] in ('visit', 'photo')], key=lambda p: p['proof_date']); note = any(p['kind'] == 'delivery note' and p['item'] == it for p in pr)
        told = any(it in m['text'] and 'delayed' in m['text'] for m in msg); share = 0; st = 'no' if late and not told else 'wait'
        if told and late: look = True
        if seen:
            z = seen[-1]; ser = set(x['serial_numbers'].split(';')); zs = set(z['serial_numbers'].split(';')) - {''}
            if any(first[k] != L for k in zs): st = 'no'; strong = True
            elif 'closed' in z['what_was_seen']: look = True
            elif N(z['quantity']) == 0: st = 'no'
            elif z['kind'] == 'photo' and not (note and zs == ser): st = 'wait'; look = True
            else: share = min(1, N(z['quantity']) / q); st = 'ok'
        if (st in ('ok',) or True) and it in high and amt > high[it] * q * 1.1 and not any('costs more' in m['text'] and it in m['text'] for m in msg) and promised:
            share = min(share, high[it] * q * 1.1 / amt); strong = True
        if not promised and not ok_change: st = 'no'
        ex = round(amt * share) if st == 'ok' else 0; ne |= st == 'no' or (st == 'ok' and ex < amt); left = ex
        for p in ps:
            a = N(p['amount']); e = min(a, left); left -= e
            res[p['payment_id']] = (e, a if st == 'wait' else 0, a - e if st != 'wait' else 0, 0)
    unk = any(c['result'].startswith('does not') for c in G['confirmations'][L])
    new1 = {seller(p)['seller_name'] for p in out if seller(p)}                # every item from one brand-new seller
    if len(new1) == 1 and len(items) > 1 and (D(l['approved_on']) - D(SN[next(iter(new1))]['started_on'])).days < 180: strong = True
    return res, 'ask' if ne or strong or unk or misses(L) else 'look' if look else 'none'

def daily(l):
    L = l['loan_id']; o = dd(int); i = dd(int); tot = cash = pers = buy = 0
    for p in G['payments'][L]:
        a = N(p['amount']); s = seller(p); k = s['seller_name'] if s else p['party_name']
        if p['direction'] == 'in': i[k] += a; continue
        o[k] += a; tot += a; cash += a * (k == 'CASH'); pers += a * (p['bank_note'] in ('JEWELLERY', 'HOME FURNITURE', 'SCHOOL FEES')); buy += a * (p['bank_note'] == 'MATERIAL')
    sales = sum(v for k, v in i.items() if k != 'MERIDIAN BANK'); circ = sum(min(v, i[k]) for k, v in o.items() if k in i)
    m = G['monthly_figures'][L]; low = [N(x['sales_this_year']) / N(x['sales_last_year']) < .5 for x in m[-3:]]
    if circ > .3 * sales or pers > .1 * tot or all(low) or N(m[-1]['stock_reported']) - N(m[0]['stock_reported']) > .6 * buy: return 'ask'
    return 'look' if cash > .25 * tot else 'none'

err = []; ck = lambda c, t: c or err.append(t)
PA = {a['payment_id']: a for a in rd('answers', 'payment_answers')}; LA = {a['loan_id']: a for a in rd('answers', 'loan_answers')}; K = ('explained', 'waiting', 'not_explained', 'cannot_see')
pay = {p['payment_id']: p for p in T['payments']}; same = tot = act = 0
ck(len(pay) == len(T['payments']) and len({l['loan_id'] for l in T['loans']}) == len(T['loans']) == len(LA), 'repeated or missing id')
for n in G: ck(set(G[n]) <= set(LA), 'unknown loan in ' + n)
for n, k in (('payments', 'paid_on'), ('proofs', 'proof_date'), ('messages', 'sent_on'), ('confirmations', 'contacted_on')): ck(all(D(x[k]) <= R for x in T[n]), 'future date in ' + n)
for a in PA.values(): ck(sum(N(a[k]) for k in K) == N(pay[a['payment_id']]['amount']) and all(N(a[k]) >= 0 for k in K), 'answer does not add up ' + a['payment_id'])
for l in T['loans']:
    L = l['loan_id']
    if l['loan_type'] == 'term':
        ck(sum(N(p['agreed_amount']) for p in G['promises'][L]) == N(l['approved_amount']), 'promise total ' + L)
        out = [p['payment_id'] for p in G['payments'][L] if p['direction'] == 'out']; ck(set(out) == {k for k, a in PA.items() if a['loan_id'] == L}, 'payment without answer ' + L)
        ck(sum(N(pay[k]['amount']) for k in out) <= N(l['approved_amount']), 'paid too much ' + L); res, ac = term(l)
        for k in out:
            tot += 1; ok = res.get(k) == tuple(N(PA[k][x]) for x in K); same += ok
            if not ok and not quiet: print('  mark', L, k, LA[L]['story'], 'checker', res.get(k), 'answer', [N(PA[k][x]) for x in K])
    else: ac = daily(l)
    ok = ac == LA[L]['expected_action']; act += ok
    if not ok and not quiet: print('  action', L, LA[L]['story'], 'checker', ac, 'answer', LA[L]['expected_action'])
print(f'{F}: errors {len(err)}; payment marks agree {same}/{tot}; actions agree {act}/{len(LA)}'); print(*err[:8], sep='\n')
if not quiet:                                                               # can one simple column give the truth away?
    y = {L: a['truth'] == 'misuse' for L, a in LA.items()}
    def auc(f):
        p = [f(l) for l in T['loans'] if y[l['loan_id']]]; n = [f(l) for l in T['loans'] if not y[l['loan_id']]]; return sum((a > b) + .5 * (a == b) for a in p for b in n) / len(p) / len(n)
    for t, f in dict(loan_number=lambda l: N(l['loan_id'][1:]), amount=lambda l: N(l['approved_amount']), approved_on=lambda l: D(l['approved_on']).toordinal(), branch=lambda l: N(l['branch'][2:]), officer=lambda l: N(l['officer_id'][2:]), renewed=lambda l: N(l['times_renewed']), contacted=lambda l: len(G['confirmations'][l['loan_id']])).items(): print(f'  leak test {t}: {auc(f):.2f}')
    c = dd(lambda: dd(int))
    for a in LA.values(): c[a['truth']][a['expected_action']] += 1; c[a['truth']]['hidden'] += a['visible_in_data'] == 'no'
    print({k: dict(v) for k, v in c.items()})
