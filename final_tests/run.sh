#!/bin/bash
# run.sh rehearsal|final   The frozen method. "final" opens the locked days and may be run once, only after Kalash approves.
set -e; cd "$(dirname "$0")"; P=~/work/v/bin/python; M=$1
if [ "$M" = rehearsal ]; then export AML_DIR=/tmp/aml/rehearsal LAST_DAY=8; T=5; S=7,8
elif [ "$M" = final ]; then [ "$KALASH_APPROVED" = yes ] || { echo "needs approval"; exit 1; }; [ ! -e results/FINAL_DONE ] || { echo "already run once"; exit 1; }; export AML_DIR=/tmp/aml/final LAST_DAY=10; T=7; S=9,10; mkdir -p $AML_DIR
else exit 1; fi
$P 0_prepare.py $M
$P 1_features.py > $AML_DIR/log.txt; $P 2_network.py >> $AML_DIR/log.txt; $P 3_payments.py $T >> $AML_DIR/log.txt; $P 4_case_features.py $T >> $AML_DIR/log.txt
export OMP_NUM_THREADS=1 POLARS_MAX_THREADS=1
for k in 1 2 3 4 5; do echo "$T $k $S simple,network,case_focus"; done | xargs -P4 -L1 $P 5_rank.py >> $AML_DIR/log.txt
$P 6_report.py $M $T $S
