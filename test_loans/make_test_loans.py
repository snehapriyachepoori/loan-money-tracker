"""Makes invented loans whose true story we know. Python standard library only.
usage: python make_test_loans.py open|locked OUTPUT_FOLDER
'data' = what the bank can see. 'answers' = the truth. No tool may read 'answers'."""
import csv, os, random, secrets, sys
from datetime import date, timedelta as td
REVIEW = date(2026, 11, 30); GRACE = 30
CAT = {
 'Plastic parts': [('Moulding machine', 1200000, 1800000, 1), ('Mould', 120000, 200000, 4), ('Cooling unit', 180000, 280000, 1), ('Air compressor', 90000, 150000, 2)],
 'Metal work': [('Lathe machine', 450000, 700000, 2), ('Welding set', 40000, 75000, 5), ('Lifting crane', 250000, 340000, 1), ('Cutting machine', 380000, 560000, 1)],
 'Garments': [('Sewing machine', 28000, 45000, 20), ('Fabric cutter', 90000, 140000, 2), ('Steam iron table', 35000, 60000, 6), ('Button machine', 70000, 110000, 3)],
 'Food packing': [('Packing machine', 350000, 550000, 2), ('Cold storage unit', 400000, 650000, 1), ('Weighing machine', 15000, 28000, 8), ('Sealing machine', 45000, 80000, 4)],
 'Furniture': [('Wood cutting machine', 180000, 290000, 2), ('Edge machine', 220000, 340000, 1), ('Paint booth', 300000, 460000, 1), ('Drill machine', 30000, 55000, 6)]}
FIRST = 'Arun Bala Charan Deepa Esha Farid Gita Hari Indu Joseph Kavya Lata Manoj Nisha Omar Priya Ravi Sara Tara Uma Vijay Yash Zoya Anil Beena Dev Mary Imran'.split()
LAST = 'Rao Das Khan Nair Patel Singh Reddy Iyer Thomas Shah Verma Bose Kulkarni Mehta Ali George'.split()
WORD = 'Silver Lotus Bright River Hill Star Green Prime Royal Metro Sun Pearl Union Eagle Coral Summit Delta Maple'.split()
AREA = ['North Estate', 'Lake Road', 'Station Road', 'Industrial Area 2', 'Market Street', 'Old Town', 'Canal Side']
COLS = {
 'borrowers': 'borrower_id business_name owner_name trade started_on address phone',
 'loans': 'loan_id borrower_id loan_type approved_amount approved_on branch officer_id times_renewed',
 'promises': 'loan_id item_no item quantity agreed_amount seller_name expected_by',
 'sellers': 'seller_name owner_name started_on address phone account_no',
 'payments': 'payment_id loan_id paid_on direction amount party_name party_account bank_note',
 'proofs': 'proof_id loan_id kind proof_date given_by seller_name item quantity amount serial_numbers what_was_seen',
 'messages': 'loan_id sent_on from_whom text bank_accepted',
 'confirmations': 'loan_id contacted_on result',
 'repayments': 'loan_id due_on amount_due paid_on amount_paid',
 'monthly_figures': 'loan_id month sales_this_year sales_last_year stock_reported',
 'usual_prices': 'item low_price high_price'}
ANS = {'payment_answers': 'payment_id loan_id item_no explained waiting not_explained cannot_see',
       'loan_answers': 'loan_id story truth expected_action visible_in_data'}
MISUSE = {'fake_seller','price_high','fewer','closed_box','personal','unknown_borrower','copied_serial','other_loan','perfect_papers','sold_later','d_circle','d_personal','d_false_stock'}
FAIL = {'honest_fail', 'd_fail', 'd_renewed'}
QUOTA = {
 'open': dict(clean=24, late_told=5, serial_typo=4, change_told=5, change_not_told=4, honest_fail=5, cash_part=4, new_seller=3, high_reason=3,
   fake_seller=4, price_high=3, fewer=3, closed_box=2, personal=3, unknown_borrower=3, copied_serial=2, other_loan=2, perfect_papers=1,
   d_clean=18, d_season=5, d_fail=4, d_cash=3, d_renewed=2, d_circle=3, d_personal=3, d_false_stock=2),
 'locked': dict(clean=14, late_told=3, serial_typo=3, change_told=3, change_not_told=3, honest_fail=3, cash_part=3, new_seller=2, high_reason=2, part_refund=1,
   fake_seller=3, price_high=2, fewer=2, closed_box=1, personal=2, unknown_borrower=2, copied_serial=2, other_loan=1, perfect_papers=1, sold_later=1,
   d_clean=11, d_season=3, d_fail=3, d_cash=2, d_renewed=2, d_circle=2, d_personal=2, d_false_stock=1)}

class Maker:
    def __init__(s, r):
        s.r = r; s.t = {k: [] for k in {**COLS, **ANS}}; s.used = set(); s.np = s.nf = 0
        for items in CAT.values():
            for n, lo, hi, _ in items: s.t['usual_prices'].append([n, lo, hi])
        s.pool = {tr: [s.seller(date(r.randint(2004, 2021), r.randint(1, 12), 5)) for _ in range(9)] for tr in CAT}
        s.general = [s.seller(date(r.randint(2004, 2021), 3, 5)) for _ in range(25)]
    def add(s, k, *row): s.t[k].append(list(row))
    def person(s): return s.r.choice(FIRST) + ' ' + s.r.choice(LAST)
    def phone(s): return '00' + str(s.r.randint(10**7, 10**8 - 1))          # not a real number format
    def addr(s, area=None):                                                  # never the same address by accident
        while True:
            x = f'{s.r.randint(1, 400)} {area or s.r.choice(AREA)}'
            if x not in s.used: s.used.add(x); return x
    def serial(s, name):                                                      # never the same number by accident
        while True:
            x = f'{name[:2].upper()}{s.r.randint(100000, 999999)}'
            if x not in s.used: s.used.add(x); return x
    def firm(s, end):
        while True:
            n = f'{s.r.choice(WORD)} {s.r.choice(WORD)} {s.r.choice(end)}'
            if n not in s.used: s.used.add(n); return n
    def seller(s, started, addr=None, phone=None):
        row = [s.firm(['Traders', 'Machines', 'Supplies', 'Tools', 'Works']), s.person(), started, addr or s.addr(), phone or s.phone(), 'AC' + str(s.r.randint(10**8, 10**9))]
        s.t['sellers'].append(row); return row
    def spell(s, n):
        x = s.r.random()
        return n if x < .6 else n.upper() if x < .8 else n.replace('Traders', 'Trdrs').replace('Machines', 'Machns').replace('Supplies', 'Suppl')
    def pay(s, L, d, amt, party, acc, note, way='out'):
        s.np += 1; pid = f'P{s.np:05d}'; s.add('payments', pid, L, d, way, amt, party, acc, note); return pid
    def proof(s, L, kind, d, by, sel, item, q, amt='', ser='', seen=''):
        if d > REVIEW: return False
        s.nf += 1; s.add('proofs', f'F{s.nf:05d}', L, kind, d, by, sel, item, q, amt, ';'.join(ser), seen); return True
    def base(s, L, typ, amt, a, trade, renewed=0):
        r = s.r; b = 'B' + L[1:]
        B = [b, s.firm(['Industries', 'Enterprises', 'Products', 'Makers']), s.person(), trade, date(r.randint(2008, 2025), r.randint(1, 10), 10), s.addr(), s.phone()]
        s.t['borrowers'].append(B); s.add('loans', L, b, typ, amt, a, f'BR{r.randint(1, 30):02d}', f'OF{r.randint(1, 60):02d}', renewed); return B
    def contact(s, L, a, res=None):
        if res or s.r.random() < .75: s.add('confirmations', L, a + td(s.r.randint(1, 20)), res or s.r.choices(['knows the loan', 'no answer'], [9, 1])[0])
    def repay(s, L, a, amt, stop):
        """stop: misses every payment from the second one on"""
        d, i, bad = a + td(182), 0, False
        while d <= REVIEW:
            due = round(amt * .06 / 100) * 100
            if stop and (i or d + td(75) <= REVIEW):
                s.add('repayments', L, d, due, '', 0); bad |= (REVIEW - d).days > 60
            else:
                p = d + td(s.r.choice([0, 0, 0, 2, 6, 15])); p = min(p, REVIEW); s.add('repayments', L, d, due, p, due)
            d += td(91); i += 1
        return bad

    # ---------- term loans: followed item by item ----------
    def term(s, L, story):
        r = s.r; trade = r.choice(list(CAT)); old = story in ('honest_fail', 'late_told', 'serial_typo', 'sold_later')
        a = date(2025, 11, 1) + td(r.randint(0, 180 if old else 320)); items = r.sample(CAT[trade], r.choice([3, 4]))
        hit = r.randrange(len(items)); ne = strong = False; look = False; plan = []
        multi = [i for i, x in enumerate(items) if x[3] > 1]
        if story == 'fewer': hit = r.choice(multi)
        for i, (n, lo, hi, q) in enumerate(items):
            q = max(1, q + r.randint(-(q // 3), q // 3)); f = 1.0
            if i == hit and story == 'price_high': f = r.uniform(1.45, 1.8)
            if i == hit and story == 'high_reason': f = r.uniform(1.25, 1.4)
            unit = round((hi * f if f > 1 else r.uniform(lo, hi)) / 500) * 500; plan.append([n, q, unit * q, hi])
        if story == 'fewer' and plan[hit][1] < 2: plan[hit][2] *= 2; plan[hit][1] = 2
        if story in ('cash_part',): plan.append(['Wages and first material', 1, round(sum(p[2] for p in plan) * r.uniform(.3, .4) / 1000) * 1000, None])
        total = sum(p[2] for p in plan); B = s.base(L, 'term', total, a, trade); same = r.random() < .12
        near = B[5].split(' ', 1)[1]
        ring = s.seller(a - td(r.randint(20, 120)), B[5] if r.random() < .5 else None, None) if story in ('fake_seller', 'unknown_borrower') else None
        if story == 'fake_seller' and ring[3] != B[5]: ring[4] = B[6]
        for i, (n, q, amt, hi) in enumerate(plan):
            sel = ring if ring and (i == hit or story == 'unknown_borrower') else r.choice(s.pool[trade])
            if i == hit and story == 'new_seller': sel = s.seller(a - td(r.randint(30, 150)), s.addr(near))
            due = a + td(r.randint(50, 110)); pd = a + td(r.randint(4, 30)); cash = hi is None
            bad = (i == hit or story == 'unknown_borrower') and story in ('fake_seller', 'unknown_borrower', 'personal', 'other_loan')
            blank_date = r.random() < .12 and not cash
            if blank_date: due = a + td(120)
            s.add('promises', L, i + 1, n, q, amt, '' if cash or r.random() < .12 else sel[0], '' if blank_date else due)
            if cash:
                pid = s.pay(L, pd, amt, 'CASH', '', 'CASH WITHDRAWAL'); s.add('payment_answers', pid, L, i + 1, 0, 0, 0, amt); look = True; continue
            late = due + td(GRACE) < REVIEW
            if i == hit and story in ('personal', 'other_loan'):
                who, note = (r.choice([('Home Style Interiors', 'HOME FURNITURE'), ('City Jewel House', 'JEWELLERY'), ('Family Motors', 'CAR BOOKING')]) if story == 'personal' else ('Other Lender Ltd', 'LOAN CLOSURE'))
                pid = s.pay(L, pd, amt, who, 'AC' + str(r.randint(10**8, 10**9)), note); s.add('payment_answers', pid, L, '', 0, 0, amt, 0); ne = True; continue
            parts = [amt] if r.random() < .5 or story == 'unknown_borrower' else [round(amt * .3), amt - round(amt * .3)]
            pids = [(s.pay(L, pd + td(k * r.randint(8, 18)), x, s.spell(sel[0]), sel[5] if r.random() > .06 else '', r.choice(['MACHINE PAYMENT', 'BILL PAYMENT', n.upper()])), x) for k, x in enumerate(parts)]
            ser = [s.serial(n) for _ in range(q)]
            got = due + td(r.randint(-12, 8)); vis = got + td(r.randint(2, 12)); share = 1.0; state = None; item_name = n; tag = i + 1
            def papers(count=q, bill_item=n, visit=None, seen='in place and working', serials=ser, photo=None):
                s.proof(L, 'bill', min(got, pd + td(20)), 'seller', sel[0], bill_item, q, amt, ser)
                s.proof(L, 'delivery note', got, 'seller', sel[0], bill_item, q, '', ser)
                if visit if visit is not None else r.random() < .6: return s.proof(L, 'visit', vis, r.choice(['bank visitor', 'outside checker']), '', bill_item, count, '', serials, seen)
                return s.proof(L, 'photo', vis, 'borrower', '', bill_item, count, '', photo or serials, seen)
            if bad:                                                             # fake seller: papers only
                s.proof(L, 'bill', pd, 'seller', sel[0], n, q, amt, ser)
                if r.random() < .6: s.proof(L, 'delivery note', due, 'seller', sel[0], n, q, '', ser)
                state = 'no' if late else 'wait'; strong = True
            elif i != hit or story in ('clean', 'honest_fail', 'new_seller', 'cash_part', 'perfect_papers'): state = 'ok' if papers() else 'wait'
            elif story == 'late_told':
                s.proof(L, 'bill', pd, 'seller', sel[0], n, q, amt, ser); s.add('messages', L, due + td(5), 'borrower', f'{n} is delayed by the seller. New date {REVIEW + td(r.randint(10, 40))}.', 'yes'); state = 'wait'; look |= late
            elif story == 'serial_typo':
                x = ser[0]; j = next((k for k in range(2, 7) if x[k] != x[k + 1]), 2); y = x[:j] + x[j + 1] + x[j] + x[j + 2:]
                if y == x: y = x[:-1] + str((int(x[-1]) + 1) % 10)
                papers(visit=False, photo=[y] + ser[1:]); state = 'wait'; look = True
            elif story in ('change_told', 'change_not_told'):
                new = r.choice([x[0] for x in CAT[trade] if x[0] not in [p[0] for p in plan]] or ['Power backup unit'])
                ser[:] = [s.serial(new) for _ in range(q)]
                ok = papers(bill_item=new, visit=True)
                if story == 'change_told': s.add('messages', L, pd - td(1), 'borrower', f'We will buy {new} instead of {n}. Same seller, same amount.', 'yes'); state = 'ok' if ok else 'wait'
                else: state = 'no'; tag = ''; ne = True
            elif story == 'high_reason': s.add('messages', L, a + td(1), 'borrower', f'{n} costs more because we need the larger size.', 'yes'); state = 'ok' if papers() else 'wait'
            elif story == 'price_high':
                state = 'part' if papers() else 'wait'; share = min(1, hi * q * 1.1 / amt); strong = True
            elif story == 'fewer':
                c = r.randint(max(1, q // 3), max(1, q - 1)); state = 'part' if papers(count=c, visit=True, serials=ser[:c]) else 'wait'; share = c / q
            elif story == 'closed_box': state = ('no' if late else 'wait'); look = papers(visit=True, seen='closed boxes, not opened', serials=[])
            elif story == 'copied_serial': s.copy.append((L, n)); state = 'no' if papers(visit=False) else 'wait'
            elif story == 'sold_later':
                papers(visit=True); s.proof(L, 'visit', min(REVIEW, vis + td(40)), 'outside checker', '', n, 0, '', [], 'not there; room is empty'); state = 'no'
            elif story == 'part_refund': state = 'ok' if papers() else 'wait'
            if state == 'no' or (state == 'part'): ne = True
            ex = {'ok': amt, 'wait': 0, 'no': 0, 'part': round(amt * share)}[state]; left = ex; no = {'no': amt, 'part': amt - ex}.get(state, 0)
            for pid, x in pids:
                e = min(x, left); left -= e; s.add('payment_answers', pid, L, tag, e, x if state == 'wait' else 0, x - e if state != 'wait' else 0, 0)
            if i == hit and story == 'part_refund':
                pid = s.pay(L, min(REVIEW, pd + td(25)), round(amt * .08), s.spell(sel[0]), sel[5], 'PRICE REDUCTION REFUND', 'in')
        s.contact(L, a, r.choice(['does not know the loan', 'no answer']) if story == 'unknown_borrower' else None)
        stop = story == 'honest_fail' or (story in MISUSE and r.random() < .35); miss = s.repay(L, a, total, stop)
        unknown = any(c[0] == L and c[2].startswith('does not') for c in s.t['confirmations'])
        return 'ask' if ne or strong or miss or unknown else 'look' if look else 'none'

    # ---------- daily loans: judged by the overall pattern ----------
    def daily(s, L, story):
        r = s.r; trade = r.choice(list(CAT)); size = r.randint(6, 40) * 100000; a = date(2026, r.randint(3, 5), r.randint(1, 25))
        B = s.base(L, 'daily', size, a, trade, r.randint(3, 5) if story == 'd_renewed' else r.choices([0, 1, 2, 3], [5, 3, 2, 1])[0])
        buyers = r.sample(s.general[:12], 4); sup = r.sample(s.pool[trade], 3); circle = [s.seller(a - td(r.randint(40, 400))) for _ in range(2)]
        s.pay(L, a, size, 'MERIDIAN BANK', '', 'LOAN DRAW', 'in'); stock = size * r.uniform(.6, .9); dip = r.choice([8, 9, 10])
        for k, m in enumerate(range(a.month + 1, 12)):
            d0 = date(2026, m, 1); last = size * r.uniform(.42, .55); f = r.uniform(.9, 1.12)
            if story == 'd_season' and m >= dip: last *= .38; f = r.uniform(.9, 1.1)
            if story in ('d_fail', 'd_renewed') and m >= 8: f = r.uniform(.2, .36)
            sales = last * f; real = sales * (.4 if story == 'd_circle' else 1); costs = min(sales, last) * .9 + (last * .15 if story in ('d_fail', 'd_renewed') else 0)
            for j in range(4):
                b = r.choice(buyers); s.pay(L, d0 + td(r.randint(1, 26)), round(real / 4), s.spell(b[0]), b[5], 'SALES', 'in')
            if story == 'd_circle':
                x = round((sales - real) / 2)
                for c in circle:
                    d = d0 + td(r.randint(2, 20)); s.pay(L, d, x, s.spell(c[0]), c[5], 'MATERIAL'); s.pay(L, d + td(r.randint(1, 4)), round(x * .99), s.spell(c[0]), c[5], 'SALES', 'in')
                costs *= .4
            c = {'d_cash': .42, 'd_personal': 0}.get(story, r.uniform(.03, .1)); pers = .28 if story == 'd_personal' else r.uniform(0, .04)
            buy = costs * (1 - c - pers - .22)
            for j in range(3): x = r.choice(sup); s.pay(L, d0 + td(r.randint(1, 26)), round(buy / 3), s.spell(x[0]), x[5], 'MATERIAL')
            s.pay(L, d0 + td(6), round(costs * .16), 'WAGES', '', 'WAGES'); s.pay(L, d0 + td(9), round(costs * .06), 'POWER COMPANY', '', 'ELECTRICITY')
            if c: s.pay(L, d0 + td(r.randint(3, 25)), round(costs * c), 'CASH', '', 'CASH WITHDRAWAL')
            if pers: w = r.choice([('City Jewel House', 'JEWELLERY'), ('Home Style Interiors', 'HOME FURNITURE'), ('Hill View School', 'SCHOOL FEES')]); s.pay(L, d0 + td(r.randint(3, 25)), round(costs * pers), w[0], '', w[1])
            stock = stock + buy * 1.6 if story == 'd_false_stock' else stock * r.uniform(.96, 1.04)
            s.add('monthly_figures', L, f'2026-{m:02d}', round(sales), round(last), round(stock))
        s.contact(L, a)
        return {'d_clean': 'none', 'd_season': 'none', 'd_cash': 'look'}.get(story, 'ask')

    def run(s, quota):
        s.copy = []; todo = [k for k, n in quota.items() for _ in range(n)]; s.r.shuffle(todo); ids = s.r.sample(range(1000, 9999), len(todo)); order = []
        for i, story in zip(ids, todo):
            L = f'L{i}'; act = s.daily(L, story) if story.startswith('d_') else s.term(L, story); order.append((L, story, act))
        copied = {L for L, _ in s.copy}
        for L, n in s.copy:                                                     # photo shows a machine from an older loan
            mine = [p for p in s.t['proofs'] if p[1] == L and p[6] == n]; ph = [p for p in mine if p[2] == 'photo']; ne = bool(ph)
            for p in ph:
                src = s.r.choice([x for x in s.t['proofs'] if x[2] in ('visit', 'photo') and x[1] not in copied and x[9] and x[3] < p[3] and x[6] == n] or [x for x in s.t['proofs'] if x[2] in ('visit', 'photo') and x[1] not in copied and x[9] and x[3] < p[3]])
                p[9] = src[9]; ids = p[9]
                for x in mine: x[9] = ids                                         # the bill uses the same copied numbers
            order = [(l, st, ('ask' if ne else ac) if l == L else ac) for l, st, ac in order]
        for L, st, ac in order:
            s.add('loan_answers', L, st, 'misuse' if st in MISUSE else 'honest failure' if st in FAIL else 'honest', ac, 'no' if (st in MISUSE or st in FAIL) and ac == 'none' else 'yes')
        for k in ('loans', 'borrowers', 'sellers', 'confirmations', 'loan_answers'): s.t[k].sort(key=lambda x: str(x[0]))
        s.t['payments'].sort(key=lambda x: (x[2], x[0]))

kind, out = sys.argv[1:3]
seed = 20261226 if kind == 'open' else secrets.randbits(64)
while True:
    try: m = Maker(random.Random(seed)); m.run(QUOTA[kind]); break
    except IndexError: seed += 1                                              # very rare: no older machine to copy; start again
for folder, cols in (('data', COLS), ('answers', ANS)):
    os.makedirs(os.path.join(out, folder), exist_ok=True)
    for k, c in cols.items():
        with open(os.path.join(out, folder, k + '.csv'), 'w', newline='', encoding='utf-8-sig') as f: w = csv.writer(f); w.writerow(c.split()); w.writerows(m.t[k])
if kind == 'locked': open(os.path.join(out, 'answers', 'seed.txt'), 'w').write(str(seed))
print(kind, {k: len(v) for k, v in m.t.items()})
