#!/bin/bash
# Rebuild milestone 1 from nothing. Usage: bash run_all.sh   (needs python3, about 2 GB of disk; uses /tmp/aml)
set -e; cd "$(dirname "$0")"; B=/tmp/aml
python3 -m venv $B/v; P=$B/v/bin/python; $P -m pip -q install duckdb==2.0.1 polars==2.2.0 numpy==2.6.0 xgboost==3.5.0 scikit-learn==1.10.0
mkdir -p $B/{a,c,practice} locked results
U=https://huggingface.co/datasets/OsamaMIT/IBM-AML-HI-Small/resolve/95aa8c419e7c43eb1f3299901aab601889c6dd1b
curl -sSfL -o $B/a/t.csv $U/HI-Small_Trans.csv; curl -sSfL -o $B/c/pat.txt $U/HI-Small_Patterns.txt
$P -c "import hashlib,sys;assert hashlib.sha256(open('$B/a/t.csv','rb').read()).hexdigest()=='b19d39f515523373f991b689c07e11e7b0b95c17a2c27a87d91584ae16c5b040'"
$P 01_load_check_lock.py $B/a/t.csv $B/c/pat.txt $B/practice locked
$P make_runs.py $B
for r in A B C D; do $P $B/$r/feat.py; done
export OMP_NUM_THREADS=1 POLARS_MAX_THREADS=1
(for v in simple net simple_nofmt net_nofmt; do for r in A B C D; do echo "$B/$r/m3.py $v"; done; echo "$B/A/m2.py $v"; done) | xargs -P4 -L1 $P
for r in A B C D; do $P $B/$r/ev3.py > $B/$r/ev3.txt; done; $P $B/A/ev2.py
$P 03_gap_count.py $B/C; $P 04_compare.py $B
