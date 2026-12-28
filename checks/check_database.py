"""Tests build step 2: is our practice database in Docker healthy, private and safe to restart?
It deletes the box and starts it again, but never deletes the volume. It uses only its own small test table.
RUN: python checks/check_database.py      (Docker Desktop must be running)"""
import pathlib, shutil, socket, subprocess, sys
R = pathlib.Path(__file__).resolve().parent.parent
DOCKER = shutil.which('docker') or r'C:\Program Files\Docker\Docker\resources\bin\docker.exe'
ok = True

def dc(*a):
    p = subprocess.run([DOCKER, 'compose', *a], cwd=R, capture_output=True, text=True, encoding='utf-8')
    return p.returncode, p.stdout.strip(), p.stderr.strip()

def sql(q):
    code, out, err = dc('exec', '-T', 'db', 'sh', '-c', 'psql -U "$POSTGRES_USER" -d loans -v ON_ERROR_STOP=1 -qAtc "$0"', q)
    if code: raise RuntimeError(err)
    return out

def show(what, passed, seen):
    global ok; ok &= bool(passed); print('Pass' if passed else 'FAIL', '|', what, '|', seen)

def login(password):
    """Signs in over the network, as an app would. Inside the box itself no password is asked, so that would prove nothing."""
    return dc('exec', '-T', '-e', f'PGPASSWORD={password}', 'db', 'sh', '-c', 'psql -h "$(hostname -i)" -U "$POSTGRES_USER" -d loans -Atc "SELECT 1"')

code, out, err = dc('up', '-d', '--wait')
if code: sys.exit(f'Could not start the database: {err}')
show('It starts and is healthy', True, sql('SHOW server_version'))
show('Document search is inside', sql("SELECT count(*) FROM pg_available_extensions WHERE name = 'vector'") == '1', 'pgvector ' + sql("SELECT default_version FROM pg_available_extensions WHERE name = 'vector'"))

place = dc('port', 'db', '5432')[1]; host, port = place.rsplit(':', 1)
with socket.create_connection((host, int(port)), 5) as s:
    s.sendall(b'\x00\x00\x00\x08\x04\xd2\x16\x2f'); reply = s.recv(1)     # asks PostgreSQL: do you speak SSL? It answers S or N
show('Only this laptop can reach it', host == '127.0.0.1' and reply in (b'S', b'N'), place)

right = dict(l.split('=', 1) for l in (R / '.env').read_text(encoding='utf-8').splitlines() if '=' in l and l[0] != '#')['DB_ADMIN_PASSWORD']
good, bad = login(right), login('wrong')
show('Right password enters, wrong password is refused', good[:2] == (0, '1') and bad[0] != 0 and 'password authentication failed' in bad[2], 'refused as it should')

sql('DROP TABLE IF EXISTS step2_test; CREATE TABLE step2_test (note text)'); sql("INSERT INTO step2_test VALUES ('9 billed, 3 seen')")
try:
    dc('restart', 'db'); dc('up', '-d', '--wait')
    show('Data stays after a restart', sql('SELECT note FROM step2_test') == '9 billed, 3 seen', 'row is there')
    old = dc('ps', '-q', 'db')[1]; dc('down'); gone = dc('ps', '-aq', 'db')[1] == ''; dc('up', '-d', '--wait'); new = dc('ps', '-q', 'db')[1]
    show('Data stays after the box is deleted and made again', gone and old != new and sql('SELECT note FROM step2_test') == '9 billed, 3 seen', f'old box {old[:6]}, new box {new[:6]}, row is there')
finally: sql('DROP TABLE IF EXISTS step2_test')
sys.exit(not ok)
