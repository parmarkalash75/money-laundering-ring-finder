"""Memory-lean version of the frozen ranking step: features sit on disk, one pick at a time. usage: 5_rank.py T PICK DAYS THREADS"""
import sys,os;B=os.environ["AML_DIR"];END=int(os.environ["LAST_DAY"]);T0=int(os.environ.get('FIRST_TRAIN','2'))
import json,polars as pl,numpy as np,xgboost as xgb,duckdb
T,pick=int(sys.argv[1]),int(sys.argv[2]);SD=[int(x) for x in sys.argv[3].split(',')];NT=int(sys.argv[4]);assert max(SD)<=END and min(SD)>T+1
PAY=[f'{n}_{k}' for n in('to','ti','ho','hi') for k in('mx','sm','n')];CASE=['c_size','c_weight','c_edges','c_meanp','c_span','c_today']
mf,kf=f'{B}/X.f32',f'{B}/keys.parquet'
if pick==0:   # build the shared table once
    k=[];cols=None;fh=open(mf,'wb')
    rule=pl.read_parquet(B+'/rule.parquet');p5=pl.read_parquet(B+'/pattern2b.parquet').with_columns(p5=pl.lit(True))
    for dd in range(T0,max(SD)+1):
        f=pl.scan_parquet(B+'/f3.parquet').filter(pl.col('d')==dd).collect().join(rule,on=['a','d'],how='anti',maintain_order='left')
        L=[x for x in f.columns if x not in('a','d','y','ny')]
        f=f.join(pl.scan_parquet(f'{B}/cf_{T}.parquet').filter(pl.col('d')==dd).collect(),on=['a','d'],how='left',maintain_order='left').join(p5,on=['a','d'],how='left',maintain_order='left')
        fh.write(np.ascontiguousarray(f.select(L+PAY+CASE).cast(pl.Float32).to_numpy()).tobytes());k.append(f.select('a','d','y',pl.col('p5').fill_null(False)))
    fh.close();pl.concat(k).write_parquet(kf);json.dump(L,open(B+'/cols.json','w'));print('rows',sum(map(len,k)),'columns',len(L+PAY+CASE));sys.exit()
f=pl.read_parquet(kf);L=json.load(open(B+'/cols.json'));W=len(L+PAY+CASE);n=len(f);M=np.memmap(mf,'f4','r',shape=(n,W));nL=len(L)
y=f['y'].to_numpy();d=f['d'].to_numpy();p5=f['p5'].to_numpy();r=np.random.default_rng(pick);keep=(y==1)|(r.random(n)<.25);tr=np.flatnonzero((d<=T)&keep);va=np.flatnonzero(d==T+1);te=np.flatnonzero(np.isin(d,SD))
P=dict(n_estimators=500,max_depth=6,learning_rate=.08,subsample=.8,colsample_bytree=.6,min_child_weight=5,eval_metric='aucpr',n_jobs=NT)
def fit(X,yy,Xv,yv,s): return xgb.XGBClassifier(**P,early_stopping_rounds=25,random_state=s).fit(X,yy,eval_set=[(Xv,yv)],verbose=False)
def pred(m,ix,get,step=400000): return np.concatenate([m.predict_proba(get(ix[i:i+step]))[:,1] for i in range(0,len(ix),step)])
def save(v,s):
    yt,dt,pt=y[te],d[te],p5[te];R=dict(T=T,pick=pick,v=v)
    f[te].with_columns(s=pl.Series(s)).write_parquet(f'{B}/s_{T}_{pick}_{v}.parquet');print('saved',v,pick,flush=True)
def three(cols,t,v):
    g=lambda ix:np.asarray(M[ix][:,cols]);X,Xv=g(t),g(v);s=0
    for sd in(0,1,2): s=s+pred(fit(X,y[t],Xv,y[v],sd),te,g)
    return s
save('simple',three(list(range(L.index('fo'))),tr,va));save('network',three(list(range(L.index('gs')+1)),tr,va))
# first look, then partner scores
g0=lambda ix:np.asarray(M[ix][:,:nL]);gr=(f['a'].hash(seed=7)%5).to_numpy();s1=np.zeros(n);X,Xv=g0(tr),g0(va)
for k in range(5): z=gr[tr]!=k;q=np.flatnonzero((d<=T)&(gr==k));s1[q]=pred(fit(X[z],y[tr][z],Xv,y[va],k),q,g0)
q=np.flatnonzero(d>T);s1[q]=pred(fit(X,y[tr],Xv,y[va],9),q,g0);del X,Xv
con=duckdb.connect(f'{B}/look_{pick}.duckdb');con.execute("set threads=2; set memory_limit='4GB'");z=f.select('a','d').with_columns(s=pl.Series(s1),i=pl.int_range(pl.len()));con.register('z0',z.to_arrow());con.execute("create or replace table z as select * from z0")
N=np.zeros((n,5),'f4')
for dd in range(T0,max(SD)+1):
    o=con.sql(f"select z.i,max(p.s) m1,sum(p.s) m2,avg(p.s) m3,max(case when l.nw=1 then p.s end) m4,count(case when p.s>.3 then 1 end) m5 from (select * from z where d={dd}) z left join (select * from '{B}/links.parquet' where d={dd}) l on l.a=z.a left join (select * from z where d={dd}) p on p.a=l.b group by 1 order by 1").pl();N[o['i'].to_numpy()]=o.select('m1','m2','m3','m4','m5').cast(pl.Float32).to_numpy()
con.close();os.remove(f'{B}/look_{pick}.duckdb')
get=lambda ix:np.c_[M[ix][:,:nL],s1[ix].astype('f4'),N[ix],M[ix][:,nL:]]
t,v=tr[~p5[tr]],va[~p5[va]];X,Xv=get(t),get(v);s=0
for sd in(0,1,2): s=s+pred(fit(X,y[t],Xv,y[v],sd),te,get)
save('case_focus',s)
