import polars as pl,numpy as np,xgboost as xgb
f=pl.read_parquet('/tmp/aml/m3/f3.parquet').join(pl.read_parquet('/tmp/aml/E/rule.parquet'),on=['a','d'],how='anti',maintain_order='left')
L=[x for x in f.columns if x not in('a','d','y','ny')];new=L[L.index('gs')+1:]
t=f.filter(pl.col('d')>=7).join(pl.read_parquet('/tmp/aml/m3/s_partners.parquet').select('a','d','s'),on=['a','d'],maintain_order='left').with_columns(rk=pl.col('s').rank('ordinal',descending=True).over('d'))
h=t.filter(pl.col('rk')<=100); print('feature: median top100 | other laundering | normal')
for c in new: print(f'{c:14s}',h[c].median(),t.filter((pl.col('y')==1)&(pl.col('rk')>100))[c].median(),t.filter(pl.col('y')==0)[c].median())
r=np.random.default_rng(1);tr=f.filter(pl.col('d').is_between(2,5));tr=tr.filter((tr['y']==1)|pl.Series(r.random(tr.height)<.25));va=f.filter(pl.col('d')==6)
m=xgb.XGBClassifier(n_estimators=500,max_depth=6,learning_rate=.08,subsample=.8,colsample_bytree=.6,min_child_weight=5,eval_metric='aucpr',early_stopping_rounds=25,random_state=0,n_jobs=1).fit(tr[L].to_numpy(),tr['y'].to_numpy(),eval_set=[(va[L].to_numpy(),va['y'].to_numpy())],verbose=False)
c=m.get_booster().predict(xgb.DMatrix(h[L].to_numpy()),pred_contribs=True)[:,:-1].mean(0)
print('SHAP top100',[(L[i],round(float(c[i]),2)) for i in np.argsort(-c)[:14]])
from sklearn.tree import DecisionTreeClassifier,export_text
q=[x for x in L]; dt=DecisionTreeClassifier(max_depth=4,min_samples_leaf=40,class_weight={0:1,1:20}).fit(tr[q].cast(pl.Float64).fill_null(-1).to_numpy(),tr['y'].to_numpy())
X=t[q].cast(pl.Float64).fill_null(-1).to_numpy();lf=dt.apply(X);y=t['y'].to_numpy()
print(sorted([(round(float(y[lf==k].mean()),3),int((lf==k).sum()),int(y[lf==k].sum())) for k in np.unique(lf)],reverse=True)[:5]);print(export_text(dt,feature_names=q,max_depth=4)[:3500])
