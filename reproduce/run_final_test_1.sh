#!/bin/bash
# Rebuild final test 1 from the public data and compare it with the reported results. It changes no result in this project.
# Usage: bash reproduce/run_final_test_1.sh [work folder]     Needs Python 3.12 or newer and about 5 GB of disk.
# JOBS=1 uses less memory and takes longer. The default is 2, which needs about 16 GB of memory.
set -euo pipefail
R="$(cd "$(dirname "$0")/.." && pwd)"; W="${1:-$HOME/ring_finder_work}"; JOBS="${JOBS:-2}"; PY="${PYTHON:-python3}"
"$PY" -c 'import sys; sys.exit(0 if sys.version_info>=(3,12) else "This needs Python 3.12 or newer. You have "+sys.version.split()[0])'
mkdir -p "$W"/{raw,practice,locked,data,code/results}; W="$(cd "$W" && pwd)"
[ -x "$W/venv/bin/python" ] || "$PY" -m venv "$W/venv"
P="$W/venv/bin/python"; "$P" -m pip -q install --disable-pip-version-check -r "$R/reproduce/requirements.txt"
"$P" -c 'import xgboost' || { echo "XGBoost could not start. On a Mac, run: brew install libomp"; exit 1; }
U=https://huggingface.co/datasets/OsamaMIT/IBM-AML-HI-Small/resolve/95aa8c419e7c43eb1f3299901aab601889c6dd1b
[ -s "$W/raw/payments.csv" ] || { curl -fSL -o "$W/raw/payments.part" "$U/HI-Small_Trans.csv"; mv "$W/raw/payments.part" "$W/raw/payments.csv"; }
[ -s "$W/raw/patterns.txt" ] || { curl -fSL -o "$W/raw/patterns.part" "$U/HI-Small_Patterns.txt"; mv "$W/raw/patterns.part" "$W/raw/patterns.txt"; }
"$P" -c 'import hashlib,sys
h=hashlib.sha256()
with open(sys.argv[1],"rb") as f:
    for b in iter(lambda:f.read(1<<20),b""): h.update(b)
sys.exit(0 if h.hexdigest()=="b19d39f515523373f991b689c07e11e7b0b95c17a2c27a87d91584ae16c5b040" else "The downloaded file is not the expected one.")' "$W/raw/payments.csv"
cp "$R"/final_tests/[1-6]_*.py "$W/code/"; cd "$W/code"
echo "1 of 4: checking and splitting the payments"; "$P" "$R/milestone1/01_load_check_lock.py" "$W/raw/payments.csv" "$W/raw/patterns.txt" "$W/practice" "$W/locked" > "$W/checks.txt"
"$P" "$R/reproduce/prepare.py" "$W"
export AML_DIR="$W/data" LAST_DAY=10
echo "2 of 4: describing accounts, networks and payments"; { "$P" 1_features.py; "$P" 2_network.py; "$P" 3_payments.py 7; "$P" 4_case_features.py 7; } > "$W/log.txt"
echo "3 of 4: training and ranking, five random samples, $JOBS at a time"; export OMP_NUM_THREADS=1 POLARS_MAX_THREADS=1
for k in 1 2 3 4 5; do echo "$k"; done | xargs -P "$JOBS" -I{} "$P" 5_rank.py 7 {} 9,10 simple,network,case_focus >> "$W/log.txt"
echo "4 of 4: measuring"; "$P" 6_report.py final 7 9,10 > "$W/report.txt"
"$P" "$R/reproduce/compare.py" "$W/code/results/final.json" "$R/final_tests/results/final.json"
