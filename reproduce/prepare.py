"""Same job as final_tests/0_prepare.py, without fixed folder paths: 1 to 10 September payments, and the ring list cut at the same day."""
import sys,duckdb
W=sys.argv[1];c=duckdb.connect();c.execute("set threads=1")
c.execute(f"copy (select * from '{W}/practice/t.parquet' union all select * from '{W}/locked/final_test_1_LOCKED.parquet') to '{W}/data/t.parquet'")
L=open(W+'/raw/patterns.txt').readlines();open(W+'/data/pat.txt','w').write(''.join(x for x in L if not(x[:1]=='2' and x[:10]>'2022/09/10')))
print('payments ready:',c.sql(f"select count(*),max(ts) from '{W}/data/t.parquet'").fetchall()[0])
