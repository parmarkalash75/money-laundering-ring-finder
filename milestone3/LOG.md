# Milestone 3 log, 30 December 2026: network features and ranking model

Practice days only (7 and 8 September), average per day over 5 random picks. Not final results. 9 and 10 September were not used.
"Main" is every account left after the written rule. "Harder" also takes out the second pattern: a first-time ACH payment of $5,000 to $20,000.

| Version | Main, top 100 | Main, top 500 | Checks to catch 80% | Harder, top 100 | Harder, top 500 |
| --- | --- | --- | --- | --- | --- |
| No network | 79.2 | 186.4 | 9,489 | 38.4 | 77.1 |
| Milestone 2 network model | 91.4 | 231.5 | 5,558 | 43.5 | 87.1 |
| + partner features | 99.9 | 283.4 | 4,934 | 56.8 | 107.3 |
| + second look (**current version**) | 99.6 (99.5 to 100) | 302.2 | 4,246 | 75.4 (73 to 77) | 117.1 |

- **Partner features:** how active today's partners are, and how much money came from or went to first-time partners.
- **Second look:** the model scores everyone once, then scores again knowing how suspicious each account's partners looked. Training accounts get first-look scores from models that never saw them.
- Checks to catch 80%: 55% fewer than the no-network model (target 25%).

## Why the main score is almost perfect
This was treated as a warning. The cause is the second pattern again. The new features measure the exact size of a first-time ACH payment, so the model reads the pattern almost perfectly.
About 89% of the top 100 had the pattern when first checked (partner features, one pick, first band).
When a first-time ACH payment of $10,000 to $20,000 arrives from a partner who is also busy with ACH, it is laundering 95 to 100% of the time.
No feature uses payments after the day being scored, and the model never trains on 6 to 8 September (6 September only decides when to stop).
**The harder score is the honest measure of the model. On it, the 80-of-100 target is not met (75.4).**

## Correction to milestone 2
The band was first given as about $6,300 to $25,100, from coarse steps. In finer steps it is $5,000 to $20,000. Harder scores with the first band were kinder: the current version gets about 84 instead of 75, and the milestone 2 model 51 instead of 43.5.
The band was found on practice days that include 7 and 8 September.

## Failures and fixes
- The second-look version first crashed on a missing library (pyarrow). Installed.
- The first batch was stopped and rerun in full once the band was corrected. Its finished results are in `results/first_try/`.
