# Milestone 3, third round, 30 December 2026

Kalash asked for more improvement before final test 1. Practice days only. 9 and 10 September were not used.
The measure and the rule for accepting a change were written first, in `results/plan.txt`: a new version had to be at least 3 better in the "hardest" top 100 (no written-rule cases, second-pattern accounts or giant accounts), on 5 and 6 September.

| Version (2 random picks per day) | Hardest top 100 | Hardest top 500 | Harder top 100 | Main top 100 |
| --- | --- | --- | --- | --- |
| **Round 2 version (kept)** | 65.5 | 93.5 | 74.2 | 97.2 |
| + partners' other payments, pass-through money | 64.8 | 89.8 | 73.0 | 98.8 |
| Giant accounts left out of training | 65.8 | 94.8 | 65.8 | 97.8 |
| Trained again with one more recent day | 67.2 | 98.5 | 75.0 | 97.5 |
| Both the new features and the extra day | 68.2 | 101.0 | 75.5 | 98.8 |
| Slower learning, twice as many models | 64.8 | 95.2 | 74.2 | 97.8 |

**Result: nothing passed.** The best gain was 2.75, under the 3 set in advance, so the round 2 version stands. It may be a small real gain, but single scores for the same version range from 57 to 72 across days and picks.
None of these versions was scored on 7 and 8 September, to avoid wearing those days out further.
Three rounds of ideas have now been tried on the same few days. More rounds would mostly fit luck.

## Frozen method and rehearsal
The round 2 version is now one script, `final_tests/run.sh`. The rehearsal on 7 and 8 September gave exactly the round 2 results in all five picks.
- For final test 1 it trains on 2 to 7 September, stops on 8 September and scores 9 and 10 September: the same gaps as the rehearsal, moved two days later.
- It refuses to open the locked days without approval, and refuses to report a second time.
- It reports busiest accounts, no network, first network model, the final model, and cases.
- New from the rehearsal: "busiest accounts first" gets 17 right in the top 100, but only 3.5 without the giant accounts.
- The first rehearsal hit a 10-minute limit on the last pick, which was then finished by hand.
