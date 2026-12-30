"""train4.py T PICK SCOREDAYS VERSIONS. Train on 2..T, stop on T+1, score the given later days.
current = milestone 3 model. pay = + how suspicious its payments are. case = pay + the case around the account.
case_focus = case, trained without accounts that show the second pattern. case_all = case, trained on every normal account instead of a quarter."""
import sys
import os;B=os.environ["AML_DIR"];END=int(os.environ["LAST_DAY"])  # work folder; last day included
import json,polars as pl,numpy as np,xgboost as xgb,duckdb
T,pick=int(sys.argv[1]),int(sys.argv[2]);SD=[int(x) for x in sys.argv[3].split(',')];VS=sys.argv[4].split(',');O=B+'/'
f=pl.read_parquet(O+'f3.parquet').join(pl.read_parquet(B+'/rule.parquet'),on=['a','d'],how='anti',maintain_order='left').filter((pl.col('d')>=2)&(pl.col('d')<=max(SD)))
assert max(SD)<=END and min(SD)>T+1
L=[x for x in f.columns if x not in('a','d','y','ny')]
f=f.join(pl.read_parquet(f'{B}/cf_{T}.parquet'),on=['a','d'],how='left',maintain_order='left').join(pl.read_parquet(O+'pattern2b.parquet').with_columns(p5=pl.lit(True)),on=['a','d'],how='left',maintain_order='left').with_columns(pl.col('p5').fill_null(False))
PAY=[f'{n}_{k}' for n in('to','ti','ho','hi') for k in('mx','sm','n')];CASE=['c_size','c_weight','c_edges','c_meanp','c_span','c_today']
y=f['y'].to_numpy();d=f['d'].to_numpy();p5=f['p5'].to_numpy();r=np.random.default_rng(pick);keep=(y==1)|(r.random(len(y))<.25);tr=(d<=T)&keep;va=d==T+1;te=np.isin(d,SD)
P=dict(n_estimators=500,max_depth=6,learning_rate=.08,subsample=.8,colsample_bytree=.6,min_child_weight=5,eval_metric='aucpr',n_jobs=1)
def fit(X,m,s,v=va): return xgb.XGBClassifier(**P,early_stopping_rounds=25,random_state=s).fit(X[m],y[m],eval_set=[(X[v],y[v])],verbose=False)
def look(cols):
    """second look: add first-look scores of the account and its partners"""
    X=f.select(cols).cast(pl.Float32).to_numpy();g=(f['a'].hash(seed=7)%5).to_numpy();s1=np.zeros(len(y))
    for k in range(5): q=(d<=T)&(g==k);s1[q]=fit(X,tr&(g!=k),k).predict_proba(X[q])[:,1]
    q=d>T;s1[q]=fit(X,tr,9).predict_proba(X[q])[:,1]
    con=duckdb.connect();con.execute("set threads=1");z=f.select('a','d').with_columns(s=pl.Series(s1),i=pl.int_range(pl.len()));con.register('z',z.to_arrow())
    n=con.sql(f"select z.i,max(p.s) m1,sum(p.s) m2,avg(p.s) m3,max(case when l.nw=1 then p.s end) m4,count(case when p.s>.3 then 1 end) m5 from z left join '{O}links.parquet' l on l.a=z.a and l.d=z.d left join z p on p.a=l.b and p.d=l.d group by 1 order by 1").pl().select('m1','m2','m3','m4','m5').cast(pl.Float32).to_numpy()
    return np.c_[X,s1.astype('f4'),n]
LK=look(L) if set(VS)-{'simple','network'} else None;more=lambda c:np.c_[LK,f.select(c).cast(pl.Float32).to_numpy()]
for v in VS:
    X=f.select(L[:L.index('fo')]).cast(pl.Float32).to_numpy() if v=='simple' else f.select(L[:L.index('gs')+1]).cast(pl.Float32).to_numpy() if v=='network' else LK if v=='current' else more(PAY) if v=='pay' else more(PAY+CASE)
    m,vv=tr,va
    if v=='case_focus': m,vv=tr&~p5,va&~p5
    if v=='case_all': m=d<=T
    s=sum(fit(X,m,sd,vv).predict_proba(X[te])[:,1] for sd in(0,1,2));yt,dt,pt=y[te],d[te],p5[te];R=dict(T=T,pick=pick,v=v)
    for nm,k in(('main',np.ones(len(s),bool)),('harder',~pt)):
        for dd in SD:
            q=(dt==dd)&k;o=np.argsort(-s[q],kind='stable');cs=np.cumsum(yt[q][o]);R[f'{nm}_{dd}']=[int(cs[j-1]) for j in(100,200,500,1000)]+[int(np.searchsorted(cs,.8*cs[-1])+1),int(cs[-1])]
    json.dump(R,open(f'{B}/r_{T}_{pick}_{v}.json','w'));print(R,flush=True)
    f.filter(pl.Series(te)).select('a','d','y','p5').with_columns(s=pl.Series(s)).write_parquet(f'{B}/s_{T}_{pick}_{v}.parquet')
