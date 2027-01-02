"""Do our tests notice a mistake? This program changes ONE line of the tool (only in memory, never in the file), then runs the tests.
If the tests still pass, they are too weak: "NOT CAUGHT".
RUN: python checks/break_on_purpose.py rules      (12 breaks, no database)
     python checks/break_on_purpose.py load       (9 breaks, needs the database)"""
import concurrent.futures as cf, pathlib, subprocess, sys
R = pathlib.Path(__file__).resolve().parent.parent
RUN = '''import sys,types,runpy,pathlib
name,a,b,arg=sys.argv[1:5]; sys.path[:0]=['app']; s=pathlib.Path(f'app/{name}.py').read_text(encoding='utf-8'); assert s.count(a)==1,a
if 'autocommit' in b: s=s.replace(' ON COMMIT DROP','').replace('CREATE TEMP TABLE s (','DROP TABLE IF EXISTS s; CREATE TEMP TABLE s (')
m=types.ModuleType(name); m.__file__=f'app/{name}.py'; sys.modules[name]=m; exec(compile(s.replace(a,b),name,'exec'),m.__dict__)
sys.argv=['x',arg]; runpy.run_path(f'checks/check_{name}.py',run_name='__main__')'''
# what we break: (the right line, the wrong line)
LOAD = {
    'row count not checked':("if len(rows) != control['rows']","if False"),'total not checked':("if total != control['total']","if False"),
    'missing days not noticed':("if last and first > last + timedelta(1)","if False"),'old delivery accepted':("if last and day < last:","if False:"),
    'changed payment ignored':("if not may_change: aside |=","if False: aside |="),'same delivery not noticed':("if cur.fetchone(): return 'same'","if False: return 'same'"),
    'bad-row limit off':("MAX_ASIDE = 0.05","MAX_ASIDE = 9"),'no waiting line for two loads':("""cur.execute("SELECT pg_advisory_xact_lock(hashtext('nightly load'))")""","pass"),
    'not all-or-nothing':("with con.transaction(), con.cursor() as cur:  ","con.autocommit = True\n            with con.cursor() as cur:  ")}
RULES = {
    'late limit 29':("LATE_DAYS = 30 ","LATE_DAYS = 29 "),'no-date promise never late':("NO_DATE_DAYS = 120 ","NO_DATE_DAYS = 99999 "),'oldest visit counts':("v = kinds['visit'][-1]","v = kinds['visit'][0]"),
    'visit before the date blames':("(kinds['visit'][-1]['proof_date'] >= due or late > LATE_DAYS)","True"),'names joined without amount':("else 1 if plain(seller) in f['same_names'] else 3","else 3"),
    'name alone is enough':("return 1 if seller is None or alike","return 3 if seller is None or alike"),'unaccepted message counts':("if m['accepted'] and any","if any"),
    'refund ignored':("    if back:\n        x.paid","    if False:\n        x.paid"),'cash is blamed':("x.cannot_see, x.not_explained = sum(p['amount'] for p in cash), sum(p['amount'] for p in left)","x.cannot_see, x.not_explained = 0, sum(p['amount'] for p in left + cash)"),
    'waiting rows ignored':("if f['rows_aside']:","if False:"),'circle shown to the manager':("whole, signs = judge_daily(f); private += signs","whole, signs = judge_daily(f); private += signs; whole.say('circle', 'ask') if signs else None"),
    'double serial ignored':("if double: part(","if False: part(")}


def one(job):
    name, i, what, (right, wrong) = job
    p = subprocess.run([sys.executable, '-B', '-X', 'utf8', '-c', RUN, name, right, wrong, 'small' if name == 'rules' else f'loans_test_break{i}'], cwd=R, capture_output=True, text=True, encoding='utf-8')
    fails = [x[7:] for x in p.stdout.splitlines() if x.startswith('FAIL')]
    error = (p.stderr.strip().splitlines() or [''])[-1]
    stopped = p.returncode != 0 and not error.startswith(('AssertionError', 'SyntaxError', 'NameError', 'IndentationError'))      # those would be mistakes in the break itself
    return bool(fails) or stopped, what, fails[0] if fails else 'The program stopped: ' + error


if __name__ == '__main__':
    name = sys.argv[1] if len(sys.argv) > 1 else 'rules'; jobs = [(name, i, k, v) for i, (k, v) in enumerate((LOAD if name == 'load' else RULES).items())]
    with cf.ThreadPoolExecutor(3) as ex: done = list(ex.map(one, jobs))
    for ok, what, seen in done: print('Caught' if ok else 'NOT CAUGHT', '|', what, '|', seen[:170])
    print(f'{sum(d[0] for d in done)} of {len(done)} caught'); sys.exit(not all(d[0] for d in done))
