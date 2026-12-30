# Milestone 2 log, 30 December 2026: obvious-case rule and shortcut checks

Practice days only (scored on 7 and 8 September). Not final results. 9 and 10 September were not used.
Every number is the average per day over several random picks of training accounts (5 for the main versions, 3 for the feature removals). Ranges are lowest to highest pick.

## Changes made, and what they did
| Version | Top 100, network / none | Top 500, network / none | Checks to catch 80%, network / none |
| --- | --- | --- | --- |
| Fixed row order only (milestone 1, 5 picks) | 92.0 / 78.9 | 231.9 / 189.0 | not kept for all picks |
| + past-only rates and Bitcoin fix | 91.5 / 79.3 | 232.4 / 190.9 | 5,425 / 8,799 |
| + written rule removes only what it catches (**current version**) | 91.4 / 79.2 | 231.5 / 186.4 | 5,558 / 9,489 |

- **Bitcoin:** 1 Bitcoin now counts as about $11,882, learned only from past days. It made no clear difference to the results.
- **Written rule:** an account that converts its own money between currencies by ACH, and sends its first payment to a new account by ACH, on the same day. It flags 406 cases on 7 and 8 September and 345 are laundering (85%).
  Only those 406 are taken out now. The other 6,743 cases the pilot also removed are back in the ranking, so nothing goes missing.
- Fewer checks to catch 80%: 41% (5,558 against 9,489).

## A second shortcut
**An account that sends or receives a first-time ACH payment of about $6,300 to $25,100.**
(Corrected in milestone 3: in finer steps the band is $5,000 to $20,000, and the harder scores below are lower with it.)
- Payments: 970 of these on 7 and 8 September, 391 laundering (40%). Just outside the band the rate is about 2%. That sharp edge comes from how the simulation picks amounts.
- Accounts: about 662 a day, 211 of them laundering (32%). They are a third of all laundering cases left after the first rule.
- They fill 72 of the network model's top 100 and 64 of the no-network model's.
- **With them taken out of the scoring, right in the top 100 falls to 49.5 with the network and 40 without.** Top 500: 99 against 85. (One random pick, and the models were not retrained without them.)
- A small lookup table using only this pattern gets 35 in the top 100 and 158.5 in the top 500. A first way of scoring that table got 11 and 123.5. So the model does more than copy the pattern, but leans on it.
- The band was found by looking at practice days, including 7 and 8 September.

Unlike the first shortcut, this one is close to something a real investigator would check: money from a stranger, in a middling amount. The exact band is not something to expect at a real bank.

## Why each strong feature works
| Feature | Plain meaning | Why it works | Real or simulated? |
| --- | --- | --- | --- |
| f_0_ACH, fi_ach | Received ACH payments; partners who paid by ACH | 84% of laundering payments are ACH, but only 11% of all payments | Mostly the simulation |
| i_new, fi_n | Money came from new partners | About 77% of laundering payments on 5 to 8 September are the first between that pair of accounts, against about 4% of all payments. Normal accounts here keep the same partners | Real idea, exaggerated here |
| mxi | Largest amount received | The band above | Mostly the simulation |
| h_nin, h_days, h_nout | How busy the account was before | Top laundering cases come from quieter accounts than normal ones | Plausible in real life |

Wire and Reinvestment payments have no laundering at all in this data. That is also the simulation.

## Removing features (network model, 3 picks)
| Removed | Top 100 | Top 500 | Checks for 80% |
| --- | --- | --- | --- |
| Nothing (same 3 picks) | 91.0 | 232.7 | 5,578 |
| f_0_ACH | 90.7 | 227.0 | 5,898 |
| i_new | 91.8 | 229.8 | 5,644 |
| fi_ach | 90.7 | 227.8 | 5,711 |
| mxi | 90.2 | 220.8 | 5,817 |
| fi_n | 90.2 | 229.8 | 5,631 |
| h_nin | 90.8 | 226.3 | 5,778 |
| f_0_ACH + i_new | 90.8 | 229.5 | 5,927 |
| + fi_ach | 87.7 | 220.0 | 6,310 |
| + mxi | 89.0 | 216.2 | 6,222 |
| + fi_n | 81.0 | 164.7 | 10,250 |
| + h_nin | 79.7 | 158.3 | 10,680 |
| All new-partner features | 85.2 | 205.2 | 6,990 |
| All ACH features | 91.2 | 222.5 | 6,668 |
| ACH and new-partner features | 81.3 | 153.8 | 16,280 |
| Hour of day | 89.8 | 226.5 | 5,740 |
| Loops and split-and-rejoin | 89.8 | 229.8 | 5,558 |
| All amounts | 80.8 | 191.5 | 7,555 |
| All amounts and new-partner features | 73.5 | 165.3 | 9,085 |

No single feature carries the model. The loop features add nothing measurable.

## Hiding information from both models
| Hidden | Top 100, network / none | Top 500, network / none |
| --- | --- | --- |
| Nothing (5 picks) | 91.4 / 79.2 | 231.5 / 186.4 |
| Payment type and currency (5 picks) | 82.2 / 46.6 | 209.4 / 94.2 |
| All amounts (3 picks) | 80.8 / 41.2 | 191.5 / 113.3 |

The network helps most when the easy clues are hidden.

## Failures and fixes
- The first training batch failed at once: a trailing space made the job runner join lines. Fixed and rerun; no results came from the failed batch.

## Decision
Kalash, 30 December: keep the second pattern in the main score, and always show the harder score beside it.
