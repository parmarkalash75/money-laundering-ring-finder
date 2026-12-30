import polars as pl,numpy as np
f=pl.read_parquet('/tmp/aml/f.parquet').filter(pl.col('d')>=7)
print('removed',f.filter((pl.col('slf')>0)&(pl.col('xc')>0)).group_by('d').agg(pl.len(),pl.col('y').sum()).rows())
f=f.filter(~((pl.col('slf')>0)&(pl.col('xc')>0)));y=f['y'].to_numpy();d=f['d'].to_numpy();a=f['a'].to_numpy()
sc={}
for v in('simple','net','simple_nofmt','net_nofmt'):
  x=pl.read_parquet(f'/tmp/aml/h_{v}.parquet');assert (x['a'].to_numpy()==a).all() and (x['d'].to_numpy()==d).all();sc[v]=x['s'].to_numpy()
sc['rule_txns']=(f['nout']+f['nin']).to_numpy()*1.;sc['rule_newlinks']=(f['fo_n']+f['fi_n']).to_numpy()*1.;sc['rule_newlinks_value']=sc['rule_newlinks']*1e12+(f['uout']+f['uin']).to_numpy()
rings=[]
for ln in open('/tmp/aml/c/pat.txt'):
  if ln.startswith('BEGIN'): cur=[]
  elif ln.startswith('END'): rings.append(cur)
  elif ln[0]=='2': p=ln.split(',');cur.append((int(p[0][8:10]),p[2],p[4]))
for v,s in sc.items():
  row=[]
  for dd in(7,8):
    m=d==dd;o=np.argsort(-s[m],kind='stable');yy=y[m][o];aa=a[m][o];cs=np.cumsum(yy);P=yy.sum()
    A=[{x for t in r if t[0]<=dd for x in t[1:]} for r in rings if any(t[0]==dd for t in r)]
    row.append(([int(cs[k-1]) for k in(50,100,200,500,1000)],int(P),[int(np.searchsorted(cs,q*P)+1) for q in(.5,.7,.8)],[sum(bool(set(aa[:k])&z) for z in A) for k in(100,500)],len(A)))
  print(f'{v:14s}',row)
r=np.random.default_rng(0)
for p,q in(('net','simple'),('net_nofmt','simple_nofmt')):
 for k in(100,500):
  out=[]
  for _ in range(300):
    t=0
    for dd in(7,8):
      m=np.flatnonzero(d==dd);m=m[r.integers(0,len(m),len(m))]
      for s,g in((sc[p],1),(sc[q],-1)): t+=g*y[m][np.argpartition(-s[m],k)[:k]].sum()/2
    out.append(t)
  print(p,q,k,np.percentile(out,[2.5,97.5]))
