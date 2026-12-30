import duckdb;c=duckdb.connect()
c.execute("create table e as select *,row_number() over(partition by fa,ta order by ts) k,row_number() over(partition by fa,ta,fmt order by ts) kf,day(ts) d from '/tmp/aml/t.parquet' where ts<'2022-09-09' and fa<>ta")
print(c.sql("select d, sum((k=1 and fmt='ACH')::int) new_ach, sum((k=1 and fmt='ACH')::int*y) hit, sum((k=1)::int) newp, sum((k=1)::int*y) hitp, sum((fmt='ACH')::int) ach, sum(y) y from e group by 1 order by 1"))
c.execute("create table f as select * from '/tmp/aml/f.parquet'")
c.execute("create table na as select d,a,count(*) n from (select d,fa a from e where k=1 and fmt='ACH' union all select d,ta from e where k=1 and fmt='ACH') group by all")
print(c.sql("select n>=2 multi,na.d,count(*) n,sum(f.y) hit from na join f on f.a=na.a and f.d=na.d where na.d>=5 group by all order by 1,2"))
# rule ranking by number of new ACH links, ties by value
print(c.sql("with r as (select na.d,f.y,row_number() over(partition by na.d order by n desc,uout+uin desc) rk from na join f on f.a=na.a and f.d=na.d where na.d>=7) select d,sum((rk<=100)::int*y) h100,sum((rk<=500)::int*y) h500 from r group by 1"))
