# Money Laundering Ring Finder

Ranks bank accounts by how suspicious a day's activity looks, then grows each flagged account into the group of accounts it seems to be moving money with. Built and tested on IBM's **simulated** payment data, not on real bank data.

**[Open the live dashboard](https://money-laundering-ring-finder-3entmyzxvsk2xjfhswvce7.streamlit.app/)** (it may take a minute to wake up)

## Final test results
Two tests on days the model had never seen. Each was scored once. Numbers are averages per day over five random training samples.

| Laundering accounts in the daily top 100 | Test 1: no network | Test 1: final model | Test 2: no network | Test 2: final model |
| --- | --- | --- | --- | --- |
| Main score | 69.2 | **99.3** | 82.9 | **99.5** |
| Harder score, easy payment pattern removed | 28.5 | **82.2** | 59.2 | **99.1** |
| Harder score, giant accounts removed too | 19.2 | **75.7** | 50.0 | **99.0** |

| | Test 1 | Test 2 |
| --- | --- | --- |
| Data | 5.1 million payments, 515,000 accounts | 31.9 million payments, 2.1 million accounts |
| Days scored | 9 and 10 September 2022 | 15 and 16 September 2022 |
| Daily checks to catch 80%, no network | 21,014 | 83,258 |
| Daily checks to catch 80%, final model | 6,231 (70% fewer) | 19,227 (77% fewer) |
| The same saving on each day | 76% and 32% | 38% and 84% |
| Ring members recovered from the top 100 | 88.7% | 96.4% |
| Wrongly included accounts per case | 0.8 | 1.2 |

A small set of obvious cases is caught by a written rule. It is reported separately and is not in these scores.

## Read before quoting a number
- **The near-perfect main scores come largely from an easy pattern in the simulation:** a first-time ACH payment of $5,000 to $20,000. Quote the harder score beside the main one.
- **Test 2's top 100 is easier.** It has about five times as many harder laundering accounts a day. With lists matched to each dataset's size, the final model is right 96% of the time in test 2 and 90% in test 1.
- In test 1, a simpler network model needed about the same number of checks to catch 80% (6,292).
- Each test covers two days from one simulator. Margins of error treat accounts as independent, so the true ones are wider.
- Nothing here shows how the method would do at a real bank.

## What is in here
| Folder | What it holds |
| --- | --- |
| `milestone1` | Rerun of the pilot |
| `milestone2` | Written rule and shortcut checks |
| `milestone3`, `milestone3_round2`, `milestone3_round3` | Ranking model, including ideas that did not help |
| `milestone4` | Growing one account into a case |
| `final_tests`, `final_test_2` | Frozen methods, file fingerprints and results |
| `milestone7` | Team-size cost model: a workbook with live formulas |
| `reproduce` | One script that rebuilds final test 1 |
| `dashboard` | Streamlit dashboard, showing final test 1 |

Every folder has a `LOG.md` with its results, mistakes and fixes.

## Open the dashboard
Needs Python 3. The small data files it uses are included.

```
cd dashboard
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Rebuild the results
```
bash reproduce/run_final_test_1.sh
```

This downloads the small dataset, repeats final test 1 with the frozen scripts and compares every number with the reported one. It needs Python 3.12 or newer, about 16 GB of memory and about 5 GB of disk. On less memory, put `JOBS=1` in front. On a Mac, XGBoost also needs `brew install libomp`.

It was run from an empty folder on Linux, took 24 minutes, and all 165 reported numbers came out identical. **It has not been tried on a Mac yet.** Final test 2 and the practice-day experiments are kept exactly as they ran, with fixed folder paths. The script that loads cases into Neo4j has not been run on a real database.

## Data and credit
[IBM Transactions for Anti Money Laundering](https://github.com/IBM/AML-Data), shared under [CDLA-Sharing-1.0](https://cdla.dev/sharing-1-0/). The full dataset is not included. The files in `dashboard/data` contain extracts and results from it, and the extracts stay under the same licence.
