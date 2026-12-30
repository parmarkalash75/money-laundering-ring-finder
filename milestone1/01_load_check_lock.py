"""Load the raw payments, check them, and split them:
practice (1-8 Sept), locked (9-10 Sept, not to be opened before final test 1), excluded (after 10 Sept).
For the locked days only the row count is printed, never the laundering count."""
import sys,duckdb,json,pathlib
raw,pat,out,lock=sys.argv[1:5]
c=duckdb.connect(); c.execute("set preserve_insertion_order=true")
c.execute(f"""create table t as select strptime(column00,'%Y/%m/%d %H:%M') ts,column01 fb,column02 fa,column03 tb,column04 ta,
 column05::double ar,column06 rc,column07::double ap,column08 pc,column09 fmt,column10::bigint y
 from read_csv('{raw}',header=false,skip=1,all_varchar=true,names=['column00','column01','column02','column03','column04','column05','column06','column07','column08','column09','column10'])""")
c.execute("alter table t add column day date"); c.execute("update t set day=ts::date")
q=lambda s:c.sql(s).fetchall()
R={}
R['payments'],R['laundering']=q("select count(*),sum(y) from t")[0]
R['accounts']=q("select count(*) from (select fa from t union select ta from t)")[0][0]
R['after_10_sep']=q("select count(*),sum(y) from t where ts>='2022-09-11'")[0]
R['nulls']=q("select count(*) from t where ts is null or fa is null or ta is null or ap is null or ar is null or y is null")[0][0]
R['first_last']=[str(x) for x in q("select min(ts),max(ts) from t")[0]]
R['practice_by_day']=[(str(a),b,int(d)) for a,b,d in q("select day,count(*),sum(y) from t where ts<'2022-09-09' group by 1 order by 1")]
R['locked_rows']=q("select count(*) from t where ts>='2022-09-09' and ts<'2022-09-11'")[0][0]
c.execute(f"copy (select * from t where ts<'2022-09-09') to '{out}/t.parquet'")
c.execute(f"copy (select * from t where ts>='2022-09-09' and ts<'2022-09-11') to '{lock}/final_test_1_LOCKED.parquet'")
R['practice_rows']=q(f"select count(*) from '{out}/t.parquet'")[0][0]
assert R['practice_rows']+R['locked_rows']+R['after_10_sep'][0]==R['payments']
# row order must match the raw file, because the pilot's results depend on it
R['order_kept']=q(f"with a as (select row_number() over() i,* from (select * from t where ts<'2022-09-09')),b as (select row_number() over() i,* from '{out}/t.parquet') select count(*) from a join b using(i) where a.fa<>b.fa or a.ta<>b.ta or a.ts<>b.ts or a.ap<>b.ap")[0][0]==0
# ring file: count rings and payments, keep only practice-day lines
L=pathlib.Path(pat).read_text().splitlines(True)
R['rings']=sum(x.startswith('BEGIN') for x in L); R['ring_payments']=sum(x[0]=='2' for x in L if x.strip())
pathlib.Path(out,'c').mkdir(exist_ok=True)
pathlib.Path(out,'c/pat.txt').write_text(''.join(x for x in L if not(x[:1]=='2' and x[:10]>'2022/09/08')))
json.dump(R,open('results/01_checks.json','w'),indent=1,default=str); print(json.dumps(R,indent=1,default=str))
