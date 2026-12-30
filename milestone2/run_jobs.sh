#!/bin/bash
# run_jobs.sh JOBFILE OUTDIR : four at a time, one thread each. (No trailing spaces: xargs would join lines.)
export OMP_NUM_THREADS=1 POLARS_MAX_THREADS=1
awk -v o="$2" '{print o,$1,$2,"/tmp/aml/E/rule.parquet",$3,$4,$5 ($6==""?"":" " $6)}' "$1" | xargs -P4 -L1 ~/work/v/bin/python ~/work/m2/train_eval.py
