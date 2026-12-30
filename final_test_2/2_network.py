"""Milestone 3: extra network features, each using only payments up to the end of the day being scored.
partner_*: what today's partners look like. new_*: money from or to first-time partners. pass_*: money that arrives and leaves again.
Writes f3.parquet (milestone 2 features + these) and pattern2.parquet (the second easy pattern, used only for scoring)."""
import duckdb
import os;B=os.environ["AML_DIR"];END=int(os.environ["LAST_DAY"])  # work folder; last day included
c=duckdb.connect(B+"/f2.duckdb");c.execute("set threads=4; set memory_limit='10GB'")
E=B+'/'
c.execute(f"create table r as select * from '{E}t.parquet' where ts<timestamp '2022-09-01'+interval ({END}) day")
c.execute("""create table fx as select k.d kd,pc cur,median(ar/ap) r from r join (select distinct day(ts) d from r) k on day(ts)<=k.d where rc='US Dollar' and pc<>rc and ap>1 group by all
 union all select k.d,'Bitcoin',median(case when pc='Bitcoin' then ar/ap else ap/ar end) from r join (select distinct day(ts) d from r) k on day(ts)<=k.d where (pc='Bitcoin' and rc='US Dollar' and ar>1) or (pc='US Dollar' and rc='Bitcoin' and ap>1) group by 1
 union all select distinct day(ts),'US Dollar',1 from r""")
c.execute("""create table e as select ts,day(ts) d,fa,ta,fmt,ap*fx.r usd,y,row_number() over(partition by fa,ta order by ts,fmt,ap) k from r join fx on pc=cur and day(ts)=kd where fa<>ta""")
c.execute(f"create table f as select * from '{E}f.parquet'")
# new-partner money, by direction
c.execute("""create table nw as select a,d,max(case when o=0 then usd end) new_in_max,sum(case when o=0 then usd end) new_in_sum,max(case when o=1 then usd end) new_out_max,sum(case when o=1 then usd end) new_out_sum,
 max(case when o=0 and fmt='ACH' then usd end) new_in_ach,max(case when o=1 and fmt='ACH' then usd end) new_out_ach,count(*) new_pays from
 (select ta a,d,0 o,usd,fmt from e where k=1 union all select fa,d,1,usd,fmt from e where k=1) group by 1,2""")
# partners of the day: direct look at their own day
c.execute("""create table pt as select x.a,x.d,max(p.fo_n) p_fon_max,max(p.fi_n) p_fin_max,avg(p.h_days) p_hdays,max(p.nout) p_nout_max,max(p.nin) p_nin_max,max(p.f_1_ACH) p_acho_max,max(p.f_0_ACH) p_achi_max,
 max(p.sg) p_sg,max(p.gs) p_gs,min(p.h_nout+p.h_nin) p_quiet from (select distinct a,b,d from (select ta a,fa b,d from e union all select fa,ta,d from e)) x join f p on p.a=x.b and p.d=x.d group by 1,2""")
# the same, only for first-time partners
c.execute("""create table pn as select x.a,x.d,max(p.fo_n) pn_fon_max,max(p.fi_n) pn_fin_max,avg(p.h_days) pn_hdays,max(p.nout) pn_nout,min(p.h_nout+p.h_nin) pn_quiet from
 (select distinct a,b,d from (select ta a,fa b,d from e where k=1 union all select fa,ta,d from e where k=1)) x join f p on p.a=x.b and p.d=x.d group by 1,2""")
# pass-through over the last three days, first-time partners only
c.execute("""create table ps as select f.a,f.d,sum(coalesce(n.new_in_sum,0)) pass_in3,sum(coalesce(n.new_out_sum,0)) pass_out3 from f join nw n on n.a=f.a and n.d between f.d-2 and f.d group by 1,2""")
c.execute(f"""copy (select f.*,nw.* exclude(a,d),pt.* exclude(a,d),pn.* exclude(a,d),pass_in3,pass_out3,least(pass_in3,pass_out3)/nullif(greatest(pass_in3,pass_out3),0) pass_ratio
 from f left join nw using(a,d) left join pt using(a,d) left join pn using(a,d) left join ps using(a,d) order by d,a) to '{B}/f3.parquet'""")
c.execute(f"""copy (select distinct a,d from (select fa a,d from e where k=1 and fmt='ACH' and usd between 6310 and 25119 union all select ta,d from e where k=1 and fmt='ACH' and usd between 6310 and 25119) order by d,a) to '{B}/pattern2.parquet'""")
c.execute(f"""copy (select distinct a,d from (select fa a,d from e where k=1 and fmt='ACH' and usd between 5000 and 20000 union all select ta,d from e where k=1 and fmt='ACH' and usd between 5000 and 20000) order by d,a) to '{B}/pattern2b.parquet'""")
# today's links, for the second-look model
c.execute(f"""copy (select a,b,d,max(nw) nw from (select ta a,fa b,d,(k=1)::int nw from e union all select fa,ta,d,(k=1)::int from e) group by 1,2,3) to '{B}/links.parquet'""")
print(c.sql(f"select count(*),count(distinct a) from '{B}/f3.parquet'").fetchall())
