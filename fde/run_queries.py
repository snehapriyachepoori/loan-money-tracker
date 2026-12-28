"""Loads the OPEN practice tables into a temporary database and runs the queries of step 1 and step 2.
Writes 01_query_results.md and 02_evidence_results.md. It never reads the answers folder."""
import csv, pathlib, re, sqlite3
HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE.parent / 'test_loans' / 'open' / 'data'
NUMBERS = {'approved_amount', 'times_renewed', 'item_no', 'quantity', 'agreed_amount', 'amount', 'amount_due', 'amount_paid',
           'sales_this_year', 'sales_last_year', 'stock_reported', 'low_price', 'high_price'}

def load():
    db = sqlite3.connect(':memory:')
    db.execute('CREATE TABLE all_columns (table_name TEXT, column_name TEXT)')
    for f in sorted(DATA.glob('*.csv')):
        rows = list(csv.reader(open(f, encoding='utf-8-sig'))); head = rows[0]
        db.execute(f"CREATE TABLE {f.stem} ({', '.join(c + (' REAL' if c in NUMBERS else ' TEXT') for c in head)})")
        db.executemany(f"INSERT INTO {f.stem} VALUES ({','.join('?' * len(head))})", [[v if v != '' else None for v in r] for r in rows[1:]])
        db.executemany('INSERT INTO all_columns VALUES (?, ?)', [(f.stem, c) for c in head])
    db.execute('CREATE TABLE proof_serials (loan_id TEXT, serial TEXT)')   # one row for each serial number
    for loan, text in db.execute('SELECT loan_id, serial_numbers FROM proofs WHERE serial_numbers IS NOT NULL').fetchall():
        db.executemany('INSERT INTO proof_serials VALUES (?, ?)', [(loan, s.strip()) for s in text.split(';')])
    return db

def show(v):
    if v is None: return ''
    return f'{v:,.0f}' if isinstance(v, float) and v == int(v) else str(v)

def run_file(db, sql_name, result_name):
    parts = re.split(r'^-- (Q\d+) \| (.+)$', (HERE / sql_name).read_text(encoding='utf-8'), flags=re.M)
    db.executescript(parts[0])   # helper tables, if the file has any
    out = ['# Query results', '', f'Made by `python fde/run_queries.py` from the open practice loans, using `{sql_name}`. Do not edit by hand.', '']
    for q, title, sql in zip(parts[1::3], parts[2::3], parts[3::3]):
        cur = db.execute(sql); head = [d[0] for d in cur.description]; rows = cur.fetchall()
        out += [f'## {q}. {title}', '', '| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)]
        out += ['| ' + ' | '.join(show(v) for v in r) + ' |' for r in rows] or ['| ' + ' | '.join(['none'] + [''] * (len(head) - 1)) + ' |']
        out.append('')
    (HERE / result_name).write_text('\n'.join(out), encoding='utf-8', newline='\n')
    return len(parts) // 3

def main():
    db = load()
    print(sum(run_file(db, f'{n}_queries.sql', r) for n, r in (('01_audit', '01_query_results.md'), ('02_evidence', '02_evidence_results.md'))), 'queries done')

if __name__ == '__main__': main()
