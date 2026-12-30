import sys,polars as pl,numpy as np,xgboost as xgb
v=sys.argv[1];f=pl.read_parquet('/tmp/aml/f.parquet').filter(~((pl.col('slf')>0)&(pl.col('xc')>0)))
L=[x for x in f.columns if x not in('a','d','y','ny')];i=L.index('fo');S=L[:i];N=L[i:]
nog=lambda Q:[x for x in Q if x not in('xc','slf','ncur') and 'ach' not in x.lower() and not x.startswith('f_')]
cols={'simple':S,'net':S+N,'simple_nofmt':nog(S),'net_nofmt':nog(S+N)}[v]
r=np.random.default_rng(1)
tr=f.filter(pl.col('d').is_between(2,5));tr=tr.filter((tr['y']==1)|pl.Series(r.random(tr.height)<.25));va=f.filter(pl.col('d')==6);te=f.filter(pl.col('d')>=7);s=0
for sd in(0,1,2):
  m=xgb.XGBClassifier(n_estimators=500,max_depth=6,learning_rate=.08,subsample=.8,colsample_bytree=.6,min_child_weight=5,eval_metric='aucpr',early_stopping_rounds=25,random_state=sd,n_jobs=1)
  m.fit(tr[cols].to_numpy(),tr['y'].to_numpy(),eval_set=[(va[cols].to_numpy(),va['y'].to_numpy())],verbose=False);s=s+m.predict_proba(te[cols].to_numpy())[:,1]
te.select('a','d','y').with_columns(s=pl.Series(s)).write_parquet(f'/tmp/aml/h_{v}.parquet')
