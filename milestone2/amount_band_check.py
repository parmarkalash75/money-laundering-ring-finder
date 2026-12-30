"""Do laundering payments sit in a narrow amount band? And how far does a tiny lookup table get, using only
'first ACH payment between two accounts' and its dollar amount? Table learned on 2-5 Sept, scored on 7-8 Sept."""
import duckdb,json,numpy as np;c=duckdb.connect();c.execute("set threads=1")
c.execute("""create table fx as select ts::date dd,pc,median(1) z from '/tmp/aml/practice/t.parquet' group by all""")
P="'/tmp/aml/practice/t.parquet'"
c.execute(f"""create table r as select pc cur,median(ar/ap) r from {P} where rc='US Dollar' and pc<>rc and ap>1 and day(ts)<=5 group by 1 union all select 'US Dollar',1 union all select 'Bitcoin',11881.9""")
c.execute(f"""create table e as select ts,day(ts) d,fa,ta,fmt,ap*r.r usd,y,row_number() over(partition by fa,ta order by ts,fmt) k from {P} t join r on pc=cur where fa<>ta""")
print('new-partner ACH payments, laundering rate by amount: days 2-5 | days 7-8')
c.sql("""select floor(log10(greatest(usd,1))*5)/5 lg, round(10**(floor(log10(greatest(usd,1))*5)/5)) from_usd,
 sum((d<=5)::int)::int n25,sum((d<=5)::int*y)::int y25,round(avg(case when d<=5 then y end),3) p25,sum((d>=7)::int)::int n78,sum((d>=7)::int*y)::int y78,round(avg(case when d>=7 then y end),3) p78
 from e where k=1 and fmt='ACH' and d>=2 and d<>6 group by 1 order by 1""").show(max_rows=40)
print('same currency amounts, laundering by currency new ACH, median/p10/p90 usd')
c.sql("select y,count(*) n,round(quantile_cont(usd,.1)) p10,round(median(usd)) p50,round(quantile_cont(usd,.9)) p90 from e where k=1 and fmt='ACH' and d between 2 and 8 group by 1").show()
c.execute("""create table b as select floor(log10(greatest(usd,1))*5) b,(sum(y)+1.0)/(count(*)+100.0) p from e where k=1 and fmt='ACH' and d between 2 and 5 group by 1""")
c.execute("""create table sc as select a,d,1-exp(sum(ln(1-p))) s from (select fa a,d,p from e join b on floor(log10(greatest(usd,1))*5)=b where k=1 and fmt='ACH' union all select ta,d,p from e join b on floor(log10(greatest(usd,1))*5)=b where k=1 and fmt='ACH') group by 1,2""")
c.execute("create table f as select a,d,y,uout+uin v from '/tmp/aml/E/f.parquet' f anti join '/tmp/aml/E/rule.parquet' using(a,d) where d>=7")
x=c.sql("select d,y,coalesce(s,0) s,v from f left join sc using(a,d) order by d,a").fetchnumpy();o={}
def ev(name,s):
    T=[]
    for d in(7,8):
        m=x['d']==d;q=np.lexsort((np.random.default_rng(0).random(m.sum()),-s[m]));cs=np.cumsum(x['y'][m][q]);T.append([int(cs[k-1]) for k in(100,200,500,1000)]+[int(np.searchsorted(cs,.8*cs[-1])+1)])
    o[name]=np.mean(T,0).tolist();print(name,'top100/200/500/1000, checks80',o[name])
ev('lookup table: new ACH partner + amount',x['s'].astype(float))
json.dump(o,open('results/lookup_table.json','w'))
# second scoring, tried after seeing the first: use only the most suspicious payment instead of adding them up, ties to accounts with fewer payments that day
c.execute("""create table sm as select a,d,max(p) s from (select fa a,d,p from e join b on floor(log10(greatest(usd,1))*5)=b where k=1 and fmt='ACH' union all select ta,d,p from e join b on floor(log10(greatest(usd,1))*5)=b where k=1 and fmt='ACH') group by 1,2""")
x=c.sql("select f.d,f.y,coalesce(s,0)-1e-9*least(g.nout+g.nin,100000)::double s from f left join sm using(a,d) join '/tmp/aml/E/f.parquet' g using(a,d) order by d,a").fetchnumpy()
ev('lookup table: single most suspicious payment',x['s'].astype(float))
json.dump(o,open('results/lookup_table.json','w'))
c.sql("select round(10**b.b*0+10**(b.b/5)) from_usd,round(p,3) p from b where b between 17 and 24 order by b.b").show()
c.sql("select round(10**(floor(log10(usd)*5)/5)) from_usd,count(*) n78,sum(y)::int y78,round(avg(y),3) p78 from e where k=1 and fmt='ACH' and d>=7 and usd between 4000 and 150000 group by 1 order by 1").show()
c.sql("select fmt,k=1 newp,round(avg((usd between 6310 and 25119)::int),4) share_in_band,round(avg(case when usd between 6310 and 25119 then y end),4) laund_rate_in_band,round(avg(y),5) rate_all from e where d between 2 and 8 group by all order by 4 desc").show()
