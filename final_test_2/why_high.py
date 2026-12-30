"""After final test 2: why is the harder score near-perfect? Reads stored scores and features. Changes nothing."""
import polars as pl,numpy as np,json
from sklearn.tree import DecisionTreeClassifier,export_text
B='/tmp/aml/medium/run/';rule=pl.read_parquet(B+'rule.parquet');p5=pl.read_parquet(B+'pattern2b.parquet')
s=pl.read_parquet(B+'s_13_1_case_focus.parquet').drop('p5').join(p5,on=['a','d'],how='anti').with_columns(rk=pl.col('s').rank('ordinal',descending=True).over('d'))
t=pl.scan_parquet(B+'f3.parquet').filter(pl.col('d')>=15).collect().join(s.select('a','d','s','rk'),on=['a','d'],how='inner').with_columns(na=pl.max_horizontal('new_in_ach','new_out_ach').fill_null(0),hub=pl.col('fo3')>192)
h=t.filter(pl.col('rk')<=100)
print('harder top100: right',h['y'].sum(),'/200; days',h.group_by('d').agg(pl.col('y').sum()).rows(),'giants',h['hub'].sum())
C=['nin','nout','new_in_ach','new_out_ach','new_in_max','fi_n','fo_n','p_acho_max','p_achi_max','p_hdays','h_days','h_nin','h_nout','uin','uout','f_1_ACH','f_0_ACH','f_1_Bitcoin','f_0_Bitcoin','fi','fo','ncur','xc','slf','ny']
print('median: top100 right | other laundering | normal');
for c in C: print(f'{c:12s}',h.filter(pl.col('y')==1)[c].median(),t.filter((pl.col('y')==1)&(pl.col('rk')>100))[c].median(),t.filter(pl.col('y')==0)[c].median())
b=pl.col('na').cut([0.01,1000,3000,5000,20000,50000,1e6,1e8]).alias('band')
print('by largest first-time ACH, all harder accounts:',t.group_by(b).agg(pl.len(),pl.col('y').sum(),pl.col('y').mean().round(3).alias('r'),(pl.col('rk')<=100).sum().alias('in100')).sort('band').rows())
pay=pl.scan_parquet(B+'pay_13.parquet').filter((pl.col('y')==1)).collect();print('laundering payments in a listed ring by day',pay.group_by('d').agg(pl.len(),(pl.col('ring')>0).mean().round(2)).sort('d').rows())
mem=pl.concat([pay.filter(pl.col('ring')>0).select('d',a='fa',r='ring'),pay.filter(pl.col('ring')>0).select('d',a='ta',r='ring')]).filter(pl.col('d')>=15).unique()
x=h.join(mem,on=['a','d'],how='left');print('top100 in a listed ring',x.filter(pl.col('r').is_not_null()).select('a','d').unique().height,'distinct rings',x['r'].n_unique());print('most common rings',x['r'].value_counts(sort=True).head(8).rows())
sz=mem.group_by('r').len().sort('len',descending=True).head(8);print('biggest active rings (members on test days)',sz.rows())
cf=pl.read_parquet(B+'cf_13.parquet').filter(pl.col('d')>=15);print('case size of top100',h.join(cf,on=['a','d'],how='left')['c_size'].describe())
raw=[c for c in t.columns if c not in('a','d','y','ny','s','rk','na','hub')]
tr=pl.scan_parquet(B+'f3.parquet').filter(pl.col('d').is_between(12,14)).collect().join(rule,on=['a','d'],how='anti').join(p5,on=['a','d'],how='anti')
F=lambda q:q.select(raw).cast(pl.Float32).fill_null(-1).to_numpy()
m=DecisionTreeClassifier(max_depth=4,min_samples_leaf=100,class_weight={0:1,1:30},random_state=0).fit(F(tr),tr['y'].to_numpy());l=m.apply(F(t));y=t['y'].to_numpy()
T=m.tree_
for r,n,k,node in sorted([(round(float(y[l==k].mean()),2),int((l==k).sum()),int(y[l==k].sum()),k) for k in np.unique(l)],reverse=True)[:5]:
    i=np.flatnonzero(l==node)[0];X=F(t[int(i):int(i)+1]);path=[f"{raw[T.feature[q]]}{'<=' if X[0,T.feature[q]]<=T.threshold[q] else '>'}{T.threshold[q]:.4g}" for q in m.decision_path(X).indices if T.feature[q]>=0];print(r,n,k,'in top100:',t.filter(pl.Series(l==node)&(pl.col('rk')<=100)).height,path)
