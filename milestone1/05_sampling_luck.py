"""Same features (run C), same model; only the random choice of which normal accounts to train on changes. Shows how far results move by luck."""
import sys,pathlib
b,v,seed=sys.argv[1:4]
s=pathlib.Path(b,'C/m3.py').read_text()
assert s.count('default_rng(1)')==1 and s.count("h_{v}.parquet")==1
sys.argv=['m3',v]
exec(s.replace('default_rng(1)',f'default_rng({seed})').replace('h_{v}.parquet',f'luck_{{v}}_{seed}.parquet'))
