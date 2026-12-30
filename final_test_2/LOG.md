# Final test 2, 30 December 2026: bigger dataset, 15 and 16 September, scored once

Approved by Kalash at 11:40 UTC, and again at 12:09 UTC after a correction to the training days. Same frozen method, trained on 2 to 13 September, stopped on 14 September. Average per day over 5 random picks. **Measured results. The method will not be adjusted afterwards.**

Data: 31,898,238 payments, 35,230 laundering, 2,076,999 accounts. Nothing after 16 September used. SHA-256 `3126afb8155e7c8815d62bc5370549a7b5ae6bf7dfe872b3cd7813e66a3d7ff5`.

| Per day | Busiest accounts | No network | First network model | Final model | 95% range, final |
| --- | --- | --- | --- | --- | --- |
| Main, top 100 | 26.5 | 82.9 | 100 | **99.5** | 99 to 100 |
| Harder, top 100 | 26.0 | 59.2 | 96.8 | **99.1** | 98 to 100 |
| Without giant accounts too, top 100 | 11.5 | 50.0 | 94.3 | **99.0** | 97.5 to 100 (one pick) |
| Main, top 400 | 34.5 | 277 | 393 | **397** | |
| Harder, top 400 | 32.5 | 124 | 264 | **383** | |
| Harder, top 1,000 | 38.5 | 184 | 380 | **536** | |
| Checks to catch 80%, main | 782,821 | 83,258 | 27,862 | **19,227** | 17,484 to 21,163 |
| Checks to catch 80%, harder | 775,764 | 131,456 | 56,221 | **39,355** | 34,765 to 44,809 |

- **Fewer checks than no network to catch 80%:** 77% (75% to 78%). By day: 38% on 15 September (24,121 to 15,054) and 84% on 16 September (142,395 to 23,399).
- **Fewer than the first network model:** 31% (26% to 36%). In final test 1 this gain was nil.
- **Written rule:** 1,714 flags over two days, 1,492 laundering (87%).
- **Cases from the top 100:** 96% of ring members recovered (93.5% averaging ring by ring, 90% to 96%), 1.2 wrongly included per case, average 17.5 accounts.
- **Active rings reached:** 19% at 100 checks, 57% at 500. There are far more rings here, so 100 checks reach a smaller share.

All three targets are met.

## Why the scores are almost perfect
Treated as a warning and checked after the test, without changing anything (`why_high.py`, `leak_check.py`).
1. **Mostly size.** About 2,000 harder laundering accounts a day here, about 400 in the small data. The top 100 only has to hold the clearest few. Like for like, with a list as long as 20% of that day's harder laundering accounts, the final model is right 96% of the time here and 90% in final test 1. No network: 31% and 33%.
2. **Probably more history and more training examples.** Two weeks of history make "first payment between two accounts" a cleaner signal. This was not tested separately.
3. **No leak found.** No feature holds the answer. On the small data, features for a day come out identical with and without the later days. The memory-lean code matched the frozen code exactly.
4. **No single shortcut found.** The right flags spread over about 220 rings and many payment sizes. The best short rule in a simple search is right 36% of the time.

The top 100 here is too easy to separate methods well. Quote the top 400 or the like-for-like figures beside it.

## Limits
- Both datasets come from the same simulator, so this shows the method carries over to more data, not to a real bank.
- Ranges treat accounts as independent. True ranges are wider.
- Two days.

## What happened during the run
- First start: training days 8 to 13 September, chosen to save memory. It was paused before any account was ranked, because the payment model then marked 963,313 payments on 1 and 2 September as suspicious. Kalash approved going back to the frozen method's window.
- The run was restarted once between picks 4 and 5, only for a time limit. Full history: `results/run_history.txt`.
