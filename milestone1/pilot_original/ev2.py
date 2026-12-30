import polars as pl,numpy as np,re,duckdb
f=pl.read_parquet('/tmp/aml/f.parquet').filter(pl.col('d')>=7)
S={v:pl.read_parquet(f'/tmp/aml/s_{v}.parquet') for v in('simple','net','simple_nofmt','net_nofmt')}
sc={v:x['s'].to_numpy() for v,x in S.items()};y=f['y'].to_numpy();d=f['d'].to_numpy();a=f['a'].to_numpy()
assert (S['net']['a'].to_numpy()==a).all() and (S['net']['d'].to_numpy()==d).all()
sc['rule_txns']=(f['nout']+f['nin']).to_numpy()*1.;sc['rule_value']=(f['uout']+f['uin']).to_numpy();sc['rule_newlinks']=(f['fo_n']+f['fi_n']).to_numpy()*1.
c=duckdb.connect()
c.execute("create table e as select *,row_number() over(partition by fa,ta order by ts) k,day(ts) d from '/tmp/aml/t.parquet' where ts<'2022-09-09'")
q=c.sql("with v as (select distinct fa a,d from e where fa=ta and pc<>rc and fmt='ACH'),n as (select distinct fa a,d from e where fa<>ta and k=1 and fmt='ACH'),l as (select fa a,d from e where y=1 union select ta,d from e where y=1) select d,count(*) n,count(l.a) hit from v join n using(a,d) left join l using(a,d) group by 1 order by 1").fetchall()
print('RULE convert currency + first ACH to a new party, same day (d,n,hit):',q)
ev=c.sql("select fa,ta,d,y,ap from e where y=1").fetchall()
# rings from IBM pattern file
rings=[];cur=None
for ln in open('/tmp/aml/c/pat.txt'):
  if ln.startswith('BEGIN'): cur=[ln.split('-',1)[1].split(':')[0].strip(),[]]
  elif ln.startswith('END'): rings.append(cur)
  elif ln[0]=='2': p=ln.split(',');cur[1].append((int(p[0][8:10]),p[2],p[4]))
live={dd:[{x for t in r[1] if t[0]<=dd for x in t[1:]} for r in rings] for dd in(7,8)}
act={dd:[any(t[0]==dd for t in r[1]) for r in rings] for dd in(7,8)}
print('rings',len(rings),'active on 7/8',sum(act[7]),sum(act[8]))
for v,s in sc.items():
  row=[]
  for dd in(7,8):
    m=d==dd;o=np.argsort(-s[m],kind='stable');yy=y[m][o];aa=a[m][o];cs=np.cumsum(yy);P=yy.sum()
    need=[int(np.searchsorted(cs,q*P)+1) for q in(.5,.7,.8)]
    R=[sum(bool(set(aa[:k])&live[dd][i]) for i in range(len(rings)) if act[dd][i]) for k in(100,500)]
    row.append((int(cs[99]),int(cs[499]),int(cs[999]),int(P),need,R))
  print(f'{v:14s}',row)
r=np.random.default_rng(0)
def boot(x,z,k):
  out=[]
  for _ in range(300):
    t=0
    for dd in(7,8):
      m=np.flatnonzero(d==dd);m=m[np.r_[r.integers(0,len(m),len(m))]]
      for s,g in((x,1),(z,-1)): t+=g*y[m][np.argpartition(-s[m],k)[:k]].sum()/2
    out.append(t)
  return np.percentile(out,[2.5,97.5])
print('net-simple hits/day @500',boot(sc['net'],sc['simple'],500)); 
