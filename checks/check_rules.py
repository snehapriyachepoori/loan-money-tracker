"""Tests build step 6: the money rules. Part 1: small hand-made loans, no database. Part 2: all 120 practice loans in a separate test database.
Part 3 compares with the known answers; only this test reads them, never the rules.
RUN: python checks/check_rules.py            (the database must be running)
     python checks/check_rules.py small      (part 1 only)"""
import csv, json, pathlib, re, subprocess, sys, tempfile
from collections import Counter, defaultdict
from datetime import date, timedelta
R = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(R / p) for p in ('app', 'db', 'test_loans')]; sys.dont_write_bytecode = True
import rules as U
results, PARTS = [], ('explained', 'not_explained', 'waiting', 'cannot_see')
def check(what, ok, seen=''): results.append(bool(ok)); print('Pass' if ok else 'FAIL', '|', what, '|', str(seen)[:170])


# ========== 1. Small loans made by hand ==========
DUE = date(2026, 6, 1); SN = [f'S{i}' for i in range(1, 11)]
def loan(**k):
    """10 drills for Rs 1,00,000 from 'Good Tools' (account A1), paid, billed. Each test changes one thing."""
    f = dict(loan_id='X1', loan_type='term', approved_on=date(2026, 3, 1), sellers={'A1': 'Good Tools', 'A2': 'Good Toolz', 'A3': 'Other Shop'}, prices={}, same_names=set(), rows_aside=0, older_serials={},
             promises=[promise()], payments=[pay()], proofs=[paper('bill', amount=100000)], messages=[], confirmations=[], monthly_figures=[], repayments=[]); f.update(k); return f
def promise(no=1, item='Drill', quantity=10, amount=100000, seller='Good Tools', due=DUE): return dict(item_no=no, item=item, quantity=quantity, agreed_amount=amount, seller_name=seller, expected_by=due)
def pay(id='P1', amount=100000, name='Good Tools', account='A1', note='BILL', way='out', on=date(2026, 4, 1)): return dict(payment_id=id, paid_on=on, direction=way, amount=amount, party_name=name, party_account=account, bank_note=note)
def paper(kind, n=10, on=date(2026, 6, 2), serials=None, amount=None, seen='in place and working', item='Drill'):
    return dict(proof_id=f'{kind[0].upper()}{on:%m%d}', kind=kind, proof_date=on, item=item, quantity=n, amount=amount, serial_numbers=SN[:n] if serials is None else serials, what_was_seen=seen if kind in ('visit', 'photo') else None, seller_name='Good Tools')
BILL = paper('bill', amount=100000)
def says(what, f, want, action, day=date(2026, 6, 20), words='', private=0):
    """want = (explained, not explained, waiting, cannot see) of the whole loan."""
    lines, signs = U.work_out(f, day); w = lines[0]; got = tuple(getattr(w, n) for n in PARTS); text = '; '.join(w.reasons + w.warnings)
    check(what, got == want and w.action == action and words in text and len(signs) == private, f'{got} {w.action}: {text}')
def stops(what, f):
    try: U.work_out(f, DUE); check(what, False, 'IT DID NOT STOP')
    except ValueError as e: check(what, True, e)
def told(text, on=date(2026, 6, 1), yes=True): return [dict(sent_on=on, text=text, accepted=yes)]

T = 100000; before = dict(day=date(2026, 7, 1)); after = dict(day=date(2026, 7, 2))      # 30 and 31 days after the date
says('Paid and billed, 30 days late: still waiting', loan(), (0, 0, T, 0), 'none', **before)
says('One day later: ask', loan(), (0, T, 0, 0), 'ask', words='31 days after', **after)
says('T27: no date: waits 120 + 30 days, with a warning', loan(promises=[promise(due=None)]), (0, 0, T, 0), 'none', day=date(2026, 7, 29), words='no date')
says('No date, one day more: ask', loan(promises=[promise(due=None)]), (0, T, 0, 0), 'ask', day=date(2026, 7, 30))
says('Visit saw all 10', loan(proofs=[BILL, paper('visit')]), (T, 0, 0, 0), 'none')
says('Visit saw 3 of 10', loan(proofs=[BILL, paper('visit', 3)]), (30000, 70000, 0, 0), 'ask', words='7 of 10')
says('Visit BEFORE the date saw 3 of 10: the rest may still come', loan(proofs=[BILL, paper('visit', 3, date(2026, 5, 20))]), (30000, 0, 70000, 0), 'none', day=date(2026, 5, 25))
says('Visit found nothing at all', loan(proofs=[BILL, paper('visit', 0, seen='boxes were empty')]), (0, T, 0, 0), 'ask')
says('First visit saw 10, the newest only 4: the newest counts', loan(proofs=[BILL, paper('visit'), paper('visit', 4, date(2026, 6, 15))]), (40000, 60000, 0, 0), 'ask')
says('Visitor says 12, but 10 were promised: never more than paid', loan(proofs=[BILL, paper('visit', 12, serials=[])]), (T, 0, 0, 0), 'none')
says('Closed boxes: look', loan(proofs=[BILL, paper('visit', serials=[], seen='closed boxes, not opened')]), (0, 0, T, 0), 'look')
says('Closed boxes, 31 days late: ask', loan(proofs=[BILL, paper('visit', serials=[], seen='closed boxes, not opened')]), (0, T, 0, 0), 'ask', **after)
says('Words we do not know on a visit: a person looks', loan(proofs=[BILL, paper('visit', seen='hard to say')]), (0, 0, T, 0), 'look', words='hard to say')
says('Visit saw other machines than on the bill', loan(proofs=[BILL, paper('visit', 2, serials=['Z1', 'Z2'])]), (0, 0, T, 0), 'look')
says('Seen by a visit, but no bill', loan(proofs=[paper('visit')]), (0, 0, T, 0), 'look', words='no bill')
says('Delivery note and photo, same serial numbers', loan(proofs=[BILL, paper('delivery note'), paper('photo')]), (T, 0, 0, 0), 'none')
says('Photo with one wrong number', loan(proofs=[BILL, paper('delivery note'), paper('photo', serials=[*SN[:9], 'TYPO'])]), (90000, 0, 10000, 0), 'look')
says('Photo alone is not enough', loan(proofs=[BILL, paper('photo')]), (0, T, 0, 0), 'ask', **after)
says('T5: accepted delay is shown, and waits for the new date', loan(messages=told('Drill is delayed. New date 2026-09-01.')), (0, 0, T, 0), 'look', day=date(2026, 9, 20), words='the bank accepted')
says('Accepted delay is over too', loan(messages=told('Drill is delayed. New date 2026-09-01.')), (0, T, 0, 0), 'ask', day=date(2026, 10, 2))
says('The bank did not accept the delay', loan(messages=told('Drill is delayed. New date 2026-09-01.', yes=None)), (0, T, 0, 0), 'ask', **after)
says('Accepted delay, but for another machine', loan(messages=told('Lathe is delayed. New date 2026-09-01.')), (0, T, 0, 0), 'ask', **after)
seen = [BILL, paper('visit')]
says('Price exactly 10% above usual: fine', loan(proofs=seen, prices={'drill': 9091}), (T, 0, 0, 0), 'none')
says('Price above that: only the extra part', loan(proofs=seen, prices={'drill': 8000}), (88000, 12000, 0, 0), 'ask', words='usual price')
says('High price with an accepted reason', loan(proofs=seen, prices={'drill': 8000}, messages=told('Drill costs more, larger size')), (T, 0, 0, 0), 'none', words='accepted')
other = [paper('bill', amount=T, item='Lathe'), paper('visit', item='Lathe')]
says('Another machine was bought', loan(proofs=other), (0, T, 0, 0), 'ask', words='Lathe')
says('Another machine, and the bank accepted it', loan(proofs=other, messages=told('We buy Lathe instead of Drill')), (T, 0, 0, 0), 'none')
says('4 serial numbers already in an older loan', loan(proofs=seen, older_serials={s: True for s in SN[:4]}), (60000, 40000, 0, 0), 'ask', words='another loan')
says('Paid to a car dealer', loan(payments=[pay(name='Cars Ltd', account='A9', note='CAR')]), (0, T, 0, 0), 'ask', words='fits no promise')
says('T7: almost the same seller name, other account: not joined', loan(payments=[pay(name='Good Toolz', account='A2')], proofs=seen), (0, T, 0, 0), 'ask', words='fits no promise')
says('Right name, but an account nobody knows', loan(payments=[pay(account='A9')], proofs=seen), (0, T, 0, 0), 'ask')
says('Two sellers with the same name: joined only if the amount fits, with a warning', loan(same_names={'good tools'}, proofs=seen), (T, 0, 0, 0), 'none', words='two sellers have this name')
says('Two sellers with the same name, and the amount does not fit', loan(same_names={'good tools'}, proofs=seen, payments=[pay(amount=70000)]), (0, 70000, 0, 0), 'ask')
says('No account: name alone is not enough', loan(payments=[pay(account=None, amount=70000, name='Good Tls')], proofs=seen), (0, 70000, 0, 0), 'ask')
says('No account: name AND amount fit', loan(payments=[pay(account=None, name='Good Tls')], proofs=seen), (T, 0, 0, 0), 'none')
says('Paid in two parts', loan(payments=[pay(amount=30000), pay('P2', 70000, 'GOOD TLS')], proofs=seen), (T, 0, 0, 0), 'none')
says('Paid 20,000 more than the bill', loan(payments=[pay(), pay('P2', 20000)], proofs=seen), (T, 20000, 0, 0), 'ask', words='more than')
says('Cash', loan(payments=[pay(name='CASH', account=None, note='CASH WITHDRAWAL')], proofs=[]), (0, 0, 0, T), 'look')
three = [BILL, paper('visit', 3)]; back = pay('P2', 70000, way='in', on=date(2026, 6, 10))
says('The missing money came back', loan(proofs=three, payments=[pay(), back]), (30000, 0, 0, 0), 'none', words='came back')
says('Only half of it came back', loan(proofs=three, payments=[pay(), {**back, 'amount': 35000}]), (30000, 35000, 0, 0), 'ask')
stops('More came back than was paid: stop, do not guess', loan(payments=[pay(), {**back, 'amount': 200000}]))
says('V6: a paper of this loan waits for a person: no blame', loan(proofs=three, rows_aside=1), (30000, 0, 0, 70000), 'look', words='cannot judge yet')
says('Nothing paid yet', loan(payments=[], proofs=[]), (0, 0, 0, 0), 'none', **after)
owe = lambda n: [dict(due_on=date(2026, 6, 20) - timedelta(n), amount_due=5000, amount_paid=0, paid_on=None)]
says('Repayment 60 days late: only a note', loan(proofs=seen, repayments=owe(60)), (T, 0, 0, 0), 'none', words='60 days late'); says('Repayment 61 days late: ask, but the money stays explained', loan(proofs=seen, repayments=owe(61)), (T, 0, 0, 0), 'ask')
says('V11: borrower does not know the loan: private sign only', loan(proofs=seen, confirmations=[dict(result='does not know the loan')]), (T, 0, 0, 0), 'none', private=1)
draw = pay('D1', note='LOAN DRAW', way='in', name=None, account=None); daily = lambda rows, **k: loan(loan_type='daily', promises=[], proofs=[], payments=[draw, *rows], **k); mat = lambda n: pay('M1', n, note='MATERIAL')
says('Daily loan: we cannot see which rupee is which', daily([mat(90000)]), (0, 0, 0, T), 'none')
says('Daily: 16% personal spending', daily([mat(84000), pay('J', 16000, account='A3', note='JEWELLERY')]), (0, 0, 0, T), 'ask', words='personal'); says('Daily: 15% is not yet a question', daily([mat(85000), pay('J', 15000, account='A3', note='JEWELLERY')]), (0, 0, 0, T), 'none')
says('Daily: 31% cash', daily([mat(69000), pay('C', 31000, 'CASH', None, 'CASH WITHDRAWAL')]), (0, 0, 0, T), 'look')
month = lambda *v: [dict(month=date(2026, i + 1, 1), sales_this_year=a, sales_last_year=100, stock_reported=s) for i, (a, s) in enumerate(v)]
says('Daily: sales fell by 40%', daily([mat(1)], monthly_figures=month((60, 10), (60, 10), (60, 10))), (0, 0, 0, T), 'ask', words='help'); says('Daily: stock doubled, sales did not', daily([mat(1)], monthly_figures=month((100, 10), (100, 15), (100, 20))), (0, 0, 0, T), 'ask', words='stock')
ring = [pay(f'{w}{i}', 1000, 'Friend', 'A3', 'MATERIAL', w, date(2026, 4, i * 5 + (w == 'in'))) for i in (1, 2, 3) for w in ('out', 'in')]
says('V11: money in a circle 3 times: private, the manager sees nothing new', daily(ring), (0, 0, 0, T), 'none', private=1); says('In a circle only 2 times: no sign', daily(ring[:4]), (0, 0, 0, T), 'none')
if 'small' in sys.argv: print(f'{sum(results)} of {len(results)} passed'); sys.exit(not all(results))

# ========== 2. The 120 practice loans, in a test database ==========
import load as L
import make_delivery as M
from database import connect
from setup import DOCKER, make_tables, psql
DB = next((a for a in sys.argv[1:] if a.startswith('loans_test_')), 'loans_test_rules'); END, TODAY = date(2026, 11, 30), date(2026, 12, 3)
def boss(order): return subprocess.run([DOCKER, 'compose', 'exec', '-T', 'db', 'sh', '-c', 'psql -U "$POSTGRES_USER" -d postgres -v ON_ERROR_STOP=1 -qAtc "$0"', order], cwd=R, capture_output=True, text=True, encoding='utf-8')
def ask(q, *a, who=None):
    with connect('loan_app' if who else 'loan_job', DB) as c:
        if who: c.execute("SELECT set_config('app.user_id', %s, true)", (who,))
        return c.execute(q, a).fetchall()
def whole(loan, day=END): return ask('SELECT paid, explained, not_explained, waiting, cannot_see, action, reason FROM results WHERE loan_id = %s AND item_no = 0 AND day = %s', loan, day)[0]
def night(tmp, day, **rows):
    f = pathlib.Path(tmp) / f'{day}'; f.mkdir()
    for n in L.FILES:
        with open(f / f'{n}.csv', 'w', newline='', encoding='utf-8') as h: csv.writer(h).writerows([[c[0] for c in L.columns(n)], *rows.get(n, [])])
    M.write_control(f, '2026-12-01', str(day)); return L.load(f, DB, TODAY)

with tempfile.TemporaryDirectory() as tmp:
    try:
        boss(f'DROP DATABASE IF EXISTS {DB} WITH (FORCE)'); p = boss(f'CREATE DATABASE {DB}'); assert p.returncode == 0, p.stderr
        ok, _, problem = make_tables(DB); assert ok, problem
        with open(R / 'test_loans' / 'follow_up' / 'data' / 'staff.csv', encoding='utf-8-sig') as h: staff = ','.join(f"('{s['staff_id']}','{s['name']}','{s['role']}')" for s in csv.DictReader(h))
        ok, _, problem = psql(f'INSERT INTO staff VALUES {staff}', DB); assert ok, problem
        try: U.run(DB); check('Without data the rules stop', False)
        except ValueError as e: check('Without data the rules stop', True, e)
        M.make(pathlib.Path(tmp) / 'first'); assert L.load(pathlib.Path(tmp) / 'first', DB, TODAY)[0] == 'loaded'
        guard = ("import sys\ndef h(e, a):\n    if e == 'open' and 'test_loans' in str(a[0]): raise SystemExit('READ PRACTICE FILES')\nsys.addaudithook(h); sys.path.insert(0, sys.argv[1]); import rules; print(rules.run(sys.argv[2])); "
                 "print('AI' if {'ollama', 'openai', 'anthropic', 'requests', 'httpx'} & set(sys.modules) else 'no AI')")
        p = subprocess.run([sys.executable, '-c', guard, str(R / 'app'), DB], capture_output=True, text=True, encoding='utf-8'); check('T31: the rules use only the database: no answer files, no AI', p.returncode == 0 and 'no AI' in p.stdout, p.stdout.split('\n')[0] or p.stderr[-150:])
        check('L4328 shows Rs 1,23,000 not explained', whole('L4328')[:6] == (2142000, 2019000, 123000, 0, 0, 'ask'), whole('L4328')[:6])
        check('All 120 loans have a result', ask('SELECT count(*) FROM results WHERE item_no = 0 AND day = %s', END) == [(120,)], 120)
        days = [date(2025 + (m > 12), (m - 1) % 12 + 1, 1) - timedelta(1) for m in range(12, 24)]; [U.run(DB, d) for d in days]
        table = {date(2026, 6, 30): (771750, 0, 0, 771750), date(2026, 7, 31): (2142000, 345000, 0, 1797000), date(2026, 8, 31): (2142000, 1351000, 0, 791000), date(2026, 9, 30): (2142000, 2019000, 123000, 0), date(2026, 10, 31): (2142000, 2019000, 123000, 0)}
        check('L4328 month by month is the same as in our design document', all(whole('L4328', d)[:4] == v for d, v in table.items()), 'June to October')
        n, bad = ask('SELECT count(*), count(*) FILTER (WHERE explained + not_explained + waiting + cannot_see <> paid) FROM results')[0]; check('T1: the parts add up, for 13 month ends', bad == 0 and n > 3000, f'{n} results')
        bad = ask("""SELECT r.loan_id, r.day FROM results r JOIN loans l USING (loan_id) WHERE item_no = 0 AND loan_type = 'term' AND r.paid <>
                     (SELECT coalesce(sum(CASE direction WHEN 'out' THEN amount ELSE -amount END), 0) FROM payments p WHERE p.loan_id = r.loan_id AND p.paid_on <= r.day)"""); check('V1: every paid rupee is in the result', not bad, 'all term loans, all days')
        bad = ask('SELECT r.loan_id, r.item_no FROM results r, LATERAL unnest(papers) x WHERE item_no > 0 GROUP BY 1, 2, day, x HAVING count(*) > 1') + ask('SELECT r.loan_id, x FROM results r, LATERAL unnest(papers) x WHERE item_no > 0 AND x LIKE %s GROUP BY r.loan_id, r.day, x HAVING count(DISTINCT item_no) > 1', 'P%')
        check('V1: no payment is used for two items', not bad, 'none')
        bad = ask("""SELECT r.loan_id, x FROM results r, LATERAL unnest(papers) x WHERE NOT EXISTS (SELECT 1 FROM payments p WHERE p.payment_id = x AND p.loan_id = r.loan_id AND p.paid_on <= r.day)
                     AND NOT EXISTS (SELECT 1 FROM proofs p WHERE p.proof_id = x AND p.loan_id = r.loan_id AND p.proof_date <= r.day)"""); check('T3: every paper number exists, belongs to this loan, and was known on that day', not bad, ask('SELECT sum(cardinality(papers)) FROM results')[0][0])
        check('T4: no word of blame in any result', not ask("SELECT 1 FROM results WHERE reason || array_to_string(warnings, ' ') ~* 'fraud|cheat|stole|criminal|misuse|suspic'"), 'none')
        before = ask('SELECT md5(string_agg(r::text, chr(10) ORDER BY r::text)) FROM results r'); U.run(DB); check('Same day again gives exactly the same', before == ask('SELECT md5(string_agg(r::text, chr(10) ORDER BY r::text)) FROM results r') and psql("SELECT count(*) FROM history WHERE table_name = 'results'", DB)[1] == '0', 'no change, no history line')
        try: U.run(DB, date(2026, 12, 1)); check('A day without data is refused', False)
        except ValueError as e: check('A day without data is refused', True, e)
        # who sees what
        boss_of = lambda l: ask('SELECT manager_id FROM loans WHERE loan_id = %s', l)[0][0]; secret = sorted({r[0] for r in ask('SELECT loan_id FROM private_signs')})
        sees = [ask('SELECT (SELECT count(*) FROM results WHERE loan_id = %s), (SELECT count(*) FROM private_signs), (SELECT count(*) FROM history WHERE table_name = %s)', l, 'private_signs', who=boss_of(l))[0] for l in secret]
        check('V11: managers see the result, but not the private sign', len(secret) == 4 and all(a > 0 and b == c == 0 for a, b, c in sees), f'{len(secret)} loans'); hint = ask("SELECT 1 FROM results WHERE loan_id = ANY(%s) AND reason || array_to_string(warnings, ' ') ~* 'came back|know this loan|private'", secret)
        check('V11: and the result gives no hint', not hint, 'no hint'); check('Fraud team and audit see the signs; credit risk does not', [len({r[0] for r in ask('SELECT loan_id FROM private_signs', who=w)}) for w in ('FR01', 'AU01', 'CR01')] == [4, 4, 0], '4, 4, 0')
        other = next(m for m, in ask("SELECT staff_id FROM staff WHERE role = 'manager' ORDER BY 1") if m != boss_of('L4328')); check('V8: another manager does not see the result of L4328', not ask('SELECT 1 FROM results WHERE loan_id = %s', 'L4328', who=other), other)

        # ========== 3. Compare with the known answers ==========
        A = R / 'test_loans' / 'open' / 'answers'; rd = lambda n: list(csv.DictReader(open(A / n, encoding='utf-8-sig'))); true = defaultdict(lambda: [0, 0, 0, 0])
        for p in rd('payment_answers.csv'):
            for i, n in enumerate(PARTS): true[p['loan_id']][i] += int(p[n] or 0)
        ours = {r[0]: r[1:] for r in ask('SELECT loan_id, explained, not_explained, waiting, cannot_see, action FROM results WHERE item_no = 0 AND day = %s', END)}
        wrong = [l for l in true if tuple(true[l]) != ours[l][:4]]; check('Money right to the rupee in 79 of 80 term loans. Known difference: L6856', wrong == ['L6856'] and len(true) == 80, wrong)
        answers = {a['loan_id']: a for a in rd('loan_answers.csv')}; act = {l: 'ask' if l in secret else ours[l][4] for l in ours}; wrong = [l for l in answers if answers[l]['expected_action'] != act[l]]
        check('Action right in 119 of 120 loans. Known difference: L4174', wrong == ['L4174'], wrong)
        c = Counter((a['truth'], act[l]) for l, a in answers.items()); print('     |', 'What we flag:', {f'{t}: {x}': n for (t, x), n in sorted(c.items())})

        # ========== 4. New facts arrive ==========
        got = night(tmp, date(2026, 12, 1), proofs=[('N1', 'L4328', 'visit', '01/12/2026', 'bank visitor', '', 'Weighing machine', '9', '', '', 'in place and working')]); U.run(DB); w = whole('L4328', date(2026, 12, 1))
        check('T6: a new visit has a broken date: L4328 is not blamed while the row waits', w[2] == 0 and w[4] == 123000 and w[5] == 'look', w[:6])
        night(tmp, date(2026, 12, 2), proofs=[('N1', 'L4328', 'visit', '2026-12-01', 'bank visitor', '', 'Weighing machine', '4', '', '', 'in place and working')], payments=[('N2', 'L4328', '2026-12-02', 'in', '102500', 'Eagle Summit Supplies', 'AC274932961', 'REFUND')]); U.run(DB); w = whole('L4328', date(2026, 12, 2))
        check('The visit is corrected (4 seen) and money for 5 came back: closed by itself', w[:6] == (2039500, 2039500, 0, 0, 0, 'none'), w[:6]); check('The old days did not change', whole('L4328')[2] == 123000, 'November still says Rs 1,23,000')
        bad = ask('SELECT r.loan_id FROM results r, LATERAL unnest(papers) x WHERE day = %s AND action = %s AND cardinality(papers) = 0', END, 'ask'); check('No question without a paper', not bad, 'none')
    finally: boss(f'DROP DATABASE IF EXISTS {DB} WITH (FORCE)')
print(f'{sum(results)} of {len(results)} passed'); sys.exit(not all(results))
