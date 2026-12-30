"""train4.py T PICK SCOREDAYS VERSIONS. Train on 2..T, stop on T+1, score the given later days.
current = milestone 3 model. pay = + how suspicious its payments are. case = pay + the case around the account.
case_focus = case, trained without accounts that show the second pattern. case_all = case, trained on every normal account instead of a quarter."""
import sys,json,polars as pl,numpy as np,xgboost as xgb,duckdb
T,pick=int(sys.argv[1]),int(sys.argv[2]);SD=[int(x) for x in sys.argv[3].split(',')];VS=sys.argv[4].split(',');O='/tmp/aml/m3/'
f=pl.read_parquet(O+'f3.parquet').join(pl.read_parquet('/tmp/aml/E/rule.parquet'),on=['a','d'],how='anti',maintain_order='left').filter((pl.col('d')>=2)&(pl.col('d')<=max(SD)))
assert max(SD)<=8 and min(SD)>T+1
L=[x for x in f.columns if x not in('a','d','y','ny')]
f=f.join(pl.read_parquet(f'/tmp/aml/m3b/cf_{T}.parquet'),on=['a','d'],how='left',maintain_order='left').join(pl.read_parquet(O+'pattern2b.parquet').with_columns(p5=pl.lit(True)),on=['a','d'],how='left',maintain_order='left').with_columns(pl.col('p5').fill_null(False))
PAY=[f'{n}_{k}' for n in('to','ti','ho','hi') for k in('mx','sm','n')];CASE=['c_size','c_weight','c_edges','c_meanp','c_span','c_today']
y=f['y'].to_numpy();d=f['d'].to_numpy();hub=(f['fo3']>192).to_numpy();p5=f['p5'].to_numpy();r=np.random.default_rng(pick);keep=(y==1)|(r.random(len(y))<.25);tr=(d<=T)&keep;va=d==T+1;te=np.isin(d,SD)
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
import os
f=f.join(pl.read_parquet(f'/tmp/aml/m3c/lf_{T}.parquet').with_columns(pl.col('d').cast(pl.Int64)),on=['a','d'],how='left',maintain_order='left')
LINK=['po_max','po_sum','po_new','po_cnt','pt_best','pt_sum','pt_n']
C=f'/tmp/aml/m3c/B_{T}_{pick}.npy'
if os.path.exists(C): B=np.load(C)
else: B=look(L);np.save(C,B)
arr=lambda c:np.c_[B,f.select(c).cast(pl.Float32).to_numpy()]
focus,fv=tr&~p5,va&~p5; full=np.random.default_rng(pick+100)
def go(X,m,v,seeds=(0,1,2),refit=False,**kw):
    s=0
    for sd in seeds:
        q={**P,**kw};mo=xgb.XGBClassifier(**q,early_stopping_rounds=25 if not kw else 50,random_state=sd).fit(X[m],y[m],eval_set=[(X[v],y[v])],verbose=False)
        if refit:
            n=int((mo.best_iteration+1)*1.1);q['n_estimators']=n;m2=m|(v&((y==1)|(full.random(len(y))<.25)));mo=xgb.XGBClassifier(**q,random_state=sd).fit(X[m2],y[m2],verbose=False)
        s=s+mo.predict_proba(X[te])[:,1]
    return s
for v in VS:
    X=arr(PAY+CASE+(LINK if 'link' in v else []))
    if v in('case_focus','link'): s=go(X,focus,fv)
    elif v=='nohub': s=go(X,focus&~hub,fv&~hub)
    elif v in('refit','link_refit'): s=go(X,focus,fv,refit=True)
    elif v=='slow': s=go(X,focus,fv,seeds=range(6),learning_rate=.04,max_depth=5,n_estimators=1000)
    yt,dt=y[te],d[te];R=dict(T=T,pick=pick,v=v)
    for nm,k in(('main',np.ones(len(s),bool)),('harder',~p5[te]),('hardest',~p5[te]&~hub[te])):
        for dd in SD:
            q=(dt==dd)&k;cs=np.cumsum(yt[q][np.argsort(-s[q],kind='stable')]);R[f'{nm}_{dd}']=[int(cs[j-1]) for j in(100,200,500,1000)]+[int(np.searchsorted(cs,.8*cs[-1])+1),int(cs[-1])]
    json.dump(R,open(f'/tmp/aml/m3c/r_{T}_{pick}_{v}.json','w'));print(R,flush=True)
    f.filter(pl.Series(te)).select('a','d','y','p5').with_columns(s=pl.Series(s),hub=pl.Series(hub[te])).write_parquet(f'/tmp/aml/m3c/s_{T}_{pick}_{v}.parquet')
