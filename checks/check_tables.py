"""Tests build step 3: does the database itself refuse mistakes? We try to break each rule.
Uses a separate database, loans_test, which is made at the start and deleted at the end. The real one is only looked at.
RUN: python checks/check_tables.py      (the database must be running)"""
import concurrent.futures, csv, pathlib, subprocess, sys
R = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / 'db')); sys.dont_write_bytecode = True
from setup import DOCKER, SCHEMA, make_tables, psql, settings
schema = sys.argv[1] if len(sys.argv) > 1 else SCHEMA          # another file and name may be given, to prove that the tests can fail
TEST = sys.argv[2] if len(sys.argv) > 2 else 'loans_test'
assert TEST.startswith('loans_t')
results = []

def boss(sql):          # for things that cannot run inside a transaction
    return subprocess.run([DOCKER, 'compose', 'exec', '-T', 'db', 'sh', '-c', 'psql -U "$POSTGRES_USER" -d postgres -v ON_ERROR_STOP=1 -qAtc "$0"', sql], cwd=R, capture_output=True, text=True, encoding='utf-8')

def as_person(who, *steps):
    """steps: SQL, or a pair (another person, SQL). Everything is undone at the end, so tests do not disturb each other."""
    sql = ''
    for s in steps:
        name, q = s if isinstance(s, tuple) else (who, s)
        user = 'loan_job' if name == 'job' else 'loan_app'
        sql += f"RESET SESSION AUTHORIZATION; SET SESSION AUTHORIZATION {user}; DO $x$ BEGIN PERFORM set_config('app.user_id', '{name}', true); END $x$;\n{q};\n"
    return psql(sql + 'ROLLBACK;', TEST)

def check(rule, what, ok, seen): results.append(ok); print('Pass' if ok else 'FAIL', '|', rule, '|', what, '|', str(seen).split('\n')[0][:110])
def refused(rule, what, expect, who, *steps):
    ok, out, err = as_person(who, *steps); check(rule, what, not ok and expect in err, err.replace('ERROR:  ', '') if not ok else f'ALLOWED: {out}')
def gives(rule, what, want, who, *steps):
    ok, out, err = as_person(who, *steps); check(rule, what, ok and out == want, out if ok else err)

SAMPLE = """
INSERT INTO staff VALUES ('M1','Manager one','manager'),('M2','Manager two','manager'),('C1','Credit one','credit_risk'),('C2','Credit two','credit_risk'),('F1','Fraud one','fraud'),('A1','Audit one','audit'),('O1','Operations one','operations'); INSERT INTO staff VALUES ('X1','Left the bank','credit_risk',false);
INSERT INTO borrowers VALUES ('B1','Shop one','Owner','Garments'),('B2','Shop two','Owner','Garments');
INSERT INTO loans VALUES ('L1','B1','term',500000,'2026-06-01','BR1','M1'),('L2','B2','term',700000,'2026-06-01','BR1','M2');
INSERT INTO payments VALUES ('P1','L1','2026-06-10','out',184500),('P2','L2','2026-06-10','out',90000);
INSERT INTO documents (name, version, page, text) VALUES ('Policy','1',1,'A rule for all'); INSERT INTO documents (name, version, page, loan_id, text) VALUES ('Letter','1',1,'L2','About loan 2');
INSERT INTO follow_ups (loan_id, question, owner_id, due_on) VALUES ('L1','Where are 6 machines?','M1','2026-10-19');
INSERT INTO private_cases (loan_id, why, papers, opened_by) VALUES ('L1','Money came back in a circle','{P1}','C1');
"""
RESULT = "INSERT INTO results VALUES ('L1',{item},'2026-09-30','1',{paid},{e},{n},{w},{c},'{why}','{papers}')"
res = lambda item=0, paid=184500, e=61500, n=123000, w=0, c=0, why='visit saw 3 of 9', papers='{P1}': RESULT.format(**locals())
move = lambda state, more='': f"UPDATE follow_ups SET state = '{state}'{more}"
ANSWERED = [('M1', move('asked')), ('M1', move('answered'))]
CLOSE = ", decision = 'explained', reason = 'machines found', decided_by = "

def rules():
    refused('V1', 'Same payment twice', 'duplicate key', 'job', "INSERT INTO payments VALUES ('P1','L1','2026-06-10','out',184500)")
    refused('V1', 'Payment for an unknown loan', 'foreign key', 'job', "INSERT INTO payments VALUES ('P9','L9','2026-06-10','out',5)")
    refused('V1', 'Payment of 0 rupees', 'violates check', 'job', "INSERT INTO payments VALUES ('P9','L1','2026-06-10','out',0)")
    for q in ('UPDATE payments SET amount = 1', 'DELETE FROM payments', 'TRUNCATE payments'):
        ok, _, err = psql(q, TEST); check('V1', f'Even the boss: {q}', not ok and 'only be added' in err, err.replace('ERROR:  ', ''))
    gives('V2', 'A result that adds up is saved', '123000', 'job', res(), 'SELECT not_explained FROM results')
    refused('V2', 'A result that loses one rupee', 'parts_add_up', 'job', res(n=122999))
    refused('V2', 'A minus number that hides a mistake', 'violates check', 'job', res(e=184501, n=-1))
    refused('V3', 'A result without a paper', 'needs_papers', 'job', res(papers='{}'))
    refused('V3', 'A result without a reason', 'violates check', 'job', res(why=' '))
    refused('V4', 'A decision called "fraud"', 'violates check', 'M1', *ANSWERED, "UPDATE follow_ups SET decision = 'fraud', decided_by = 'M1'")
    gives('V6', '"Cannot see" has its own place', '184500|0', 'job', res(e=0, n=0, c=184500, why='no data that month'), 'SELECT cannot_see, not_explained FROM results')
    gives('V7', 'Two sellers may have the same name', '2', 'job', "INSERT INTO sellers VALUES ('AC1','Lotus Tools'),('AC2','Lotus Tools')", 'SELECT count(*) FROM sellers')
    refused('V7', 'One account cannot be two sellers', 'duplicate key', 'job', "INSERT INTO sellers VALUES ('AC1','Lotus Tools'),('AC1','Bright Tools')")
    gives('C1', 'A promise with no date marks itself', 't|f', 'job', "INSERT INTO promises VALUES ('L1',1,'Sewing machine',1,5,'S',NULL),('L1',2,'Sewing machine',1,5,'S','2026-08-01')", "SELECT string_agg(incomplete::text, '|' ORDER BY item_no) FROM (SELECT item_no, CASE WHEN incomplete THEN 't' ELSE 'f' END AS incomplete FROM promises) x")
    refused('C1', 'Nobody can hide that mark', 'incomplete', 'job', "INSERT INTO promises VALUES ('L1',1,'Sewing machine',1,5,'S',NULL,false)")
    refused('Data', 'Money came back without a day', 'violates check', 'job', "INSERT INTO repayments VALUES ('L1','2026-07-01',100,NULL,100)")
    load = "INSERT INTO loads (file_name, fingerprint, data_day, rows_expected, rows_loaded, rows_aside, result) VALUES ('f','abc','2026-06-01',10,{},{},'loaded')"
    refused('Data', 'The same file twice', 'same_file_once', 'job', load.format(9, 1), load.format(9, 1))
    refused('Data', 'A load that lost a row', 'violates check', 'job', load.format(9, 0))

def seeing():
    see = 'SELECT string_agg(loan_id, \',\' ORDER BY loan_id) FROM loans'
    for who, want, name in (('M1', 'L1', 'Manager sees only own loans'), ('M2', 'L2', 'The other manager too'), ('C1', 'L1,L2', 'Credit risk sees all'), ('A1', 'L1,L2', 'Audit sees all'),
                            ('F1', 'L1', 'Fraud team sees only loans with a private case'), ('O1', '', 'Operations: nothing yet (build step 9)'), ('X1', '', 'A person who left sees nothing'), ('', '', 'Not signed in sees nothing')):
        gives('V8', name, want, who, see)
    gives('V8', 'Manager one asks directly for loan L2', '0|0|0', 'M1', "SELECT (SELECT count(*) FROM payments WHERE loan_id='L2'), (SELECT count(*) FROM borrowers WHERE borrower_id='B2'), (SELECT count(*) FROM documents WHERE loan_id='L2')")
    refused('V8', 'Manager one asks a question about L2', 'row-level security', 'M1', "INSERT INTO follow_ups (loan_id, question, owner_id, due_on) VALUES ('L2','x','M1','2026-10-19')")
    refused('V8', 'Audit tries to write', 'row-level security', 'A1', "INSERT INTO follow_ups (loan_id, question, owner_id, due_on) VALUES ('L1','x','M1','2026-10-19')")
    gives('V11', 'Manager and private cases: rows, and rows in history', '0|0', 'M1', "SELECT (SELECT count(*) FROM private_cases), (SELECT count(*) FROM history WHERE table_name='private_cases')")
    gives('V11', 'Fraud team and audit do see them', '1|1', 'F1', "SELECT (SELECT count(*) FROM private_cases), (SELECT count(*) FROM history WHERE table_name='private_cases')")
    refused('V11', 'Manager cannot open a private case', 'row-level security', 'M1', "INSERT INTO private_cases (loan_id, why, papers, opened_by) VALUES ('L1','x','{P1}','M1')")
    refused('Users', 'The app cannot change a payment', 'permission denied', 'C1', 'UPDATE payments SET amount = 1')
    refused('Users', 'The app cannot delete a question', 'permission denied', 'C1', 'DELETE FROM follow_ups')
    refused('Users', 'The nightly job cannot read private cases', 'permission denied', 'job', 'SELECT * FROM private_cases')
    ok, out, _ = psql("SELECT count(*) FROM pg_roles WHERE rolname IN ('loan_app','loan_job') AND (rolsuper OR rolbypassrls OR rolcreaterole OR rolcreatedb)", TEST); check('Users', 'App and job have no boss powers', ok and out == '0', out)
    ok, out, _ = psql("SELECT (SELECT count(*) FROM pg_class WHERE relkind='r' AND relnamespace='public'::regnamespace AND NOT relrowsecurity), (SELECT count(*) FROM information_schema.role_table_grants WHERE grantee IN ('loan_app','loan_job') AND privilege_type IN ('DELETE','TRUNCATE'))", TEST); check('Users', 'No table without a row lock; nobody may delete', ok and out == '0|0', out)

def following():
    ask = "INSERT INTO follow_ups (loan_id, question, owner_id, due_on) VALUES ('L1','x',{},{})"
    refused('C2', 'A question without an owner', '"owner_id"', 'M1', ask.format('NULL', "'2026-10-19'"))
    refused('C2', 'A question without a date', '"due_on"', 'M1', ask.format("'M1'", 'NULL'))
    gives('V10', 'Two people close it: this must work', 'closed', 'M1', *ANSWERED, move('answered', CLOSE + "'M1'"), ('C1', move('closed', ", checked_by = 'C1'")), 'SELECT state FROM follow_ups')
    refused('V10', 'One person decides and closes', 'two_people', 'M1', *ANSWERED, move('closed', CLOSE + "'M1', checked_by = 'M1'"))
    refused('V10', 'Closing with no second person', 'two_people', 'M1', *ANSWERED, move('closed', CLOSE + "'M1'"))
    refused('V10', 'Signing with another person\'s name', 'your own name', 'M1', *ANSWERED, move('closed', CLOSE + "'M1', checked_by = 'C1'"))
    refused('V10', 'Changing a decision while closing it', 'your own name', 'M1', *ANSWERED, move('answered', CLOSE + "'M1'"), ('C1', move('closed', ", checked_by = 'C1', decision = 'not recovered'")))
    refused('V10', 'The nightly job closes a question', 'only a person', 'job', *ANSWERED, ('M1', move('answered', CLOSE + "'M1'")), ('job', move('closed')))
    refused('Moves', 'Jumping from new to closed', 'not allowed', 'M1', move('closed', CLOSE + "'M1'"))
    refused('Moves', 'A person moves it higher', 'only the clock', 'M1', move('higher'))
    gives('Moves', 'The clock moves a forgotten question higher', 'higher', 'job', move('higher'), 'SELECT state FROM follow_ups')
    refused('Moves', 'Accepting a delay without a reason', 'watching_needs_reason', 'M1', *ANSWERED, move('watching'))
    refused('Moves', 'Starting a question as closed', 'start as new', 'M1', "INSERT INTO follow_ups (loan_id, question, owner_id, due_on, state) VALUES ('L1','x','M1','2026-10-19','closed')")
    gives('V9', 'History keeps who, before and after', 'M1|new|asked', 'M1', move('asked'), "SELECT who, old_values->>'state', new_values->>'state' FROM history WHERE action = 'UPDATE' AND table_name = 'follow_ups'")
    refused('V9', 'The app writes a false history line', 'permission denied', 'C1', "INSERT INTO history (who, db_user, table_name, action) VALUES ('M1','x','x','x')")
    for q in ("UPDATE history SET who = 'x'", 'DELETE FROM history', 'TRUNCATE history'):
        ok, _, err = psql(q, TEST); check('V9', f'Even the boss: {q}', not ok and 'only be added' in err, err.replace('ERROR:  ', ''))

def practice_data():
    """All 120 open practice loans must fit, loaded by the weak nightly user. Never the locked loans, never the answers."""
    d = R / 'test_loans' / 'open' / 'data'; text = lambda n: (d / f'{n}.csv').read_text(encoding='utf-8-sig')
    names = [f.stem for f in sorted(d.glob('*.csv'))]; rows = {n: list(csv.DictReader(text(n).splitlines())) for n in names}
    managers = sorted({r['officer_id'] for r in rows['loans']})
    sql = 'INSERT INTO staff VALUES ' + ','.join(f"('{m}','Practice officer {m}','manager')" for m in managers) + ';\nSET SESSION AUTHORIZATION loan_job;\n'
    for n in names: sql += f"CREATE TEMP TABLE raw_{n} ({', '.join(c + ' text' for c in rows[n][0])});\nCOPY raw_{n} FROM STDIN (FORMAT csv, HEADER);\n{text(n).strip()}\n\\.\n"
    sql += """INSERT INTO borrowers SELECT borrower_id, business_name, owner_name, trade, started_on::date, address, phone FROM raw_borrowers;
INSERT INTO sellers SELECT account_no, seller_name, owner_name, started_on::date, address, phone FROM raw_sellers;
INSERT INTO loans SELECT loan_id, borrower_id, loan_type, approved_amount::bigint, approved_on::date, branch, officer_id, times_renewed::int FROM raw_loans;
INSERT INTO promises SELECT loan_id, item_no::int, item, quantity::int, agreed_amount::bigint, seller_name, expected_by::date FROM raw_promises;
INSERT INTO payments SELECT payment_id, loan_id, paid_on::date, direction, amount::bigint, party_name, party_account, bank_note FROM raw_payments;
INSERT INTO proofs SELECT proof_id, loan_id, kind, proof_date::date, given_by, seller_name, item, quantity::int, amount::bigint, coalesce(string_to_array(serial_numbers, ';'), '{}'), what_was_seen FROM raw_proofs;
INSERT INTO messages (loan_id, sent_on, from_whom, text, accepted) SELECT loan_id, sent_on::date, from_whom, text, bank_accepted = 'yes' FROM raw_messages;
INSERT INTO confirmations SELECT loan_id, contacted_on::date, result FROM raw_confirmations;
INSERT INTO repayments SELECT loan_id, due_on::date, amount_due::bigint, paid_on::date, amount_paid::bigint FROM raw_repayments;
INSERT INTO monthly_figures SELECT loan_id, (month || '-01')::date, sales_this_year::bigint, sales_last_year::bigint, stock_reported::bigint FROM raw_monthly_figures;
INSERT INTO usual_prices SELECT item, low_price::bigint, high_price::bigint FROM raw_usual_prices;
"""
    sql += 'SELECT ' + ", ".join(f'(SELECT count(*) FROM {n})' for n in names) + ', (SELECT sum(amount) FROM payments), (SELECT count(*) FROM promises WHERE expected_by IS NULL);\nROLLBACK;'
    ok, out, err = psql(sql, TEST + '_data')
    want = '|'.join(map(str, [*(len(rows[n]) for n in names), sum(int(p['amount']) for p in rows['payments']), sum(not p['expected_by'] for p in rows['promises'])]))
    check('Data', 'All practice rows and every rupee fit', ok and out == want, f"{sum(map(len, rows.values())):,} rows, Rs {sum(int(p['amount']) for p in rows['payments']):,}" if ok and out == want else err or out)

def sign_in():
    for user, key in (('loan_app', 'APP_DB_PASSWORD'), ('loan_job', 'JOB_DB_PASSWORD')):
        go = lambda pw: subprocess.run([DOCKER, 'compose', 'exec', '-T', '-e', f'PGPASSWORD={pw}', 'db', 'sh', '-c', f'psql -h "$(hostname -i)" -U {user} -d loans -Atc "SELECT count(*) FROM loans"'], cwd=R, capture_output=True, text=True)
        good, bad = go(settings().get(key, '')), go('wrong'); check('Users', f'{user} signs in to the real database; a wrong password is refused', good.returncode == 0 and bad.returncode != 0, good.stderr or 'as it should')

try:
    for db in (TEST, TEST + '_data'):
        boss(f'DROP DATABASE IF EXISTS {db}'); p = boss(f'CREATE DATABASE {db}'); assert p.returncode == 0, p.stderr
        ok, _, err = make_tables(db, schema); assert ok, err
    ok, _, err = psql(SAMPLE, TEST); assert ok, err
    with concurrent.futures.ThreadPoolExecutor(4) as pool:                    # four groups at the same time, to save waiting
        for job in [pool.submit(g) for g in (rules, seeing, following, practice_data)]: job.result()
    if schema == SCHEMA:
        sign_in(); cols = "SELECT string_agg(table_name || column_name || data_type, ',' ORDER BY table_name, column_name) FROM information_schema.columns WHERE table_schema = 'public'"
        a, b = psql(cols), psql(cols, TEST); check('Data', 'The real database has the same tables as the tested file', a[0] and a[1] == b[1] != '', 'same')
finally:
    for db in (TEST, TEST + '_data'): boss(f'DROP DATABASE IF EXISTS {db}')
print(f'{sum(results)} of {len(results)} passed'); sys.exit(not all(results))
