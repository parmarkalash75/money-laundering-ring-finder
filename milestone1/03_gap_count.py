"""Practice days only. How many laundering account-days does the pilot remove from the ranking without the written rule catching them?
Also: which currencies have no learned rate."""
import duckdb,sys,json
b=sys.argv[1]; c=duckdb.connect(); c.execute("set threads=2")
c.execute(f"create table e as select *,row_number() over(partition by fa,ta order by ts,fmt) k,day(ts) d from '{b}/t.parquet'")
c.execute("""create table rule as select * from (select distinct fa a,d from e where fa=ta and pc<>rc and fmt='ACH') join
 (select distinct fa a,d from e where fa<>ta and k=1 and fmt='ACH') using(a,d)""")
c.execute(f"""create table f as select f.a,f.d,f.y,(slf>0 and xc>0) removed, rule.a is not null caught,
 exists(select 1 from e where e.fa=f.a and e.d=f.d and fa=ta and pc<>rc) own_conv
 from '{b}/f.parquet' f left join rule using(a,d)""")
print('caught but not removed:',c.sql("select count(*) from f where caught and not removed").fetchall())
rows=c.sql("""select d,count(*) accounts,sum(y)::int laundering,sum(removed::int)::int removed,sum(removed::int*y)::int removed_l,
 sum(caught::int)::int rule_flags,sum(caught::int*y)::int rule_l,sum((removed and not caught)::int)::int gap,sum((removed and not caught)::int*y)::int gap_l,
 sum((removed and not own_conv)::int)::int removed_no_own_conversion from f group by 1 order by 1""")
print(rows); json.dump([dict(zip(rows.columns,r)) for r in rows.fetchall()],open('results/03_gap.json','w'),indent=1)
print(c.sql("select pc,rc,count(*) n,sum(y)::int y,median(ap) median_paid from e where pc='Bitcoin' or rc='Bitcoin' group by 1,2 order by 3 desc limit 8"))
print(c.sql("select pc, count(*) n, median(ap) med from e group by 1 order by 1"))
