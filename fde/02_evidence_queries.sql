-- FDE step 2: which causes does the data support?
-- Open practice loans only. The answers folder is never read. "Today" is 30 November 2026.
-- Run all of them:  python fde/run_queries.py
-- A "sign" is something a person should ask about. It is NOT proof that anyone did wrong.
-- Helper table: one row for each promised machine, with its signs.
CREATE TABLE machine AS
SELECT m.*, (late_no_proof OR fewer_seen OR shared_serial OR high_price) AS sign FROM (
  SELECT r.loan_id, r.item_no, r.item, r.agreed_amount, r.seller_name, r.expected_by,
    EXISTS (SELECT 1 FROM proofs f WHERE f.loan_id = r.loan_id AND f.item = r.item AND f.kind <> 'bill') AS has_proof,
    EXISTS (SELECT 1 FROM proofs f WHERE f.loan_id = r.loan_id AND f.item = r.item AND f.kind = 'visit') AS has_visit,
    EXISTS (SELECT 1 FROM messages g WHERE g.loan_id = r.loan_id AND g.bank_accepted = 'yes' AND LOWER(g.text) LIKE '%' || LOWER(r.item) || '%') AS accepted,
    (r.expected_by IS NOT NULL AND JULIANDAY('2026-11-30') - JULIANDAY(r.expected_by) > 30
      AND NOT EXISTS (SELECT 1 FROM proofs f WHERE f.loan_id = r.loan_id AND f.item = r.item AND f.kind <> 'bill')
      AND NOT EXISTS (SELECT 1 FROM messages g WHERE g.loan_id = r.loan_id AND g.bank_accepted = 'yes' AND LOWER(g.text) LIKE '%' || LOWER(r.item) || '%')) AS late_no_proof,
    EXISTS (SELECT 1 FROM proofs b JOIN proofs v ON v.loan_id = b.loan_id AND v.item = b.item AND v.kind = 'visit'
            WHERE b.kind = 'bill' AND b.loan_id = r.loan_id AND b.item = r.item AND v.quantity < b.quantity) AS fewer_seen,
    EXISTS (SELECT 1 FROM proofs f JOIN proof_serials s ON s.loan_id = f.loan_id AND f.serial_numbers LIKE '%' || s.serial || '%'
            WHERE f.loan_id = r.loan_id AND f.item = r.item AND s.serial IN (SELECT serial FROM proof_serials GROUP BY serial HAVING COUNT(DISTINCT loan_id) > 1)) AS shared_serial,
    EXISTS (SELECT 1 FROM proofs f JOIN usual_prices u ON u.item = f.item WHERE f.loan_id = r.loan_id AND f.item = r.item AND f.kind = 'bill'
            AND 1.0 * f.amount / f.quantity > 1.1 * u.high_price
            AND NOT EXISTS (SELECT 1 FROM messages g WHERE g.loan_id = r.loan_id AND g.bank_accepted = 'yes' AND LOWER(g.text) LIKE '%' || LOWER(r.item) || '%')) AS high_price
  FROM promises r WHERE r.item IN (SELECT item FROM usual_prices)) m;
-- Helper table: payments that match neither the promised name nor the promised account, where every promise names a seller.
CREATE TABLE wrong_receiver AS
SELECT p.* FROM payments p JOIN loans l USING (loan_id) WHERE l.loan_type = 'term' AND p.direction = 'out' AND p.party_account IS NOT NULL
  AND NOT EXISTS (SELECT 1 FROM promises r WHERE r.loan_id = p.loan_id AND LOWER(r.seller_name) = LOWER(p.party_name))
  AND NOT EXISTS (SELECT 1 FROM promises r JOIN sellers s ON s.seller_name = r.seller_name WHERE r.loan_id = p.loan_id AND s.account_no = p.party_account)
  AND NOT EXISTS (SELECT 1 FROM promises r WHERE r.loan_id = p.loan_id AND r.seller_name IS NULL);
-- Helper table: one row for each term loan.
CREATE TABLE term AS
SELECT l.*, (EXISTS (SELECT 1 FROM machine m WHERE m.loan_id = l.loan_id AND m.sign) OR EXISTS (SELECT 1 FROM wrong_receiver w WHERE w.loan_id = l.loan_id)) AS sign
FROM loans l WHERE l.loan_type = 'term';

-- Q25 | What signs are there, and when could each one be noticed?
SELECT 'fewer things seen than billed' AS sign, COUNT(*) AS cases, COUNT(DISTINCT loan_id) AS loans, 'after payment, by a visit' AS earliest_time FROM machine WHERE fewer_seen
UNION ALL SELECT 'late with no proof and no reason', COUNT(*), COUNT(DISTINCT loan_id), 'after payment, when the date passes' FROM machine WHERE late_no_proof
UNION ALL SELECT 'same serial number in two loans', COUNT(*), COUNT(DISTINCT loan_id), 'when papers arrive, by comparing loans' FROM machine WHERE shared_serial
UNION ALL SELECT 'price far above usual, no reason', COUNT(*), COUNT(DISTINCT loan_id), 'BEFORE payment, if the bill or quote comes first' FROM machine WHERE high_price
UNION ALL SELECT 'paid to someone outside the promise', COUNT(*), COUNT(DISTINCT loan_id), 'BEFORE payment' FROM wrong_receiver
UNION ALL SELECT 'term loans with any sign', SUM(sign), SUM(sign), 'of ' || COUNT(*) FROM term;

-- Q26 | C1: do vague promises have more signs, or do they hide them?
SELECT CASE WHEN seller_name IS NULL AND expected_by IS NULL THEN '4 no seller and no date' WHEN expected_by IS NULL THEN '3 no date'
            WHEN seller_name IS NULL THEN '2 no seller' ELSE '1 complete' END AS promise,
       COUNT(*) AS machines, SUM(NOT has_proof) AS no_proof_after_bill, SUM(late_no_proof) AS noticed_as_late, SUM(sign) AS any_sign
FROM machine GROUP BY 1 ORDER BY 1;

-- Q27 | C1: machines with no date and no proof. How long since approval?
SELECT m.loan_id, m.item, m.agreed_amount, l.approved_on, CAST(JULIANDAY('2026-11-30') - JULIANDAY(l.approved_on) AS INT) AS days_since_approval, m.accepted
FROM machine m JOIN loans l USING (loan_id) WHERE m.expected_by IS NULL AND NOT m.has_proof ORDER BY 5 DESC;

-- Q28 | C2 and C5: how long have late machines waited without any recorded action?
SELECT m.loan_id, m.item, m.agreed_amount, m.expected_by, CAST(JULIANDAY('2026-11-30') - JULIANDAY(m.expected_by) AS INT) AS days_late,
       (SELECT COUNT(*) FROM messages g WHERE g.loan_id = m.loan_id) AS messages_in_loan
FROM machine m WHERE late_no_proof ORDER BY 5 DESC;

-- Q29 | C4: do new or linked sellers have more signs?
SELECT seller_type, COUNT(*) AS machines, SUM(sign) AS with_sign, ROUND(100.0 * SUM(sign) / COUNT(*)) AS percent_with_sign, COUNT(DISTINCT loan_id) AS loans
FROM (SELECT m.loan_id, m.sign, CASE WHEN m.seller_name IS NULL THEN '4 seller not named' WHEN s.phone = b.phone OR s.address = b.address THEN '3 same phone or address as borrower'
        WHEN JULIANDAY(l.approved_on) - JULIANDAY(s.started_on) < 180 THEN '2 seller under 6 months old' ELSE '1 older seller, no link' END AS seller_type
      FROM machine m JOIN loans l USING (loan_id) JOIN borrowers b USING (borrower_id) LEFT JOIN sellers s ON s.seller_name = m.seller_name)
GROUP BY 1 ORDER BY 1;

-- Q30 | C4 and C13: was the seller paid before the first bill?
SELECT CASE WHEN first_paid < first_bill THEN 'paid before the first bill' ELSE 'bill came first or same day' END AS timing,
       COUNT(*) AS loan_seller_pairs, SUM(has_sign) AS with_sign, ROUND(AVG(JULIANDAY(first_bill) - JULIANDAY(first_paid)), 1) AS average_days_bill_after_payment
FROM (SELECT m.loan_id, m.seller_name, MAX(m.sign) AS has_sign,
        (SELECT MIN(paid_on) FROM payments p JOIN sellers s ON s.account_no = p.party_account WHERE p.loan_id = m.loan_id AND s.seller_name = m.seller_name AND p.direction = 'out') AS first_paid,
        (SELECT MIN(proof_date) FROM proofs f WHERE f.loan_id = m.loan_id AND f.seller_name = m.seller_name AND f.kind = 'bill') AS first_bill
      FROM machine m WHERE m.seller_name IS NOT NULL GROUP BY 1, 2)
WHERE first_paid IS NOT NULL AND first_bill IS NOT NULL GROUP BY 1;

-- Q31 | C6: for late machines with no proof, did a message change the result?
SELECT CASE WHEN accepted THEN 'message accepted: treated as waiting' ELSE 'no message: becomes a question' END AS case_type, COUNT(*) AS machines, SUM(agreed_amount) AS promised_rs
FROM machine WHERE expected_by IS NOT NULL AND JULIANDAY('2026-11-30') - JULIANDAY(expected_by) > 30 AND NOT has_proof GROUP BY 1;

-- Q32 | C8: what can only be seen by looking at many loans together?
SELECT 'serial numbers used in two loans' AS thing, COUNT(*) AS found FROM (SELECT 1 FROM proof_serials GROUP BY serial HAVING COUNT(DISTINCT loan_id) > 1)
UNION ALL SELECT 'phones shared by two borrowers', COUNT(*) FROM (SELECT 1 FROM borrowers GROUP BY phone HAVING COUNT(*) > 1)
UNION ALL SELECT 'addresses shared by two borrowers', COUNT(*) FROM (SELECT 1 FROM borrowers GROUP BY address HAVING COUNT(*) > 1)
UNION ALL SELECT 'phones shared by two sellers', COUNT(*) FROM (SELECT 1 FROM sellers GROUP BY phone HAVING COUNT(*) > 1)
UNION ALL SELECT 'accounts paid by more than one loan', COUNT(*) FROM (SELECT 1 FROM payments WHERE party_account IS NOT NULL AND direction = 'out' GROUP BY party_account HAVING COUNT(DISTINCT loan_id) > 1);

-- Q33 | C9: how much daily-loan money leaves as cash?
SELECT COUNT(*) AS daily_loans, SUM(cash > 0) AS loans_with_cash, SUM(cash > 0.3 * out_rs) AS loans_over_30_percent_cash, ROUND(100.0 * MAX(cash / out_rs)) AS highest_percent
FROM (SELECT p.loan_id, SUM(p.amount) AS out_rs, SUM(CASE WHEN p.bank_note LIKE '%CASH%' THEN p.amount ELSE 0 END) AS cash
      FROM payments p JOIN loans l USING (loan_id) WHERE l.loan_type = 'daily' AND p.direction = 'out' GROUP BY 1);

-- Q34 | C10: is money coming in and going out mixed in the same loan account?
SELECT loan_type, COUNT(*) AS loans, SUM(in_rs > 0) AS loans_with_money_in, ROUND(AVG(1.0 * out_rs / approved_amount), 2) AS average_money_out_compared_with_loan
FROM (SELECT l.loan_type, l.loan_id, l.approved_amount, SUM(CASE WHEN p.direction = 'in' THEN p.amount ELSE 0 END) AS in_rs, SUM(CASE WHEN p.direction = 'out' THEN p.amount ELSE 0 END) AS out_rs
      FROM loans l JOIN payments p USING (loan_id) GROUP BY l.loan_id) GROUP BY 1;

-- Q35 | C11: how many term payments to a promised seller would be lost by matching the name only?
SELECT COUNT(*) AS payments_to_promised_accounts, SUM(NOT same_name) AS name_is_different, ROUND(100.0 * SUM(NOT same_name) / COUNT(*)) AS percent
FROM (SELECT EXISTS (SELECT 1 FROM promises r WHERE r.loan_id = p.loan_id AND LOWER(r.seller_name) = LOWER(p.party_name)) AS same_name
      FROM payments p JOIN loans l USING (loan_id) WHERE l.loan_type = 'term' AND p.direction = 'out'
      AND EXISTS (SELECT 1 FROM promises r JOIN sellers s ON s.seller_name = r.seller_name WHERE r.loan_id = p.loan_id AND s.account_no = p.party_account));

-- Q36 | C13: do officers with more loans have more signs?
SELECT CASE WHEN n >= 3 THEN '3 or more term loans' ELSE '1 or 2 term loans' END AS officer_load, COUNT(*) AS officers, SUM(n) AS loans, SUM(signs) AS loans_with_sign, ROUND(100.0 * SUM(signs) / SUM(n)) AS percent
FROM (SELECT officer_id, COUNT(*) AS n, SUM(sign) AS signs FROM term GROUP BY 1) GROUP BY 1;

-- Q37 | C14: where fewer things were seen, what did the seller's papers say?
SELECT b.loan_id, b.item, b.quantity AS bill, d.quantity AS delivery_note, v.quantity AS visit, v.given_by AS visitor
FROM proofs b JOIN proofs v ON v.loan_id = b.loan_id AND v.item = b.item AND v.kind = 'visit' AND v.quantity < b.quantity
LEFT JOIN proofs d ON d.loan_id = b.loan_id AND d.item = b.item AND d.kind = 'delivery note' WHERE b.kind = 'bill' ORDER BY 1;

-- Q38 | C14: signs by the strongest proof for each billed machine
SELECT CASE WHEN has_visit THEN '1 visited' WHEN has_proof THEN '2 only seller or borrower proof' ELSE '3 no proof after the bill' END AS proof,
       COUNT(*) AS machines, SUM(fewer_seen) AS fewer_seen, SUM(shared_serial) AS shared_serial, SUM(high_price) AS high_price, SUM(late_no_proof) AS late_no_proof
FROM machine GROUP BY 1 ORDER BY 1;

-- Q39 | C15: do loans where the borrower was not reached have more signs?
SELECT COALESCE(c.result, 'never contacted') AS contact, COUNT(*) AS term_loans, SUM(t.sign) AS with_sign, ROUND(100.0 * SUM(t.sign) / COUNT(*)) AS percent
FROM term t LEFT JOIN confirmations c USING (loan_id) GROUP BY 1 ORDER BY 2 DESC;

-- Q40 | C16: how large is a daily loan compared with yearly sales?
SELECT CASE WHEN share < 0.2 THEN '1 under 20%' WHEN share <= 0.3 THEN '2 20% to 30%' ELSE '3 over 30%' END AS loan_compared_with_year_sales, COUNT(*) AS loans, SUM(sales_down) AS sales_down_30_percent
FROM (SELECT l.loan_id, l.approved_amount / (AVG(f.sales_last_year) * 12) AS share, SUM(f.sales_this_year) < 0.7 * SUM(f.sales_last_year) AS sales_down
      FROM loans l JOIN monthly_figures f USING (loan_id) GROUP BY 1) GROUP BY 1 ORDER BY 1;

-- Q41 | C16: do short repayments and money signs come together?
SELECT CASE WHEN t.sign THEN 'has a money sign' ELSE 'no money sign' END AS loan, COUNT(DISTINCT t.loan_id) AS loans_with_a_repayment_due,
       COUNT(DISTINCT CASE WHEN COALESCE(r.amount_paid, 0) < r.amount_due THEN t.loan_id END) AS loans_short
FROM term t JOIN repayments r USING (loan_id) GROUP BY 1;

-- Q42 | C17: do renewed daily loans show more falling sales?
SELECT CASE WHEN times_renewed = 0 THEN '1 never renewed' WHEN times_renewed <= 2 THEN '2 renewed 1 or 2 times' ELSE '3 renewed 3 times or more' END AS renewals, COUNT(*) AS daily_loans, SUM(down) AS sales_down_30_percent
FROM (SELECT l.loan_id, l.times_renewed, SUM(f.sales_this_year) < 0.7 * SUM(f.sales_last_year) AS down FROM loans l JOIN monthly_figures f USING (loan_id) GROUP BY 1) GROUP BY 1 ORDER BY 1;

-- Q43 | Another explanation: is it only one trade, or only large loans?
SELECT 'trade: ' || b.trade AS part, COUNT(*) AS term_loans, SUM(t.sign) AS with_sign, ROUND(100.0 * SUM(t.sign) / COUNT(*)) AS percent FROM term t JOIN borrowers b USING (borrower_id) GROUP BY 1
UNION ALL SELECT CASE WHEN approved_amount >= 2500000 THEN 'loan of Rs 25 lakh or more' ELSE 'loan below Rs 25 lakh' END, COUNT(*), SUM(sign), ROUND(100.0 * SUM(sign) / COUNT(*)) FROM term GROUP BY 1;

-- Q44 | C2, C7, C12, C18: does our data have anything to test these causes?
SELECT needed, CASE WHEN EXISTS (SELECT 1 FROM all_columns WHERE column_name LIKE pattern) THEN 'yes' ELSE 'NO DATA' END AS in_data
FROM (SELECT 'C2: who must follow up' AS needed, '%follow%' AS pattern UNION ALL SELECT 'C2: date of the action', '%action%' UNION ALL SELECT 'C7: staff report or complaint', '%complaint%'
  UNION ALL SELECT 'C12: how a past case ended', '%outcome%' UNION ALL SELECT 'C18: loans at other banks', '%other_bank%');
