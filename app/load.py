"""Loads one delivery from the bank: a folder with 12 csv files and control.json (the bank's own counts and totals).
Everything goes in, or nothing. A few bad rows are set aside for a person, never guessed and never lost.

RUN: python app/load.py <folder>     loads the folder
     python app/load.py              says how old our data is"""
import csv, hashlib, io, json, pathlib, re, sys
from collections import Counter
from datetime import date, timedelta
import psycopg
from psycopg import sql
from psycopg.types.json import Jsonb
from database import connect

MAX_ASIDE = 0.05        # more bad rows than this = the whole delivery is refused. Our proposal; a real bank decides
FEW = 5                 # in one small file, fewer than 5 bad rows do not stop the night

# For each file: the key, may an old row change, and the columns as "name in file : kind : name in table (if different)".
# past = a day that cannot be after the data day. day = may be in the future.
FILES = {
    'borrowers':       ('borrower_id', True, 'borrower_id:text business_name:text owner_name:text trade:text started_on:past address:text phone:text'),
    'sellers':         ('account_no', True, 'seller_name:text owner_name:text started_on:past address:text phone:text account_no:text'),
    'loans':           ('loan_id', True, 'loan_id:text borrower_id:text loan_type:text approved_amount:money approved_on:past branch:text officer_id:text:manager_id times_renewed:count'),
    'promises':        ('loan_id item_no', True, 'loan_id:text item_no:count item:text quantity:count agreed_amount:money seller_name:text expected_by:day'),
    'payments':        ('payment_id', False, 'payment_id:text loan_id:text paid_on:past direction:text amount:money party_name:text party_account:text bank_note:text'),
    'proofs':          ('proof_id', True, 'proof_id:text loan_id:text kind:text proof_date:past given_by:text seller_name:text item:text quantity:count amount:money serial_numbers:list what_was_seen:text'),
    'messages':        ('loan_id sent_on from_whom text', False, 'loan_id:text sent_on:past from_whom:text text:text bank_accepted:yes:accepted'),
    'confirmations':   ('loan_id contacted_on', False, 'loan_id:text contacted_on:past result:text'),
    'repayments':      ('loan_id due_on', True, 'loan_id:text due_on:day amount_due:money paid_on:past amount_paid:money'),
    'monthly_figures': ('loan_id month', True, 'loan_id:text month:month sales_this_year:money sales_last_year:money stock_reported:money'),
    'usual_prices':    ('item', True, 'item:text low_price:money high_price:money'),
    'balances':        ('borrower_id day', True, 'borrower_id:text day:past balance:money'),
}                       # the order matters: a loan needs its borrower first
TYPES = {'text': 'text', 'past': 'date', 'day': 'date', 'month': 'date', 'money': 'bigint', 'count': 'int', 'list': 'text[]', 'yes': 'boolean'}


class Refused(Exception): """The whole delivery is not good enough."""
class BadCell(Exception): """One row is not good enough."""


def columns(name):
    """Gives [(name in file, kind, name in table), ...]"""
    return [(c.split(':') + [c.split(':')[0]])[:3] for c in FILES[name][2].split()]


# ---------- 1. Read, without the database ----------
def a_day(text):
    if not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', text): raise ValueError
    return date.fromisoformat(text)


def read_cell(column, kind, text, data_day):
    """Text to a real value. We never guess: '1,84,500', '3/4/26' or 'today' is refused, not repaired."""
    if text == '': return [] if kind == 'list' else None
    if kind == 'text': return text
    if kind == 'list': return text.split(';')
    if kind == 'yes':
        if text not in ('yes', 'no'): raise BadCell(f'{column} is not yes or no')
        return text == 'yes'
    if kind in ('money', 'count'):
        if not re.fullmatch(r'-?[0-9]{1,15}' if kind == 'money' else r'-?[0-9]{1,9}', text): raise BadCell(f'{column} is not a whole number')
        return int(text)
    try: d = a_day(text + '-01' if kind == 'month' else text)
    except ValueError: raise BadCell(f'{column} is not a date')
    if kind != 'day' and d > data_day: raise BadCell(f'{column} is in the future')
    return d


def read_control(raw):
    """The bank's control note: which days, and how many rows and rupees each file must have."""
    try:
        note = json.loads(raw.decode('utf-8-sig')); first, last, files = a_day(note['from_day']), a_day(note['day']), note['files']
        good = all(type(files[f][k]) is int for f in files for k in ('rows', 'total'))
    except (ValueError, KeyError, TypeError, AttributeError, UnicodeDecodeError): raise Refused('control.json cannot be read')
    if not good or first > last: raise Refused('control.json has wrong values')
    if set(files) != {f'{n}.csv' for n in FILES}: raise Refused('control.json does not name exactly our 12 files')
    return first, last, files


def read_file(name, raw, control):
    """Gives the rows as text. Refuses if the file is not exactly what the bank says it sent."""
    want, file = [c[0] for c in columns(name)], f'{name}.csv'
    try:
        text = raw.decode('utf-8-sig'); lines = list(csv.reader(io.StringIO(text, newline=''), strict=True))
    except (UnicodeDecodeError, csv.Error): raise Refused(f'{file} is damaged')
    if '\0' in text or not lines or any(len(l) != len(want) for l in lines): raise Refused(f'{file} is damaged')
    if lines[0] != want: raise Refused(f'{file} has other columns than we agreed')
    rows = [dict(zip(want, l)) for l in lines[1:]]
    if len(rows) != control['rows']: raise Refused(f"{file}: the bank says {control['rows']} rows, the file has {len(rows)}")
    total = sum(int(r[c]) for r in rows for c, kind, _ in columns(name) if kind == 'money' and re.fullmatch(r'-?[0-9]{1,15}', r[c]))
    if total != control['total']: raise Refused(f"{file}: the bank says Rs {control['total']} in total, the file has Rs {total}")
    return rows


# ---------- 2. Put one file in ----------
def in_words(e):
    """The database's answer in plain words. Never the values: this text is seen by many people."""
    d = e.diag; name = (d.constraint_name or '').removeprefix(f'{d.table_name}_')
    if e.sqlstate == '23502': return f'{d.column_name} is empty'
    if e.sqlstate == '23503': return f"{name.removesuffix('_fkey')} is not known"
    if e.sqlstate == '23514': return f"{name.removesuffix('_check')} is not allowed" if name not in ('check', '') else 'the values do not fit together'
    return 'the database refused this row'


def put(cur, order, lines):
    """Tries all lines together. If the database refuses, it cuts them in half again and again, until the bad line is alone."""
    if not lines: return {}
    try:
        with cur.connection.transaction(): cur.execute(order, (lines,))
        return {}
    except (psycopg.IntegrityError, psycopg.DataError) as e:
        if len(lines) == 1: return {lines[0]: in_words(e)}
    half = len(lines) // 2
    return {**put(cur, order, lines[:half]), **put(cur, order, lines[half:])}


def load_file(cur, name, rows, data_day):
    """Gives (counts, {line: why it was set aside}, {line: key})."""
    key, may_change, _ = FILES[name]; key = key.split(); cols = columns(name); names = [c[2] for c in cols]
    good, aside, keys, seen, same_in_file = {}, {}, {}, {}, 0
    for line, r in enumerate(rows, 2):                                  # line 1 is the header
        keys[line] = ' | '.join(r[c] for c, _, t in cols if t in key)
        try: value = tuple(read_cell(c, kind, r[c], data_day) for c, kind, _ in cols)
        except BadCell as e: aside[line] = str(e); value = None
        if keys[line] in seen:                                          # the same number twice in one file
            first = seen[keys[line]]
            if value is not None and good.get(first) == value: same_in_file += 1; continue
            for x in (first, line): good.pop(x, None); aside.setdefault(x, 'this number is in the file twice, with different details')
            continue
        seen[keys[line]] = line
        if value is not None: good[line] = value

    I = sql.Identifier; table = I(name); listed = lambda p, cs: sql.SQL(', ').join(sql.SQL('{}.{}').format(I(p), I(c)) for c in cs)
    cur.execute(sql.SQL('CREATE TEMP TABLE s (line int PRIMARY KEY, {}) ON COMMIT DROP').format(
        sql.SQL(', ').join(sql.SQL('{} {}').format(I(t), sql.SQL(TYPES[kind])) for _, kind, t in cols)))
    with cur.copy(sql.SQL('COPY s (line, {}) FROM STDIN').format(sql.SQL(', ').join(map(I, names)))) as c:
        for line, value in good.items(): c.write_row((line, *value))
    # which of them do we have already, and are they the same?
    match = sql.SQL(' AND ').join(sql.SQL('s.{0} = t.{0}').format(I(k)) for k in key)
    cur.execute(sql.SQL('SELECT s.line, ROW({}) IS NOT DISTINCT FROM ROW({}) FROM s JOIN {} t ON {}').format(listed('s', names), listed('t', names), table, match))
    have = dict(cur.fetchall()); other = [n for n, same in have.items() if not same]
    if not may_change: aside |= {n: 'this came before with different details' for n in other}
    new = [n for n in good if n not in have]; change = other if may_change else []
    order = sql.SQL('INSERT INTO {} ({}) SELECT {} FROM s WHERE line = ANY(%s)').format(table, sql.SQL(', ').join(map(I, names)), listed('s', names))
    bad = put(cur, order, new)
    rest = [n for n in names if n not in key]
    order = sql.SQL('UPDATE {} t SET {} FROM s WHERE {} AND s.line = ANY(%s)').format(table, sql.SQL(', ').join(sql.SQL('{0} = s.{0}').format(I(c)) for c in rest), match)
    bad |= put(cur, order, change); aside |= bad
    cur.execute('DROP TABLE s')
    count = Counter(new=len(new) - sum(n in bad for n in new), changed=len(change) - sum(n in bad for n in change), same=sum(have.values()) + same_in_file)
    assert sum(count.values()) + len(aside) == len(rows), f'{name}: a row disappeared'
    return count, aside, keys


# ---------- 3. Put the whole delivery in ----------
def load_all(cur, raw, today):
    """Gives (data day, rows the bank sent, counts, rows aside). Raises Refused if anything is wrong."""
    if 'control.json' not in raw: raise Refused('control.json is missing')
    first, day, control = read_control(raw['control.json'])
    if set(raw) != set(control) | {'control.json'}: raise Refused('missing or unknown files: ' + ', '.join(sorted((set(raw) ^ set(control)) - {'control.json'})))
    if day > today: raise Refused('the data day is in the future')
    cur.execute("SELECT max(data_day) FROM loads WHERE result = 'loaded'"); last = cur.fetchone()[0]
    if last and day < last: raise Refused(f'we already have newer data, of {last}')
    if last and first > last + timedelta(1): raise Refused(f'days are missing: we have data until {last}, this starts on {first}')
    files = {n: read_file(n, raw[f'{n}.csv'], control[f'{n}.csv']) for n in FILES}          # read all, before writing anything
    sent, total, aside, arrived = sum(map(len, files.values())), Counter(), [], set()
    for name, rows in files.items():
        count, bad, keys = load_file(cur, name, rows, day); total += count
        if len(bad) >= FEW and len(bad) > MAX_ASIDE * len(rows): raise Refused(f'{name}.csv: {len(bad)} of {len(rows)} rows are bad. Most often: {Counter(bad.values()).most_common(1)[0][0]}')
        aside += [(name, n, keys[n], rows[n - 2].get('loan_id'), Jsonb(rows[n - 2]), why) for n, why in sorted(bad.items())]
        arrived |= {(name, k) for n, k in keys.items() if n not in bad}
    if len(aside) >= FEW and len(aside) > MAX_ASIDE * sent: raise Refused(f'{len(aside)} of {sent} rows are bad')
    return day, sent, total, aside, arrived


def load(folder, db='loans', today=None):
    """Gives (result, words). result is 'loaded', 'same' or 'refused'."""
    folder = pathlib.Path(folder)
    if not folder.is_dir(): return 'refused', 'there is no such folder'
    raw = {f.name: f.read_bytes() for f in sorted(folder.iterdir()) if f.is_file()}         # read once, so nobody can change a file between check and load
    mark = hashlib.sha256(b''.join(hashlib.sha256(x).digest() for f in raw for x in (f.encode(), raw[f]))).hexdigest()
    with connect('loan_job', db) as con:
        try:
            with con.transaction(), con.cursor() as cur:                                    # all or nothing
                cur.execute("SELECT pg_advisory_xact_lock(hashtext('nightly load'))")       # two loads at once: the second waits
                cur.execute("SELECT 1 FROM loads WHERE fingerprint = %s AND result = 'loaded'", (mark,))
                if cur.fetchone(): return 'same', 'we already have this delivery. Nothing changed'
                day, sent, total, aside, arrived = load_all(cur, raw, today or date.today())
                words = f"{sent} rows: {total['new']} new, {total['changed']} changed, {total['same']} already there, {len(aside)} set aside"
                cur.execute("INSERT INTO loads (file_name, fingerprint, data_day, rows_expected, rows_loaded, rows_aside, result, why) VALUES (%s,%s,%s,%s,%s,%s,'loaded',%s) RETURNING load_id",
                            (folder.name, mark, day, sent, total.total(), len(aside), words))
                load_id = cur.fetchone()[0]
                cur.execute('SELECT aside_id, table_name, row_key FROM set_aside WHERE fixed_by_load IS NULL')
                fixed = [i for i, table, key in cur.fetchall() if (table, key) in arrived]  # a good copy came
                cur.execute('UPDATE set_aside SET fixed_by_load = %s WHERE aside_id = ANY(%s)', (load_id, fixed))
                cur.executemany('INSERT INTO set_aside (load_id, table_name, line_no, row_key, loan_id, bank_row, why) VALUES (%s,%s,%s,%s,%s,%s,%s)', [(load_id, *a) for a in aside])
            return 'loaded', words
        except (Refused, psycopg.errors.InsufficientPrivilege, AssertionError) as e: why = str(e).splitlines()[0]
        # Here everything is already undone. We keep only the note that somebody tried.
        try: day = read_control(raw['control.json'])[1]
        except (KeyError, Refused): day = None
        con.execute("INSERT INTO loads (file_name, fingerprint, data_day, rows_expected, rows_loaded, result, why) VALUES (%s,%s,%s,0,0,'refused',%s)", (folder.name, mark, day, why))
        return 'refused', why


def data_status(db='loans', today=None):
    """How old is our data? The file of one day comes in the night after it, so yesterday is fresh."""
    today = today or date.today()
    with connect('loan_job', db) as con:
        last = con.execute("SELECT max(data_day) FROM loads WHERE result = 'loaded'").fetchone()[0]
        tried = con.execute('SELECT result, why FROM loads ORDER BY load_id DESC LIMIT 1').fetchone()
        open_rows = con.execute('SELECT count(*) FROM set_aside WHERE fixed_by_load IS NULL').fetchone()[0]
    state = 'no data' if not last else 'fresh' if last >= today - timedelta(1) else 'old data'
    return {'state': state, 'data_day': last, 'rows_aside': open_rows, 'last_refusal': tried[1] if tried and tried[0] == 'refused' else None}


if __name__ == '__main__':
    try:
        if len(sys.argv) == 1: print(*(f'{k}: {v}' for k, v in data_status().items()), sep='\n'); sys.exit()
        result, words = load(sys.argv[1])
    except psycopg.OperationalError: sys.exit('The database does not answer. Start it with: docker compose up -d --wait')
    print(f'{result}: {words}'); sys.exit(result == 'refused')
