#!/bin/bash
# Final test 2: medium data. Train 2-13 Sept, stop 14, score 15 and 16 once. Only after Kalash approves.
set -e; cd "$(dirname "$0")"; P=~/work/v/bin/python
[ "$KALASH_APPROVED_TEST2" = yes ] || { echo "needs approval"; exit 1; }; [ ! -e results/FINAL2_DONE ] || { echo "already run once"; exit 1; }
export AML_DIR=/tmp/aml/medium/run LAST_DAY=16 FIRST_TRAIN=2; T=13; S=15,16
[ -e $AML_DIR/f3.parquet ] || { $P 0_prepare_medium.py; $P 1_features.py; $P 2_network.py; }
rm -f $AML_DIR/f1.duckdb $AML_DIR/f2.duckdb
[ -e $AML_DIR/pay_$T.parquet ] || $P 3_payments.py $T > $AML_DIR/log3.txt 2>&1
rm -f $AML_DIR/f3.duckdb
[ -e $AML_DIR/cf_$T.parquet ] || $P 4_case_features.py $T > $AML_DIR/log4.txt 2>&1
[ -e $AML_DIR/keys.parquet ] || $P 5_rank.py $T 0 $S 4 > $AML_DIR/log5.txt 2>&1
for k in 1 2 3 4 5; do [ -e $AML_DIR/s_${T}_${k}_case_focus.parquet ] || $P 5_rank.py $T $k $S 4 >> $AML_DIR/log5.txt 2>&1; done
$P 6_report.py final2 $T $S > final2_report.log 2>&1; $P 7_ranges.py $T $S final2 > final2_ranges.log 2>&1
