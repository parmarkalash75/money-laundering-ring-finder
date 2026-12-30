# Milestone 4 log, 30 December 2026: rebuilding rings from one flagged account

Practice days only (7 and 8 September). One trained model, one random pick. 9 and 10 September were not used.

**How it works:** a model scores every payment. Starting from one flagged account, the case grows along suspicious payments made up to that day, until the combined suspicion drops below 0.2, or 50 accounts.
**How it is measured:** of the other known members of the starting account's ring so far, how many are in the case? An account counts as wrongly included if it has touched no laundering payment so far.

| Method, starting from the top 100 | Members recovered | Wrongly included per case | Average case size |
| --- | --- | --- | --- |
| All direct partners | 26% | 182 | 190 |
| Rule: any first-time ACH payment | 65% | 18.7 | 28.8 |
| Rule: first-time ACH of $5,000 to $20,000 | 57% | 0.6 | 8.5 |
| **Case building, cut-off 0.2** | **74%** | **1.0** | **12.3** |

95% range for recovery, averaging ring by ring: 67% to 82% (113 ring-days). The whole ring came back in 64% of cases.
Other cut-offs are in `results/cases_grid.json`: 0.7 gives 69% with 0.1 wrong, 0.02 gives 76% with 6.5 wrong. The cut-off was chosen on these same days.

## Checks, because parts looked too good
- **Ceiling.** The ring list calls some groups one ring although their payments never connect (most "stack" and "bipartite" rings). No tool that follows money could join them. Following a ring's own payments perfectly reaches 73%, so 74% is everything reachable, plus a little through links between rings. By shape: stack 10%, bipartite 32%, all others 96% to 100%.
- **Leak check.** Rings that began on 7 September or later, which no model could have trained on: 60% recovered, against a ceiling of 62%.
- **Payment type and amount hidden** from the payment model: 73% recovered, 1.3 wrong per case. So this does not rest on the second pattern.
- **Harder starting accounts** (second pattern removed): 79% recovered. 79 of those 200 starts were not in a listed ring active that day.
- **Why it works this well:** most ring payments (86%) are between accounts that never paid each other before, which is rare for normal accounts in this simulation. Real banks are messier, so expect less.

## Not covered
- Cases started from a wrong flag were not measured separately.
- Laundering outside the 370 listed rings has no ring to recover.

## Proposed target for the final tests, set before opening them
At least 65% of ring members recovered from the top 100, with at most 2 wrongly included accounts per case. Waiting for Kalash.
