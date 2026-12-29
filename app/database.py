"""Opens the database as one of the two weak users. Never as the boss."""
import os, pathlib
import psycopg
ENV = pathlib.Path(__file__).resolve().parent.parent / '.env'
PASSWORD = {'loan_job': 'JOB_DB_PASSWORD', 'loan_app': 'APP_DB_PASSWORD'}


def connect(user, db='loans'):
    lines = ENV.read_text(encoding='utf-8').splitlines() if ENV.exists() else []
    s = {**dict(line.split('=', 1) for line in lines if '=' in line and not line.startswith('#')), **os.environ}
    return psycopg.connect(host=s.get('DB_HOST') or '127.0.0.1', port=s.get('DB_PORT') or 5433, dbname=db, user=user,
                           password=s[PASSWORD[user]], connect_timeout=5)
