import sys,duckdb
T=int(sys.argv[1]);c=duckdb.connect();c.execute("set threads=2");c.execute(f"create table p as select * from '/tmp/aml/m3b/pay_{T}.parquet'")
c.execute("create table o(a varchar,d int,po_max double,po_sum double,po_new double,po_cnt int);create table w(a varchar,d int,pt_best double,pt_sum double,pt_n int)")
for dd in range(2,min(T+3,8)+1):
    c.execute(f"create or replace temp table e as select u,v,max(p) p from (select fa u,ta v,p from p where d<={dd} and p>=.02 union all select ta,fa,p from p where d<={dd} and p>=.02) group by 1,2")
    c.execute(f"create or replace temp table l as select u a,v b,max(nw) nw from (select fa u,ta v,nw from p where d={dd} union all select ta,fa,nw from p where d={dd}) group by 1,2")
    c.execute("create or replace temp table r as select u,v,p,row_number() over(partition by u order by p desc,v) k,count(*) over(partition by u) n from e")
    # strongest suspicious link of partner b that is not with a itself
    c.execute(f"""insert into o select a,{dd},max(q),sum(q),max(case when nw=1 then q end),sum((q>.2)::int) from
     (select l.a,l.nw,coalesce(case when r1.v<>l.a then r1.p else r2.p end,0) q from l left join r r1 on r1.u=l.b and r1.k=1 left join r r2 on r2.u=l.b and r2.k=2) group by 1""")
    # in-then-out: suspicious payment in, then one out of similar size, same day or later, to someone else
    c.execute(f"""insert into w select i.ta,{dd},max(i.p*x.p),sum(i.p*x.p),count(*) from p i join p x on x.fa=i.ta and x.ta<>i.fa and x.id>i.id and x.d<={dd} and i.d>={dd}-3 and x.usd between i.usd*.7 and i.usd*1.3 where i.p>=.05 and x.p>=.05 and i.d<={dd} group by 1""")
c.execute(f"copy (select * from o left join w using(a,d) order by d,a) to '/tmp/aml/m3c/lf_{T}.parquet'");print(T,c.sql("select d,count(*),count(pt_n) from o left join w using(a,d) group by 1 order by 1").fetchall())
