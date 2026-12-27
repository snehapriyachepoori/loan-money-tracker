-- FDE step 1: what does the bank's data really show?
-- Open practice loans only. The answers folder is never read.
-- "Today" in this data is 30 November 2026.
-- Run all of them:  python fde/run_queries.py

-- Q01 | How many rows are in each table?
SELECT 'borrowers' AS table_name, COUNT(*) AS row_count FROM borrowers
UNION ALL SELECT 'loans', COUNT(*) FROM loans
UNION ALL SELECT 'promises', COUNT(*) FROM promises
UNION ALL SELECT 'payments', COUNT(*) FROM payments
UNION ALL SELECT 'proofs', COUNT(*) FROM proofs
UNION ALL SELECT 'sellers', COUNT(*) FROM sellers
UNION ALL SELECT 'messages', COUNT(*) FROM messages
UNION ALL SELECT 'confirmations', COUNT(*) FROM confirmations
UNION ALL SELECT 'repayments', COUNT(*) FROM repayments
UNION ALL SELECT 'monthly_figures', COUNT(*) FROM monthly_figures
UNION ALL SELECT 'usual_prices', COUNT(*) FROM usual_prices;

-- Q02 | How many loans of each type, and for how much money?
SELECT loan_type, COUNT(*) AS loans, SUM(approved_amount) AS approved_rs,
       MIN(approved_on) AS first_approved, MAX(approved_on) AS last_approved
FROM loans GROUP BY loan_type;

-- Q03 | Which important fields are empty? (Wages are left out, because they have no seller.)
SELECT 'machine without seller' AS gap, SUM(seller_name IS NULL) AS empty_rows, COUNT(*) AS all_rows FROM promises WHERE item IN (SELECT item FROM usual_prices)
UNION ALL SELECT 'machine without expected date', SUM(expected_by IS NULL), COUNT(*) FROM promises WHERE item IN (SELECT item FROM usual_prices)
UNION ALL SELECT 'machine without seller or date', SUM(seller_name IS NULL OR expected_by IS NULL), COUNT(*) FROM promises WHERE item IN (SELECT item FROM usual_prices)
UNION ALL SELECT 'term loans with such a machine', COUNT(DISTINCT CASE WHEN seller_name IS NULL OR expected_by IS NULL THEN loan_id END), COUNT(DISTINCT loan_id) FROM promises WHERE item IN (SELECT item FROM usual_prices)
UNION ALL SELECT 'payment without account number', SUM(party_account IS NULL), COUNT(*) FROM payments
UNION ALL SELECT 'term payment without account number', SUM(p.party_account IS NULL), COUNT(*)
  FROM payments p JOIN loans l USING (loan_id) WHERE l.loan_type = 'term';

-- Q04 | Do any rows point to a loan or borrower that does not exist?
SELECT 'payments' AS table_name, COUNT(*) AS lost_rows FROM payments WHERE loan_id NOT IN (SELECT loan_id FROM loans)
UNION ALL SELECT 'promises', COUNT(*) FROM promises WHERE loan_id NOT IN (SELECT loan_id FROM loans)
UNION ALL SELECT 'proofs', COUNT(*) FROM proofs WHERE loan_id NOT IN (SELECT loan_id FROM loans)
UNION ALL SELECT 'repayments', COUNT(*) FROM repayments WHERE loan_id NOT IN (SELECT loan_id FROM loans)
UNION ALL SELECT 'loans without borrower', COUNT(*) FROM loans WHERE borrower_id NOT IN (SELECT borrower_id FROM borrowers);

-- Q05 | Is any payment entered twice?
SELECT 'same payment number' AS test, COUNT(*) AS repeats FROM (SELECT payment_id FROM payments GROUP BY payment_id HAVING COUNT(*) > 1)
UNION ALL SELECT 'same loan, day, amount, name and direction', COUNT(*) FROM
  (SELECT 1 FROM payments GROUP BY loan_id, paid_on, amount, party_name, direction HAVING COUNT(*) > 1);

-- Q06 | Do the promised items add up to the approved term loan?
SELECT COUNT(*) AS term_loans, SUM(diff = 0) AS equal, SUM(diff > 0) AS promise_is_more, SUM(diff < 0) AS promise_is_less
FROM (SELECT l.loan_id, SUM(p.agreed_amount) - l.approved_amount AS diff
      FROM loans l JOIN promises p USING (loan_id) WHERE l.loan_type = 'term' GROUP BY l.loan_id);

-- Q07 | How often is one seller account written with different names?
SELECT COUNT(*) AS accounts, SUM(names > 1) AS accounts_with_many_names, MAX(names) AS most_names
FROM (SELECT party_account, COUNT(DISTINCT party_name) AS names FROM payments
      WHERE party_account IS NOT NULL GROUP BY party_account);

-- Q08 | When term-loan money is paid, does the receiver match the promise?
SELECT CASE WHEN by_name THEN '1 same name as promised'
            WHEN by_account THEN '2 name is written differently, but the account belongs to a promised seller'
            WHEN party_account IS NULL THEN '3 no account number, name does not match'
            WHEN open_promise THEN '4 not matched, and this loan has a promise without a seller'
            ELSE '5 not matched at all' END AS result,
       COUNT(*) AS payments, SUM(amount) AS paid_rs
FROM (SELECT p.amount, p.party_account,
        EXISTS (SELECT 1 FROM promises r WHERE r.loan_id = p.loan_id AND LOWER(r.seller_name) = LOWER(p.party_name)) AS by_name,
        EXISTS (SELECT 1 FROM promises r JOIN sellers s ON s.seller_name = r.seller_name
                WHERE r.loan_id = p.loan_id AND s.account_no = p.party_account) AS by_account,
        EXISTS (SELECT 1 FROM promises r WHERE r.loan_id = p.loan_id AND r.seller_name IS NULL) AS open_promise
      FROM payments p JOIN loans l USING (loan_id) WHERE l.loan_type = 'term' AND p.direction = 'out')
GROUP BY 1 ORDER BY 1;

-- Q09 | Which promised machines are more than 30 days late with nothing except perhaps a bill?
SELECT COUNT(*) AS items_past_30_days, SUM(only_bill) AS no_delivery_photo_or_visit,
       COUNT(DISTINCT CASE WHEN only_bill THEN loan_id END) AS loans_affected,
       SUM(CASE WHEN only_bill THEN agreed_amount ELSE 0 END) AS promised_rs
FROM (SELECT r.loan_id, r.agreed_amount, NOT EXISTS (SELECT 1 FROM proofs f WHERE f.loan_id = r.loan_id
        AND f.item = r.item AND f.kind <> 'bill') AS only_bill
      FROM promises r WHERE r.expected_by IS NOT NULL AND JULIANDAY('2026-11-30') - JULIANDAY(r.expected_by) > 30
        AND r.item IN (SELECT item FROM usual_prices));

-- Q10 | Where did a visitor count fewer things than the bill says?
SELECT b.loan_id, b.item, b.quantity AS billed, v.seen, b.amount AS bill_rs,
       ROUND(b.amount * (b.quantity - v.seen) / b.quantity) AS missing_rs
FROM proofs b JOIN (SELECT loan_id, item, MAX(quantity) AS seen FROM proofs WHERE kind = 'visit' GROUP BY loan_id, item) v
  ON v.loan_id = b.loan_id AND v.item = b.item
WHERE b.kind = 'bill' AND v.seen < b.quantity ORDER BY b.loan_id;

-- Q11 | Which serial numbers appear in more than one loan?
SELECT serial, GROUP_CONCAT(DISTINCT loan_id) AS loans FROM proof_serials
GROUP BY serial HAVING COUNT(DISTINCT loan_id) > 1 ORDER BY serial;

-- Q12 | Which bills are more than 10% above the usual high price?
SELECT f.loan_id, f.item, ROUND(f.amount / f.quantity) AS price_each, u.high_price AS usual_high,
       ROUND(100.0 * (f.amount / f.quantity) / u.high_price - 100) AS percent_above,
       EXISTS (SELECT 1 FROM messages m WHERE m.loan_id = f.loan_id AND m.bank_accepted = 'yes'
               AND LOWER(m.text) LIKE '%' || LOWER(f.item) || '%') AS reason_accepted
FROM proofs f JOIN usual_prices u USING (item)
WHERE f.kind = 'bill' AND 1.0 * f.amount / f.quantity > 1.1 * u.high_price ORDER BY f.loan_id;

-- Q13 | Which promised sellers are new, or share a phone or address with the borrower?
SELECT COUNT(*) AS loan_seller_pairs,
       SUM(JULIANDAY(approved_on) - JULIANDAY(seller_start) < 180) AS seller_under_6_months,
       SUM(seller_phone = borrower_phone) AS same_phone, SUM(seller_address = borrower_address) AS same_address
FROM (SELECT DISTINCT l.loan_id, l.approved_on, s.seller_name, s.started_on AS seller_start, s.phone AS seller_phone,
        s.address AS seller_address, b.phone AS borrower_phone, b.address AS borrower_address
      FROM loans l JOIN promises r USING (loan_id) JOIN sellers s ON s.seller_name = r.seller_name
      JOIN borrowers b USING (borrower_id));

-- Q14 | Was every borrower asked directly whether they know the loan?
SELECT l.loan_type, COALESCE(c.result, 'never contacted') AS result, COUNT(*) AS loans
FROM loans l LEFT JOIN confirmations c USING (loan_id) GROUP BY 1, 2 ORDER BY 1, 3 DESC;

-- Q15 | Which repayments are late or short?
SELECT COUNT(*) AS repayments_due, SUM(COALESCE(amount_paid, 0) >= amount_due AND paid_on <= due_on) AS paid_on_time,
       SUM(COALESCE(amount_paid, 0) >= amount_due AND paid_on > due_on) AS paid_late,
       SUM(COALESCE(amount_paid, 0) < amount_due) AS short_or_unpaid,
       COUNT(DISTINCT CASE WHEN COALESCE(amount_paid, 0) < amount_due THEN loan_id END) AS loans_short
FROM repayments;

-- Q16 | How much money leaves as cash?
SELECT l.loan_type, SUM(p.amount) AS money_out_rs, SUM(CASE WHEN p.bank_note LIKE '%CASH%' THEN p.amount ELSE 0 END) AS cash_rs,
       ROUND(100.0 * SUM(CASE WHEN p.bank_note LIKE '%CASH%' THEN p.amount ELSE 0 END) / SUM(p.amount), 1) AS cash_percent
FROM payments p JOIN loans l USING (loan_id) WHERE p.direction = 'out' GROUP BY l.loan_type;

-- Q17 | Which daily-loan businesses sold at least 30% less than the same months last year?
SELECT COUNT(*) AS daily_loans, SUM(now_rs < 0.7 * before_rs) AS sales_down_30_percent
FROM (SELECT loan_id, SUM(sales_this_year) AS now_rs, SUM(sales_last_year) AS before_rs FROM monthly_figures GROUP BY loan_id);

-- Q18 | How many loans were renewed?
SELECT loan_type, SUM(times_renewed > 0) AS renewed_loans, MAX(times_renewed) AS most_renewals, COUNT(*) AS loans
FROM loans GROUP BY loan_type;

-- Q19 | Which information does the bank not have at all in this data?
SELECT needed, CASE WHEN EXISTS (SELECT 1 FROM all_columns WHERE column_name LIKE pattern) THEN 'yes' ELSE 'MISSING' END AS in_data
FROM (SELECT 'account balance' AS needed, '%balance%' AS pattern UNION ALL SELECT 'owner of an alert', '%alert%'
  UNION ALL SELECT 'reason for delay', '%reason%' UNION ALL SELECT 'decision made', '%decision%'
  UNION ALL SELECT 'consent', '%consent%' UNION ALL SELECT 'security for the loan', '%security%'
  UNION ALL SELECT 'final result of the loan', '%final%');

-- Q20 | One loan from promise to proof: L4328
SELECT r.item, r.quantity AS promised, r.expected_by,
  (SELECT quantity FROM proofs f WHERE f.loan_id = r.loan_id AND f.item = r.item AND f.kind = 'bill') AS billed,
  (SELECT quantity FROM proofs f WHERE f.loan_id = r.loan_id AND f.item = r.item AND f.kind = 'delivery note') AS on_delivery_note,
  (SELECT quantity FROM proofs f WHERE f.loan_id = r.loan_id AND f.item = r.item AND f.kind IN ('visit','photo') ORDER BY kind DESC LIMIT 1) AS seen
FROM promises r WHERE r.loan_id = 'L4328' ORDER BY r.item_no;

-- Q21 | For billed machines, who gave the strongest proof?
SELECT strongest_proof, COUNT(*) AS billed_items, SUM(amount) AS bill_rs
FROM (SELECT b.amount, CASE
        WHEN EXISTS (SELECT 1 FROM proofs f WHERE f.loan_id = b.loan_id AND f.item = b.item AND f.kind = 'visit') THEN '1 visit by the bank or an outside checker'
        WHEN EXISTS (SELECT 1 FROM proofs f WHERE f.loan_id = b.loan_id AND f.item = b.item AND f.kind = 'photo') THEN '2 photo from the borrower'
        WHEN EXISTS (SELECT 1 FROM proofs f WHERE f.loan_id = b.loan_id AND f.item = b.item AND f.kind = 'delivery note') THEN '3 delivery note from the seller'
        ELSE '4 only a bill' END AS strongest_proof
      FROM proofs b WHERE b.kind = 'bill') GROUP BY 1 ORDER BY 1;

-- Q22 | How many sellers are named in the promises of more than one loan?
SELECT COUNT(*) AS promised_sellers, SUM(loans > 1) AS in_more_than_one_loan, MAX(loans) AS most_loans
FROM (SELECT seller_name, COUNT(DISTINCT loan_id) AS loans FROM promises WHERE seller_name IS NOT NULL GROUP BY seller_name);

-- Q23 | What kind of loans have payments that look repeated?
SELECT l.loan_type, x.bank_note, COUNT(*) AS repeated_groups, MIN(x.amount) AS smallest_rs, MAX(x.amount) AS largest_rs
FROM (SELECT loan_id, amount, MIN(bank_note) AS bank_note FROM payments
      GROUP BY loan_id, paid_on, amount, party_name, direction HAVING COUNT(*) > 1) x
JOIN loans l USING (loan_id) GROUP BY 1, 2 ORDER BY 1, 2;

-- Q24 | Of the late machines in Q09, how many have a message that the bank accepted?
SELECT CASE WHEN accepted THEN 'bank accepted a delay or change' ELSE 'no accepted reason in our data' END AS result,
       COUNT(*) AS items, SUM(agreed_amount) AS promised_rs, GROUP_CONCAT(loan_id, ', ') AS loans
FROM (SELECT r.loan_id, r.agreed_amount, EXISTS (SELECT 1 FROM messages m WHERE m.loan_id = r.loan_id
        AND m.bank_accepted = 'yes' AND LOWER(m.text) LIKE '%' || LOWER(r.item) || '%') AS accepted
      FROM promises r WHERE JULIANDAY('2026-11-30') - JULIANDAY(r.expected_by) > 30
        AND r.item IN (SELECT item FROM usual_prices)
        AND NOT EXISTS (SELECT 1 FROM proofs f WHERE f.loan_id = r.loan_id AND f.item = r.item AND f.kind <> 'bill'))
GROUP BY 1 ORDER BY 1;
