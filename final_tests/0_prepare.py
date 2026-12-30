import sys,os,duckdb;B=os.environ['AML_DIR'];END=int(os.environ['LAST_DAY']);m=sys.argv[1];src="'/tmp/aml/practice/t.parquet'"
sql=f"select * from {src}"+(" union all select * from '/root/work/m1/locked/final_test_1_LOCKED.parquet'" if m=='final' else '')
c=duckdb.connect();c.execute("set threads=1");c.execute(f"copy ({sql}) to '{B}/t.parquet'")
L=open('/tmp/aml/c/pat.txt').readlines();open(B+'/pat.txt','w').write(''.join(x for x in L if not(x[:1]=='2' and x[:10]>f'2022/09/{END:02d}')));print(m,c.sql(f"select count(*),max(ts) from '{B}/t.parquet'").fetchall())
