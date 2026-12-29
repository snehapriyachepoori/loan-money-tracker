"""Makes the tables and database users in our practice database, one time, and then adds each new change once. It never deletes anything.
RUN: python db/setup.py      (Docker Desktop and the database must be running)"""
import pathlib, secrets, shutil, subprocess, sys
R = pathlib.Path(__file__).resolve().parent.parent
ENV = R / '.env'
SCHEMA = R / 'db' / 'schema.sql'
CHANGES = sorted((R / 'db' / 'changes').glob('[0-9][0-9]_*.sql'))     # 01_..., 02_...
DOCKER = shutil.which('docker') or r'C:\Program Files\Docker\Docker\resources\bin\docker.exe'


def settings():
    return dict(line.split('=', 1) for line in ENV.read_text(encoding='utf-8').splitlines() if '=' in line and not line.startswith('#'))


def psql(sql, db='loans'):
    """Runs SQL as the boss, all or nothing. Gives back (worked, answer, problem). SQL goes in by a pipe, so passwords are not in the command."""
    p = subprocess.run([DOCKER, 'compose', 'exec', '-T', 'db', 'sh', '-c', 'psql -U "$POSTGRES_USER" -d "$0" -v ON_ERROR_STOP=1 -1qAt', db],
                       cwd=R, input=sql, capture_output=True, text=True, encoding='utf-8')
    return p.returncode == 0, p.stdout.strip(), p.stderr.strip()


def add_missing_passwords():
    have = settings()
    new = [f'{name}={secrets.token_urlsafe(24)}' for name in ('APP_DB_PASSWORD', 'JOB_DB_PASSWORD') if not have.get(name)]
    if new:
        kept = [line for line in ENV.read_text(encoding='utf-8').splitlines() if line not in ('APP_DB_PASSWORD=', 'JOB_DB_PASSWORD=')]
        ENV.write_text('\n'.join(kept + new) + '\n', encoding='utf-8', newline='\n')


def make_tables(db='loans', schema=SCHEMA):
    worked, answer, problem = psql(pathlib.Path(schema).read_text(encoding='utf-8'), db)
    return (worked, answer, problem) if not worked else add_changes(db)


def add_changes(db='loans'):
    """Runs only the changes this database does not have yet. The number of the last one is kept as a note on the schema."""
    worked, note, problem = psql("SELECT obj_description('public'::regnamespace)", db)
    if not worked: return worked, note, problem
    last, new = int(note) if note.isdigit() else 0, []
    for f in CHANGES:
        number = int(f.name[:2])
        if number <= last: continue
        worked, _, problem = psql(f"{f.read_text(encoding='utf-8')}\nCOMMENT ON SCHEMA public IS '{number}';", db)      # both or nothing
        if not worked: return False, '', f'{f.name}: {problem}'
        new.append(f.name)
    return True, ', '.join(new), ''


if __name__ == '__main__':
    worked, count, problem = psql("SELECT count(*) FROM pg_tables WHERE schemaname = 'public'")
    if not worked: sys.exit(f'The database does not answer: {problem}')
    if count != '0':
        worked, new, problem = add_changes()
        sys.exit(f'{count} tables were already there. New changes: {new or "none"}' if worked else f'Nothing was changed: {problem}')
    add_missing_passwords()
    worked, _, problem = make_tables()
    if not worked: sys.exit(f'Nothing was made: {problem}')
    s = settings()
    worked, _, problem = psql(f"SET log_statement = 'none'; ALTER ROLE loan_app PASSWORD '{s['APP_DB_PASSWORD']}'; ALTER ROLE loan_job PASSWORD '{s['JOB_DB_PASSWORD']}';")
    if not worked: sys.exit('The tables are made, but the passwords could not be set')
    print(psql("SELECT count(*) FROM pg_tables WHERE schemaname = 'public'")[1], 'tables made')
