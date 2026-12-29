"""Works out the follow-up story again from 'data' only, and compares it with 'answers'. Checks the practice data, not a product.
RUN: python test_loans/check_follow_up.py [folder]"""
import csv, pathlib, re, sys
from collections import Counter, defaultdict
from datetime import date, timedelta as td
H = pathlib.Path(__file__).resolve().parent; F = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else H / 'follow_up'
rd = lambda p: list(csv.DictReader(open(p, encoding='utf-8-sig'))); D = date.fromisoformat; N = lambda x: int(x or 0)
data = {f.stem: rd(f) for f in (F / 'data').glob('*.csv')}; ans = {f.stem: rd(f) for f in (F / 'answers').glob('*.csv')}; old = {f.stem: rd(f) for f in (H / 'open' / 'data').glob('*.csv')}
START, END = date(2026, 12, 1), date(2027, 2, 28); err = []; ck = lambda ok, t: ok or err.append(t)
loans = {l['loan_id']: l for l in old['loans']}; staff = {s['staff_id']: s for s in data['staff']}; Q = {q['question_no']: q for q in data['questions']}

# ---------- 1. Is every row possible? ----------
for name, key in (('staff', 'staff_id'), ('questions', 'question_no'), ('actions', 'action_no'), ('new_payments', 'payment_id'), ('new_proofs', 'proof_id')): ck(len({r[key] for r in data[name]}) == len(data[name]), f'repeated number in {name}')
ck(not {p['payment_id'] for p in old['payments']} & {p['payment_id'] for p in data['new_payments']} and not {p['proof_id'] for p in old['proofs']} & {p['proof_id'] for p in data['new_proofs']}, 'a number is already used in the first part')
for name, col in (('questions', 'raised_on'), ('actions', 'day'), ('new_messages', 'sent_on'), ('new_payments', 'paid_on'), ('new_proofs', 'proof_date'), ('manager_changes', 'day'), ('private_cases', 'day')):
    ck(all(START <= D(r[col]) <= END for r in data[name]), f'day outside the story in {name}'); ck(all(D(r[col]).weekday() < 5 for r in data[name]), f'weekend work in {name}')
for name, rows in data.items(): ck(all(r['loan_id'] in loans for r in rows if 'loan_id' in r), f'unknown loan in {name}')
ck(len({q['loan_id'] for q in data['questions']}) == len(data['questions']), 'two questions for one loan')
manager = {L: l['officer_id'] for L, l in loans.items()}
for q in Q.values(): ck(q['owner_id'] == manager[q['loan_id']] and D(q['due_on']) == D(q['raised_on']) + td(21) and staff[q['next_owner']]['role'] == 'credit_risk', f"owner or date of {q['question_no']}")
texts = [r[c] for n, c in (('questions', 'question'), ('new_messages', 'text'), ('actions', 'reason'), ('actions', 'decision'), ('private_cases', 'why')) for r in data[n]]
ck(not re.search(r'fraud|cheat|stole|criminal', ' '.join(texts).lower()), 'a word of blame')
true_money = defaultdict(int)
for a in rd(H / 'open' / 'answers' / 'payment_answers.csv'): true_money[a['loan_id']] += N(a['not_explained'])
for q in Q.values():
    if true_money[q['loan_id']]: ck(N(q['amount']) == true_money[q['loan_id']], f"amount of {q['question_no']}")
secret = {p['loan_id'] for p in data['private_cases']}; paid_ids = {p['payment_id']: p['loan_id'] for p in old['payments']}
ck(all(p['papers'] and all(paid_ids.get(x) == p['loan_id'] for x in p['papers'].split(';')) for p in data['private_cases']), 'private case with a wrong paper')

# ---------- 2. Play the days: first the clock at night, then the people ----------
MOVES = {('new', 'ask'): 'asked', ('asked', 'answer'): 'answered', ('answered', 'accept new date'): 'watching', ('watching', 'paper came'): 'answered', ('answered', 'close'): 'closed', ('higher', 'close'): 'closed', ('closed', 'open again'): 'new'}
S = {}; clock, refused, moves = [], [], Counter(); acts = defaultdict(list)
for a in data['actions']: acts[a['day']].append(a)
def act(a, day):
    """Gives a reason if the action must be refused, else does it."""
    s = S[a['question_no']]; w = staff[a['who']]; L = s['loan']
    if w['left_on'] and D(w['left_on']) <= day: return 'left the bank'
    if w['role'] not in ('manager', 'credit_risk') or (w['role'] == 'manager' and manager[L] != a['who']): return 'may not see this loan'
    if a['action'] == 'hand over': s['owner'] = a['new_owner']; return
    if a['action'] == 'decide':
        if s['state'] not in ('answered', 'higher') or not a['reason']: return 'not ready for a decision'
        s.update(decision=a['decision'], by=a['who']); return
    to = MOVES.get((s['state'], a['action']))
    if not to: return f"{s['state']}: {a['action']} is not possible"
    if to == 'closed' and (not s['decision'] or a['who'] in (s['by'], s['owner'])): return 'two people are needed'
    if to == 'watching' and not (a['reason'] and a['due_on'] and D(a['due_on']) > day): return 'no reason or no new date'
    if to == 'new': s['decision'] = s['by'] = ''
    moves[s['state'], to] += 1; s['state'] = to; s['due'] = D(a['due_on']) if a['due_on'] else s['due']
day = START
while day <= END:
    for q, s in sorted(S.items()):
        if s['due'] < day and s['state'] in ('new', 'asked', 'answered', 'watching'):
            was = s['state']; watching = was == 'watching'; s['state'] = 'new' if watching else 'higher'; s['due'] += td(7 if watching else 9); s['owner'] = s['owner'] if watching else Q[q]['next_owner']
            moves[was, s['state']] += 1; clock.append((str(day), q, was, s['state'], s['owner'], str(s['due'])))
    for c in data['manager_changes']:
        if c['day'] == str(day): ck(manager[c['loan_id']] == c['old_manager'], 'wrong old manager'); manager[c['loan_id']] = c['new_manager']
    for q in Q.values():
        if q['raised_on'] == str(day): S[q['question_no']] = dict(loan=q['loan_id'], state='new', owner=q['owner_id'], due=D(q['due_on']), decision='', by='')
    for a in acts[str(day)]:
        why = act(a, day)
        if why: refused.append(a['action_no'])
    day += td(1)
ck(sorted(clock) == sorted(tuple(c.values()) for c in ans['clock_moves']), 'clock moves differ: ' + str(set(clock) ^ {tuple(c.values()) for c in ans['clock_moves']})[:300])
ck(refused == [r['action_no'] for r in ans['refused_actions']], f'refused actions differ: {refused}')
end = {q: (s['loan'], s['state'], s['owner'], str(s['due']), s['decision'], 'yes' if s['state'] != 'closed' and s['due'] < END else 'no') for q, s in S.items()}
for e in ans['end_states']:
    want = tuple(e[k] for k in ('loan_id', 'state', 'owner_id', 'due_on', 'decision', 'overdue')); ck(end.get(e['question_no']) == want, f"end of {e['question_no']}: {end.get(e['question_no'])} is not {want}")
ck(len(end) == len(ans['end_states']), 'number of questions')
same = sum(end.get(e['question_no'], ('',) * 2)[1] == e['state'] for e in ans['end_states'])

# ---------- 3. Is every kind of case there? ----------
ck(len(moves) == 11, f'only {len(moves)} of 11 moves happen')
ck({s['decision'] for s in S.values() if s['state'] == 'closed'} == {'explained', 'change accepted', 'money returned', 'moved to help', 'not recovered'}, 'a kind of decision is missing')
back = defaultdict(int)
for p in data['new_payments']: back[p['loan_id']] += N(p['amount'])
for q, s in S.items():
    returned = s['decision'] == 'money returned'; decided = [a['day'] for a in data['actions'] if a['question_no'] == q and a['action'] == 'decide']
    ck((back.get(s['loan'], 0) == N(Q[q]['amount']) and all(p['paid_on'] <= decided[-1] for p in data['new_payments'] if p['loan_id'] == s['loan'])) if returned else s['loan'] not in back, f'money that came back: {q}')

# ---------- 4. Repayments and balances ----------
plan = defaultdict(list); past = defaultdict(int); last = {}
for r in old['repayments']: past[r['loan_id']] += N(r['amount_due']); last[r['loan_id']] = r['due_on']
for r in data['repayments']: plan[r['loan_id']].append(r); ck(r['due_on'] > last.get(r['loan_id'], '2026-11-30') and (N(r['amount_paid']) in (0, N(r['amount_due']))) and bool(N(r['amount_paid'])) == bool(r['paid_on']) and (not r['paid_on'] or r['due_on'] <= r['paid_on'] <= str(END)), 'repayment row ' + r['loan_id'])
for L, l in loans.items():
    if l['loan_type'] == 'term': ck(past[L] + sum(N(r['amount_due']) for r in plan[L]) == N(l['approved_amount']), f'repayments of {L} do not add up to the loan')
bal = defaultdict(dict)
for b in data['balances']: ck(b['day'] not in bal[b['borrower_id']], 'two balances for one day'); bal[b['borrower_id']][b['day']] = N(b['balance'])
got = []
for L in sorted(plan):
    for r in plan[L]:
        if D(r['due_on']) > END: continue
        week = [str(D(r['due_on']) - td(k)) for k in range(1, 8)]; hit = next((d for d in week if d in bal[loans[L]['borrower_id']]), None)
        b = bal[loans[L]['borrower_id']].get(hit); got.append((L, r['due_on'], '' if b is None else str(b), 'no data' if b is None else 'warn' if b < N(r['amount_due']) else 'fine', 'paid' if r['paid_on'] else 'not paid'))
want = [(w['loan_id'], w['due_on'], w['balance'], w['expected'], w['what_happened']) for w in ans['repayment_warnings']]; ck(got == want, 'repayment warnings differ')
kinds = Counter((g[3], g[4]) for g in got); ck(len(kinds) >= 5, f'kinds of warnings {dict(kinds)}')
print(f"follow-up data: errors {len(err)}; end states agree {same}/{len(ans['end_states'])}; clock moves {len(clock)}; refused actions {len(refused)}; kinds of moves {len(moves)}/11; warnings {len(got)} {({' + '.join(k): v for k, v in sorted(kinds.items())})}")
print(*err[:8], sep='\n'); sys.exit(bool(err))
