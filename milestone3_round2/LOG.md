# Milestone 3, second round, 30 December 2026: lifting the harder score

Kalash asked for this before approving final test 1. Practice days only. 9 and 10 September were not used.
"Harder" leaves out the written-rule cases and first-time ACH payments of $5,000 to $20,000.

**How versions were chosen:** compared on 5 and 6 September (each trained only on earlier days, 2 random picks). The choice was written to `results/choice.txt` before 7 and 8 September were scored with it.
Those two days are not fresh: earlier work, including the pattern's amount range, used them.

| Version | Harder top 100, 5-6 Sept | Harder top 100, 7-8 Sept (5 picks) | Harder top 500, 7-8 | Main top 100, 7-8 | Checks for 80%, main, 7-8 |
| --- | --- | --- | --- | --- | --- |
| No network | not run | 38.4 | 77.1 | 79.2 | 9,489 |
| Before (second look) | 63.0 | 75.4 | 117.1 | 99.6 | 4,246 |
| + how suspicious its payments are | 68.5 | not run | not run | not run | not run |
| + the case around it | 70.0 | 81.7 | 124.3 | 99.2 | 4,257 |
| + trained on every normal account | 71.0 | not run | not run | not run | not run |
| **+ case, trained without second-pattern accounts (chosen)** | **74.2** | **82.4** | 125.1 | 98.1 | 4,269 |
| Average of the last two case versions | 72.5 | 83.5 | 125.7 | 98.9 | 4,196 |

- The chosen version was not the highest on 7-8 September. The choice was not changed after seeing that. The new versions are too close to tell apart.
- One random pick, resampling accounts: 76 to 91 for the new version. Gain over the old one: 2 to 12.5. Gain over no network: 37 to 52.5. Linked accounts are treated as independent, so the true ranges are wider.
- Checks to catch 80%: 55% fewer than no network.

## Shortcut check: a third easy group
About 15 giant accounts a day pay hundreds of others. With so many payments, nearly all of them touch a laundering payment (27 of 30 on 7-8 September), though only about 0.14% of their payments are laundering. They fill about 14 places in the harder top 100 (one pick).

| Harder top 100 without giant accounts, 7-8 Sept, 5 picks | |
| --- | --- |
| No network | 27.4 |
| Before | 65.6 |
| Chosen version | 75.1 |

**So the 80 target is met on the harder score as defined (82.4), but not once the giant accounts are also left out (75.1).** The gain over the old version holds either way.
No other short rule stood out. Right flags spread over all first-payment sizes, and 45 of 167 had no first-time ACH payment.

## Rings, using the new top 100
87% of ring members recovered, 1.1 wrongly included per case (before: 74%, 1.0). The way cases are built did not change. The new ranking starts from different accounts, so this is mostly easier starting points, not better rebuilding. The proposed target stays at 65% and 2.
