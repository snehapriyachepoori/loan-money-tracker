# Query results

Made by `python fde/run_queries.py` from the open practice loans, using `02_evidence_queries.sql`. Do not edit by hand.

## Q25. What signs are there, and when could each one be noticed?

| sign | cases | loans | earliest_time |
|---|---|---|---|
| fewer things seen than billed | 3 | 3 | after payment, by a visit |
| late with no proof and no reason | 9 | 9 | after payment, when the date passes |
| same serial number in two loans | 4 | 4 | when papers arrive, by comparing loans |
| price far above usual, no reason | 3 | 3 | BEFORE payment, if the bill or quote comes first |
| paid to someone outside the promise | 4 | 4 | BEFORE payment |
| term loans with any sign | 21 | 21 | of 80 |

## Q26. C1: do vague promises have more signs, or do they hide them?

| promise | machines | no_proof_after_bill | noticed_as_late | any_sign |
|---|---|---|---|---|
| 1 complete | 219 | 23 | 7 | 16 |
| 2 no seller | 26 | 3 | 2 | 3 |
| 3 no date | 28 | 8 | 0 | 0 |
| 4 no seller and no date | 4 | 2 | 0 | 0 |

## Q27. C1: machines with no date and no proof. How long since approval?

| loan_id | item | agreed_amount | approved_on | days_since_approval | accepted |
|---|---|---|---|---|---|
| L9920 | Sealing machine | 290,000 | 2025-12-13 | 352 | 1 |
| L1204 | Fabric cutter | 225,000 | 2026-03-04 | 271 | 0 |
| L2212 | Sewing machine | 1,012,500 | 2026-03-16 | 259 | 0 |
| L1882 | Wood cutting machine | 560,000 | 2026-04-28 | 216 | 1 |
| L3520 | Cooling unit | 237,000 | 2026-04-30 | 214 | 1 |
| L9365 | Button machine | 229,500 | 2026-08-13 | 109 | 0 |
| L6061 | Drill machine | 360,500 | 2026-08-23 | 99 | 0 |
| L1060 | Air compressor | 252,000 | 2026-08-26 | 96 | 0 |
| L1060 | Cooling unit | 244,000 | 2026-08-26 | 96 | 0 |
| L4174 | Packing machine | 755,000 | 2026-09-17 | 74 | 0 |

## Q28. C2 and C5: how long have late machines waited without any recorded action?

| loan_id | item | agreed_amount | expected_by | days_late | messages_in_loan |
|---|---|---|---|---|---|
| L1096 | Sewing machine | 495,000 | 2026-03-11 | 264 | 0 |
| L7598 | Lifting crane | 268,500 | 2026-03-13 | 262 | 0 |
| L7487 | Lathe machine | 953,000 | 2026-04-10 | 234 | 0 |
| L5716 | Wood cutting machine | 481,000 | 2026-04-17 | 227 | 0 |
| L2103 | Fabric cutter | 181,000 | 2026-05-29 | 185 | 0 |
| L8508 | Packing machine | 1,022,000 | 2026-06-28 | 155 | 0 |
| L1778 | Edge machine | 271,000 | 2026-09-12 | 79 | 0 |
| L8750 | Cooling unit | 245,000 | 2026-09-20 | 71 | 0 |
| L9365 | Sewing machine | 830,000 | 2026-10-16 | 45 | 0 |

## Q29. C4: do new or linked sellers have more signs?

| seller_type | machines | with_sign | percent_with_sign | loans |
|---|---|---|---|---|
| 1 older seller, no link | 231 | 13 | 6 | 77 |
| 2 seller under 6 months old | 9 | 1 | 11 | 5 |
| 3 same phone or address as borrower | 7 | 2 | 29 | 5 |
| 4 seller not named | 30 | 3 | 10 | 27 |

## Q30. C4 and C13: was the seller paid before the first bill?

| timing | loan_seller_pairs | with_sign | average_days_bill_after_payment |
|---|---|---|---|
| bill came first or same day | 10 | 3 | 0 |
| paid before the first bill | 190 | 11 | 19.4 |

## Q31. C6: for late machines with no proof, did a message change the result?

| case_type | machines | promised_rs |
|---|---|---|
| message accepted: treated as waiting | 6 | 3,637,500 |
| no message: becomes a question | 9 | 4,746,500 |

## Q32. C8: what can only be seen by looking at many loans together?

| thing | found |
|---|---|
| serial numbers used in two loans | 7 |
| phones shared by two borrowers | 0 |
| addresses shared by two borrowers | 0 |
| phones shared by two sellers | 0 |
| accounts paid by more than one loan | 45 |

## Q33. C9: how much daily-loan money leaves as cash?

| daily_loans | loans_with_cash | loans_over_30_percent_cash | highest_percent |
|---|---|---|---|
| 40 | 37 | 3 | 42 |

## Q34. C10: is money coming in and going out mixed in the same loan account?

| loan_type | loans | loans_with_money_in | average_money_out_compared_with_loan |
|---|---|---|---|
| daily | 40 | 40 | 2.87 |
| term | 80 | 0 | 1 |

## Q35. C11: how many term payments to a promised seller would be lost by matching the name only?

| payments_to_promised_accounts | name_is_different | percent |
|---|---|---|
| 347 | 43 | 12 |

## Q36. C13: do officers with more loans have more signs?

| officer_load | officers | loans | loans_with_sign | percent |
|---|---|---|---|---|
| 1 or 2 term loans | 33 | 46 | 13 | 28 |
| 3 or more term loans | 10 | 34 | 8 | 24 |

## Q37. C14: where fewer things were seen, what did the seller's papers say?

| loan_id | item | bill | delivery_note | visit | visitor |
|---|---|---|---|---|---|
| L4328 | Weighing machine | 9 | 9 | 3 | outside checker |
| L8394 | Weighing machine | 7 | 7 | 6 | bank visitor |
| L9393 | Wood cutting machine | 2 | 2 | 1 | outside checker |

## Q38. C14: signs by the strongest proof for each billed machine

| proof | machines | fewer_seen | shared_serial | high_price | late_no_proof |
|---|---|---|---|---|---|
| 1 visited | 144 | 3 | 0 | 2 | 0 |
| 2 only seller or borrower proof | 97 | 0 | 4 | 1 | 0 |
| 3 no proof after the bill | 36 | 0 | 0 | 0 | 9 |

## Q39. C15: do loans where the borrower was not reached have more signs?

| contact | term_loans | with_sign | percent |
|---|---|---|---|
| knows the loan | 52 | 13 | 25 |
| never contacted | 18 | 7 | 39 |
| no answer | 9 | 1 | 11 |
| does not know the loan | 1 | 0 | 0 |

## Q40. C16: how large is a daily loan compared with yearly sales?

| loan_compared_with_year_sales | loans | sales_down_30_percent |
|---|---|---|
| 1 under 20% | 36 | 6 |
| 2 20% to 30% | 4 | 0 |

## Q41. C16: do short repayments and money signs come together?

| loan | loans_with_a_repayment_due | loans_short |
|---|---|---|
| has a money sign | 15 | 3 |
| no money sign | 36 | 4 |

## Q42. C17: do renewed daily loans show more falling sales?

| renewals | daily_loans | sales_down_30_percent |
|---|---|---|
| 1 never renewed | 20 | 1 |
| 2 renewed 1 or 2 times | 14 | 3 |
| 3 renewed 3 times or more | 6 | 2 |

## Q43. Another explanation: is it only one trade, or only large loans?

| part | term_loans | with_sign | percent |
|---|---|---|---|
| trade: Food packing | 17 | 5 | 29 |
| trade: Furniture | 17 | 3 | 18 |
| trade: Garments | 19 | 6 | 32 |
| trade: Metal work | 11 | 2 | 18 |
| trade: Plastic parts | 16 | 5 | 31 |
| loan below Rs 25 lakh | 73 | 19 | 26 |
| loan of Rs 25 lakh or more | 7 | 2 | 29 |

## Q44. C2, C7, C12, C18: does our data have anything to test these causes?

| needed | in_data |
|---|---|
| C2: who must follow up | NO DATA |
| C2: date of the action | NO DATA |
| C7: staff report or complaint | NO DATA |
| C12: how a past case ended | NO DATA |
| C18: loans at other banks | NO DATA |
