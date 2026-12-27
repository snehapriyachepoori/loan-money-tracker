"""Scores the circle rule on the OPEN set. Only this file reads answers."""
import csv, pathlib
from circle_rule_first_try import flag
A = pathlib.Path(__file__).resolve().parent.parent / 'test_loans' / 'open' / 'answers' / 'loan_answers.csv'
truth = {a['loan_id'] for a in csv.DictReader(open(A, encoding='utf-8-sig')) if a['story'] == 'd_circle'}
print('circle loans', len(truth), '| found', len(flag & truth), '| wrongly flagged', len(flag - truth))
