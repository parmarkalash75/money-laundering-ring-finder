"""Milestone 2 features. The pilot's features with three fixes: fixed row order, currency rates from past days only, and a Bitcoin rate.
Also writes rule.parquet: accounts caught each day by the written obvious-case rule."""
import os;B=os.environ["AML_DIR"];END=int(os.environ["LAST_DAY"])  # work folder; last day included
import duckdb,datetime as dt
c=duckdb.connect(); c.execute("set threads=4; set memory_limit='11GB'")
# keep only days 1-8: days 9-10 stay untouched as the final test, 11+ is the leaky tail
c.execute(f"""create table r as select * from '{B}/t.parquet' where ts<timestamp '2022-09-01'+interval ({END}) day""")
# USD rates learned from observed conversions
# FIX: the rate used on day k is learned only from conversions on days up to k
c.execute("""create table fx as select k.d kd, pc cur, median(ar/ap) r from r join (select distinct day(ts) d from r) k on day(ts)<=k.d
 where rc='US Dollar' and pc<>rc and ap>1 group by all""")
# FIX: Bitcoin payments are far below 1 unit, so the filter above drops them all. Learn its rate from both directions, again only from past days.
c.execute("""insert into fx select k.d,'Bitcoin',median(case when pc='Bitcoin' then ar/ap else ap/ar end) from r join (select distinct day(ts) d from r) k on day(ts)<=k.d
 where (pc='Bitcoin' and rc='US Dollar' and ar>1) or (pc='US Dollar' and rc='Bitcoin' and ap>1) group by 1""")
print('bitcoin rate per day',c.sql("select * from fx where cur='Bitcoin' order by 1").fetchall())
c.execute("""insert into fx select distinct day(ts),'US Dollar',1 from r""")
print('rates per day',c.sql("select kd,count(*) from fx group by 1 order by 1").fetchall())
c.execute("""create table t as select row_number() over() id, ts, day(ts) d, fa,ta,fb,tb, ap*coalesce(fx.r,1) usd, fmt, pc,rc, y from r left join fx on pc=cur and day(ts)=kd""")
c.execute("create table e as select * from t where fa<>ta")
F=['ACH','Cheque','Credit Card','Cash','Bitcoin','Wire','Reinvestment']
side="select fa a,d,ts,usd,fmt,pc cur,1 o,(fb<>tb)::int xb,(pc<>rc)::int xc,(fa=ta)::int slf,y from t union all select ta,d,ts,usd,fmt,rc,0,(fb<>tb)::int,(pc<>rc)::int,(fa=ta)::int,y from t"
c.execute(f"create table s as {side}")
fm=",".join(f"sum((o={o} and fmt='{f}')::int) f_{o}_{f.replace(' ','')}" for o in(0,1) for f in F)
c.execute(f"""create table simple as select a,d,max(y) y,sum(y) ny,sum(o) nout,sum(1-o) nin,sum(usd*o) uout,sum(usd*(1-o)) uin,
 max(usd*o) mxo,max(usd*(1-o)) mxi,avg(usd) av,min(usd) mn,stddev_pop(usd) sd,count(distinct cur) ncur,avg(xb) xb,sum(xc) xc,sum(slf) slf,min(hour(ts)) h0,max(hour(ts)) h1,{fm}
 from s group by a,d""")
# history strictly before today
c.execute("""create table hist as select a,d,coalesce(sum(nout) over w,0) h_nout,coalesce(sum(nin) over w,0) h_nin,coalesce(sum(uout) over w,0) h_uout,
 coalesce(sum(uin) over w,0) h_uin,coalesce(max(mxo) over w,0) h_mxo,coalesce(max(mxi) over w,0) h_mxi,count(*) over w h_days,
 coalesce(sum("f_1_ACH") over w,0) h_acho,coalesce(sum("f_0_ACH") over w,0) h_achi
 from simple window w as (partition by a order by d rows between unbounded preceding and 1 preceding)""")
# network features, per day using only edges with day<=d
c.execute("create table fans(a varchar,d int,fo int,fi int,fo_n int,fi_n int,fo3 int,fi3 int,fobk int,fibk int,fo_ach int,fi_ach int)")
c.execute("create table nb(a varchar,d int,o_fo double,o_fi double,i_fo double,i_fi double,o_new double,i_new double)")
c.execute("create table cyc(a varchar,d int,c2 int,c3 int,sg int,gs int)")
for d in range(1,END+1):
  c.execute(f"create or replace temp table p as select fa,ta,min(d) d0,max(d) d1,sum(usd) u,count(*) n,max((fmt='ACH')::int) ach,min(fb) fb,min(tb) tb from e where d<={d} group by 1,2")
  c.execute("create or replace temp table act as select distinct a from simple where d=%d"%d)
  c.execute(f"""create or replace temp table fo as select fa a,count(*) fo,sum((d0={d})::int) fn,sum((d1>{d}-3)::int) f3,count(distinct tb) bk,sum(ach) ach from p group by 1""")
  c.execute(f"""create or replace temp table fi as select ta a,count(*) fi,sum((d0={d})::int) fn,sum((d1>{d}-3)::int) f3,count(distinct fb) bk,sum(ach) ach from p group by 1""")
  c.execute(f"""insert into fans select a,{d},coalesce(fo.fo,0),coalesce(fi.fi,0),coalesce(fo.fn,0),coalesce(fi.fn,0),coalesce(fo.f3,0),coalesce(fi.f3,0),coalesce(fo.bk,0),coalesce(fi.bk,0),coalesce(fo.ach,0),coalesce(fi.ach,0) from act left join fo using(a) left join fi using(a)""")
  c.execute(f"""insert into nb with o as (select p.fa a,avg(coalesce(fo.fo,0)) x,avg(fi.fi) y,avg((d0={d})::int) z from p left join fo on fo.a=ta left join fi on fi.a=ta where d1={d} group by 1),
   i as (select p.ta a,avg(fo.fo) x,avg(coalesce(fi.fi,0)) y,avg((d0={d})::int) z from p left join fo on fo.a=fa left join fi on fi.a=fa where d1={d} group by 1)
   select act.a,{d},o.x,o.y,i.x,i.y,o.z,i.z from act left join o using(a) left join i using(a)""")
  # small-degree edges in last 4 days for loop/scatter-gather search; hubs excluded
  c.execute(f"create or replace temp table q as select fa,ta,d1 from p join fo on fo.a=fa join fi on fi.a=ta where fo.fo<=30 and fi.fi<=30 and d1>{d}-5")
  c.execute("create or replace temp table two as select x.fa a,x.ta m,y.ta b from q x join q y on x.ta=y.fa")
  c.execute(f"""insert into cyc with c2 as (select a,count(*) k from two where a=b group by 1), c3 as (select two.a,count(*) k from two join q on q.fa=two.b and q.ta=two.a where a<>b group by 1),
   pr as (select a,b,count(distinct m) k from two where a<>b group by 1,2 having k>=2), sg as (select a,max(k) k from pr group by 1), gs as (select b a,max(k) k from pr group by 1)
   select act.a,{d},coalesce(c2.k,0),coalesce(c3.k,0),coalesce(sg.k,0),coalesce(gs.k,0) from act left join c2 using(a) left join c3 using(a) left join sg using(a) left join gs using(a)""")
c.execute(f"copy (select * from simple join hist using(a,d) join fans using(a,d) join nb using(a,d) join cyc using(a,d) order by d,a) to '{B}/f.parquet'")
print(c.sql(f"select d,count(*),sum(y),sum((c2>0)::int),sum((c2>0 and y=1)::int),sum((c3>0)::int),sum((c3>0 and y=1)::int),sum((sg>1)::int),sum((sg>1 and y=1)::int) from '{B}/f.parquet' group by 1 order by 1"))

# Written rule: converts own money between currencies by ACH, and sends its first payment to a new account by ACH, on the same day.
# Two first payments in the same minute: ACH counts as first, so the answer never depends on row order.
c.execute(f"""copy (with e as (select *,day(ts) d,row_number() over(partition by fa,ta order by ts,fmt) k from r)
 select * from (select distinct fa a,d from e where fa=ta and pc<>rc and fmt='ACH') join (select distinct fa a,d from e where fa<>ta and k=1 and fmt='ACH') using(a,d) order by d,a) to '{B}/rule.parquet'""")
