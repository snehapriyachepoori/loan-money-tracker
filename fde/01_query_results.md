# Query results

Made by `python fde/run_queries.py` from the open practice loans, using `01_audit_queries.sql`. Do not edit by hand.

## Q01. How many rows are in each table?

| table_name | row_count |
|---|---|
| borrowers | 120 |
| loans | 120 |
| promises | 281 |
| payments | 3670 |
| proofs | 764 |
| sellers | 160 |
| messages | 13 |
| confirmations | 88 |
| repayments | 92 |
| monthly_figures | 286 |
| usual_prices | 20 |

## Q02. How many loans of each type, and for how much money?

| loan_type | loans | approved_rs | first_approved | last_approved |
|---|---|---|---|---|
| daily | 40 | 99,100,000 | 2026-03-02 | 2026-05-24 |
| term | 80 | 134,834,500 | 2025-11-02 | 2026-09-17 |

## Q03. Which important fields are empty? (Wages are left out, because they have no seller.)

| gap | empty_rows | all_rows |
|---|---|---|
| machine without seller | 30 | 277 |
| machine without expected date | 32 | 277 |
| machine without seller or date | 58 | 277 |
| term loans with such a machine | 45 | 80 |
| payment without account number | 1194 | 3670 |
| term payment without account number | 33 | 419 |

## Q04. Do any rows point to a loan or borrower that does not exist?

| table_name | lost_rows |
|---|---|
| payments | 0 |
| promises | 0 |
| proofs | 0 |
| repayments | 0 |
| loans without borrower | 0 |

## Q05. Is any payment entered twice?

| test | repeats |
|---|---|
| same payment number | 0 |
| same loan, day, amount, name and direction | 19 |

## Q06. Do the promised items add up to the approved term loan?

| term_loans | equal | promise_is_more | promise_is_less |
|---|---|---|---|
| 80 | 80 | 0 | 0 |

## Q07. How often is one seller account written with different names?

| accounts | accounts_with_many_names | most_names |
|---|---|---|
| 78 | 68 | 3 |

## Q08. When term-loan money is paid, does the receiver match the promise?

| result | payments | paid_rs |
|---|---|---|
| 1 same name as promised | 330 | 102,797,950 |
| 2 name is written differently, but the account belongs to a promised seller | 43 | 14,060,850 |
| 3 no account number, name does not match | 7 | 2,981,350 |
| 4 not matched, and this loan has a promise without a seller | 35 | 12,142,850 |
| 5 not matched at all | 4 | 2,851,500 |

## Q09. Which promised machines are more than 30 days late with nothing except perhaps a bill?

| items_past_30_days | no_delivery_photo_or_visit | loans_affected | promised_rs |
|---|---|---|---|
| 211 | 15 | 15 | 8,384,000 |

## Q10. Where did a visitor count fewer things than the bill says?

| loan_id | item | billed | seen | bill_rs | missing_rs |
|---|---|---|---|---|---|
| L4328 | Weighing machine | 9 | 3 | 184,500 | 123,000 |
| L8394 | Weighing machine | 7 | 6 | 171,500 | 24,500 |
| L9393 | Wood cutting machine | 2 | 1 | 426,000 | 213,000 |

## Q11. Which serial numbers appear in more than one loan?

| serial | loans |
|---|---|
| AI175097 | L5555,L5797 |
| AI759948 | L5555,L5797 |
| MO249721 | L4614,L4846 |
| MO335159 | L4614,L4846 |
| MO587024 | L4614,L4846 |
| MO819004 | L4614,L4846 |
| MO921014 | L4614,L4846 |

## Q12. Which bills are more than 10% above the usual high price?

| loan_id | item | price_each | usual_high | percent_above | reason_accepted |
|---|---|---|---|---|---|
| L2266 | Button machine | 185,500 | 110,000 | 69 | 0 |
| L2833 | Cold storage unit | 894,500 | 650,000 | 38 | 1 |
| L7108 | Drill machine | 73,000 | 55,000 | 33 | 1 |
| L8689 | Weighing machine | 49,500 | 28,000 | 77 | 0 |
| L8745 | Moulding machine | 2,493,000 | 1,800,000 | 39 | 1 |
| L8851 | Fabric cutter | 230,000 | 140,000 | 64 | 0 |

## Q13. Which promised sellers are new, or share a phone or address with the borrower?

| loan_seller_pairs | seller_under_6_months | same_phone | same_address |
|---|---|---|---|
| 211 | 10 | 3 | 2 |

## Q14. Was every borrower asked directly whether they know the loan?

| loan_type | result | loans |
|---|---|---|
| daily | knows the loan | 22 |
| daily | never contacted | 14 |
| daily | no answer | 4 |
| term | knows the loan | 52 |
| term | never contacted | 18 |
| term | no answer | 9 |
| term | does not know the loan | 1 |

## Q15. Which repayments are late or short?

| repayments_due | paid_on_time | paid_late | short_or_unpaid | loans_short |
|---|---|---|---|---|
| 92 | 49 | 28 | 15 | 7 |

## Q16. How much money leaves as cash?

| loan_type | money_out_rs | cash_rs | cash_percent |
|---|---|---|---|
| daily | 284,914,335 | 25,975,082 | 9.1 |
| term | 134,834,500 | 2,554,000 | 1.9 |

## Q17. Which daily-loan businesses sold at least 30% less than the same months last year?

| daily_loans | sales_down_30_percent |
|---|---|
| 40 | 6 |

## Q18. How many loans were renewed?

| loan_type | renewed_loans | most_renewals | loans |
|---|---|---|---|
| daily | 20 | 3 | 40 |
| term | 0 | 0 | 80 |

## Q19. Which information does the bank not have at all in this data?

| needed | in_data |
|---|---|
| account balance | MISSING |
| owner of an alert | MISSING |
| reason for delay | MISSING |
| decision made | MISSING |
| consent | MISSING |
| security for the loan | MISSING |
| final result of the loan | MISSING |

## Q20. One loan from promise to proof: L4328

| item | promised | expected_by | billed | on_delivery_note | seen |
|---|---|---|---|---|---|
| Weighing machine | 9 | 2026-09-18 | 9 | 9 | 3 |
| Sealing machine | 5 | 2026-07-27 | 5 | 5 | 5 |
| Cold storage unit | 1 | 2026-08-21 | 1 | 1 | 1 |
| Packing machine | 2 | 2026-08-31 | 2 | 2 | 2 |

## Q21. For billed machines, who gave the strongest proof?

| strongest_proof | billed_items | bill_rs |
|---|---|---|
| 1 visit by the bank or an outside checker | 153 | 68,418,000 |
| 2 photo from the borrower | 89 | 45,827,000 |
| 3 delivery note from the seller | 8 | 3,230,500 |
| 4 only a bill | 22 | 11,472,500 |

## Q22. How many sellers are named in the promises of more than one loan?

| promised_sellers | in_more_than_one_loan | most_loans |
|---|---|---|
| 55 | 40 | 9 |

## Q23. What kind of loans have payments that look repeated?

| loan_type | bank_note | repeated_groups | smallest_rs | largest_rs |
|---|---|---|---|---|
| daily | MATERIAL | 4 | 176,080 | 355,827 |
| daily | SALES | 15 | 86,753 | 510,400 |

## Q24. Of the late machines in Q09, how many have a message that the bank accepted?

| result | items | promised_rs | loans |
|---|---|---|---|
| bank accepted a delay or change | 6 | 3,637,500 | L2567, L4822, L8192, L9915, L8212, L7111 |
| no accepted reason in our data | 9 | 4,746,500 | L7487, L9365, L5716, L2103, L8750, L7598, L1096, L1778, L8508 |
