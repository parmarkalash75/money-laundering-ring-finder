"""Harder score with the ~15 giant accounts (paid more than 192 different accounts in three days) also left out."""
import polars as pl,numpy as np,json
f=pl.read_parquet('/tmp/aml/E/f.parquet').filter(pl.col('d')>=5);hub=f.filter(pl.col('fo3')>192).select('a','d')
print('giant accounts per day, laundering:',f.join(hub,on=['a','d'],how='semi').group_by('d').agg(pl.len(),pl.col('y').sum(),(pl.col('ny')/(pl.col('nin')+pl.col('nout'))).mean().alias('share_of_their_payments')).sort('d').rows())
p5=pl.read_parquet('/tmp/aml/m3/pattern2b.parquet');o={}
def sc(p,days):
    s=pl.read_parquet(p).filter(pl.col('d').is_in(days)).join(p5,on=['a','d'],how='anti').join(hub,on=['a','d'],how='anti')
    return [np.mean([s.filter(pl.col('d')==d).sort('s',descending=True)['y'][:k].sum() for d in days]) for k in(100,500)]
for v,ps in(('no network',[f'/tmp/aml/m3/s_simple_{i}.parquet' for i in range(1,6)]),('current',[f'/tmp/aml/m3/s_second_{i}.parquet' for i in range(1,6)]),('case',[f'/tmp/aml/m3b/s_5_{i}_case.parquet' for i in range(1,6)]),('case_focus',[f'/tmp/aml/m3b/s_5_{i}_case_focus.parquet' for i in range(1,6)])):
    a=np.array([sc(p,(7,8)) for p in ps]);o[v]=a.mean(0).round(1).tolist();print(v,'top100/500',o[v],'top100 by pick',a[:,0].tolist())
json.dump(o,open('results/no_hubs.json','w'))
