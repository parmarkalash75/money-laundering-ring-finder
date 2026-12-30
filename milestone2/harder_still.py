"""Take out the second pattern as well: accounts that sent or received a first ACH payment of $6,310-$25,119 that day. How good is the ranking on what is left?
Models were trained with those accounts present; this only changes who is scored."""
import duckdb,json,numpy as np;c=duckdb.connect();c.execute("set threads=1")
c.execute("""create table r as select pc cur,median(ar/ap) r from '/tmp/aml/practice/t.parquet' where rc='US Dollar' and pc<>rc and ap>1 group by 1 union all select 'US Dollar',1 union all select 'Bitcoin',11881.9""")
c.execute("""create table e as select *,row_number() over(partition by fa,ta order by ts,fmt) k from (select ts,day(ts) d,fa,ta,fmt,ap*r.r usd from '/tmp/aml/practice/t.parquet' join r on pc=cur) where fa<>ta""")
c.execute("create table g as select fa a,d from e where k=1 and fmt='ACH' and usd between 6310 and 25119 and d>=7 union select ta,d from e where k=1 and fmt='ACH' and usd between 6310 and 25119 and d>=7")
print('second pattern: accounts, laundering, per day',c.sql("select d,count(*),sum(y)::int from g join '/tmp/aml/E/f.parquet' f using(a,d) anti join '/tmp/aml/E/rule.parquet' using(a,d) group by 1 order by 1").fetchall());o={}
for v in('rule_net','rule_simple'):
    x=c.sql(f"select s.d,s.y,s.s,g.a is not null p from '/tmp/aml/m2/{v}_scores.parquet' s left join g using(a,d)").fetchnumpy();T=[];S=[]
    for d in(7,8):
        m=x['d']==d;q=np.argsort(-x['s'][m],kind='stable');yy=x['y'][m][q];pp=np.asarray(x['p'][m][q],bool)
        S.append([int(pp[:k].sum()) for k in(100,500)]);z=np.cumsum(yy[~pp]);T.append([int(z[k-1]) for k in(100,200,500,1000)]+[int(z[-1]),int(np.searchsorted(z,.8*z[-1])+1)])
    o[v]=dict(second_pattern_in_top100_500=np.mean(S,0).tolist(),remaining_top100_200_500_1000_total_checks80=np.mean(T,0).tolist());print(v,o[v])
json.dump(o,open('results/harder_still.json','w'),indent=1)
