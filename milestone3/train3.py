"""train3.py VERSION PICK. Versions: simple (no network), base (milestone 2 features), partners (+ milestone 3 features), second (partners + a second look that also sees how suspicious today's partners are).
The second look uses first-look scores made without the account's own label: training accounts are split in 5 groups, each scored by a model that never saw that group."""
import sys,json,polars as pl,numpy as np,xgboost as xgb,duckdb
v,pick=sys.argv[1],int(sys.argv[2]); O='/tmp/aml/m3/'
f=pl.read_parquet(O+'f3.parquet').join(pl.read_parquet('/tmp/aml/E/rule.parquet'),on=['a','d'],how='anti',maintain_order='left').filter(pl.col('d')>=2)
assert f['d'].max()<=8
L=[x for x in f.columns if x not in('a','d','y','ny')]; base=L[:L.index('gs')+1]; cols=L[:L.index('fo')] if v=='simple' else base if v=='base' else L
y=f['y'].to_numpy(); d=f['d'].to_numpy(); r=np.random.default_rng(pick)
keep=(y==1)|(r.random(len(y))<.25); tr=(d<=5)&keep
P=dict(n_estimators=500,max_depth=6,learning_rate=.08,subsample=.8,colsample_bytree=.6,min_child_weight=5,eval_metric='aucpr',n_jobs=1)
def fit(X,mask,seed): 
    m=xgb.XGBClassifier(**P,early_stopping_rounds=25,random_state=seed); m.fit(X[mask],y[mask],eval_set=[(X[d==6],y[d==6])],verbose=False); return m
X=f.select(cols).cast(pl.Float32).to_numpy()
if v=='second':
    g=(f['a'].hash(seed=7)%5).to_numpy(); s1=np.zeros(len(y))
    for k in range(5): m=fit(X,tr&(g!=k),k); q=(d<=5)&(g==k); s1[q]=m.predict_proba(X[q])[:,1]
    m=fit(X,tr,9); q=d>=6; s1[q]=m.predict_proba(X[q])[:,1]
    con=duckdb.connect(); con.execute("set threads=1"); z=f.select('a','d').with_columns(s=pl.Series(s1),i=pl.int_range(pl.len())); con.register('z',z.to_arrow())
    n=con.sql(f"""select z.i,max(p.s) m1,sum(p.s) m2,avg(p.s) m3,max(case when l.nw=1 then p.s end) m4,count(case when p.s>.3 then 1 end) m5 from z left join '{O}links.parquet' l on l.a=z.a and l.d=z.d left join z p on p.a=l.b and p.d=l.d group by 1 order by 1""").pl().select('m1','m2','m3','m4','m5').cast(pl.Float32).to_numpy()
    X=np.c_[X,s1.astype('f4'),n]
te=d>=7; s=sum(fit(X,tr,sd).predict_proba(X[te])[:,1] for sd in(0,1,2))
T=f.filter(pl.col('d')>=7).select('a','d','y').with_columns(s=pl.Series(s)); p2=T.join(pl.read_parquet(O+'pattern2.parquet').with_columns(p2=pl.lit(True)),on=['a','d'],how='left',maintain_order='left')['p2'].fill_null(False).to_numpy()
p5=T.join(pl.read_parquet(O+'pattern2b.parquet').with_columns(p2=pl.lit(True)),on=['a','d'],how='left',maintain_order='left')['p2'].fill_null(False).to_numpy()
def ev(mask):
    out=[]
    for dd in(7,8):
        m=(T['d'].to_numpy()==dd)&mask; o=np.argsort(-s[m],kind='stable'); cs=np.cumsum(T['y'].to_numpy()[m][o]); out.append([int(cs[k-1]) for k in(100,200,500,1000)]+[int(np.searchsorted(cs,.5*cs[-1])+1),int(np.searchsorted(cs,.8*cs[-1])+1)])
    return np.mean(out,0).tolist()
R=dict(v=v,pick=pick,n=X.shape[1],main=ev(np.ones(len(s),bool)),harder=ev(~p5),harder_first_band=ev(~p2)); json.dump(R,open(f'{O}r_{v}_{pick}.json','w')); print(R,flush=True)
T.write_parquet(f'{O}s_{v}_{pick}.parquet')
