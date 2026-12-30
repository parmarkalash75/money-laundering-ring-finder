import polars as pl,numpy as np
from sklearn.tree import DecisionTreeClassifier,export_text
pl.Config.set_tbl_cols(30);pl.Config.set_tbl_width_chars(220)
f=pl.read_parquet('/tmp/aml/f.parquet')
for v in('simple_nofmt','net_nofmt'):
  s=pl.read_parquet(f'/tmp/aml/s_{v}.parquet').drop('y').join(f,on=['a','d'])
  for lo,hi in((0,100),(100,500)):
    t=pl.concat([s.filter(pl.col('d')==d).sort('s',descending=True).slice(lo,hi-lo) for d in(7,8)])
    print(v,lo,hi,t.select(pl.col('y').mean(),*[pl.col(c).median() for c in('nout','nin','slf','xc','mn','uout','fo','fi','fo_n','fi_n','h_nout','h_days','i_new','o_new')]).row(0,named=True), 'share with slf&xc',round(t.select(((pl.col('slf')>0)&(pl.col('xc')>0)).mean()).item(),2), 'slf>0',round(t.select((pl.col('slf')>0).mean()).item(),2))
# shallow tree on the no-payment-type simple features to find any short rule
C=['nout','nin','slf','uout','uin','mn','mxo','mxi','sd','xb','h0','h1','h_nout','h_nin','h_days','fo_n','fi_n']
tr=f.filter(pl.col('d').is_between(4,6));te=f.filter(pl.col('d')>=7)
for nm,Q in(('with self-transfer count',C),('without',[c for c in C if c!='slf'])):
  m=DecisionTreeClassifier(max_depth=4,min_samples_leaf=50,class_weight={0:1,1:30}).fit(tr[Q].fill_null(-1).to_numpy(),tr['y'].to_numpy())
  l=m.apply(te[Q].fill_null(-1).to_numpy());y=te['y'].to_numpy();print(nm,sorted([(round(y[l==k].mean(),3),int((l==k).sum()),int(y[l==k].sum())) for k in np.unique(l)],reverse=True)[:4])
