"""Packs the 120 open practice loans the way a bank would send them: 12 csv files and a control note, for 30 November 2026.
It takes only 'data', never the answers. Balances are empty for now: they belong to the follow-up story.
RUN: python test_loans/make_delivery.py <new folder>"""
import csv, json, pathlib, shutil, sys
D = pathlib.Path(__file__).resolve().parent / 'open' / 'data'
MONEY = {'loans': ['approved_amount'], 'promises': ['agreed_amount'], 'payments': ['amount'], 'proofs': ['amount'], 'repayments': ['amount_due', 'amount_paid'],
         'monthly_figures': ['sales_this_year', 'sales_last_year', 'stock_reported'], 'usual_prices': ['low_price', 'high_price'], 'balances': ['balance']}


def write_control(folder, from_day, day):
    """Counts the files, as the bank would do in its own system."""
    files = {}
    for f in sorted(pathlib.Path(folder).glob('*.csv')):
        with open(f, encoding='utf-8-sig', newline='') as h: rows = list(csv.DictReader(h))
        files[f.name] = {'rows': len(rows), 'total': sum(int(r[c]) for r in rows for c in MONEY.get(f.stem, []) if r[c].lstrip('-').isdigit())}
    (pathlib.Path(folder) / 'control.json').write_text(json.dumps({'from_day': from_day, 'day': day, 'files': files}, indent=1), encoding='utf-8')


def make(folder):
    folder = pathlib.Path(folder); folder.mkdir(parents=True)          # stops if the folder is already there
    for f in D.glob('*.csv'): shutil.copy(f, folder)
    (folder / 'balances.csv').write_text('borrower_id,day,balance\n', encoding='utf-8')
    write_control(folder, '2024-01-01', '2026-11-30')


if __name__ == '__main__': make(sys.argv[1]); print('made', sys.argv[1])
