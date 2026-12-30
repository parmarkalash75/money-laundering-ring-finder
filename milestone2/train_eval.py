"""Train on 2-5 Sept, stop on 6 Sept, score 7 and 8 Sept (practice days). One call = one version and one random pick of normal accounts.
usage: train_eval.py OUTDIR NAME FEATURES.parquet RULE.parquet removal(pilot|rule) set(net|simple|net_nofmt|simple_nofmt) pick [comma,separated,features,to,drop]"""
import sys,json,polars as pl,numpy as np,xgboost as xgb,pathlib
out,name,ff,rf,rem,st,pick=sys.argv[1:8]; drop=sys.argv[8].split(',') if len(sys.argv)>8 and sys.argv[8] else []
f=pl.read_parquet(ff); L=[x for x in f.columns if x not in('a','d','y','ny')]
assert f['d'].max()<=8
i=L.index('fo'); S=L[:i]; N=L[i:]
nog=lambda Q:[x for x in Q if x not in('xc','slf','ncur') and 'ach' not in x.lower() and not x.startswith('f_')]
cols={'simple':S,'net':S+N,'simple_nofmt':nog(S),'net_nofmt':nog(S+N)}[st]
assert all(x in L for x in drop),drop; cols=[x for x in cols if x not in drop]
f=f.filter(~((pl.col('slf')>0)&(pl.col('xc')>0))) if rem=='pilot' else f.join(pl.read_parquet(rf),on=['a','d'],how='anti',maintain_order='left')
r=np.random.default_rng(int(pick))
tr=f.filter(pl.col('d').is_between(2,5)); tr=tr.filter((tr['y']==1)|pl.Series(r.random(tr.height)<.25)); va=f.filter(pl.col('d')==6); te=f.filter(pl.col('d')>=7); s=0; it=[]
for sd in(0,1,2):
  m=xgb.XGBClassifier(n_estimators=500,max_depth=6,learning_rate=.08,subsample=.8,colsample_bytree=.6,min_child_weight=5,eval_metric='aucpr',early_stopping_rounds=25,random_state=sd,n_jobs=1)
  m.fit(tr[cols].to_numpy(),tr['y'].to_numpy(),eval_set=[(va[cols].to_numpy(),va['y'].to_numpy())],verbose=False); s=s+m.predict_proba(te[cols].to_numpy())[:,1]; it.append(m.best_iteration)
  if sd==0 and int(pick)==1: m.save_model(f'{out}/{name}_model.json'); json.dump(cols,open(f'{out}/{name}_cols.json','w'))
rings=[]
for ln in open(pathlib.Path(ff).parent/'c/pat.txt'):
  if ln.startswith('BEGIN'): cur=[]
  elif ln.startswith('END'): rings.append(cur)
  elif ln[:1]=='2': p=ln.split(','); cur.append((int(p[0][8:10]),p[2],p[4]))
y=te['y'].to_numpy(); d=te['d'].to_numpy(); a=te['a'].to_numpy(); R=dict(name=name,pick=int(pick),n_features=len(cols),trees=it); K=(50,100,200,500,1000); T=[]
for dd in(7,8):
  m=d==dd; o=np.argsort(-s[m],kind='stable'); yy=y[m][o]; aa=a[m][o]; cs=np.cumsum(yy); P=yy.sum()
  A=[{x for t in g if t[0]<=dd for x in t[1:]} for g in rings if any(t[0]==dd for t in g)]
  T.append([*(int(cs[k-1]) for k in K),int(P),int(np.searchsorted(cs,.5*P)+1),int(np.searchsorted(cs,.8*P)+1),sum(bool(set(aa[:100])&z) for z in A),sum(bool(set(aa[:500])&z) for z in A),len(A)])
R['days']=T; av=lambda j:(T[0][j]+T[1][j])/2
R.update({f'top{k}':av(j) for j,k in enumerate(K)},launderers=av(5),checks50=av(6),checks80=av(7),rings100=(T[0][8]+T[1][8])/(T[0][10]+T[1][10]),rings500=(T[0][9]+T[1][9])/(T[0][10]+T[1][10]))
json.dump(R,open(f'{out}/{name}_p{pick}.json','w'))
if int(pick)==1: te.select('a','d','y').with_columns(s=pl.Series(s)).write_parquet(f'{out}/{name}_scores.parquet')
