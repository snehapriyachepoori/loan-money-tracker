"""The heart of the tool: which part of the loan money is explained, not explained, waiting, or cannot be seen?
Fixed rules only. No AI. Same facts, same day = same answer. It never says "fraud"; it says what a person should ask.

RUN: python app/rules.py            works out all loans for the last data day, and saves the results
     python app/rules.py L4328      shows one saved loan"""
import difflib, re, sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from itertools import combinations

VERSION = 'rules-1'
# Our guesses. A real bank must decide them.
LATE_DAYS = 30              # a machine may be this late before we ask
NO_DATE_DAYS = 120          # no date in the promise: we expect it this long after approval, so it can still become late
PRICE_ROOM = 10             # percent above the usual high price
REPAYMENT_LATE_DAYS = 60
SAME_NAME = 0.75            # how alike two names must be. A name alone is never enough
PERSONAL, PERSONAL_WORDS = 0.15, ('JEWELLERY', 'HOME FURNITURE', 'SCHOOL FEES', 'CAR BOOKING')
MUCH_CASH, SALES_FALL, STOCK_GROWS = 0.30, 0.30, 2.0
CIRCLE_DAYS, CIRCLE_LOW, CIRCLE_HIGH, CIRCLE_TIMES = 10, 0.90, 1.05, 3
OTHER = 99                  # item number for money that belongs to no promised item
RANK = {'none': 0, 'look': 1, 'ask': 2}


def plain(name): return re.sub(r'[^a-z0-9]+', ' ', (name or '').lower()).strip()
def alike(a, b): return bool(a and b) and difflib.SequenceMatcher(None, plain(a), plain(b)).ratio() >= SAME_NAME
def rs(n):
    """184500 becomes 'Rs 1,84,500'."""
    s = str(abs(n)); head, tail = s[:-3], s[-3:]
    while head: tail = f'{head[-2:]},{tail}'; head = head[:-2]
    return f"Rs {'-' if n < 0 else ''}{tail}"


class Line:
    """The result of one item, or of the whole loan."""
    def __init__(self, item_no, paid):
        self.item_no, self.paid = item_no, paid
        self.explained = self.not_explained = self.waiting = self.cannot_see = 0
        self.action, self.reasons, self.warnings, self.papers = 'none', [], [], []

    def say(self, reason, action='none'):
        self.reasons.append(reason); self.action = max(self.action, action, key=RANK.get)

    def check(self):
        parts = (self.explained, self.not_explained, self.waiting, self.cannot_see)
        if min(parts) < 0 or sum(parts) != self.paid: raise ValueError(f'item {self.item_no}: the parts {parts} do not add up to {self.paid}')      # V2: stop loudly
        if not self.reasons or (self.paid and not self.papers): raise ValueError(f'item {self.item_no}: no reason or no paper')                       # V3
        return self


# ---------- 1. What did the bank accept? ----------
def accepted(f, *items):
    """Accepted messages that name one of these items."""
    return [m for m in f['messages'] if m['accepted'] and any(plain(i) in plain(m['text']) for i in items if i)]


def new_date(messages):
    dates = [date.fromisoformat(d) for m in messages if 'delay' in m['text'].lower() for d in re.findall(r'\b20\d\d-[01]\d-[0-3]\d\b', m['text'])]
    return max(dates, default=None)


# ---------- 2. Which bill and which payment belong to which promise? ----------
def join_bills(f):
    """Gives {item number: bill}. A bill for something else is joined only if the promise has no bill, and seller and amount fit."""
    bills, out = [p for p in f['proofs'] if p['kind'] == 'bill'], {}
    for r in f['promises']:
        mine = [b for b in bills if plain(b['item']) == plain(r['item'])]
        if mine: out[r['item_no']] = mine[-1]; bills = [b for b in bills if b not in mine]
    for b in bills:
        for r in f['promises']:
            if r['item_no'] not in out and b['amount'] == r['agreed_amount'] and (not r['seller_name'] or plain(r['seller_name']) == plain(b['seller_name'])):
                out[r['item_no']] = b; break
    return out


def join_payments(f, bills):
    """Gives ({item number: payments}, payments that fit nowhere). V7: never by name alone. The account must fit, or the name AND the amount."""
    need, left, got = {}, [p for p in f['payments'] if p['direction'] == 'out' and not is_cash(p)], defaultdict(list)
    for r in f['promises']: need[r['item_no']] = (bills.get(r['item_no']) or r).get('amount') or r['agreed_amount']
    lack = lambda no: need[no] - sum(p['amount'] for p in got[no])

    def fits(p, r):
        """3 = the account belongs to the promised seller. 1 = only a hint, so the amount must fit too."""
        b = bills.get(r['item_no']); seller = r['seller_name'] or (b and b['seller_name']); owner = f['sellers'].get(p['party_account'])
        if p['party_account']:
            if owner and seller: return 0 if plain(owner) != plain(seller) else 1 if plain(seller) in f['same_names'] else 3
            return 1 if owner and not seller else 0                             # the promise names no seller: "cannot match" is not "wrong"
        return 1 if seller is None or alike(p['party_name'], seller) else 0

    def names(p, r):
        b = bills.get(r['item_no']); return plain(p['bank_note']) in {plain(r['item']), plain(b['item']) if b else None}

    def take(p, no): got[no].append(p); left.remove(p)
    for p in left[:]:                                                           # first: the bank note names the item
        for r in f['promises']:
            if names(p, r) and fits(p, r) and p['amount'] <= lack(r['item_no']): take(p, r['item_no']); break
    for r in sorted(f['promises'], key=lambda r: r['item_no']):                 # then: payments that together give exactly the missing amount
        no = r['item_no']; can = [p for p in left if fits(p, r)][:12]
        group = next((c for n in range(1, len(can) + 1) for c in combinations(can, n) if sum(p['amount'] for p in c) == lack(no)), ())
        for p in group: take(p, no)
    for p in left[:]:                                                           # last: right account, but the amounts do not fit exactly
        sure = [r['item_no'] for r in f['promises'] if fits(p, r) == 3]
        if sure: take(p, max(sure, key=lack))
    return got, left


def is_cash(p): return 'CASH' in (p['bank_note'] or '').upper() or plain(p['party_name']) == 'cash'


# ---------- 3. One promised item ----------
def judge_item(f, r, bill, payments, refund, day):
    """Splits the money of one item. f = facts of the loan known on this day."""
    paid = sum(p['amount'] for p in payments); x = Line(r['item_no'], paid); what = bill['item'] if bill else r['item']
    x.papers = [p['payment_id'] for p in payments] + [p['payment_id'] for p in refund]
    agreed = accepted(f, r['item'], what); told = new_date(agreed); due = told or r['expected_by'] or f['approved_on'] + timedelta(NO_DATE_DAYS)
    if not r['expected_by']: x.warnings.append('the promise has no date' + ('' if told else f'. We expect it on {due}, {NO_DATE_DAYS} days after approval'))
    if not r['seller_name']: x.warnings.append('the promise names no seller')
    if plain(r['seller_name'] or (bill and bill['seller_name'])) in f['same_names']: x.warnings.append('two sellers have this name. Check the account number')
    for m in agreed: x.warnings.append(f"the bank accepted on {m['sent_on']}: {m['text']}")                    # V5
    proofs = sorted((p for p in f['proofs'] if plain(p['item']) == plain(what)), key=lambda p: (p['proof_date'], p['proof_id']))
    x.papers += [p['proof_id'] for p in proofs]
    if not paid: x.say('nothing is paid yet'); return x.check()
    left, pieces = paid, (bill or r)['quantity'] or r['quantity']

    def part(name, money, reason, action='none'):
        nonlocal left
        money = min(money, left)
        if money > 0: setattr(x, name, getattr(x, name) + money); left -= money; x.say(f'{rs(money)} {reason}', action)

    # paid more than the paper says; price far above usual
    limit = bill['amount'] if bill and bill['amount'] else r['agreed_amount']
    part('not_explained', paid - limit, f'is more than the {rs(limit)} on the paper', 'ask')
    high = f['prices'].get(plain(what))
    if bill and bill['amount'] and high:
        top = high * pieces * (100 + PRICE_ROOM) // 100; over = bill['amount'] - top
        if over > 0 and any(re.search(r'\bcosts?\b|\bprice\b', m['text'].lower()) for m in agreed): x.say('the price is high, but the bank accepted the reason')
        elif over > 0: part('not_explained', left * over // bill['amount'], f'is above the usual price of {what} plus {PRICE_ROOM}%', 'ask')
    # something else was bought
    if bill and plain(bill['item']) != plain(r['item']) and not any('instead' in m['text'].lower() for m in agreed):
        part('not_explained', left, f"was paid for {bill['item']}, but {r['item']} was promised", 'ask'); return finish(x, refund)
    # the same machine shown in two loans
    base, mine = left, set(s for p in proofs for s in p['serial_numbers']); double = {s for s in mine if f['older_serials'].get(s)}
    share = lambda n: base * min(n, pieces) // pieces
    if double: part('not_explained', share(len(double)), f"is for {len(double)} of {pieces} {what}: this serial number is already in older papers of another loan", 'ask')
    rest = pieces - min(len(double), pieces)
    old_delay = bool(told) and any((day - m['sent_on']).days > LATE_DAYS for m in agreed)
    if left: judge_proof(x, part, share, bill, proofs, double, rest, pieces, what, due, day, old_delay)
    return finish(x, refund)


def judge_proof(x, part, share, bill, proofs, double, rest, pieces, what, due, day, old_delay):
    """Is there good proof for the rest? The newest visit counts most. Without a visit: delivery note and photo with the same serial numbers."""
    kinds = {k: [p for p in proofs if p['kind'] == k] for k in ('visit', 'photo', 'delivery note')}
    billed = set(bill['serial_numbers']) if bill else set(); good, why, hold = 0, '', ''
    if kinds['visit']:
        v = kinds['visit'][-1]; seen = set(v['serial_numbers']) - double; n = len(seen) if seen else (v['quantity'] or 0) if not v['serial_numbers'] else 0
        if v['quantity'] is None: hold = 'the visit has no count'
        elif v['quantity'] > 0 and v['what_was_seen'] != 'in place and working': hold = f"the visit says: {v['what_was_seen'] or 'nothing'}"
        elif seen and billed and not seen <= billed: hold = 'the visit saw other serial numbers than the bill'
        elif not bill: hold = 'the visit saw it, but there is no bill'
        else: good, why = min(n, rest), f"is explained: a visit on {v['proof_date']} saw {v['quantity']} of {pieces}"
    elif kinds['photo'] and kinds['delivery note'] and bill:
        photo, note = (set(s for p in kinds[k] for s in p['serial_numbers']) for k in ('photo', 'delivery note'))
        same = (photo & note & (billed or note)) - double; good, why = min(len(same), rest), 'is explained: delivery note and photo show the same serial numbers'
        if good < rest: hold = 'serial numbers on photo, delivery note and bill do not fit'
    part('explained', part_left(x) if good >= rest else share(good), why)
    if not part_left(x): return
    late = (day - due).days; closed = kinds['visit'] and 'closed' in (kinds['visit'][-1]['what_was_seen'] or '') and late > LATE_DAYS
    if closed: part('not_explained', part_left(x), f'is not explained: {hold}, and it is {late} days after the date {due}', 'ask'); return
    if hold: part('waiting', part_left(x), f'waits: {hold}', 'look'); return
    if kinds['visit'] and (kinds['visit'][-1]['proof_date'] >= due or late > LATE_DAYS): part('not_explained', part_left(x), f'is for {rest - good} of {pieces} {what} that the visit did not see', 'ask')
    elif late > LATE_DAYS: part('not_explained', part_left(x), f'has no good proof, {late} days after the date {due}', 'ask')
    else: part('waiting', part_left(x), f'waits for proof of {what}, expected on {due}', 'look' if old_delay else 'none')


def part_left(x): return x.paid - x.explained - x.not_explained - x.waiting - x.cannot_see


def finish(x, refund):
    """Money that came back first covers what was not explained."""
    back = sum(p['amount'] for p in refund)
    if back:
        x.paid -= back; x.say(f'{rs(back)} came back'); x.warnings.append(f'{rs(back)} came back')
        for name in ('not_explained', 'waiting', 'cannot_see', 'explained'): n = min(back, getattr(x, name)); setattr(x, name, getattr(x, name) - n); back -= n
        if not x.not_explained and x.action == 'ask': x.action = 'none'
    return x.check()


# ---------- 4. One loan ----------
def work_out(f, day):
    """Gives (lines, private signs). Line 0 is the whole loan."""
    lines, private = [], [('the borrower says: I do not know this loan', [])] if any(c['result'] == 'does not know the loan' for c in f['confirmations']) else []
    if f['loan_type'] == 'daily': whole, signs = judge_daily(f); private += signs
    else:
        bills = join_bills(f); got, left = join_payments(f, bills); back = join_refunds(f, got, left)
        lines = [judge_item(f, r, bills.get(r['item_no']), got[r['item_no']], back[r['item_no']], day) for r in f['promises']]
        cash = [p for p in f['payments'] if p['direction'] == 'out' and is_cash(p)]
        if left or cash or back[OTHER]:
            x = Line(OTHER, sum(p['amount'] for p in left + cash)); x.papers = [p['payment_id'] for p in left + cash + back[OTHER]]
            x.cannot_see, x.not_explained = sum(p['amount'] for p in cash), sum(p['amount'] for p in left)
            if cash: x.say(f'{rs(x.cannot_see)} was taken as cash. The bank cannot see where it went', 'look')
            for p in left: x.say(f"{rs(p['amount'])} went to {p['party_name'] or 'an unknown receiver'} ({p['bank_note'] or 'no note'}), which fits no promise", 'ask')
            lines.append(finish(x, back[OTHER]))
        whole = Line(0, sum(x.paid for x in lines))
        for name in ('explained', 'not_explained', 'waiting', 'cannot_see'): setattr(whole, name, sum(getattr(x, name) for x in lines))
        whole.papers = [p for x in lines for p in x.papers]
        for x in lines:
            for reason in x.reasons if x.action != 'none' else []: whole.say(f"{'other money' if x.item_no == OTHER else f'item {x.item_no}'}: {reason}", x.action)
            whole.warnings += [f"{'other money' if x.item_no == OTHER else f'item {x.item_no}'}: {w}" for w in x.warnings]
        if not whole.reasons: whole.say('the money fits, or is not due yet')
    late = [(r, (day - r['due_on']).days) for r in f['repayments'] if r['due_on'] < day and r['amount_paid'] < r['amount_due']]
    for r, n in late:                                                           # kept apart from "not explained"
        whole.warnings.append(f"repayment of {rs(r['amount_due'])} due on {r['due_on']} is {n} days late")
    if any(n > REPAYMENT_LATE_DAYS for _, n in late): whole.say(f'a repayment is more than {REPAYMENT_LATE_DAYS} days late', 'ask')
    if f['rows_aside']:                                                         # V6: our own gap is never the borrower's fault
        for x in [whole, *lines]:
            x.cannot_see += x.not_explained; x.not_explained = 0; x.action = 'look' if x.action == 'ask' else x.action
        whole.say(f"{f['rows_aside']} bank rows of this loan wait for a person, so we cannot judge yet", 'look')
    return [whole.check(), *lines], private


def join_refunds(f, got, left):
    """Money back from an account goes to the item that was paid to that account, best where the amount is the same."""
    back = defaultdict(list)
    for p in f['payments']:
        if p['direction'] != 'in': continue
        places = [(no, q) for no, group in [*got.items(), (OTHER, left)] for q in group if (p['party_account'] and q['party_account'] == p['party_account']) or (not p['party_account'] and alike(q['party_name'], p['party_name']))]
        room = lambda no: sum(q['amount'] for q in (left if no == OTHER else got[no])) - sum(b['amount'] for b in back[no])
        places = [no for no, _ in places if room(no) >= p['amount']] or [no for no in [*got, OTHER] if room(no) >= p['amount']]
        if not places: raise ValueError('more money came back than was paid')
        back[max(places, key=lambda no: (room(no) == p['amount'], -no))].append(p)
    return back


def judge_daily(f):
    """Daily loans: loan money and sales money are in one account, so nobody can say which rupee is which. We look only at patterns."""
    pays = f['payments']; out = [p for p in pays if p['direction'] == 'out']; total = sum(p['amount'] for p in out) or 1
    drawn = [p for p in pays if plain(p['bank_note']) == 'loan draw']
    x = Line(0, sum(p['amount'] for p in drawn)); x.cannot_see = x.paid; x.papers = [p['payment_id'] for p in drawn]
    x.say('daily loan: loan money and sales money are mixed, so we look at patterns only')
    def pattern(rows, limit, text, action):
        money = sum(p['amount'] for p in rows)
        if money > limit * total: x.say(f'{rs(money)} ({100 * money // total}% of money out) {text}', action); x.papers.extend(p['payment_id'] for p in rows)
    pattern([p for p in out if (p['bank_note'] or '').upper() in PERSONAL_WORDS], PERSONAL, 'looks like personal spending', 'ask')
    pattern([p for p in out if is_cash(p)], MUCH_CASH, 'was taken as cash', 'look')
    m = sorted(f['monthly_figures'], key=lambda m: m['month']); last = [r for r in m[-3:] if r['sales_this_year'] is not None and r['sales_last_year']]
    if len(last) == 3:
        now, before = sum(r['sales_this_year'] for r in last), sum(r['sales_last_year'] for r in last)
        if now < (1 - SALES_FALL) * before: x.say(f'sales of the last 3 months fell by {100 - 100 * now // before}%. Ask how the bank can help', 'ask')
    stock = [r['stock_reported'] for r in m if r['stock_reported']]; sales = [r['sales_this_year'] for r in m if r['sales_this_year']]
    if len(stock) > 1 and stock[-1] >= STOCK_GROWS * stock[0] and sales and sales[-1] < STOCK_GROWS * sales[0]: x.say(f'reported stock grew from {rs(stock[0])} to {rs(stock[-1])}, but sales did not', 'ask')
    pairs = circles(pays)
    return x, [(f"money went out and nearly the same came back from the same account, {len(pairs)} times", [i for p in pairs for i in p])] if len(pairs) >= CIRCLE_TIMES else []


def circles(pays):
    """Pairs: money out to an account, and nearly the same amount back from it within a few days."""
    pairs, used, by = [], set(), defaultdict(list)
    for p in pays:
        if p['party_account']: by[p['party_account']].append(p)
    for rows in by.values():
        rows = sorted(rows, key=lambda p: (p['paid_on'], p['payment_id']))
        for o in (p for p in rows if p['direction'] == 'out'):
            b = next((b for b in rows if b['direction'] == 'in' and b['payment_id'] not in used and 0 <= (b['paid_on'] - o['paid_on']).days <= CIRCLE_DAYS and CIRCLE_LOW <= b['amount'] / o['amount'] <= CIRCLE_HIGH), None)
            if b: used.add(b['payment_id']); pairs.append((o['payment_id'], b['payment_id']))
    return pairs


# ---------- 5. Read the facts, save the results ----------
DAY_OF = {'payments': 'paid_on', 'proofs': 'proof_date', 'messages': 'sent_on', 'confirmations': 'contacted_on', 'monthly_figures': 'month', 'repayments': 'due_on', 'promises': None}


def read_facts(cur, day):
    """All loans with only what was known on this day. Gives {loan: facts}."""
    from psycopg.rows import dict_row
    cur = cur.connection.cursor(row_factory=dict_row); ask = lambda q, *a: cur.execute(q, a).fetchall()
    sellers = {s['account_no']: s['seller_name'] for s in ask('SELECT account_no, seller_name FROM sellers')}
    many = Counter(plain(n) for n in sellers.values()); same_names = {n for n, k in many.items() if k > 1}
    prices = {plain(p['item']): p['high_price'] for p in ask('SELECT item, high_price FROM usual_prices')}
    facts = {l['loan_id']: {**l, 'sellers': sellers, 'prices': prices, 'same_names': same_names, 'rows_aside': 0, 'older_serials': {}, **{t: [] for t in DAY_OF}} for l in ask('SELECT loan_id, loan_type, approved_on FROM loans WHERE approved_on <= %s ORDER BY loan_id', day)}
    order = {'payments': 'paid_on, payment_id', 'proofs': 'proof_date, proof_id', 'promises': 'item_no', 'messages': 'sent_on, message_id', 'confirmations': 'contacted_on', 'monthly_figures': 'month', 'repayments': 'due_on'}
    for t, col in DAY_OF.items():
        for r in ask(f'SELECT * FROM {t}' + (f' WHERE {col} <= %s' if col else '') + f' ORDER BY loan_id, {order[t]}', *([day] if col else [])):
            if r['loan_id'] in facts: facts[r['loan_id']][t].append(r)
    for f in facts.values():
        for r in f['repayments']:
            if r['paid_on'] and r['paid_on'] > day: r['amount_paid'] = 0        # on that day it was not paid yet
    for r in ask('SELECT loan_id, count(*) AS n FROM set_aside WHERE fixed_by_load IS NULL AND loan_id IS NOT NULL GROUP BY 1'):
        if r['loan_id'] in facts: facts[r['loan_id']]['rows_aside'] = r['n']
    mark_double_serials(facts)
    return facts


def mark_double_serials(facts):
    """A serial number that an older paper of ANOTHER loan already has. The loan that had it first is not blamed."""
    first = {}
    for f in facts.values():
        for p in f['proofs']:
            for s in p['serial_numbers']: first[s] = min(first.get(s, (date.max, '')), (p['proof_date'], f['loan_id']))
    for f in facts.values(): f['older_serials'] = {s: True for p in f['proofs'] for s in p['serial_numbers'] if first[s][1] != f['loan_id']}


def run(db='loans', day=None):
    """Works out every loan and saves it, all or nothing. Gives words."""
    from database import connect
    with connect('loan_job', db) as con, con.transaction(), con.cursor() as cur:
        cur.execute("SELECT pg_advisory_xact_lock(hashtext('nightly load'))")   # never while new data is coming in
        cur.execute("SELECT max(data_day) FROM loads WHERE result = 'loaded'"); data_day = cur.fetchone()[0]
        if not data_day: raise ValueError('there is no data')
        day = day or data_day
        if day > data_day: raise ValueError(f'we have data only until {data_day}')
        rows, signs, count = [], [], Counter()
        for loan, f in read_facts(cur, day).items():
            lines, private = work_out(f, day); count[lines[0].action] += 1
            rows += [(loan, x.item_no, day, VERSION, x.paid, x.explained, x.not_explained, x.waiting, x.cannot_see, '; '.join(x.reasons), x.papers, x.action, x.warnings) for x in lines]
            signs += [(loan, day, VERSION, sign, papers) for sign, papers in private]
        have = {(r[0], r[1]) for r in cur.execute('SELECT loan_id, item_no FROM results WHERE day = %s AND rule_version = %s', (day, VERSION)).fetchall()}
        rows += [(loan, no, day, VERSION, 0, 0, 0, 0, 0, 'after a correction by the bank, nothing is left here', [], 'none', []) for loan, no in sorted(have - {r[:2] for r in rows})]
        cols = 'paid explained not_explained waiting cannot_see reason papers action warnings'.split()
        cur.executemany(f"INSERT INTO results AS t (loan_id, item_no, day, rule_version, {', '.join(cols)}) VALUES ({', '.join(['%s'] * 13)}) ON CONFLICT (loan_id, item_no, day, rule_version) DO UPDATE SET "
                        f"{', '.join(f'{c} = excluded.{c}' for c in cols)} WHERE ({', '.join(f't.{c}' for c in cols)}) IS DISTINCT FROM ({', '.join(f'excluded.{c}' for c in cols)})", rows)
        cur.executemany('INSERT INTO private_signs VALUES (%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING', signs)
    return f"{day}: {sum(count.values())} loans. Ask {count['ask']}, look {count['look']}, nothing to do {count['none']}"        # private signs are not counted here: this line may be seen by many


def show(loan, db='loans'):
    from database import connect
    with connect('loan_job', db) as con:
        rows = con.execute('SELECT r.item_no, p.item, r.paid, r.explained, r.not_explained, r.waiting, r.cannot_see, r.reason, r.warnings, r.papers, r.day, r.action FROM results r LEFT JOIN promises p USING (loan_id, item_no) '
                           'WHERE loan_id = %s AND rule_version = %s AND day = (SELECT max(day) FROM results WHERE loan_id = %s AND rule_version = %s) ORDER BY item_no', (loan, VERSION, loan, VERSION)).fetchall()
    if not rows: return f'no result for {loan}'
    out = [f'{loan} on {rows[0][10]}. What to do: {rows[0][11].upper()}']
    for no, item, paid, e, n, w, c, reason, warnings, papers, *_ in rows:
        out += ['', 'WHOLE LOAN' if no == 0 else 'OTHER MONEY' if no == OTHER else f'Item {no}: {item}', f'  paid {rs(paid)} = explained {rs(e)} + not explained {rs(n)} + waiting {rs(w)} + cannot see {rs(c)}', f'  why: {reason}']
        out += [f'  note: {x}' for x in warnings] + ([f"  papers: {', '.join(papers)}"] if no else [])
    return '\n'.join(out)


if __name__ == '__main__': print(show(sys.argv[1]) if len(sys.argv) > 1 else run())
