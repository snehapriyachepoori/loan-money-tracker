"""Plays the three practice months inside a real test database, as the real people, and compares the end with the answers.
Night: the weak job user moves forgotten questions. Day: people act through the weak app user. Nobody acts as the boss.
RUN: python checks/check_follow_up_data.py      (the database must be running)"""
import csv, pathlib, subprocess, sys
from datetime import date, timedelta as td
R = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / 'db')); sys.dont_write_bytecode = True
from setup import DOCKER, make_tables, psql
from practice_rows import load_sql
TEST = sys.argv[2] if len(sys.argv) > 2 else 'loans_test_follow'; assert TEST.startswith('loans_test_'); F = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else R / 'test_loans' / 'follow_up'
rd = lambda p: list(csv.DictReader(open(F / f'{p}.csv', encoding='utf-8-sig')))
v = lambda x: 'NULL' if x in ('', None) else "'" + str(x).replace("'", "''") + "'"
row = lambda r, *k: '(' + ','.join(v(r[c]) for c in k) + ')'
results = []
def check(what, ok, seen): results.append(ok); print('Pass' if ok else 'FAIL', '|', what, '|', str(seen).split('\n')[0][:150])
def boss(sql): return subprocess.run([DOCKER, 'compose', 'exec', '-T', 'db', 'sh', '-c', 'psql -U "$POSTGRES_USER" -d postgres -v ON_ERROR_STOP=1 -qAtc "$0"', sql], cwd=R, capture_output=True, text=True, encoding='utf-8')
BOSS, JOB = 'RESET SESSION AUTHORIZATION;\n', 'RESET SESSION AUTHORIZATION; SET SESSION AUTHORIZATION loan_job;\n'
person = lambda who: f"RESET SESSION AUTHORIZATION; SET SESSION AUTHORIZATION loan_app; DO $x$ BEGIN PERFORM set_config('app.user_id', '{who}', true); END $x$;\n"

staff, Q, acts = rd('data/staff'), rd('data/questions'), rd('data/actions'); assert [q['question_no'] for q in Q] == [f'Q{i:03d}' for i in range(1, len(Q) + 1)]
num = lambda q: int(q[1:])
sql, old = load_sql('INSERT INTO staff VALUES ' + ','.join(row(s, 'staff_id', 'name', 'role') for s in staff) + ';')
sql += BOSS + 'CREATE TEMP TABLE tried (action_no text, ok boolean, why text); GRANT INSERT ON tried TO loan_app; CREATE TEMP TABLE next_owner (id bigint, staff_id text); GRANT SELECT ON next_owner TO loan_job;\n'
sql += 'INSERT INTO next_owner VALUES ' + ','.join(f"({num(q['question_no'])},{v(q['next_owner'])})" for q in Q) + ';\n' + JOB
sql += 'INSERT INTO repayments VALUES ' + ','.join(row(r, 'loan_id', 'due_on', 'amount_due', 'paid_on', 'amount_paid') for r in rd('data/repayments')) + ';\n'
sql += 'INSERT INTO balances VALUES ' + ','.join(row(b, 'borrower_id', 'day', 'balance') for b in rd('data/balances')) + ';\n'
SET = {'ask': "state='asked'", 'answer': "state='answered'", 'paper came': "state='answered'", 'accept new date': "state='watching', due_on={due_on}, reason={reason}", 'open again': "state='new', due_on={due_on}, reason={reason}",
       'decide': "decision={decision}, reason={reason}, decided_by={who}", 'close': "state='closed', checked_by={who}", 'hand over': 'owner_id={new_owner}'}
on = lambda rows, col, d: [r for r in rows if r[col] == d]
msgs, pays, prf, secret, change = (rd('data/' + n) for n in ('new_messages', 'new_payments', 'new_proofs', 'private_cases', 'manager_changes'))
day = date(2026, 12, 1)
while day <= date(2027, 2, 28):
    d = str(day); sql += JOB + f"""UPDATE follow_ups f SET state='higher', owner_id=n.staff_id, due_on=due_on+9 FROM next_owner n WHERE n.id=f.follow_up_id AND state IN ('new','asked','answered') AND due_on<'{d}';
UPDATE follow_ups SET state='new', due_on=due_on+7 WHERE state='watching' AND due_on<'{d}';\n"""
    for c in on(change, 'day', d): sql += f"UPDATE loans SET manager_id={v(c['new_manager'])} WHERE loan_id={v(c['loan_id'])};\n"
    for p in on(pays, 'paid_on', d): sql += 'INSERT INTO payments VALUES ' + row(p, 'payment_id', 'loan_id', 'paid_on', 'direction', 'amount', 'party_name', 'party_account', 'bank_note') + ';\n'
    for p in on(prf, 'proof_date', d): sql += f"INSERT INTO proofs VALUES ({v(p['proof_id'])},{v(p['loan_id'])},{v(p['kind'])},'{d}',{v(p['given_by'])},{v(p['seller_name'])},{v(p['item'])},{v(p['quantity'])},NULL,coalesce(string_to_array({v(p['serial_numbers'])},';'),'{{}}'),{v(p['what_was_seen'])});\n"
    for q in on(Q, 'raised_on', d): sql += f"INSERT INTO follow_ups (loan_id, item_no, question, amount, owner_id, due_on) VALUES {row(q, 'loan_id', 'item_no', 'question', 'amount', 'owner_id', 'due_on')};\n"
    for m in on(msgs, 'sent_on', d): sql += f"INSERT INTO messages (loan_id, sent_on, from_whom, text, accepted, accepted_by) VALUES ({v(m['loan_id'])},'{d}',{v(m['from_whom'])},{v(m['text'])},{'true' if m['bank_accepted'] == 'yes' else 'NULL'},{v(m['accepted_by'])});\n"
    for s in on(staff, 'left_on', d): sql += BOSS + f"UPDATE staff SET active=false WHERE staff_id={v(s['staff_id'])};\n"
    for c in on(secret, 'day', d): sql += person(c['opened_by']) + f"INSERT INTO private_cases (loan_id, why, papers, opened_by) VALUES ({v(c['loan_id'])},{v(c['why'])},string_to_array({v(c['papers'])},';'),{v(c['opened_by'])});\n"
    for a in on(acts, 'day', d):
        change_to = SET[a['action']].format(**{k: v(x) for k, x in a.items()})
        sql += person(a['who']) + f"DO $x$ DECLARE n int; BEGIN UPDATE follow_ups SET {change_to} WHERE follow_up_id={num(a['question_no'])}; GET DIAGNOSTICS n = ROW_COUNT; INSERT INTO tried VALUES ('{a['action_no']}', n = 1, CASE WHEN n = 0 THEN 'this person does not see the question' END); EXCEPTION WHEN OTHERS THEN INSERT INTO tried VALUES ('{a['action_no']}', false, SQLERRM); END $x$;\n"
    day += td(1)
hidden = next(c['loan_id'] for c in secret if c['loan_id'] == 'L1435'); boss_of = next(q['owner_id'] for q in Q if q['loan_id'] == hidden)
sql += person(boss_of) + f"""SELECT 'manager', (SELECT count(*) FROM follow_ups WHERE loan_id='{hidden}'), (SELECT count(*) FROM private_cases), (SELECT count(*) FROM history WHERE table_name='private_cases');\n"""
sql += person('CR01') + "SELECT 'silent', (SELECT count(*) FROM follow_ups WHERE loan_id IN ('L1679','L7461','L7930','L8563'));\n"
sql += BOSS + """SELECT 'end', follow_up_id, loan_id, state, owner_id, due_on, coalesce(decision,''), CASE WHEN state<>'closed' AND due_on<'2027-02-28' THEN 'yes' ELSE 'no' END FROM follow_ups ORDER BY 2;
SELECT 'no', action_no, why FROM tried WHERE NOT ok ORDER BY action_no;
SELECT 'clock', count(*) FROM history WHERE table_name='follow_ups' AND who='loan_job' AND action='UPDATE';
SELECT 'people', count(*) FROM history WHERE table_name='follow_ups' AND who<>'loan_job';
SELECT 'rows', (SELECT count(*) FROM payments), (SELECT count(*) FROM proofs), (SELECT count(*) FROM repayments), (SELECT count(*) FROM balances), (SELECT count(*) FROM messages);
ROLLBACK;"""
try:
    boss(f'DROP DATABASE IF EXISTS {TEST}'); p = boss(f'CREATE DATABASE {TEST}'); assert p.returncode == 0, p.stderr
    ok, _, problem = make_tables(TEST); assert ok, problem
    ok, out, problem = psql(sql, TEST)
finally: boss(f'DROP DATABASE IF EXISTS {TEST}')
check('Every row of the three months fits the tables', ok, 'yes' if ok else problem)
if ok:
    got = [l.split('|') for l in out.splitlines()]; pick = lambda k: [l[1:] for l in got if l[0] == k]
    want = [[str(num(e['question_no'])), e['loan_id'], e['state'], e['owner_id'], e['due_on'], e['decision'], e['overdue']] for e in rd('answers/end_states')]
    bad = [(g, w) for g, w in zip(pick('end'), want) if g != w]; check('Every question ends as the answers say', not bad and len(pick('end')) == len(want), bad[:1] or f'{len(want)} of {len(want)}')
    no = {l[0]: l[1] for l in pick('no')}; check('The database refuses only the wrong actions', list(no) == [r['action_no'] for r in rd('answers/refused_actions')], '; '.join(f'{k}: {x}' for k, x in no.items()))
    check('The clock moves only forgotten questions', pick('clock') == [[str(len(rd('answers/clock_moves')))]], pick('clock')[0][0] + ' moves')
    check('History kept every accepted action', pick('people') == [[str(len(acts) - len(no))]], pick('people')[0][0] + ' lines')
    check('The manager sees the normal question, but not the private case', pick('manager') == [['1', '0', '0']], pick('manager')[0])
    check('Four secret loans have no question at all', pick('silent') == [['0']], pick('silent')[0])
    n = [len(old['payments']) + len(pays), len(old['proofs']) + len(prf), len(old['repayments']) + len(rd('data/repayments')), len(rd('data/balances')), len(old['messages']) + len(msgs)]; check('No row is lost', pick('rows') == [[str(x) for x in n]], n)
print(f'{sum(results)} of {len(results)} passed'); sys.exit(not all(results))
