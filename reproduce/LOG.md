# Milestone 8 log, 30 December 2026: rebuilding final test 1

- `run_final_test_1.sh` ran from an empty folder with a fresh download and a fresh install, on Linux with Python 3.13. It took 24 minutes with two samples at a time.
- All 165 reported numbers came out identical. This repeats the same test. It is not a new result and nothing was tuned.
- `prepare.py` replaces the frozen `0_prepare.py`, which has fixed folder paths. The six frozen scripts after it are used unchanged.
- Not done: a run on a Mac, and a one-step rebuild of final test 2 or the practice-day experiments.
- `dashboard/4_case_check.py` draws the six cases for the hand check: five at random from the 73 correct flags with 3 to 10 payments, plus the only false alarm.
