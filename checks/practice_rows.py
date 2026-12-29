"""The open practice loans as SQL, loaded by the weak nightly user. Used by the database tests. Never the locked loans, never the answers."""
import csv, pathlib
R = pathlib.Path(__file__).resolve().parent.parent


def load_sql(staff=None):
    """Gives (SQL, rows). staff: ready 'INSERT INTO staff' line; if empty, the managers are made from the loans."""
    d = R / 'test_loans' / 'open' / 'data'; text = lambda n: (d / f'{n}.csv').read_text(encoding='utf-8-sig')
    names = [f.stem for f in sorted(d.glob('*.csv'))]; rows = {n: list(csv.DictReader(text(n).splitlines())) for n in names}
    managers = sorted({r['officer_id'] for r in rows['loans']})
    sql = staff or 'INSERT INTO staff VALUES ' + ','.join(f"('{m}','Practice officer {m}','manager')" for m in managers) + ';'
    sql += '\nSET SESSION AUTHORIZATION loan_job;\n'
    for n in names: sql += f"CREATE TEMP TABLE raw_{n} ({', '.join(c + ' text' for c in rows[n][0])});\nCOPY raw_{n} FROM STDIN (FORMAT csv, HEADER);\n{text(n).strip()}\n\\.\n"
    sql += """INSERT INTO borrowers SELECT borrower_id, business_name, owner_name, trade, started_on::date, address, phone FROM raw_borrowers;
INSERT INTO sellers SELECT account_no, seller_name, owner_name, started_on::date, address, phone FROM raw_sellers;
INSERT INTO loans SELECT loan_id, borrower_id, loan_type, approved_amount::bigint, approved_on::date, branch, officer_id, times_renewed::int FROM raw_loans;
INSERT INTO promises SELECT loan_id, item_no::int, item, quantity::int, agreed_amount::bigint, seller_name, expected_by::date FROM raw_promises;
INSERT INTO payments SELECT payment_id, loan_id, paid_on::date, direction, amount::bigint, party_name, party_account, bank_note FROM raw_payments;
INSERT INTO proofs SELECT proof_id, loan_id, kind, proof_date::date, given_by, seller_name, item, quantity::int, amount::bigint, coalesce(string_to_array(serial_numbers, ';'), '{}'), what_was_seen FROM raw_proofs;
INSERT INTO messages (loan_id, sent_on, from_whom, text, accepted) SELECT loan_id, sent_on::date, from_whom, text, bank_accepted = 'yes' FROM raw_messages;
INSERT INTO confirmations SELECT loan_id, contacted_on::date, result FROM raw_confirmations;
INSERT INTO repayments SELECT loan_id, due_on::date, amount_due::bigint, paid_on::date, amount_paid::bigint FROM raw_repayments;
INSERT INTO monthly_figures SELECT loan_id, (month || '-01')::date, sales_this_year::bigint, sales_last_year::bigint, stock_reported::bigint FROM raw_monthly_figures;
INSERT INTO usual_prices SELECT item, low_price::bigint, high_price::bigint FROM raw_usual_prices;
"""
    return sql, rows
