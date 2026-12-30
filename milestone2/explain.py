"""Which features drive the network model (SHAP), and what each strong one looks like in the data. Practice days only."""
import json,polars as pl,numpy as np,xgboost as xgb
B='/tmp/aml/m2/';out={}
f=pl.read_parquet('/tmp/aml/E/f.parquet').join(pl.read_parquet('/tmp/aml/E/rule.parquet'),on=['a','d'],how='anti',maintain_order='left').filter(pl.col('d')>=7)
s=pl.read_parquet(B+'rule_net_scores.parquet'); assert s['a'].equals(f['a'])
f=f.with_columns(s=s['s']).with_columns(rk=pl.col('s').rank('ordinal',descending=True).over('d'))
for v in('rule_net','rule_simple'):
    m=xgb.Booster();m.load_model(B+v+'_model.json');c=json.load(open(B+v+'_cols.json'))
    g=f if v=='rule_net' else f
    t=g.filter(pl.col('rk')<=500); r=g.sample(20000,seed=0)
    sh=lambda x:m.predict(xgb.DMatrix(x[c].to_numpy(),feature_names=m.feature_names),pred_contribs=True)[:,:-1]
    A,Bg=sh(t),sh(r); o=np.argsort(-A.mean(0))
    out[v]=[(c[j],round(float(A[:,j].mean()),3),round(float(np.abs(Bg[:,j]).mean()),3)) for j in o[:18]]
    print(v,'pushes top-500 up most: (feature, mean SHAP top500, mean |SHAP| random)');print(out[v])
top=[x[0] for x in out['rule_net'][:14]]
al=f.filter(pl.col('y')==1)
print('feature medians: top100 hits | all laundering | all others');
for c in top: print(f"{c:12s}",f.filter((pl.col('rk')<=100)&(pl.col('y')==1))[c].median(),al[c].median(),f.filter(pl.col('y')==0)[c].median())
# single-feature rankings: how good is each feature alone in the top 100?
res=[]
for c in json.load(open(B+'rule_net_cols.json')):
  for sg in(1,-1):
    h=0
    for d in(7,8):
      x=f.filter(pl.col('d')==d);z=np.nan_to_num(x[c].cast(pl.Float64).to_numpy(allow_copy=True) if False else x[c].cast(pl.Float64).fill_null(-1e18 if sg==1 else 1e18).to_numpy())*sg
      rnd=np.random.default_rng(0).random(len(z)); o=np.lexsort((rnd,-z))[:100]; h+=x['y'].to_numpy()[o].sum()/2
    res.append((float(h),c,sg))
print('alone, right in top 100:',sorted(res,reverse=True)[:15])
out['alone']=sorted(res,reverse=True)[:30]; json.dump(out,open('results/explain.json','w'),indent=1)
