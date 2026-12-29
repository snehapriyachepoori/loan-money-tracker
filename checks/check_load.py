"""Tests build step 5: only whole and correct deliveries may enter. Works in its own test database, never in the real one.
After every refusal it compares a picture of ALL tables with the picture before.
RUN: python checks/check_load.py      (the database must be running)"""
import csv, json, pathlib, subprocess, sys, tempfile, threading, time
from datetime import date
R = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(R / p) for p in ('app', 'db', 'test_loans')]; sys.dont_write_bytecode = True
import load as L
import make_delivery as M
from database import connect
from setup import make_tables, psql
DB = sys.argv[1] if len(sys.argv) > 1 else 'loans_test_load'; assert DB.startswith('loans_test_')
TODAY, results = date(2026, 12, 2), []


def check(what, ok, seen=''): results.append(bool(ok)); print('Pass' if ok else 'FAIL', '|', what, '|', str(seen)[:170])
def boss(order): ok, _, problem = psql_alone(order); assert ok, problem
def psql_alone(order):                                          # CREATE DATABASE cannot run inside a transaction
    from setup import DOCKER
    p = subprocess.run([DOCKER, 'compose', 'exec', '-T', 'db', 'sh', '-c', 'psql -U "$POSTGRES_USER" -d postgres -v ON_ERROR_STOP=1 -qAtc "$0"', order], cwd=R, capture_output=True, text=True, encoding='utf-8')
    return p.returncode == 0, p.stdout, p.stderr
def ask(q, *a):
    with connect('loan_job', DB) as c: return c.execute(q, a).fetchall()
def picture():
    """Every row of every table, as one checksum for each table. 'loads' is left out: it must remember refusals."""
    with connect('loan_job', DB) as c: return {t: c.execute(f"SELECT count(*), md5(coalesce(string_agg(x::text, '~' ORDER BY x::text), '')) FROM {t} x").fetchone() for t in [*L.FILES, 'set_aside', 'staff']}


T = tempfile.TemporaryDirectory(); TMP = pathlib.Path(T.name); number = 0
def folder():
    global number; number += 1; return TMP / f'd{number}'
def night(rows, day='2026-12-01', first='2026-12-01', control=True):
    """A small delivery: empty files, plus the rows we give. rows = {'payments': [(...), ...]}"""
    f = folder(); f.mkdir()
    for n in L.FILES:
        with open(f / f'{n}.csv', 'w', newline='', encoding='utf-8') as h: csv.writer(h).writerows([[c[0] for c in L.columns(n)], *rows.get(n, [])])
    if control: M.write_control(f, first, day)
    return f
def edit(f, name, old, new): p = f / name; t = p.read_bytes(); assert old in t, old; p.write_bytes(t.replace(old, new, 1)); return f
def refused(what, f, words, today=TODAY):
    before = picture(); got = L.load(f, DB, today); after = picture(); check(what, got[0] == 'refused' and words in got[1] and before == after, got[1] if before == after else 'DATA CHANGED')
def aside(what, table, row, why, number_of_rows=1):
    """One bad row between two good ones: the good ones go in, the bad one waits for a person."""
    global pay; good = [pay_row(), pay_row()]; rows = {'payments': good}; rows.setdefault(table, []); rows[table] = [*rows[table], *row] if table == 'payments' else row
    before = ask('SELECT count(*) FROM payments')[0][0]; got = L.load(night(rows), DB, TODAY); last = ask('SELECT why, line_no FROM set_aside ORDER BY aside_id DESC LIMIT %s', number_of_rows)
    check(what, got[0] == 'loaded' and f'{number_of_rows} set aside' in got[1] and all(why in w for w, _ in last) and ask('SELECT count(*) FROM payments')[0][0] == before + 2, f'{last[0]}; the 2 good rows are in')
pay = 0
def pay_row(**k):
    global pay; pay += 1; r = dict(id=f'T{pay:05d}', loan='L4328', on='2026-12-01', way='out', amount='1000', to='Some Seller', account='AC1', note=''); r.update(k); return tuple(r.values())


try:
    psql_alone(f'DROP DATABASE IF EXISTS {DB} WITH (FORCE)'); boss(f'CREATE DATABASE {DB}'); ok, _, problem = make_tables(DB); assert ok, problem
    first = folder(); M.make(first); managers = sorted({r['officer_id'] for r in csv.DictReader(open(first / 'loans.csv', encoding='utf-8-sig'))})
    check('Before the first file we say "no data"', L.data_status(DB, TODAY)['state'] == 'no data', 'no data')
    refused('Loans whose managers we do not know', first, 'manager_id is not known')
    ok, _, problem = psql('INSERT INTO staff VALUES ' + ','.join(f"('{m}','Practice {m}','manager')" for m in managers), DB); assert ok, problem

    # ---------- good files ----------
    t = time.time(); got = L.load(first, DB, TODAY); check('All 120 practice loans go in', got == ('loaded', '5614 rows: 5614 new, 0 changed, 0 already there, 0 set aside'), f'{got[1]}, in {time.time() - t:.1f} s')
    db = {n: ask(f'SELECT count(*) FROM {n}')[0][0] for n in L.FILES}; file = {n: len(list(csv.reader(open(first / f'{n}.csv', encoding='utf-8-sig')))) - 1 for n in L.FILES}
    check('Every table has as many rows as its file', db == file, sum(db.values()))
    sums = {n: ask(f"SELECT {'+'.join(f'coalesce(sum({c}),0)' for c in cs)} FROM {n}")[0][0] for n, cs in M.MONEY.items()}; note = json.loads((first / 'control.json').read_text())['files']
    check('Every rupee is there', all(sums[n] == note[f'{n}.csv']['total'] for n in sums), f"payments Rs {sums['payments']:,}")
    sent = {r['payment_id']: tuple(r.values()) for r in csv.DictReader(open(first / 'payments.csv', encoding='utf-8-sig'))}
    have = {r[0]: tuple('' if v is None else str(v) for v in r) for r in ask('SELECT payment_id, loan_id, paid_on, direction, amount, party_name, party_account, bank_note FROM payments')}
    check('Each payment is the same as in the file, cell by cell', sent == have, f'{len(have)} payments')
    before = picture(); got = L.load(first, DB, TODAY); check('T2: same delivery again changes nothing', got[0] == 'same' and picture() == before and len(ask("SELECT 1 FROM loads WHERE result='loaded'")) == 1, got[1])
    M.write_control(first, '2025-01-01', '2026-11-30'); got = L.load(first, DB, TODAY); check('Same rows in a new delivery are counted once', '0 new, 0 changed, 5614 already there' in got[1] and picture() == before, got[1])

    # ---------- whole delivery refused ----------
    p = [pay_row(id=f'X{i}') for i in range(10)]; new = lambda **k: night({'payments': p}, **k)
    half = new(); b = (half / 'payments.csv').read_bytes().splitlines(True); (half / 'payments.csv').write_bytes(b''.join(b[:6])); refused('T24: half of the file is missing', half, 'the bank says 10 rows, the file has 5')
    refused('File stops in the middle of a line', edit(new(), 'payments.csv', b'X9,L4328,2026-12-01,out,1000,Some Seller,AC1,', b'X9,L4328,2026-1'), 'damaged')
    refused('One amount is different from the bank total', edit(new(), 'payments.csv', b'1000', b'9000'), 'in total')
    f = new(); (f / 'proofs.csv').unlink(); refused('One file is missing', f, 'files: proofs.csv')
    f = new(); (f / 'extra.csv').write_text('x'); refused('One file too many', f, 'files: extra.csv')
    refused('Control note is missing', new(control=False), 'control.json is missing')
    f = new(); (f / 'control.json').write_text('{"day": '); refused('Control note is broken', f, 'cannot be read')
    f = new(); c = json.loads((f / 'control.json').read_text()); del c['files']['payments.csv']; (f / 'control.json').write_text(json.dumps(c)); refused('Control note forgets the payments', f, '12 files')
    refused('Column names changed', edit(new(), 'payments.csv', b'amount', b'betrag'), 'other columns')
    refused('Two columns changed places', edit(new(), 'payments.csv', b'party_name,party_account', b'party_account,party_name'), 'other columns')
    refused('Not a text file', edit(new(), 'payments.csv', b'Some', b'\xff\xfe\x00'), 'damaged')
    refused('T6: one day is missing between', new(first='2026-12-02', day='2026-12-02'), 'days are missing')
    refused('Older than what we have', new(first='2026-11-01', day='2026-11-29'), 'newer data')
    refused('Data day is tomorrow', new(first='2026-12-01', day='2026-12-03'), 'in the future')
    refused('Too many bad rows (6 of 10)', night({'payments': [*p[:4], *[pay_row(loan='L0000') for _ in range(6)]]}), '6 of 10 rows are bad')
    refused('Folder is empty', (lambda f: (f.mkdir(), f)[1])(folder()), 'control.json is missing')
    check('Every refusal is written down with a reason', ask("SELECT count(*), count(why) FROM loads WHERE result = 'refused'") == [(17, 17)], '17 refusals')
    s = L.data_status(DB, TODAY); check('Status says "old data" and why', s['state'] == 'old data' and s['data_day'] == date(2026, 11, 30) and s['last_refusal'], s['state'])

    # ---------- one bad row waits, the rest goes in ----------
    aside('Payment for an unknown loan', 'payments', [pay_row(loan='L0000')], 'loan_id is not known')
    check('Status is now "fresh", with 1 row waiting', (s := L.data_status(DB, TODAY))['state'] == 'fresh' and s['rows_aside'] == 1 and not s['last_refusal'], s['data_day'])
    aside('Amount below zero', 'payments', [pay_row(amount='-500')], 'amount is not allowed'); aside('Amount is zero', 'payments', [pay_row(amount='0')], 'amount is not allowed')
    aside('Amount written as 1,84,500', 'payments', [pay_row(amount='1,84,500')], 'not a whole number'); aside('Amount with paise', 'payments', [pay_row(amount='99.50')], 'not a whole number')
    aside('Amount is empty', 'payments', [pay_row(amount='')], 'amount is empty'); aside('Payment day in the future', 'payments', [pay_row(on='2026-12-02')], 'in the future')
    aside('Day written as 01/12/2026', 'payments', [pay_row(on='01/12/2026')], 'not a date'); aside('A day that does not exist', 'payments', [pay_row(on='2026-02-30')], 'not a date')
    aside('Direction is neither in nor out', 'payments', [pay_row(way='back')], 'direction is not allowed'); aside('Unknown kind of proof', 'proofs', [('N1', 'L4328', 'rumour', '2026-12-01', 'borrower', '', 'Table', '1', '', '', '')], 'kind is not allowed')
    aside('Repayment has money but no day', 'repayments', [('L4328', '2027-01-15', '5000', '', '5000')], 'do not fit together')
    r = pay_row(); aside('Old payment comes with another amount', 'payments', [('P03019', *sent['P03019'][1:4], '999', *sent['P03019'][5:])], 'different details')
    check('V1: the old payment did not change', ask("SELECT amount FROM payments WHERE payment_id = 'P03019'") == [(184500,)], 'still Rs 1,84,500')
    a = pay_row(); aside('Same number twice in one file, two amounts', 'payments', [a, (*a[:4], '7', *a[5:])], 'twice', 2)
    a = pay_row(); got = L.load(night({'payments': [a, a]}), DB, TODAY); check('Same row twice in one file counts once', '1 new, 0 changed, 1 already there, 0 set aside' in got[1], got[1])
    got = L.load(night({'loans': [('L9999', 'B9999', 'term', '5000', '2026-12-01', 'BR1', managers[0], '0')], 'promises': [('L9999', '1', 'Table', '1', '5000', '', '')]}), DB, TODAY)
    check('A new loan without its borrower waits, and its promise waits too', '2 set aside' in got[1] and ask("SELECT table_name, why FROM set_aside WHERE loan_id = 'L9999' ORDER BY 1") == [('loans', 'borrower_id is not known'), ('promises', 'loan_id is not known')], got[1])

    # ---------- changes and repair ----------
    waiting = ask("SELECT bank_row FROM set_aside WHERE why = 'loan_id is not known'")[0][0]; f = night({'payments': [tuple(('L4328' if c == 'loan_id' else waiting[c]) for c, _, _ in L.columns('payments'))]}); L.load(f, DB, TODAY)
    check('A corrected row closes the waiting one', ask('SELECT fixed_by_load IS NOT NULL FROM set_aside WHERE row_key = %s', waiting['payment_id']) == [(True,)], waiting['payment_id'])
    old = ask("SELECT business_name, owner_name, trade, started_on, address FROM borrowers WHERE borrower_id = 'B4328'")[0]; got = L.load(night({'borrowers': [('B4328', *old, '0000000000')]}), DB, TODAY)
    ok, hist, _ = psql("SELECT who, old_values->>'phone' <> new_values->>'phone' FROM history WHERE table_name = 'borrowers'", DB); check('A changed phone number: updated, and history keeps the old one', '0 new, 1 changed' in got[1] and hist == 'loan_job|t', hist)
    word = "x'); DROP TABLE payments; --"; a = pay_row(note=word); L.load(night({'payments': [a]}), DB, TODAY); check('Dangerous text is stored as plain text', ask('SELECT bank_note FROM payments WHERE payment_id = %s', a[0]) == [(word,)], word)
    words = 'మిషన్ ఆలస్యం, ₹5,000 "late"\nline 2'; L.load(night({'messages': [('L4328', '2026-12-01', 'borrower', words, '')]}), DB, TODAY); check('Telugu, quotes and a new line survive', ask("SELECT accepted FROM messages WHERE text = %s", words) == [(None,)], 'the same text came back')
    L.load(night({'balances': [('B4328', '2026-11-30', '-250')]}), DB, TODAY); check('A balance below zero is allowed', ask('SELECT balance FROM balances') == [(-250,)], '-250')
    check('The loader is the weak user: it cannot delete or change a payment', all(subprocess.run([sys.executable, '-c', f"import sys; sys.path.insert(0, r'{R / 'app'}'); from database import connect\nwith connect('loan_job', '{DB}') as c: c.execute(\"{q}\")"], capture_output=True, text=True).stderr.count('InsufficientPrivilege') for q in ('DELETE FROM payments', 'UPDATE payments SET amount = 1', 'UPDATE set_aside SET why = why')), 'refused 3 times')
    for who, want in (('manager', 0), ('credit_risk', 1)):
        psql(f"INSERT INTO staff VALUES ('Z{who}','Test','{who}')", DB)
        with connect('loan_app', DB) as c: c.execute("SELECT set_config('app.user_id', %s, true)", (f'Z{who}',)); n = c.execute('SELECT count(*) FROM set_aside').fetchone()[0]
        check(f'Waiting rows: {who} sees {"them" if want else "none"}', bool(n) == bool(want), n)

    # ---------- T18: two at once, many rows, sudden stop ----------
    f = night({'payments': [pay_row(), pay_row()]}); answers = []; ts = [threading.Thread(target=lambda: answers.append(L.load(f, DB, TODAY)[0])) for _ in range(5)]; [t.start() for t in ts]; [t.join() for t in ts]
    check('T18: five loads of one delivery at the same moment', sorted(answers) == ['loaded'] + ['same'] * 4, answers)
    big = night({'payments': [pay_row() for _ in range(100_000)]}); before = picture(); start = lambda: subprocess.Popen([sys.executable, '-c', f"import sys; sys.path.insert(0, r'{R / 'app'}'); import load, datetime; print(load.load(r'{big}', '{DB}', datetime.date(2026, 12, 2)))"], stdout=subprocess.PIPE, text=True)
    child = start(); busy = False
    with connect('loan_job', DB) as c:
        c.autocommit = True; end = time.time() + 40
        while not busy and child.poll() is None and time.time() < end: busy = c.execute("SELECT count(*) FROM pg_stat_activity WHERE state = 'active' AND query LIKE 'INSERT INTO \"payments\"%'").fetchone()[0] > 0
    child.kill(); child.wait(); time.sleep(1); check('T18: stopped suddenly while writing 1,00,000 payments: nothing stays', busy and picture() == before, 'killed while writing' if busy else 'WAS NOT WRITING YET')
    t = time.time(); got = L.load(big, DB, TODAY); check('T18: after the stop, the same delivery goes in whole', '100000 new' in got[1], f'{got[1]}, in {time.time() - t:.0f} s')
    check('No row disappeared in any load', ask("SELECT count(*) FROM loads WHERE result = 'loaded' AND rows_loaded + rows_aside <> rows_expected") == [(0,)], f"{ask('SELECT count(*) FROM loads')[0][0]} tries")
finally: psql_alone(f'DROP DATABASE IF EXISTS {DB} WITH (FORCE)'); T.cleanup()
print(f'{sum(results)} of {len(results)} passed'); sys.exit(not all(results))
