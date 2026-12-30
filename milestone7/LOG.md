# Milestone 7 log, 30 December 2026: cost model and business documents

- `cost_model.xlsx`: live workbook. Detection numbers are measured on final test 1; money and time are assumptions. Built by `build_xlsx.py`.
- `curves7.py`, `size.py`, `stop_rule.py` read stored scores only. No model was changed or rerun.
- Documents: two-page recommendation, model risk report and product document (kept separately).

## Recommendation
Written-rule flags (about 170 a day), then the top 300 ranked accounts. Final test 1: 403 of 750 laundering accounts found (54%), 86% of checks right.

| To find the same 250 ranked accounts a day | Checks | 95% range |
| --- | --- | --- |
| Final model | 300 | |
| First network model | 737 | 648 to 835 |
| No network | 2,524 (3,772 and 1,276 by day) | 2,187 to 2,886 |
| Busiest accounts first | 64,918 | 56,843 to 72,756 |

With the rule-caught checks included, cost is 83% lower than without the network (88% and 68% by day). Against the simpler network model it is 48% lower. The 99% against "busiest accounts first" is not used, because that baseline is weak.

## Decisions and corrections
- 300 was chosen after the test results were known. The practice days bend in the same place (54% right for checks 251 to 300, then 27%).
- A fixed number does not carry over to another bank, so the advice is a rule: go on while at least 1 in 5 of the last 50 checks is right. It stops at about 380 a day in final test 1 and 1,790 in final test 2.
- About 167 of the 300 are the easy ACH pattern. Without it, the rule stops near 200 checks and finds about 96.
- The value of a caught account is unknown. It is shown as a break-even: 300 to 500 checks pays off above about INR 2,900 per account.
- Time per check has no good public source. The 45 minutes is an assumption.
