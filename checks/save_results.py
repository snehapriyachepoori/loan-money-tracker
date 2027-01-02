"""Runs every test and keeps the full result of each one in checks/test_results/<day>/, so anybody can read later what was tested and what came out.
RUN: python checks/save_results.py       (the database must be running; about three minutes)"""
import concurrent.futures as cf, pathlib, re, subprocess, sys, time
from datetime import date, datetime
R = pathlib.Path(__file__).resolve().parent.parent; OUT = R / 'checks' / 'test_results' / f'{date.today()}'
TOGETHER = {'tables': ('check_tables.py',), 'follow_up_data': ('check_follow_up_data.py',), 'loading': ('check_load.py',), 'money_rules': ('check_rules.py',), 'break_the_rules': ('break_on_purpose.py', 'rules'), 'break_the_loader': ('break_on_purpose.py', 'load')}
ALONE = {'database': ('check_database.py',), 'project': ('run_all.py',)}     # check_database restarts the database


def run(job):
    name, (program, *more) = job; start = time.time()
    p = subprocess.run([sys.executable, '-B', '-X', 'utf8', str(R / 'checks' / program), *more], cwd=R, capture_output=True, text=True, encoding='utf-8')
    text = (p.stdout + p.stderr).replace(str(R), '.').replace(R.as_posix(), '.'); text = re.sub(r'[A-Za-z]:[\\/]Users[\\/]\S*', '(path)', text)      # this repo is public: no computer paths
    return name, ' '.join([program, *more]), p.returncode == 0, round(time.time() - start), text.strip()


with cf.ThreadPoolExecutor(3) as ex: done = list(ex.map(run, TOGETHER.items()))
done += [run(j) for j in ALONE.items()]
OUT.mkdir(parents=True, exist_ok=True)
for name, _, _, _, text in done: (OUT / f'{name}.txt').write_text(text + '\n', encoding='utf-8', newline='\n')
last = lambda t: next((x for x in reversed(t.splitlines()) if re.search(r'\d+ of \d+', x)), t.splitlines()[-1] if t else '').replace('|', '/')[:90]
rows = [f"| `{cmd}` | {'Pass' if ok else '**FAIL**'} | {last(text)} | {sec} s | [{name}.txt]({name}.txt) |" for name, cmd, ok, sec, text in done]
version = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], cwd=R, capture_output=True, text=True).stdout.strip()
(OUT / 'README.md').write_text('\n'.join([f'# Test results, {date.today()}', '', f'Run at {datetime.now():%H:%M}, on the code saved after commit `{version}`. Made by `python checks/save_results.py`. Do not edit by hand.', '',
    '| Test program | Result | Last line | Time | Every single test |', '|---|---|---|---|---|', *rows]) + '\n', encoding='utf-8', newline='\n')
print('\n'.join(rows)); sys.exit(not all(d[2] for d in done))
