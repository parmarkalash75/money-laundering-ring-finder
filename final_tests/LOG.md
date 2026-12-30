# Final test 1, 30 December 2026: 9 and 10 September, scored once

Approved by Kalash on the decision card at 11:05 UTC. Method frozen before the locked days were opened (`FROZEN_SHA256.txt`). Trained on 2 to 7 September, stopped on 8 September. Average per day over 5 random picks. **These are measured results and will not be tuned further.**

| Right in the top 100 | Practice, 7-8 Sept | **Final, 9-10 Sept** | 95% range, final |
| --- | --- | --- | --- |
| Main: busiest accounts | 17 | 17.5 | |
| Main: no network | 79.2 | **69.2** | 62 to 76 |
| Main: first network model | 91.4 | **88.4** | 84 to 93 |
| Main: final model | 98.1 | **99.3** | 97.5 to 100 |
| Harder: busiest accounts | 17 | 17.0 | |
| Harder: no network | 38.4 | **28.5** | 23 to 36 |
| Harder: first network model | 43.5 | **42.6** | 35 to 50 |
| Harder: final model | 82.4 | **82.2** | 73 to 90 |
| Without giant accounts too: no network | 27.4 | **19.2** | |
| Without giant accounts too: final model | 75.1 | **75.7** | 68 to 86 |

"Harder" leaves out first-time ACH payments of $5,000 to $20,000. The near-perfect main score comes from that easy pattern, not from a strong model.

| Final test, main | No network | First network model | Final model |
| --- | --- | --- | --- |
| Top 200 / 500 / 1,000 right | 101 / 153 / 188 | 143 / 217 / 277 | 194 / 273 / 312 |
| Checks to catch 50% | 3,819 | 1,240 | 840 |
| Checks to catch 80% | 21,014 | 6,292 | 6,231 |
| Active rings reached at 100 / 500 checks | 50% / 78% | 53% / 88% | 56% / 99% |

**Written rule:** 339 flags over the two days, 307 laundering (91%). Reported separately, never blended in.

**Cases, from the final model's top 100:** 88.7% of ring members recovered; 85% averaging ring by ring (range 80% to 91%); 0.8 wrongly included accounts per case; average case 12 accounts.

## Against the targets
| Target | Result |
| --- | --- |
| At least 80 right in the top 100, obvious cases removed | Met: 99.3 main, 82.2 harder. Not met without the giant accounts (75.7). The range on the harder score goes below 80 |
| At least 25% fewer checks to catch 80% | Met: 70% fewer (range 61% to 75%) |
| Ring members recovered at least 65%, at most 2 wrong per case | Met |

## Read these before quoting a number
- **The 70% needs care.** It was 55% in practice. On 10 September it is 32% (5,058 to 3,456 checks). On 9 September it is 76% (36,970 to 9,006), because the no-network model did very badly that day. Quote both days.
- **For catching 80%, the later improvements added nothing** over the first network model (6,231 against 6,292). On the harder score the first network model needs fewer checks (10,935 against 13,425), though the range for that gap just touches zero. The final model is better at the top of the list, which is what a small team uses.
- The harder score was 89 on 9 September and 75 on 10 September.
- Ranges resample accounts as if independent. Linked accounts are not, so true ranges are wider. It is still two days in one simulated world.
- Ring recovery is high partly because of which accounts the model picks to start from.

## What happened during the run
- The machine ran out of memory in the fourth random pick. No scores had been viewed. The last two picks were finished with the same frozen scripts, two at a time instead of four. History: `results/run_history.txt`.
- `7_ranges.py` was written after the test to add margins of error to the workload numbers. It reads stored scores and changes no model.
