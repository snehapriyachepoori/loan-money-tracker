"""Adds the 62 invented staff to our practice database, one time. Staff do not come in the nightly file:
who works here decides who sees what, so the weak nightly user may not change it. In a real bank this comes from its sign-in system.
RUN: python db/add_practice_staff.py"""
import csv, sys
from setup import R, psql

if __name__ == '__main__':
    q = lambda v: "'" + v.replace("'", "''") + "'"
    with open(R / 'test_loans' / 'follow_up' / 'data' / 'staff.csv', encoding='utf-8-sig') as f:
        rows = ','.join(f"({q(r['staff_id'])},{q(r['name'])},{q(r['role'])})" for r in csv.DictReader(f))     # on 30 November all still work here
    worked, answer, problem = psql(f'INSERT INTO staff VALUES {rows} ON CONFLICT DO NOTHING; SELECT count(*) FROM staff')
    sys.exit(problem if not worked else print(answer, 'staff in the database'))
