"""Runs every check we have today and writes checks/results.md.
These check our practice data and small early programs. The real tool is only partly built. The parts that need the database have their own tests: check_tables, check_load, check_rules, check_follow_up_data.
Only the makers and checkers of practice data and the circle scorer may read the answers."""
import csv, datetime as dt, pathlib, re, shutil, subprocess, sys, tempfile
R = pathlib.Path(__file__).resolve().parent.parent
DATA = R / 'test_loans' / 'open' / 'data'
sys.path.insert(0, str(R / 'experiments')); sys.dont_write_bytecode = True
rows = []

def run(*a, cwd=R):
    p = subprocess.run([sys.executable, '-B', *map(str, a)], cwd=cwd, capture_output=True, text=True, encoding='utf-8')
    return p.returncode, p.stdout + p.stderr

def check(no, what, test):
    try: ok, seen = test()
    except Exception as e: ok, seen = False, f'{type(e).__name__}: {e}'
    rows.append((no, what, 'Pass' if ok else 'FAIL', str(seen).replace('|', '/'))); print(*rows[-1], sep=' | ')

def queries():
    fs = [R / 'fde' / n for n in ('01_query_results.md', '02_evidence_results.md')]; before = [f.read_text(encoding='utf-8') for f in fs]; code, out = run('fde/run_queries.py')
    return code == 0 and [f.read_text(encoding='utf-8') for f in fs] == before, out.strip() + '; same results as the saved files'

def loans():
    code, out = run('check_test_loans.py', 'open', cwd=R / 'test_loans'); line = next(l for l in out.splitlines() if 'errors' in l)
    n = re.search(r'errors (\d+); payment marks agree (\d+)/(\d+); actions agree (\d+)/(\d+)', line).groups()
    return code == 0 and n[0] == '0' and n[1] == n[2] and n[3] == n[4], line

def remake():
    clean = lambda p: p.read_bytes().replace(b'\r\n', b'\n')
    with tempfile.TemporaryDirectory() as t:
        shutil.copy(R / 'test_loans' / 'make_test_loans.py', t); code, out = run('make_test_loans.py', 'open', 'open', cwd=t)
        old = sorted((R / 'test_loans' / 'open').rglob('*.csv')); bad = [p.name for p in old if clean(p) != clean(pathlib.Path(t) / 'open' / p.relative_to(R / 'test_loans' / 'open'))]
    return code == 0 and old and not bad, f'{len(old)} files, {len(bad)} different'

def follow_up():
    code, out = run('test_loans/check_follow_up.py'); F = R / 'test_loans' / 'follow_up'; clean = lambda p: p.read_bytes().replace(b'\r\n', b'\n')
    with tempfile.TemporaryDirectory() as t:
        made, _ = run('test_loans/make_follow_up.py', t); old = sorted(F.rglob('*.csv')); bad = [p.name for p in old if clean(p) != clean(pathlib.Path(t) / p.relative_to(F))]
    return code == 0 and made == 0 and len(old) == 14 and not bad, out.split('; warnings')[0].strip() + f'; made again: {len(old)} files, {len(bad)} different'

def small_rules():
    code, out = run('checks/check_rules.py', 'small'); return code == 0, out.strip().splitlines()[-1]

def example():
    import monthly_status_one_loan as m
    got = m.status('2026-11-30'); keep = m.proofs[:]
    m.proofs[:] = [p for p in keep if p['proof_id'] != 'F00669']; without = m.status('2026-11-30'); m.proofs[:] = keep
    ok = got == (2142000, 2019000, 123000, 0) and without == (2142000, 1957500, 0, 184500)
    return ok, f'not explained Rs {got[2]:,}; if the visit is removed, it becomes waiting Rs {without[3]:,}, not blame'

def sums():
    import monthly_status_one_loan as m
    days = [(dt.date(2026, 6, 1) + dt.timedelta(i)).isoformat() for i in range(183)]; r = [m.status(d) for d in days]
    return all(p == e + n + w and min(e, n, w) >= 0 for p, e, n, w in r), f'{len(r)} days checked for loan L4328'

def report():
    pay = {p['payment_id']: p for p in csv.DictReader(open(DATA / 'payments.csv', encoding='utf-8-sig'))}
    pr = {p['proof_id']: p for p in csv.DictReader(open(DATA / 'proofs.csv', encoding='utf-8-sig'))}
    got = (pay['P03019']['amount'], pr['F00667']['quantity'], pr['F00668']['quantity'], pr['F00669']['quantity'])
    return got == ('184500', '9', '9', '3') and (9 - 3) * 184500 // 9 == 123000, f'paid, billed, delivered, seen = {got}'

def no_answers():
    guard = ("import sys, runpy\ndef h(e, a):\n    if e == 'open' and 'answers' in str(a[0]).replace(chr(92), '/').split('/'): raise SystemExit('READ ANSWERS')\n"
             "sys.addaudithook(h); f = sys.argv[1]; sys.argv = [f]; sys.path.insert(0, f.rsplit('/', 1)[0]); runpy.run_path(f, run_name='__main__')")
    files = ['fde/run_queries.py', 'experiments/monthly_status_one_loan.py', 'experiments/circle_rule_first_try.py']
    bad = [f for f in files if run('-c', guard, f)[0] != 0]; caught = 'READ ANSWERS' in run('-c', guard, 'experiments/score_circle_rule.py')[1]
    return not bad and caught, f'{len(files)} programs clean; the guard also caught the scorer, as it should'

def circle():
    code, out = run('experiments/score_circle_rule.py'); return code == 0 and 'found 3 | wrongly flagged 0' in out, out.strip()

def ai():
    import json, ai_cost
    e = json.loads((R / 'experiments' / 'ai_model_test_results.json').read_text(encoding='utf-8')); c = json.loads((R / 'experiments' / 'ai_cost_results.json').read_text(encoding='utf-8'))
    doc = (R / 'docs' / '25_ai_model_choice.md').read_text(encoding='utf-8'); right = {m: v['right'] for m, v in e.items()}
    ok = c == ai_cost.work() and all(v['right'] == sum(r['pass'] for r in v['rows']) and f"{v['right']} of 15" in doc for v in e.values()) and '1,31,063' in doc
    return ok, f'right answers out of 15: {right}. The models were not asked again here'

def cloud():
    import json, cloud_cost
    c = json.loads((R / 'experiments' / 'cloud_cost_results.json').read_text(encoding='utf-8')); doc = (R / 'docs' / '26_cloud_database_and_sign_in.md').read_text(encoding='utf-8')
    want = ['Rs 263', 'Rs 1,667', 'Rs 48,018', 'Rs 823', 'Rs 1,89,588', 'Rs 355']; v = [c[k]['total_rs_month'] for k in c]
    return c == cloud_cost.work() and v == [263, 1667, 48018, 189588] and [c[k]['total_rs_borrower_year'] for k in ('First version', 'Full bank')] == [823, 355] and all(w in doc for w in want), f'total a month in Rs: {v}'

def busy():
    import json, busy_hour
    b = json.loads((R / 'experiments' / 'busy_hour_results.json').read_text(encoding='utf-8')); doc = (R / 'fde' / '03_architecture.md').read_text(encoding='utf-8'); f = b['Full bank']
    return b == busy_hour.work() and f['answers_at_once_needed'] == 3 and '| 50 | 455 | 4,570 |' in doc and '| 2 | **3** | 13 |' in doc and '| 9.5 s | 9.7 s | 9.7 s |' in doc, f"full bank: {f['questions_busy_hour']} questions, {f['answers_at_once_needed']} answers at once needed"

def design():
    doc = (R / 'fde' / '03_architecture.md').read_text(encoding='utf-8'); rules = [l for l in doc.splitlines() if re.match(r'\| R\d+ \|', l)]
    no_test = [f'V{n}' for n in range(1, 12) if not any(re.search(rf'\bV{n}\b', l) and re.search(r'\bT\d+', l.split('|')[-2]) for l in rules)]
    return len(rules) == 16 and not no_test, no_test or f'{len(rules)} must-do points; all 11 must-never rules have a planned test'

def links():
    bad = [f'{f.name}: {u}' for f in R.rglob('*.md') for u in re.findall(r'\]\(([^)#]+)', f.read_text(encoding='utf-8')) if '://' not in u and not (f.parent / u).exists()]
    return not bad, bad or 'all files that we link to exist'

def private():
    files = [f for f in R.rglob('*') if f.is_file() and '.git' not in f.parts and f.suffix in ('.md', '.py', '.sql', '.csv', '.json')]
    pat = re.compile(r'[\w.+-]+@(?!anthropic\.com)[\w-]+\.\w+|C:[\\/]+Users[\\/]+\w+|sk-[A-Za-z0-9_-]{16,}|ghp_\w{20,}')
    bad = [f.name for f in files if pat.search(f.read_text(encoding='utf-8-sig'))]
    return not bad and not list(R.rglob('locked_do_not_open')), bad or f'{len(files)} files checked'

for a in (('A1', 'All data queries run and give the saved results', queries), ('A2', 'Practice loans agree with their answers', loans),
          ('A3', 'The same practice loans can be made again', remake), ('A4', 'L4328 gives the right amount, and changes when a proof is removed', example),
          ('A5', 'Explained + not explained + waiting = paid, every day', sums), ('A6', 'Papers in the sample report are real practice papers', report),
          ('A7', 'Programs do not read the answers', no_answers), ('A8', 'Circle rule. **Not a fair test**', circle),
          ('A9', 'Links between files work', links), ('A10', 'AI exam marks and costs in the document match the saved results', ai), ('A11', 'Cloud costs in the document match the program', cloud), ('A12', 'No email, computer path, key or locked loan in this repo', private),
          ('A13', 'Busiest hour in the design matches the program', busy), ('A14', 'Every must-never rule has a planned test in the design', design),
          ('A15', 'Follow-up practice data agrees with its answers, and can be made again', follow_up),
          ('A16', 'Money rules on small hand-made loans', small_rules)): check(*a)
good = sum(r[2] == 'Pass' for r in rows)
out = ['# Check results', '', f'Run on {dt.date.today():%d %B %Y} with `python checks/run_all.py`. **{good} of {len(rows)} passed.** Do not edit by hand.', '',
       '**This does not mean the tool works. It is only partly built.** These checks cover the practice data, early programs and the money rules on small hand-made loans.', '',
       '| No. | What we checked | Result | What we saw |', '|---|---|---|---|'] + ['| ' + ' | '.join(r) + ' |' for r in rows]
(R / 'checks' / 'results.md').write_text('\n'.join(out) + '\n', encoding='utf-8', newline='\n')
sys.exit(good != len(rows))
