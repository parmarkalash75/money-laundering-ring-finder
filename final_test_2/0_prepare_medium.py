import duckdb,os
B='/tmp/aml/medium/run';os.makedirs(B,exist_ok=True);c=duckdb.connect('/tmp/aml/medium/m.duckdb',read_only=True);c.execute("set memory_limit='8GB'")
c.execute(f"copy (select *,ts::date as day from t where ts<'2022-09-17') to '{B}/t.parquet'")
L=open('/tmp/aml/medium/raw/HI-Medium_Patterns.txt').readlines();open(B+'/pat.txt','w').write(''.join(x for x in L if not(x[:1]=='2' and x[:10]>'2022/09/16')))
print(c.sql(f"select count(*) from '{B}/t.parquet'").fetchall(),'rings listed',sum(x.startswith('BEGIN') for x in L))
