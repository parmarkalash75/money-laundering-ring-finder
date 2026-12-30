"""Is a third easy pattern behind the harder score? Harder accounts only (written rule and second pattern removed)."""
import polars as pl,numpy as np
from sklearn.tree import DecisionTreeClassifier,export_text
f=pl.read_parquet('/tmp/aml/m3/f3.parquet').join(pl.read_parquet('/tmp/aml/m3b/cf_5.parquet'),on=['a','d'],how='left',maintain_order='left').join(pl.read_parquet('/tmp/aml/E/rule.parquet'),on=['a','d'],how='anti',maintain_order='left').join(pl.read_parquet('/tmp/aml/m3/pattern2b.parquet'),on=['a','d'],how='anti',maintain_order='left')
t=f.join(pl.read_parquet('/tmp/aml/m3b/s_5_1_case_focus.parquet').select('a','d','s'),on=['a','d'],how='inner',maintain_order='left').with_columns(rk=pl.col('s').rank('ordinal',descending=True).over('d'),na=pl.max_horizontal('new_in_ach','new_out_ach').fill_null(0))
h=t.filter(pl.col('rk')<=100)
print('top100 right',h['y'].sum()/2,'| with a first-time ACH payment',(h['na']>0).mean())
b=pl.col('na').cut([0.01,1000,3000,4000,5000,20000,22000,25000,50000]).alias('band')
print(h.group_by(b).agg(pl.len(),pl.col('y').sum()).sort('band').rows())
print('all harder accounts, same bands, laundering rate',t.group_by(b).agg(pl.len(),pl.col('y').sum(),pl.col('y').mean().round(3).alias('r')).sort('band').rows())
print('case size of right flags: quartiles',h.filter(pl.col('y')==1)['c_size'].quantile(.25),h.filter(pl.col('y')==1)['c_size'].median(),h.filter(pl.col('y')==1)['c_size'].quantile(.75))
print('history: right flags with suspicious payment on an earlier day',((h.filter(pl.col('y')==1)['hi_mx'].fill_null(0)>.2)|(h.filter(pl.col('y')==1)['ho_mx'].fill_null(0)>.2)).mean())
L=[c for c in f.columns if c not in('a','d','y','ny')];raw=[c for c in L if c in f.columns and not c.startswith(('to_','ti_','ho_','hi_','c_'))]
tr=f.filter(pl.col('d').is_between(2,6));te=f.filter(pl.col('d')>=7)
m=DecisionTreeClassifier(max_depth=4,min_samples_leaf=40,class_weight={0:1,1:30},random_state=0).fit(tr[raw].cast(pl.Float64).fill_null(-1).to_numpy(),tr['y'].to_numpy());X=te[raw].cast(pl.Float64).fill_null(-1).to_numpy();l=m.apply(X);y=te['y'].to_numpy()
print('best short rules without model scores (right share, accounts in 2 days, right):',sorted([(round(float(y[l==k].mean()),2),int((l==k).sum()),int(y[l==k].sum())) for k in np.unique(l)],reverse=True)[:6])
# wide resampling: whole days fixed, accounts resampled
a=pl.read_parquet('/tmp/aml/m3b/s_5_1_current.parquet').filter(~pl.col('p5'));c=pl.read_parquet('/tmp/aml/m3b/s_5_1_case_focus.parquet').filter(~pl.col('p5'));sm=pl.read_parquet('/tmp/aml/m3/s_simple_1.parquet').join(pl.read_parquet('/tmp/aml/m3/pattern2b.parquet'),on=['a','d'],how='anti',maintain_order='left');assert a['a'].equals(c['a']) and sm['a'].equals(c['a'])
r=np.random.default_rng(0);D=c['d'].to_numpy();Y=c['y'].to_numpy();S={'current':a['s'].to_numpy(),'case_focus':c['s'].to_numpy(),'no network':sm['s'].to_numpy()};out={k:[] for k in S}
for _ in range(400):
    v=dict.fromkeys(S,0)
    for dd in(7,8):
        ix=np.flatnonzero(D==dd);ix=ix[r.integers(0,len(ix),len(ix))]
        for k,s in S.items(): v[k]+=Y[ix][np.argpartition(-s[ix],100)[:100]].sum()/2
    for k in S: out[k].append(v[k])
q=lambda z:np.percentile(z,[2.5,97.5]).tolist();z={k:np.array(v) for k,v in out.items()}
print('95% ranges, top 100 harder:',{k:q(v) for k,v in z.items()},'gain over current',q(z['case_focus']-z['current']),'gain over no network',q(z['case_focus']-z['no network']))
