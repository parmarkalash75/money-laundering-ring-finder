# Milestone 1 log, 29 December 2026

All model results are for practice days (7 and 8 September). They are not final results and do not go on a resume.
No model has touched 9 or 10 September. Those rows are in `locked/`; only their number (862,792) was printed.

## Data checks
| Check | Handoff | Rerun |
| --- | --- | --- |
| Payments | 5,078,345 | 5,078,345 |
| Laundering payments | 5,177 | 5,177 |
| Accounts | 515,080 | 515,080 |
| After 10 September (laundering) | 1,108 (655) | 1,108 (655) |
| Rings / payments in rings | 370 / 3,209 | 370 / 3,209 |
| Rule for obvious cases, 7 and 8 September | 345 of 406 | 345 of 406 |

The file's SHA-256 matches the handoff.

## Runs, harder cases only, average of the two days
A and B are the pilot code as written, run twice. C fixes the row order. D is C plus currency rates learned only from past days.

| Measure | Pilot | A | B | C | D |
| --- | --- | --- | --- | --- | --- |
| Network model, right in top 100 | 92 | 93.5 | 93 | 94.5 | 94.5 |
| No-network model, top 100 | 80 | 80 | 78 | 80 | 80 |
| Busiest accounts, top 100 | 16 | 16.5 | 16.5 | 16.5 | 16.5 |
| Network model, top 500 | 226 | 231 | 234 | 240.5 | 240.5 |
| No-network model, top 500 | 190 | 188 | 187.5 | 192 | 192 |
| Busiest accounts, top 500 | 25 | 24.5 | 23.5 | 24 | 24 |
| Checks to catch 80%, network | 5,200 | 5,418 | 5,654.5 | 5,426.5 | 5,426.5 |
| Checks to catch 80%, no network | 8,700 | 8,818.5 | 8,379.5 | 8,892.5 | 8,892.5 |
| Fewer checks | 40% | 39% | 33% | 39% | 39% |
| Rings reached at 500, network / none | 86% / 76% | 84.5% / 75.5% | 84.5% / 76.0% | 85.8% / 75.5% | 85.8% / 75.5% |
| Rings reached at 100, network / none | no gain | 48.5% / 47.2% | 45.1% / 47.2% | 47.6% / 47.6% | 47.6% / 47.6% |
| Payment type hidden, top 100, network / none | 83 / 46 | 84.5 / 45.5 | 82.5 / 47 | 82.5 / 44 | 82.5 / 43 |

Network gain, 95% range (treats accounts as independent, so probably too narrow): run A 9 to 20 in the top 100 and 31 to 54 in the top 500.
First, too-good result (all cases, run A): 100 of 100 on both days, with and without the network. Reproduced.

## Pass mark
Proposed before any rerun: counts exact, top 100 within 3, top 500 within 10.
**The pilot as written passes, both times.** Run C and D's network model is 14.5 above the pilot in the top 500, outside the margin.
Cause: training keeps a random quarter of normal accounts, picked by row position, so a new row order picks different accounts.
Test: run C repeated with five random picks (`results/05_sampling_luck.json`), all reported:
network top 500 = 240.5, 231.5, 228, 226, 233.5; top 100 = 94.5, 91.5, 92.5, 89.5, 92.
No-network top 500 = 192, 188, 194, 186, 185; top 100 = 80, 76.5, 78.5, 79.5, 80.
So 240.5 was a lucky pick. Do not quote run C or D alone as an improvement.

## Findings
1. **Row order.** Runs A and B have the same feature values in a different order and give different results. Fixed in C.
2. **Currency rates used later days.** Fixed in D. The main measures did not change (with payment type hidden, the no-network top 100 went from 44 to 43), because the simulated rates barely move (at most 0.0004%). C and D matching was checked: 422,134 network scores differ slightly, so it is not a copied file.
3. **Removed but not caught.** On 7 and 8 September the pilot removes 7,149 cases; the written rule flags 406 of them. The other 6,743 hold 6 laundering cases, against 345 the rule catches. Small, but must be reported. Decide at milestone 2.
4. **New: Bitcoin has no rate.** The code learns rates only from conversions into US dollars of more than 1 unit. All 10 such Bitcoin payments are below 1 Bitcoin, so it gets no rate and 1 Bitcoin counts as 1 dollar. The data implies about 11,900 dollars (median of 1,223 dollar-to-Bitcoin payments: 11,874). Affects 121,738 payments on practice days. Not fixed yet; fix as a separate version and report both.

## Decisions
- Pass mark and milestone 1 go-ahead: Kalash's "okay so do you think we should begin?" was read as a yes to the plan.
- The ring file given to the pilot code has lines after 8 September removed.
- Library versions are now recorded in `requirements.txt`. The pilot's were not.

## Failures and fixes
- A background training job never started because the `time` command was missing where it was used. Its success message was misleading; the missing output files showed the problem. Rerun properly.

## Full run of `run_all.sh`, start to finish
Run on the cloud Linux machine in a clean folder, with a fresh download. It finished without errors in 346 seconds.
- **Data checks:** identical to the first time.
- **Runs C and D (fixed row order):** every ranking measure is identical, so the row-order fix works.
- **Runs A and B (pilot as written):** they moved again, as expected, and stay inside the pass mark.

| Pilot as written, average per day | Pilot | A | B | A, full run | B, full run |
| --- | --- | --- | --- | --- | --- |
| Top 100, network / none | 92 / 80 | 93.5 / 80 | 93 / 78 | 90 / 78 | 93 / 78.5 |
| Top 500, network / none | 226 / 190 | 231 / 188 | 234 / 187.5 | 233.5 / 188 | 229.5 / 185 |
| Fewer checks to catch 80% | 40% | 39% | 33% | 42% | 38% |
| Payment type hidden, top 100, network / none | 83 / 46 | 84.5 / 45.5 | 82.5 / 47 | 82 / 51.5 | 79 / 46 |

With all cases included, the no-network model got 100 and 99 right this time, not 100 and 100. The network model got 100 on both days.

**Found by this run:** when a pair of accounts has two payments in the same minute, the obvious-case rule had no fixed way to choose the first. Its count for 1 and 2 September changed between runs. 7 and 8 September did not (345 of 406 every time).
`03_gap_count.py` now breaks ties by payment type, with ACH first, and gives the same answer each time. This was changed after the full run; only that script was rerun. The final wording of the rule belongs to milestone 2.

The locked file's SHA-256 can differ between rebuilds because of how it is stored. The rows and their order were compared and are the same.

## Not tested
- `run_all.sh` has not been run on a Mac.


## Credit
Data: IBM, https://github.com/IBM/AML-Data , licence CDLA-Sharing-1.0. The locked file is a slice of it under the same licence.
