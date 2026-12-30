"""Load the medium data, check it, and look at daily payment counts to choose the cut-off.
Laundering is printed only as a grand total and for the thin tail after the cut-off, never for days that could be tested."""
import duckdb,json;c=duckdb.connect('/tmp/aml/medium/m.duckdb');c.execute("set memory_limit='9GB'");c.execute("set preserve_insertion_order=true")
c.execute("""create table t as select strptime(c0,'%Y/%m/%d %H:%M') ts,c1 fb,c2 fa,c3 tb,c4 ta,c5::double ar,c6 rc,c7::double ap,c8 pc,c9 fmt,c10::bigint y from read_csv('/tmp/aml/medium/raw/HI-Medium_Trans.csv',header=false,skip=1,all_varchar=true,names=['c0','c1','c2','c3','c4','c5','c6','c7','c8','c9','c10'])""")
R={};R['payments'],R['laundering_total'],R['first'],R['last']=c.sql("select count(*),sum(y)::int,min(ts)::varchar,max(ts)::varchar from t").fetchall()[0]
R['accounts']=c.sql("select count(*) from (select fa from t union select ta from t)").fetchall()[0][0];R['blank']=c.sql("select count(*) from t where ts is null or ap is null or ar is null or y is null").fetchall()[0][0]
R['payments_by_day']=[(a,b,w) for a,b,w in c.sql("select ts::date::varchar,count(*),dayname(ts::date) from t group by 1,3 order by 1").fetchall()]
json.dump(R,open('results/medium_checks.json','w'),indent=1)
for k,v in R.items(): print(k,v)
