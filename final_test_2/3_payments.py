"""Milestone 4, step 1: score every payment for laundering, so a case can grow along suspicious payments.
Trained on payments of 2-5 Sept, stopped on 6 Sept. Payments on training days are scored by models that never saw them:
all payments of one known ring share a group, so no model scores a ring it was trained on. Features use only payments up to that payment's day."""
import sys
import os;B=os.environ["AML_DIR"];END=int(os.environ["LAST_DAY"])  # work folder; last day included
import duckdb,polars as pl,numpy as np,xgboost as xgb,hashlib,json
c=duckdb.connect(B+"/f3.duckdb");c.execute("set threads=4; set memory_limit='8GB'")
SRC=f"'{B}/t.parquet'"
c.execute(f"create table r0 as select row_number() over() id,*,day(ts) d from {SRC} where day(ts)<={END}")
c.execute("""create table fx as select k.d kd,pc cur,median(ar/ap) r from r0 join (select distinct d from r0) k on r0.d<=k.d where rc='US Dollar' and pc<>rc and ap>1 group by all
 union all select k.d,'Bitcoin',median(case when pc='Bitcoin' then ar/ap else ap/ar end) from r0 join (select distinct d from r0) k on r0.d<=k.d where (pc='Bitcoin' and rc='US Dollar' and ar>1) or (pc='US Dollar' and rc='Bitcoin' and ap>1) group by 1
 union all select distinct d,'US Dollar',1 from r0""")
c.execute("create table e as select id,ts,d,fa,ta,fmt,pc,rc,fb,tb,ap*fx.r usd,y,row_number() over(partition by fa,ta order by ts,fmt,id) k from r0 join fx on pc=cur and d=kd where fa<>ta")
S="nout,nin,uout,uin,fo_n,fi_n,h_nout,h_nin,h_days,f_1_ACH,f_0_ACH,fo,fi".split(',')
sel=lambda p:','.join(f'{p}.{x} {p}_{x}' for x in S)
c.execute("create table pf as "+f"""select e.id,e.ts,e.d,e.fa,e.ta,e.y,e.usd,(k=1)::int nw,least(k,50) k,hour(e.ts) h,(fb<>tb)::int xb,(pc<>rc)::int xc,{','.join(f"(fmt='{f}')::int m{i}" for i,f in enumerate(['ACH','Cheque','Credit Card','Cash','Bitcoin','Wire','Reinvestment']))},
 {sel('s')},{sel('t')} from e join '{B}/f.parquet' s on s.a=e.fa and s.d=e.d join '{B}/f.parquet' t on t.a=e.ta and t.d=e.d order by e.id""")
T0=int(os.environ.get('FIRST_TRAIN','2'));T=int(sys.argv[1])
# ring label for each listed laundering payment, matched on minute, sender, receiver
ring={};n=0
for ln in open(B+'/pat.txt'):
    if ln.startswith('BEGIN'): n+=1
    elif ln[:1]=='2': p=ln.split(',');ring[(p[0],p[2],p[4])]=n

# memory-lean: only keys for every payment; features only for the rows being trained on or scored, one day at a time
q=c.sql("select id,ts,d,fa,ta,y,usd,nw,(('0x'||substr(md5(fa),1,8))::ubigint%4)::int g from pf order by id").pl()
y=q['y'].to_numpy();d=q['d'].to_numpy();grp=q['g'].to_numpy().copy()
ix=np.flatnonzero(y==1);sub=q[ix];rid=np.zeros(len(y),int)
for i,t,a,b in zip(ix,sub['ts'].dt.strftime('%Y/%m/%d %H:%M').to_list(),sub['fa'].to_list(),sub['ta'].to_list()):
    z=ring.get((t,a,b))
    if z: rid[i]=z;grp[i]=z%4
q=q.drop('ts','g')
L=[x for x in c.sql("select * from pf limit 0").columns if x not in('id','ts','d','fa','ta','y')]
r=np.random.default_rng(1);tr=(d>=T0)&(d<=T)&((y==1)|(r.random(len(y))<.1));va=(d==T+1)&((y==1)|(r.random(len(y))<.3))
ids=q['id'].to_numpy()
def feats(mask):
    c.register('want',pl.DataFrame({'id':ids[mask]}).to_arrow());o=c.sql("select pf.* from pf semi join want using(id) order by id").pl().select(L).cast(pl.Float32).to_numpy();c.unregister('want');return o
Xt,Xv=feats(tr),feats(va);yt,yv,gt=y[tr],y[va],grp[tr]
def fit(m,seed):
    mo=xgb.XGBClassifier(n_estimators=400,max_depth=6,learning_rate=.1,subsample=.8,colsample_bytree=.6,min_child_weight=5,eval_metric='aucpr',early_stopping_rounds=20,random_state=seed,n_jobs=4)
    return mo.fit(Xt[m],yt[m],eval_set=[(Xv,yv)],verbose=False)
full=fit(np.ones(len(yt),bool),0);mods=[fit(gt!=g,g) for g in range(4)];s=np.zeros(len(y),'f4')
for dd in range(1,END+1):
    for part in range(4):
        m=np.flatnonzero((d==dd)&(ids%4==part))
        if not len(m): continue
        X=feats(m)
        if T0<=dd<=T:
            for g in range(4):
                k=grp[m]==g
                if k.any(): s[m[k]]=mods[g].predict_proba(X[k])[:,1]
        else: s[m]=full.predict_proba(X)[:,1]
q.with_columns(p=pl.Series(s),ring=pl.Series(rid)).filter(pl.col('d')<=T+3).write_parquet(f'{B}/pay_{T}.parquet')
