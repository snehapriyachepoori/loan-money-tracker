"""Makes the tables and database users in our practice database, one time. It never deletes anything.
RUN: python db/setup.py      (Docker Desktop and the database must be running)"""
import pathlib, secrets, shutil, subprocess, sys
R = pathlib.Path(__file__).resolve().parent.parent
ENV = R / '.env'
SCHEMA = R / 'db' / 'schema.sql'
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
    return psql(pathlib.Path(schema).read_text(encoding='utf-8'), db)


if __name__ == '__main__':
    worked, count, problem = psql("SELECT count(*) FROM pg_tables WHERE schemaname = 'public'")
    if not worked: sys.exit(f'The database does not answer: {problem}')
    if count != '0': sys.exit(f'{count} tables are already there. Nothing was changed.')
    add_missing_passwords()
    worked, _, problem = make_tables()
    if not worked: sys.exit(f'Nothing was made: {problem}')
    s = settings()
    worked, _, problem = psql(f"SET log_statement = 'none'; ALTER ROLE loan_app PASSWORD '{s['APP_DB_PASSWORD']}'; ALTER ROLE loan_job PASSWORD '{s['JOB_DB_PASSWORD']}';")
    if not worked: sys.exit('The tables are made, but the passwords could not be set')
    print(psql("SELECT count(*) FROM pg_tables WHERE schemaname = 'public'")[1], 'tables made')
